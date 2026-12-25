#!/usr/bin/env python3
"""The patch intake's store: what is held, what the public list carries, and who may move a message from one to the other.

  python3 -I scripts/intake_store.py ROOT receive          one message on standard input; held, or dropped with a reason
  python3 -I scripts/intake_store.py ROOT held             what waits for a maintainer, with what check_patch.py finds in each patch
  python3 -I scripts/intake_store.py ROOT release MSGID --by NAME [--maintainers FILE]
  python3 -I scripts/intake_store.py ROOT reply PARENT-MSGID NEW-MSGID --by NAME [--state STATE] < text
  python3 -I scripts/intake_store.py ROOT take-down MSGID --by NAME --reason TEXT
  python3 -I scripts/intake_store.py ROOT list             what the public list carries, oldest first

ROOT holds two bare git repositories laid out as public-inbox lays out a list (one commit for each message, the message in a file `m`)
and an index. `held.git` keeps the exact bytes received and is never published. `list.git` keeps the normalised plain-text message,
and only after a maintainer releases it: it is what a read-only mirror carries. The rules, each one a theorem of the study's model
(research/company/004-how-agents-collaborate/formal/Forge.lean) or a test of it:

  * a message id is archived once; a reply is archived only after its parent (post_result, good_replies_are_older);
  * nothing is ever removed from the list: a take-down adds a message, and the history keeps the original until the repository is
    rewritten, which is a decision for the founder (post_keeps_every_message);
  * only a registered maintainer, never an agent, releases or replies (an_agent_never_signs); no trailer is added to any message;
  * only a maintainer's own message says where a series stands (`X-State`): `normalise` writes a sender's mail with a fixed set of
    headers, so no sender can set it;
  * nothing is sent: this makes no network call and no mail.

Limits (a flood is dropped, counted and never held): per sender per hour, per day, and the size of the held queue. The store trusts
its operator: `--by` names a maintainer and is not authenticated here, so releasing is a command a person runs on the store's host.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import hashlib
import os
import re
import sqlite3
import subprocess
import sys
from contextlib import contextmanager
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_patch as cp  # noqa: E402
import get_maintainer as gm  # noqa: E402
import intake_message as im  # noqa: E402

LIMITS = {"per_sender_hour": 20, "per_day": 500, "held": 2000}
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0"}
STATE = re.compile(r"(?:answered|changes|declined|withdrawn|accepted [0-9a-f]{40})\Z")   # `accepted` names the commit that is in main
SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (msgid TEXT PRIMARY KEY, sender TEXT, subject TEXT, kind TEXT, flags TEXT, state TEXT,
  received INTEGER, held_commit TEXT, list_commit TEXT, decided_by TEXT, decided_at INTEGER, rewrite_needed INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS drops (reason TEXT, at INTEGER);
"""


@dataclass(frozen=True)
class Outcome:
    status: str  # held dropped duplicate released replied taken-down discarded refused
    detail: str = ""


def iso(ts: int) -> str:
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git(repo: str | None, *args: str, data: bytes | None = None, env: dict | None = None, check: bool = True) -> bytes:
    cmd = ["git"] + (["-C", repo] if repo else []) + list(args)
    return subprocess.run(cmd, input=data, capture_output=True, check=check, env={**os.environ, **GIT_ENV, **(env or {})}).stdout


def _head(repo: str) -> str:
    return _git(repo, "rev-parse", "-q", "--verify", "refs/heads/master", check=False).decode().strip()


def _commit(repo: str, content: bytes, message: str, ts: int) -> str:
    """One commit holding exactly one file `m`: the layout of a public-inbox list. Compare-and-swap on the branch, never forced."""
    blob = _git(repo, "hash-object", "-w", "--stdin", data=content).decode().strip()
    tree = _git(repo, "mktree", data=f"100644 blob {blob}\tm\n".encode()).decode().strip()
    head = _head(repo)
    who = {"GIT_AUTHOR_NAME": "intake", "GIT_AUTHOR_EMAIL": "intake@gal.invalid", "GIT_COMMITTER_NAME": "intake",
           "GIT_COMMITTER_EMAIL": "intake@gal.invalid", "GIT_AUTHOR_DATE": f"{ts} +0000", "GIT_COMMITTER_DATE": f"{ts} +0000"}
    commit = _git(repo, "commit-tree", tree, *(["-p", head] if head else []), "-m", message, env=who).decode().strip()
    _git(repo, "update-ref", "refs/heads/master", commit, head or "0" * 40)
    return commit


