#!/usr/bin/env python3
"""Hand a maintainer's signed commands that arrive by mail (a release, an answer) to intake_release.py, once, before the normal poller sees the Maildir.

  python3 -I scripts/intake_release_poll.py STORE_ROOT MAILDIR --allowed-signers FILE [--maintainers FILE] [--limit N]

A maintainer signs a record (intake_release.py) and mails it, from their own machine, to the list's own address (scripts/send_release.py composes the
mail). The mail is a COMMAND when its Subject starts with `GAL RELEASE` or `GAL ANSWER`. Such a mail never goes to the normal intake, whatever it holds: it is read
(at most MAX_BYTES of it), and carried out only if it is one plain-text part whose body is the record followed by the armored SSH signature, and
intake_release.carry_out accepts it. Anything else about it is refused. The file then moves to MAILDIR/release/done (carried out) or MAILDIR/release/refused,
and one line goes to MAILDIR/release-log.jsonl: the time, a hash of the file name, the status, the reason and the first 16 characters of the record's digest;
never the text. A mail whose Subject starts with neither is not touched: the normal poller takes it. A link is never followed, nothing is deleted,
nothing is sent, no network is used. Standard library only; the host holds only the maintainer's public key."""
from __future__ import annotations

import argparse
import datetime
import email
import email.policy
import hashlib
import json
import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_release as ir  # noqa: E402
import intake_store as st  # noqa: E402

PREFIXES = ("GAL RELEASE", "GAL ANSWER")
MAX_BYTES = 16384


def split_command(raw: bytes) -> tuple[bytes, bytes]:
    """(record, signature) of a command mail, or a Refused: one plain-text part, the record, then the armored signature."""
    msg = email.message_from_bytes(raw, policy=email.policy.default)
    if msg.is_multipart() or msg.get_content_type() != "text/plain":
        raise ir.Refused("a release command is one plain-text part")
    body = msg.get_content().replace("\r\n", "\n")   # mail is carried with CRLF line ends; the record was signed with LF
    cut = body.find(ir.BEGIN)
    if cut < 1:
        raise ir.Refused("no SSH signature in the command")
    record = body[:cut].rstrip("\n") + "\n"
    signature = body[cut:].strip() + "\n"
    if not signature.isascii():
        raise ir.Refused("the signature is not ASCII")
    return record.encode("utf-8"), signature.encode("ascii")   # the record's own format says what may be in it


def is_command(path: str) -> tuple[bool, bytes]:
    """Whether the file is a command (its Subject starts with the prefix), and what was read of it (never more than MAX_BYTES + 1)."""
    with open(path, "rb") as fh:
        raw = fh.read(MAX_BYTES + 1)
    head = raw.split(b"\n\n", 1)[0].decode("utf-8", "replace")
    msg = email.message_from_string(head, policy=email.policy.default)
    return " ".join(str(msg.get("Subject", "")).split()).startswith(PREFIXES), raw


def poll(store: st.Store, root: str, maildir: str, allowed_signers: str, now: int, limit: int = 50) -> dict[str, int]:
    new = os.path.join(maildir, "new")
    counts: dict[str, int] = {}
    handled = 0
    for name in sorted(os.listdir(new)):
        path = os.path.join(new, name)
        try:
            if not stat.S_ISREG(os.lstat(path).st_mode):
                continue
            command, raw = is_command(path)
        except OSError:
            continue
        if not command:
            continue
        if handled >= limit:
            break
        handled += 1
        digest = ""
        try:
            if len(raw) > MAX_BYTES:
                raise ir.Refused("the command is larger than a release command can be")
            record, signature = split_command(raw)
            digest = hashlib.sha256(record).hexdigest()[:16]
            out = ir.carry_out(store, root, record, signature, allowed_signers, now)
            status, reason = out.status, out.detail
        except ir.Refused as why:
            status, reason = "refused", str(why)
        except ValueError:   # includes UnicodeError
            status, reason = "refused", "unreadable"
        dest = "done" if status in ("released", "replied") else "refused"
        os.makedirs(os.path.join(maildir, "release", dest), exist_ok=True)
        os.replace(path, os.path.join(maildir, "release", dest, name))
        line = {"at": st.iso(now), "file": hashlib.sha256(name.encode("utf-8", "replace")).hexdigest()[:16], "status": status, "reason": reason, "record": digest}
        with open(os.path.join(maildir, "release-log.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(line) + "\n")
        counts[status] = counts.get(status, 0) + 1
    return counts


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("store")
    ap.add_argument("maildir")
    ap.add_argument("--allowed-signers", required=True)
    ap.add_argument("--maintainers", default=st.gm.DEFAULT)
    ap.add_argument("--limit", type=int, default=50)
    a = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(a.maildir, "new")):
        print(f"intake_release_poll: {a.maildir}/new does not exist", file=sys.stderr)
        return 2
    store = st.Store(a.store, st.maintainers_from(a.maintainers))
    counts = poll(store, a.store, a.maildir, a.allowed_signers, int(datetime.datetime.now(datetime.timezone.utc).timestamp()), a.limit)
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
