#!/usr/bin/env python3
"""Compose, and with --send deliver, the mail that carries a signed release record to the patch list.

  python3 -I scripts/send_release.py RECORD SIGNATURE --from ADDRESS [--to patches@lists.gal.run] [--smtp-host mx.lists.gal.run] [--send]

Run by the maintainer on their own machine, after `ssh-keygen -Y sign -f KEY -n gal-list-release RECORD`. Without --send it prints the message (read it first).
With --send it delivers it straight to the list's mail host on port 25, as any mail server would, with no login: the signature is the authority, not the sender.
The mail is plain ASCII text in one part: the record exactly as signed, then the armored signature. It holds no secret (the record names a message and its
digest; the signature is public by nature). Standard library only."""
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
    if not record.isascii() or not signature.isascii() or not signature.startswith(b"-----BEGIN SSH SIGNATURE-----"):
        raise SystemExit("send_release: the record or the signature is not what ssh-keygen -Y sign makes")
    lines = record.decode("ascii").splitlines()
    msgid = next((line[len("msgid: "):] for line in lines if line.startswith("msgid: ")), "")
    msg = EmailMessage(policy=SMTP)
    msg["From"], msg["To"] = sender, to
    msg["Subject"] = "GAL RELEASE " + msgid[:200]
    msg["Date"] = email.utils.formatdate(localtime=False)
    msg["Message-ID"] = f"<release.{hashlib.sha256(record).hexdigest()[:20]}.{int(time.time())}@release.gal.invalid>"
    msg.set_content(record.decode("ascii").rstrip("\n") + "\n\n" + signature.decode("ascii").strip() + "\n", subtype="plain", charset="us-ascii", cte="7bit")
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
        record = fh.read(4096)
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