class Store:
    def __init__(self, root: str, maintainers: dict[str, str]):
        """`maintainers` maps a registered maintainer's name to an address. Nobody else releases, replies or takes down."""
        self.root, self.maintainers = root, dict(maintainers)
        os.makedirs(root, exist_ok=True)
        self.held, self.list = os.path.join(root, "held.git"), os.path.join(root, "list.git")
        for path in (self.held, self.list):
            if not os.path.isdir(path):
                _git(None, "init", "--bare", "-q", "-b", "master", "--template=", path)
        self.db = sqlite3.connect(os.path.join(root, "index.sqlite"))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    @contextmanager
    def _locked(self):
        fd = os.open(os.path.join(self.root, "lock"), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def _row(self, msgid: str):
        return self.db.execute("SELECT * FROM messages WHERE msgid=?", (msgid,)).fetchone()

    def _count(self, sql: str, *args) -> int:
        return self.db.execute(sql, args).fetchone()[0]

    def _drop(self, reason: str, now: int) -> Outcome:
        self.db.execute("INSERT INTO drops VALUES (?, ?)", (reason, now))
        self.db.commit()
        return Outcome("dropped", reason)

    def receive(self, raw: bytes, now: int) -> Outcome:
        """Hold the exact bytes, or drop with the first reason. Nothing is published here."""
        d = im.examine(raw)
        with self._locked():
            if not d.ok:
                return self._drop(d.reasons[0], now)
            if self._row(d.msgid):
                return Outcome("duplicate")
            if self._count("SELECT COUNT(*) FROM messages WHERE sender=? AND held_commit IS NOT NULL AND received>?", d.sender, now - 3600) >= LIMITS["per_sender_hour"]:
                return self._drop("rate-limited-sender", now)
            if self._count("SELECT COUNT(*) FROM messages WHERE held_commit IS NOT NULL AND received>?", now - 86400) >= LIMITS["per_day"]:
                return self._drop("rate-limited-day", now)
            if self._count("SELECT COUNT(*) FROM messages WHERE state='held'") >= LIMITS["held"]:
                return self._drop("held-queue-full", now)
            commit = _commit(self.held, raw, d.msgid, now)
            self.db.execute("INSERT INTO messages (msgid, sender, subject, kind, flags, state, received, held_commit) VALUES (?,?,?,?,?,'held',?,?)",
                            (d.msgid, d.sender, d.subject, d.kind, ",".join(d.flags), now, commit))
            self.db.commit()
            return Outcome("held", ",".join(d.flags))

    def _parent_ok(self, in_reply_to: str) -> bool:
        ref = re.search(r"<[^<>\s]+>", in_reply_to or "")
        if not ref:
            return True
        row = self._row(ref.group(0))
        return bool(row and row["state"] in ("released", "taken-down"))

    def _publish(self, msg: bytes, msgid: str, now: int) -> str:
        return _commit(self.list, msg, msgid, now)

    def _post_as(self, by: str, msgid: str, subject: str, parent: str, text: str, now: int, state: str) -> None:
        """Publish a message a maintainer wrote, answering `parent`, and record it as released. The caller holds the lock."""
        d = im.Decision(True, [], msgid, self.maintainers[by].lower(), f"{by} <{self.maintainers[by]}>", subject, parent, parent, "", text, "reply")
        commit = self._publish(im.normalise(d, iso(now), X_State=state), msgid, now)
        self.db.execute("INSERT INTO messages (msgid, sender, subject, kind, flags, state, received, list_commit, decided_by, decided_at) "
                        "VALUES (?,?,?,'reply','','released',?,?,?,?)", (msgid, d.sender, subject, now, commit, by, now))

    def release(self, msgid: str, by: str, now: int) -> Outcome:
        """A maintainer moves a held message to the public list, once its parent is there."""
        if by not in self.maintainers:
            return Outcome("refused", "not-a-maintainer")
        with self._locked():
            row = self._row(msgid)
            if row is None:
                return Outcome("refused", "unknown")
            if row["state"] == "released":
                return Outcome("released", "already")
            if row["state"] != "held":
                return Outcome("refused", "state-" + row["state"])
            d = im.examine(_git(self.held, "show", f"{row['held_commit']}:m"))
            if not d.ok:  # cannot happen for what receive() held; refuse rather than publish
                return Outcome("refused", "not-publishable")
            if not self._parent_ok(d.in_reply_to):
                return Outcome("refused", "parent-not-archived")
            commit = self._publish(im.normalise(d, iso(row["received"])), msgid, now)
            self.db.execute("UPDATE messages SET state='released', list_commit=?, decided_by=?, decided_at=? WHERE msgid=?", (commit, by, now, msgid))
            self.db.commit()
            return Outcome("released")

    def reply(self, parent: str, msgid: str, text: str, by: str, now: int, state: str = "answered") -> Outcome:
        """A maintainer answers a message that is on the public list; the answer is published at once, with where the series now stands."""
        if by not in self.maintainers:
            return Outcome("refused", "not-a-maintainer")
        if not STATE.match(state):
            return Outcome("refused", "unknown-state")
        with self._locked():
            row = self._row(parent)
            if row is None or row["state"] not in ("released", "taken-down"):
                return Outcome("refused", "parent-not-archived")
            if self._row(msgid) or not im.MSGID.match(msgid):
                return Outcome("refused", "bad-or-taken-message-id")
            if not text.strip() or im.has_hidden(text):
                return Outcome("refused", "empty-or-hidden-text")
            subject = row["subject"] if row["subject"].lower().startswith("re:") else "Re: " + row["subject"]
            self._post_as(by, msgid, subject, parent, text, now, state)
            self.db.commit()
            return Outcome("replied")

    def take_down(self, msgid: str, by: str, reason: str, now: int) -> Outcome:
        """Say on the list that a published message was removed. History keeps the original until the repository is rewritten."""
        if by not in self.maintainers:
            return Outcome("refused", "not-a-maintainer")
        with self._locked():
            row = self._row(msgid)
            if row is None or row["state"] != "released":
                return Outcome("refused", "not-released")
            tomb = f"<takedown.{hashlib.sha256(msgid.encode()).hexdigest()[:16]}@gal.run>"
            self._post_as(by, tomb, "Removed: " + row["subject"], msgid, f"A maintainer removed this message: {' '.join(reason.split())}\n", now, "removed")
            self.db.execute("UPDATE messages SET state='taken-down', rewrite_needed=1, decided_by=?, decided_at=? WHERE msgid=?", (by, now, msgid))
            self.db.commit()
            return Outcome("taken-down", "original stays in history until the repository is rewritten")

    def discard(self, msgid: str, by: str, now: int) -> Outcome:
        """A maintainer rejects a held message. It never reaches the list; the held repository is private."""
        if by not in self.maintainers:
            return Outcome("refused", "not-a-maintainer")
        with self._locked():
            row = self._row(msgid)
            if row is None or row["state"] != "held":
                return Outcome("refused", "not-held")
            self.db.execute("UPDATE messages SET state='discarded', decided_by=?, decided_at=? WHERE msgid=?", (by, now, msgid))
            self.db.commit()
            return Outcome("discarded")

    def state(self, msgid: str) -> str | None:
        row = self._row(msgid)
        return row["state"] if row else None

    def held_ids(self) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT msgid FROM messages WHERE state='held' ORDER BY received, msgid")]

    def report(self, msgid: str) -> list[str]:
        """What scripts/check_patch.py says about a held patch, read on the text that would be published: advice for the maintainer who reads
        it, never a condition of release (a message that is not a patch has nothing to check)."""
        row = self._row(msgid)
        if row is None or row["state"] != "held" or row["kind"] != "patch":
            return []
        d = im.examine(_git(self.held, "show", f"{row['held_commit']}:m"))
        return [str(f) for f in cp.check(im.normalise(d, iso(row["received"])).decode("utf-8"))] if d.ok else []

    def needs_rewrite(self) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT msgid FROM messages WHERE rewrite_needed=1 ORDER BY msgid")]

    def drops(self) -> dict[str, int]:
        return {r[0]: r[1] for r in self.db.execute("SELECT reason, COUNT(*) FROM drops GROUP BY reason")}

    def list_messages(self) -> list[bytes]:
        """What the public list carries, oldest first, as published."""
        commits = _git(self.list, "rev-list", "--reverse", "refs/heads/master", check=False).decode().split()
        return [_git(self.list, "show", f"{c}:m") for c in commits]


def maintainers_from(path: str) -> dict[str, str]:
    """The registered maintainers: every `M: Name <address>` of a MAINTAINERS file."""
    with open(path, encoding="utf-8") as fh:
        sections = gm.parse(fh.read())
    out = {}
    for s in sections:
        for m in s.get("M", []):
            found = re.fullmatch(r"(.+?)\s*<([^<>]+)>", m)
            if found:
                out[found.group(1)] = found.group(2)
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root")
    ap.add_argument("action", choices=["receive", "held", "release", "reply", "take-down", "list"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--by", default="")
    ap.add_argument("--reason", default="")
    ap.add_argument("--state", default="answered")
    ap.add_argument("--maintainers", default=gm.DEFAULT)
    a = ap.parse_args(argv)
    store = Store(a.root, maintainers_from(a.maintainers))
    now = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    if a.action == "receive":
        out = store.receive(sys.stdin.buffer.read(), now)
    elif a.action == "held":
        for msgid in store.held_ids():
            row = store._row(msgid)
            print("\t".join([msgid, row["kind"], row["sender"], row["flags"] or "-"]))
            for line in store.report(msgid):
                print("    " + line)
        return 0
    elif a.action == "list":
        sys.stdout.buffer.write(b"\n\x00\n".join(store.list_messages()))
        return 0
    elif a.action == "release" and len(a.ids) == 1:
        out = store.release(a.ids[0], a.by, now)
    elif a.action == "reply" and len(a.ids) == 2:
        out = store.reply(a.ids[0], a.ids[1], sys.stdin.read(), a.by, now, a.state)
    elif a.action == "take-down" and len(a.ids) == 1 and a.reason:
        out = store.take_down(a.ids[0], a.by, a.reason, now)
    else:
        ap.print_usage(sys.stderr)
        return 2
    print(f"{out.status}{': ' + out.detail if out.detail else ''}")
    return 0 if out.status in ("held", "released", "replied", "taken-down", "duplicate") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
