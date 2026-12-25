#!/usr/bin/env python3
"""Patch series on the public list: which released messages make one series, whether it is complete, and the files that apply it.

  python3 -I scripts/intake_series.py ROOT series                    every series the list carries, complete or not, as JSON lines
  python3 -I scripts/intake_series.py ROOT export MSGID OUT_DIR      one series (MSGID: its cover letter or any of its messages) as
                                                                     OUT_DIR/series.json and OUT_DIR/0001.mbox, 0002.mbox, ...
  python3 -I scripts/intake_series.py SERIES_DIR apply REPO          the exported files, applied to the clean git repository REPO whose HEAD is the base

ROOT is the intake store (intake_store.py). Only released messages are on `list.git`, so a series is built from nothing a maintainer has not
released. `series` and `export` read the list and write files; they apply nothing. `apply` runs `git am --patch-format=mboxrd --keep-cr` on the
exported files in a scratch repository you name, with hooks off and no identity of anyone's: it refuses unless the series is complete, the
repository is clean and at the series' base commit, every patch applies, and the result adds no symbolic link or submodule (a refused apply leaves the
repository where it was; git itself refuses a path inside .git). Nothing here makes a network call or sends mail.

A series is the messages of one thread that carry the same `[PATCH ... vN i/n]` version, ordered by i. It is **complete** only when
patches 1..n are each present exactly once, every message names the same n, n is at most MAX_PATCHES, and nothing names a prerequisite
patch. An incomplete series is reported with its problems and is never exported as if it were whole. The record carries every message of
the thread (the review trail), the base commit when the cover letter or first patch names one (`git format-patch --base`), and a digest
over the patches in order, so a later step can bind to exactly these bytes.

Standard library only; the list's messages are data, never instructions.
"""
from __future__ import annotations

import argparse
import email
import email.policy
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_store as st  # noqa: E402

MAX_PATCHES = 100
MAX_DEPTH = 500
MSGID = re.compile(r"<[^<>\s]+>")
BRACKET = re.compile(r"\[([^\]\n]{1,200})\]")
INDEX = re.compile(r"(\d{1,4})/(\d{1,4})\Z")
VERSION = re.compile(r"v(\d{1,3})\Z", re.I)
REPLY = re.compile(r"\s*(re|fw|fwd|aw|sv)(\[\d+\])?\s*:", re.I)
HAS_DIFF = re.compile(r"^(diff --git |--- a/|\+\+\+ b/|@@ )", re.M)
BASE = re.compile(r"^base-commit: ([0-9a-f]{40})[ \t]*$", re.M)
PREREQ = re.compile(r"^prerequisite-patch-id: ", re.M)


def parse_subject(subject: str):
    """(version, index, total) of a `[... PATCH ... vN i/n]` subject, or None when it is not a patch subject."""
    for group in BRACKET.findall(subject):
        tokens = group.split()
        if not any(t.upper() == "PATCH" for t in tokens):
            continue
        version, index, total = 1, 1, 1
        for t in tokens:
            if VERSION.match(t):
                version = int(t[1:])
            elif INDEX.match(t):
                index, total = (int(x) for x in t.split("/"))
        return version, index, total
    return None


class Msg:
    __slots__ = ("msgid", "parent", "subject", "sender", "body", "raw", "sha256", "parsed")

    def __init__(self, raw: bytes):
        m = email.message_from_bytes(raw, policy=email.policy.default)
        ids = MSGID.findall(str(m.get("Message-ID", "")))
        self.msgid = ids[0] if ids else ""
        reply = MSGID.findall(str(m.get("In-Reply-To", "")))
        refs = MSGID.findall(str(m.get("References", "")))
        self.parent = reply[0] if reply else (refs[-1] if refs else "")
        self.subject = " ".join(str(m.get("Subject", "")).split())
        self.sender = " ".join(str(m.get("From", "")).split())
        self.body = raw.partition(b"\n\n")[2].decode("utf-8", "replace")
        self.raw = raw
        self.sha256 = hashlib.sha256(raw).hexdigest()
        # A reply is never part of a series, whatever patch subject it quotes; a numbered patch carries a diff (a cover letter, number 0, does not).
        self.parsed = None if REPLY.match(self.subject) else parse_subject(self.subject)
        if self.parsed and self.parsed[1] >= 1 and not HAS_DIFF.search(self.body):
            self.parsed = None


def thread_root(msgs: dict, mid: str) -> str:
    """The topmost message on the list; for a loop of replies, the smallest id in the loop, so every member of it agrees."""
    path = []
    while mid not in path and len(path) < MAX_DEPTH:
        path.append(mid)
        parent = msgs[mid].parent
        if not parent or parent not in msgs:
            return mid
        mid = parent
    return min(path[path.index(mid):]) if mid in path else min(path)


