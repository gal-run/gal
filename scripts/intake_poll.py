#!/usr/bin/env python3
"""Feed a directory of received messages to the patch intake store, once.

  python3 -I scripts/intake_poll.py STORE_ROOT MAILDIR [--maintainers FILE] [--limit N]

MAILDIR follows the Maildir convention: whatever puts a message there writes it into `tmp/` and renames it into `new/`, so a file in `new/` is
complete, and `tmp/` is never read. Each file in `new/` is one message. It is handed to the store's `receive`, then moved to `done/` (held, or a
duplicate of one already held) or to `dropped/` (refused, or unreadable). A line goes to `MAILDIR/log.jsonl` for each file: the time, a hash of the
file name, the outcome and the reason, never the text of the message. A symbolic link is never followed, a file larger than the intake's limit is
read only as far as that limit, and nothing is ever deleted: the producer's copy is the original. This sends nothing. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import get_maintainer as gm  # noqa: E402
import intake_message as im  # noqa: E402
import intake_store as st  # noqa: E402


def _log(maildir: str, now: int, name: str, status: str, reason: str) -> None:
    line = {"at": st.iso(now), "file": hashlib.sha256(name.encode("utf-8", "replace")).hexdigest()[:16], "status": status, "reason": reason}
    with open(os.path.join(maildir, "log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(line) + "\n")


def poll(store: st.Store, maildir: str, now: int, limit: int = 500) -> dict[str, int]:
    """Hand every complete file of MAILDIR/new to the store, oldest name first, at most `limit` of them. Returns the counts of the outcomes."""
    new = os.path.join(maildir, "new")
    for sub in ("done", "dropped"):
        os.makedirs(os.path.join(maildir, sub), exist_ok=True)
    counts: dict[str, int] = {}
    for name in sorted(os.listdir(new))[:limit]:
        path = os.path.join(new, name)
        try:
            if not stat.S_ISREG(os.lstat(path).st_mode):  # a link, a directory, a device: never followed
                status, reason = "dropped", "not-a-file"
            else:
                with open(path, "rb") as fh:
                    raw = fh.read(im.LIMITS["bytes"] + 1)
                out = store.receive(raw, now)
                status, reason = out.status, out.detail
        except OSError:
            status, reason = "dropped", "unreadable"
        dest = "done" if status in ("held", "duplicate") else "dropped"
        os.replace(path, os.path.join(maildir, dest, name))
        _log(maildir, now, name, status, reason)
        counts[status] = counts.get(status, 0) + 1
    return counts


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("store")
    ap.add_argument("maildir")
    ap.add_argument("--maintainers", default=gm.DEFAULT)
    ap.add_argument("--limit", type=int, default=500)
    a = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(a.maildir, "new")):
        print(f"intake_poll: {a.maildir}/new does not exist", file=sys.stderr)
        return 2
    store = st.Store(a.store, st.maintainers_from(a.maintainers))
    counts = poll(store, a.maildir, int(datetime.datetime.now(datetime.timezone.utc).timestamp()), a.limit)
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
