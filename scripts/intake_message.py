#!/usr/bin/env python3
"""Examine one incoming message for the patch intake: take it or drop it, and say why.

  python3 -I scripts/intake_message.py FILE        the decision as JSON; exit 0 when the message is taken, 1 when it is dropped

The message is data. This reads it and never runs, opens, follows or obeys anything in it. It takes plain text and patch parts only
(a mail client's HTML alternative is ignored when a plain-text part sits beside it; a picture is left out and counted; HTML alone, and
every other kind of attachment, are dropped), refuses a message that is too big, too deeply nested or has too many parts, and needs
exactly one well-formed Message-ID and a sender address. What it takes is turned into a normalised plain-text message (`normalise`): the
same words, in UTF-8, with a fixed set of headers, so nothing but text reaches the public archive. Standard library only.
"""
from __future__ import annotations

import email
import email.policy
import email.utils
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field

LIMITS = {"bytes": 1_048_576, "depth": 4, "parts": 8, "headers": 200, "header_bytes": 16_384, "id_bytes": 255}
TEXT_OK = {"text/plain", "text/x-patch", "text/x-diff"}
IGNORED = {"application/pgp-signature"}
MSGID = re.compile(r"<[^<>\s@]+@[^<>\s@]+>\Z")
PATCH_BODY = re.compile(r"^(diff --git |--- a/|\+\+\+ b/|@@ )", re.M)
INVISIBLE = {"Cf", "Cc"}


def has_hidden(text: str) -> bool:
    """Invisible or control characters other than ordinary white space: they can hide text from a reader."""
    return any(unicodedata.category(c) in INVISIBLE and c not in "\t\n\r\f" for c in text)


@dataclass
class Decision:
    ok: bool
    reasons: list[str] = field(default_factory=list)
    msgid: str = ""
    sender: str = ""          # the address, lower case
    sender_header: str = ""   # name and address as sent
    subject: str = ""
    in_reply_to: str = ""
    references: str = ""
    date: str = ""
    text: str = ""
    kind: str = "other"       # patch | reply | other
    flags: list[str] = field(default_factory=list)
    pictures: int = 0         # left out of the text

    def as_json(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "text"} | {"text_bytes": len(self.text.encode("utf-8"))}


class _Drop(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def _leaves(part, depth: int, seen: list[int]) -> list[str]:
    """The text of every part we take, in order; `seen` counts [parts, pictures]. Raises _Drop for a part we refuse."""
    ctype = part.get_content_type()
    if part.is_multipart():
        if depth + 1 > LIMITS["depth"]:
            raise _Drop("mime-too-deep")
        children = part.get_payload()
        if ctype == "multipart/alternative":
            kept = [c for c in children if c.is_multipart() or c.get_content_type() in TEXT_OK]
            if not kept:
                raise _Drop("no-plain-text")  # HTML alone
            seen[0] += len(children) - len(kept)
            children = kept
        out: list[str] = []
        for child in children:
            out += _leaves(child, depth + 1, seen)
        return out
    seen[0] += 1
    if seen[0] > LIMITS["parts"]:
        raise _Drop("too-many-parts")
    if ctype in IGNORED:
        return []
    if part.get_content_maintype() == "image":
        seen[1] += 1
        return []
    if ctype not in TEXT_OK:
        raise _Drop("attachment-not-allowed")
    payload = part.get_payload(decode=True) or b""
    try:
        return [payload.decode(part.get_content_charset() or "utf-8", "strict")]
    except (UnicodeDecodeError, LookupError):
        raise _Drop("bad-encoding") from None


def examine(raw: bytes) -> Decision:
    """The decision about one message. Pure: no files, no network, no clock."""
    if len(raw) > LIMITS["bytes"]:
        return Decision(False, ["too-big"])
    if b"\x00" in raw:
        return Decision(False, ["nul-byte"])
    try:
        head = re.split(rb"\r?\n\r?\n", raw, maxsplit=1)[0]
        if len(head) > LIMITS["header_bytes"]:
            return Decision(False, ["headers-too-big"])
        msg = email.message_from_bytes(raw, policy=email.policy.default)
        if len(msg.keys()) > LIMITS["headers"]:
            return Decision(False, ["too-many-headers"])
        ids = msg.get_all("Message-ID") or []
        if len(ids) != 1:
            return Decision(False, ["no-message-id" if not ids else "many-message-ids"])
        msgid = str(ids[0]).strip()
        if len(msgid.encode()) > LIMITS["id_bytes"] or not MSGID.match(msgid):
            return Decision(False, ["bad-message-id"])
        sender_header = " ".join(str(msg.get("From", "")).split())
        addr = email.utils.parseaddr(sender_header)[1]
        if not re.fullmatch(r"[^@\s<>]+@[^@\s<>]+", addr):
            return Decision(False, ["bad-from"])
        seen = [0, 0]
        pieces = _leaves(msg, 0, seen)
    except _Drop as d:
        return Decision(False, [d.reason])
    except Exception:  # an unparseable or hostile structure (RecursionError included) is dropped, never crashed on
        return Decision(False, ["unparseable"])
    text = "\n".join(pieces)
    if not pieces:
        return Decision(False, ["no-plain-text"])
    if not text.strip():
        return Decision(False, ["empty"])
    subject = " ".join(str(msg.get("Subject", "")).split())
    in_reply_to = " ".join(str(msg.get("In-Reply-To", "")).split())
    flags = ["hidden-characters"] if has_hidden(text + subject) else []
    kind = "patch" if re.search(r"\[PATCH", subject, re.I) and PATCH_BODY.search(text) else "reply" if in_reply_to else "other"
    return Decision(True, [], msgid, addr.lower(), sender_header, subject, in_reply_to, " ".join(str(msg.get("References", "")).split()),
                    " ".join(str(msg.get("Date", "")).split()), text, kind, flags, seen[1])


def normalise(d: Decision, received: str, **extra: str) -> bytes:
    """The message as the public archive carries it: fixed headers, one plain-text body, UTF-8. Never the original bytes."""
    def line(name: str, value: str) -> str:
        return f"{name}: {' '.join(value.split())}\n" if value else ""
    head = (line("Message-ID", d.msgid) + line("From", d.sender_header) + line("Date", d.date or received) + line("Subject", d.subject)
            + line("In-Reply-To", d.in_reply_to) + line("References", d.references) + line("X-Received", received)
            + line("X-Pictures-Left-Out", str(d.pictures or ""))
            + "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n"  # without these a reader must guess US-ASCII
            + "".join(line(k.replace("_", "-"), v) for k, v in extra.items()))
    return (head + "\n").encode("utf-8") + d.text.encode("utf-8")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    with open(argv[0], "rb") as fh:
        d = examine(fh.read())
    print(json.dumps(d.as_json(), indent=1))
    return 0 if d.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