def load(raws: list[bytes]) -> dict[str, Msg]:
    """The list's messages by id, in list order (the first of a repeated id wins; a message without an id is ignored)."""
    msgs: dict[str, Msg] = {}
    for raw in raws:
        m = Msg(raw)
        if m.msgid and m.msgid not in msgs:
            msgs[m.msgid] = m
    return msgs


def assemble(raws: list[bytes]) -> list[dict]:
    """Every series on the list, oldest root first. A dict per series: see the module note. Pure: no file, no process."""
    msgs = load(raws)
    order = list(msgs)
    roots = {mid: thread_root(msgs, mid) for mid in order}
    groups: dict[tuple, list[str]] = {}
    for mid in order:
        if msgs[mid].parsed:
            groups.setdefault((roots[mid], msgs[mid].parsed[0]), []).append(mid)
    series = []
    for (root, version), mids in groups.items():
        problems, by_index = [], {}
        totals = {msgs[mid].parsed[2] for mid in mids}
        for mid in mids:
            by_index.setdefault(msgs[mid].parsed[1], []).append(mid)
        total = max(totals)
        limit = min(total, MAX_PATCHES)
        if len(totals) > 1:
            problems.append(f"the messages name different totals: {sorted(totals)}")
        if total > MAX_PATCHES:
            problems.append(f"{total} patches: more than {MAX_PATCHES}")
        if total < 1:
            problems.append("a series of no patches")
        for index, ids in sorted(by_index.items()):
            if len(ids) > 1:
                problems.append(f"patch {index} appears {len(ids)} times: {' '.join(ids)}")
        missing = [i for i in range(1, limit + 1) if i not in by_index]
        if missing:
            problems.append(f"missing patches: {missing[:20]}")
        extra = [i for i in by_index if i > total]
        if extra:
            problems.append(f"patch numbers beyond the total: {sorted(extra)[:20]}")
        cover = (by_index.get(0) or [None])[0]
        first = (by_index.get(1) or [None])[0]
        texts = [msgs[x].body for x in (cover, first) if x]
        bases = {b for t in texts for b in BASE.findall(t)}
        if len(bases) > 1:
            problems.append("the cover letter and the first patch name different base commits")
        if any(PREREQ.search(msgs[x].body) for x in mids):
            problems.append("the series names prerequisite patches, which this tool does not fetch")
        patches = [{"index": i, "msgid": ids[0], "subject": msgs[ids[0]].subject, "sender": msgs[ids[0]].sender,
                    "sha256": msgs[ids[0]].sha256} for i, ids in sorted(by_index.items()) if 1 <= i <= limit and len(ids) == 1]
        thread = [mid for mid in order if roots[mid] == root and mid not in mids]
        digest = hashlib.sha256(json.dumps([[p["index"], p["sha256"]] for p in patches], separators=(",", ":")).encode()).hexdigest()
        series.append({"schema": 1, "kind": "gal-list-series", "root": root, "cover": cover, "version": version, "total": total,
                       "subject": msgs[cover or first or mids[0]].subject, "base_commit": next(iter(bases)) if len(bases) == 1 else None,
                       "patches": patches, "thread": thread, "digest": digest, "complete": not problems, "problems": problems})
    return series


def raw_messages(root: str) -> list[bytes]:
    if not os.path.isdir(os.path.join(root, "list.git")):
        raise SystemExit(f"{root}: no intake store here (no list.git); nothing is created")
    return st.Store(root, {}).list_messages()


def mboxrd(raw: bytes) -> bytes:
    """One message as one mboxrd record: a `From ` line, every body line that starts with `>*From ` quoted once more."""
    text = re.sub(rb"^(>*From )", rb">\1", raw if raw.endswith(b"\n") else raw + b"\n", flags=re.M)
    return b"From %s Mon Sep 17 00:00:00 2001\n%s\n" % (hashlib.sha1(raw).hexdigest().encode(), text)


def select(series: list[dict], msgid: str) -> dict:
    own = [s for s in series if msgid == s["cover"] or msgid in [p["msgid"] for p in s["patches"]]]
    hits = own or [s for s in series if msgid == s["root"] or msgid in s["thread"]]   # each version counts the others' messages as its thread
    if len(hits) != 1:
        raise SystemExit(f"{msgid}: {'no series' if not hits else 'more than one series'} on the list carries it")
    return hits[0]


