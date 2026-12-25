#!/usr/bin/env python3
"""Compose, and with --send deliver, the mail that carries a signed record, a release or an answer, to the patch list.

  python3 -I scripts/send_release.py RECORD SIGNATURE --from ADDRESS [--to patches@lists.gal.run] [--smtp-host mx.lists.gal.run] [--send]

Run by the maintainer on their own machine, after `ssh-keygen -Y sign -f KEY -n gal-list-release RECORD` (the namespace is the same for both). Without --send it prints the message (read it first).
With --send it delivers it straight to the list's mail host on port 25, as any mail server would, with no login: the signature is the authority, not the sender.
The mail is one plain-text part: the record exactly as signed, then the armored signature. A release is plain ASCII; an answer travels as base64, so that no mail
server changes a line of it. It holds no secret (the record names a message, and an answer is published; the signature is public by nature). Standard library only."""
from __future__ import annotations

import argparse
import email.utils
import hashlib
import smtplib
import sys
import time
from email.message import EmailMessage
from email.policy import SMTP


def compose(record: bytes, signature: bytes, sender: str, to: str) -> EmailMessage:
    answer = record.startswith(b"gal-list-answer v1\n")
    if not (answer or record.isascii()) or not signature.isascii() or not signature.startswith(b"-----BEGIN SSH SIGNATURE-----"):
        raise SystemExit("send_release: the record or the signature is not what ssh-keygen -Y sign makes")
    named = "to: " if answer else "msgid: "
    msgid = next((line[len(named):] for line in record.decode("utf-8").split("\n") if line.startswith(named)), "")
    msg = EmailMessage(policy=SMTP)
    msg["From"], msg["To"] = sender, to
    msg["Subject"] = ("GAL ANSWER " if answer else "GAL RELEASE ") + msgid[:200]
    msg["Date"] = email.utils.formatdate(localtime=False)
    msg["Message-ID"] = f"<release.{hashlib.sha256(record).hexdigest()[:20]}.{int(time.time())}@release.gal.invalid>"
    msg.set_content(record.decode("utf-8").rstrip("\n") + "\n\n" + signature.decode("ascii").strip() + "\n", subtype="plain",
                    **({"charset": "utf-8", "cte": "base64"} if answer else {"charset": "us-ascii", "cte": "7bit"}))
    return msg


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("record")
    ap.add_argument("signature")
    ap.add_argument("--from", dest="sender", required=True)
    ap.add_argument("--to", default="patches@lists.gal.run")
    ap.add_argument("--smtp-host", default="mx.lists.gal.run")   # the list domain has an MX record, not an address: deliver to the host it names
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args(argv)
    with open(a.record, "rb") as fh:
        record = fh.read(16384)
    with open(a.signature, "rb") as fh:
        signature = fh.read(8192)
    msg = compose(record, signature, a.sender, a.to)
    if not a.send:
        sys.stdout.write(msg.as_string())
        return 0
    with smtplib.SMTP(a.smtp_host, 25, timeout=30) as smtp:
        smtp.send_message(msg)
    print(f"delivered to {a.smtp_host}:25 for {a.to}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