def export(root: str, msgid: str, out: str) -> dict:
    raws = raw_messages(root)
    chosen = select(assemble(raws), msgid)
    if not chosen["complete"]:
        raise SystemExit("not exported: the series is incomplete: " + "; ".join(chosen["problems"]))
    msgs = load(raws)
    os.makedirs(out, mode=0o700, exist_ok=False)
    for p in chosen["patches"]:
        with open(os.path.join(out, "%04d.mbox" % p["index"]), "xb") as fh:
            fh.write(mboxrd(msgs[p["msgid"]].raw))
    with open(os.path.join(out, "series.json"), "x", encoding="utf-8") as fh:
        fh.write(json.dumps(chosen, indent=1, sort_keys=True) + "\n")
    return chosen


GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_NAME": "gal patch list", "GIT_AUTHOR_EMAIL": "list@gal.invalid",
           "GIT_COMMITTER_NAME": "gal patch list", "GIT_COMMITTER_EMAIL": "list@gal.invalid"}


def run_git(repo: str, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """git in REPO with the repository's hooks switched off, no signing and, unless ENV says otherwise, the list as committer."""
    return subprocess.run(["git", "-C", repo, "-c", "core.hooksPath=" + os.devnull, "-c", "commit.gpgsign=false", *args], capture_output=True, text=True,
                          env={**os.environ, **GIT_ENV, **(env or {})}, timeout=600)


def git(repo: str, *args: str, env: dict[str, str] | None = None) -> str:
    run = run_git(repo, *args, env=env)
    if run.returncode:
        raise SystemExit(f"git {args[0]} failed: {(run.stderr or run.stdout).strip().splitlines()[-1:] or ['']}")
    return run.stdout


def apply_series(series_dir: str, repo: str) -> dict:
    """The exported series on REPO's HEAD, or a refusal that leaves REPO as it was."""
    with open(os.path.join(series_dir, "series.json"), encoding="utf-8") as fh:
        info = json.load(fh)
    if info.get("kind") != "gal-list-series" or info.get("complete") is not True or not info.get("patches"):
        raise SystemExit("not applied: series.json is not a complete series")
    files = ["%04d.mbox" % p["index"] for p in info["patches"]]
    if sorted(os.listdir(series_dir)) != sorted(files + ["series.json"]):
        raise SystemExit("not applied: the directory is not exactly series.json and one file for each patch")
    base = git(repo, "rev-parse", "--verify", "HEAD^{commit}").strip()
    if git(repo, "status", "--porcelain", "--untracked-files=all").strip():
        raise SystemExit("not applied: the repository is not clean")
    if info.get("base_commit") and info["base_commit"] != base:
        raise SystemExit(f"not applied: the series is based on {info['base_commit'][:12]} and the repository is at {base[:12]}: the author must rebase")
    run = run_git(repo, "am", "--patch-format=mboxrd", "--keep-cr", "--no-3way", *[os.path.join(os.path.abspath(series_dir), f) for f in files])
    if run.returncode:
        run_git(repo, "am", "--abort")
        run_git(repo, "reset", "-q", "--hard", base)
        raise SystemExit("not applied: git am refused: " + ((run.stderr or run.stdout).strip().splitlines() or [""])[-1])
    head = git(repo, "rev-parse", "HEAD").strip()
    count = len(git(repo, "rev-list", f"{base}..{head}").split())
    raw = git(repo, "diff", "--raw", "-z", "--no-renames", base, head).split("\0")
    changes = [(raw[i].split(), raw[i + 1]) for i in range(0, len(raw) - 1, 2) if raw[i].startswith(":")]   # (old mode, new mode, ...), path
    if count != info["total"] or any(m[0] in (":120000", ":160000") or m[1] in ("120000", "160000") for m, path in changes):
        run_git(repo, "reset", "-q", "--hard", base)
        raise SystemExit("not applied: the result has the wrong number of commits, a symbolic link or a submodule")
    return {"base": base, "head": head, "commits": count, "paths": sorted({path for _, path in changes}), "series_digest": info["digest"], "root": info["root"],
            "cover": info["cover"], "subject": info["subject"], "thread": info["thread"]}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("series")
    ex = sub.add_parser("export")
    ex.add_argument("msgid")
    ex.add_argument("out")
    ap_ = sub.add_parser("apply")
    ap_.add_argument("repo")
    a = ap.parse_args(argv)
    if a.cmd == "apply":
        print(json.dumps(apply_series(a.root, a.repo), sort_keys=True))
    elif a.cmd == "series":
        for s in assemble(raw_messages(a.root)):
            print(json.dumps(s, sort_keys=True))
    else:
        print(json.dumps(export(a.root, a.msgid, a.out), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
