#!/usr/bin/env python3
"""Decide by signed record: a maintainer releases one held message, or answers one on the public list, with an SSH key, checked by the host that holds the store.

  python3 -I scripts/intake_release.py ROOT show MSGID                       (MSGID is the id, or sha256:HEX of the id) the held message as the maintainer reads it (control and hidden characters shown as markers), and what check_patch.py finds
  python3 -I scripts/intake_release.py ROOT record MSGID --by NAME [--hours N]   the record to sign: exactly this message (its id and the SHA-256 of the held bytes), this store, this name, a time window
  python3 -I scripts/intake_release.py ROOT release-signed RECORD SIGNATURE --allowed-signers FILE [--maintainers FILE]    does what the record says: releases, or answers
  python3 -I scripts/intake_release.py STORE-ID answer-record MSGID TEXT-FILE --by NAME [--state STATE] [--hours N]        the record to sign for an answer: it needs the store's id, not the store

The maintainer signs the record on their own machine:   ssh-keygen -Y sign -f KEY -n gal-list-release RECORD     (writes RECORD.sig)
`release-signed` then releases the message if, and only if, ALL of these hold:
  * the record has exactly the seven lines of this format, ASCII and LF, and nothing else;
  * it names this store (the store's own id), a message that is still held, and the SHA-256 of the held bytes as they are now;
  * its `by` is a registered maintainer (`M:` in MAINTAINERS) and a principal of the allowed-signers file;
  * `ssh-keygen -Y verify` accepts the signature over exactly these record bytes, in the namespace `gal-list-release`, for that principal;
  * the time is inside its window (at most 48 hours long, and not issued in the future).
An ANSWER is a record of its own format: seven lines (`to` names the message on the list, `state` where the series now stands: answered, changes, declined, withdrawn, or
accepted and the commit in main), an empty line, and the text exactly as it will be published. The signature covers all of it, and the same rules hold for the store, the name,
the time and the key. The answer's own message id is made from the record's digest, so a record answers once.

A release record is single-use because the message stops being held when it is released. Every release is written to the store's `release_records` table
(the record's digest, the message, the name, the key's fingerprint, the time). Nothing here sends mail, makes a network call, or holds a key: the
host has the maintainer's PUBLIC key in the allowed-signers file and nothing that can sign. An agent that can read a plain key file or use an unlocked
agent on the maintainer's machine could still sign, so the key must need something an agent cannot supply: a passphrase typed each time, or a hardware
key that wants a touch (`sk-ssh-ed25519`, with `verify-required` in the allowed-signers line when it should also want its PIN). Standard library only."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_message as im  # noqa: E402
import intake_pages as ipg  # noqa: E402
import intake_store as st  # noqa: E402

NAMESPACE = "gal-list-release"
MAX_RECORD, MAX_SIG, MAX_ANSWER = 2048, 8192, 8192   # the text of an answer; the command mail that carries it is read up to 16 KiB
MAX_HOURS = 48
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,39}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")
KEYS = ("gal-list-release v1", "store", "msgid", "held-sha256", "by", "issued", "expires")
ANSWER_KEYS = ("gal-list-answer v1", "store", "to", "state", "by", "issued", "expires")
BEGIN = "-----BEGIN SSH SIGNATURE-----"
SCHEMA = """CREATE TABLE IF NOT EXISTS release_records (record_sha256 TEXT PRIMARY KEY, msgid TEXT, by TEXT, key_fingerprint TEXT, at INTEGER);"""


class Refused(Exception):
    pass


def store_id(root: str) -> str:
    """The store's own identity, made on first use: a record signed for one store cannot release anything in another."""
    path = os.path.join(root, "store-id")
    if not os.path.exists(path):
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(os.urandom(16).hex() + "\n")
    with open(path, encoding="ascii") as fh:
        value = fh.read().strip()
    if not re.fullmatch(r"[0-9a-f]{32}", value):
        raise Refused("the store's id file is malformed")
    return value


def held_bytes(store: st.Store, msgid: str) -> tuple[bytes, object]:
    row = store._row(msgid)
    if row is None or row["state"] != "held":
        raise Refused("that message is not held")
    return st._git(store.held, "show", f"{row['held_commit']}:m"), row


def resolve_msgid(store: st.Store, ident: str) -> str:
    """A held message by its id, or by `sha256:` and the SHA-256 of its id (a caller that can pass only 64 hex characters uses the second form)."""
    if not ident.startswith("sha256:"):
        return ident
    want = ident[len("sha256:"):]
    if not HEX64.match(want):
        raise Refused("a sha256: selector is 64 lowercase hex characters")
    found = [m for m in store.held_ids() if hashlib.sha256(m.encode()).hexdigest() == want]
    if len(found) != 1:
        raise Refused("no held message has that id digest")
    return found[0]


def make_record(store: st.Store, root: str, msgid: str, by: str, now: int, hours: int) -> bytes:
    if by not in store.maintainers or not NAME.match(by):
        raise Refused("--by is not a registered maintainer with a plain name")
    if not 1 <= hours <= MAX_HOURS:
        raise Refused(f"--hours must be 1 to {MAX_HOURS}")
    data, _ = held_bytes(store, msgid)
    text = "\n".join(["gal-list-release v1", f"store: {store_id(root)}", f"msgid: {msgid}", f"held-sha256: {hashlib.sha256(data).hexdigest()}", f"by: {by}",
                      f"issued: {st.iso(now)}", f"expires: {st.iso(now + hours * 3600)}"]) + "\n"
    return text.encode("ascii")


def parse_lines(record: bytes, keys: tuple[str, ...]) -> dict[str, str]:
    """Exactly the seven lines, in order; anything else is refused, not tolerated. In both formats the third line names a message."""
    if len(record) > MAX_RECORD or not record.endswith(b"\n") or b"\r" in record or not record.isascii() or b"\0" in record:
        raise Refused("the record is not seven ASCII lines with LF endings")
    lines = record.decode("ascii")[:-1].split("\n")
    if len(lines) != len(keys) or lines[0] != keys[0]:
        raise Refused("the record does not have exactly the seven lines of this format")
    fields = {}
    for key, line in zip(keys[1:], lines[1:]):
        if not line.startswith(key + ": ") or "  " in line or line != line.strip():
            raise Refused(f"the record's {key} line is malformed")
        fields[key] = line[len(key) + 2:]
    if not re.fullmatch(r"[0-9a-f]{32}", fields["store"]) or not im.MSGID.match(fields[keys[2]]) or len(fields[keys[2]]) > 255:
        raise Refused("the record's store or msgid is malformed")
    if not NAME.match(fields["by"]) or not TIME.match(fields["issued"]) or not TIME.match(fields["expires"]):
        raise Refused("the record's name or time is malformed")
    return fields


def parse_record(record: bytes) -> dict[str, str]:
    fields = parse_lines(record, KEYS)
    if not HEX64.match(fields["held-sha256"]):
        raise Refused("the record's digest is malformed")
    return fields


def parse_answer(record: bytes) -> tuple[dict[str, str], str]:
    """The seven lines of an answer and its text, which is refused unless it is what a reader will see: UTF-8, nothing hidden, one line end at its end."""
    head, _, body = record.partition(b"\n\n")
    fields = parse_lines(head + b"\n", ANSWER_KEYS)
    if not st.STATE.match(fields["state"]):
        raise Refused("the record's state is not one of this format")
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Refused("the answer is not UTF-8") from exc
    if len(body) > MAX_ANSWER or not text.strip() or text != text.strip("\n") + "\n" or "\r" in text or im.has_hidden(text) or BEGIN in text:
        raise Refused("the answer is empty, too long, or holds what a reader would not see")
    return fields, text


def make_answer(store: str, to: str, by: str, state: str, text: str, now: int, hours: int) -> bytes:
    """The record a maintainer signs to answer message `to`. `store` is the store's id, as every release record made for it shows."""
    if not 1 <= hours <= MAX_HOURS:
        raise Refused(f"--hours must be 1 to {MAX_HOURS}")
    lines = [ANSWER_KEYS[0], f"store: {store}", f"to: {to}", f"state: {state}", f"by: {by}", f"issued: {st.iso(now)}", f"expires: {st.iso(now + hours * 3600)}"]
    record = ("\n".join(lines) + "\n\n" + text.replace("\r\n", "\n").strip("\n") + "\n").encode("utf-8")
    parse_answer(record)   # what the host would refuse is not worth a signature
    return record


def epoch(stamp: str) -> int:
    return int(datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())


def verify_signature(record: bytes, signature: bytes, allowed_signers: str, principal: str) -> str:
    """ssh-keygen -Y verify over exactly these bytes. Returns the signing key's fingerprint."""
    if len(signature) > MAX_SIG or not signature.isascii() or not signature.startswith(BEGIN.encode()):
        raise Refused("the signature is not an armored SSH signature")
    if not os.path.isfile(allowed_signers):
        raise Refused("the allowed-signers file does not exist")
    with tempfile.TemporaryDirectory(prefix="gal-release-") as tmp:
        sig = os.path.join(tmp, "record.sig")
        with open(sig, "wb") as fh:
            fh.write(signature)
        try:
            run = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", allowed_signers, "-I", principal, "-n", NAMESPACE, "-s", sig], input=record,
                                 capture_output=True, timeout=20, env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"})
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise Refused(f"ssh-keygen could not run ({type(exc).__name__})") from exc
    if run.returncode != 0:
        raise Refused("the signature is not valid for that name, key and record")
    found = re.search(rb"with \S+ key (SHA256:[A-Za-z0-9+/=]+)", run.stdout)
    return found.group(1).decode() if found else "unknown"


def check_claims(store: st.Store, root: str, fields: dict[str, str], now: int) -> str:
    """The record is for this store, by a registered maintainer, and inside its time window. Returns the name, which the signature must still prove."""
    if fields["store"] != store_id(root):
        raise Refused("the record is for another store")
    if fields["by"] not in store.maintainers:
        raise Refused("the record's name is not a registered maintainer")
    issued, expires = epoch(fields["issued"]), epoch(fields["expires"])
    if not issued - 300 <= now <= expires or not 0 < expires - issued <= MAX_HOURS * 3600:
        raise Refused("the record is outside its time window")
    return fields["by"]


def keep(store: st.Store, record: bytes, msgid: str, by: str, fingerprint: str, now: int) -> None:
    store.db.executescript(SCHEMA)
    store.db.execute("INSERT OR IGNORE INTO release_records VALUES (?,?,?,?,?)", (hashlib.sha256(record).hexdigest(), msgid, by, fingerprint, now))
    store.db.commit()


def carry_out(store: st.Store, root: str, record: bytes, signature: bytes, allowed_signers: str, now: int) -> st.Outcome:
    """What the signed record says: an answer, or a release. The first line is under the signature, so one can never be read as the other."""
    act = answer_signed if record.startswith(ANSWER_KEYS[0].encode() + b"\n") else release_signed
    return act(store, root, record, signature, allowed_signers, now)


def answer_signed(store: st.Store, root: str, record: bytes, signature: bytes, allowed_signers: str, now: int) -> st.Outcome:
    try:
        fields, text = parse_answer(record)
        by = check_claims(store, root, fields, now)
        fingerprint = verify_signature(record, signature, allowed_signers, by)
    except Refused as why:
        return st.Outcome("refused", str(why))
    msgid = f"<answer.{hashlib.sha256(record).hexdigest()[:32]}@gal.run>"
    out = store.reply(fields["to"], msgid, text, by, now, fields["state"])
    if out.status == "replied":
        keep(store, record, msgid, by, fingerprint, now)
    return out


def release_signed(store: st.Store, root: str, record: bytes, signature: bytes, allowed_signers: str, now: int) -> st.Outcome:
    try:
        fields = parse_record(record)
        by = check_claims(store, root, fields, now)
        data, _ = held_bytes(store, fields["msgid"])
        if hashlib.sha256(data).hexdigest() != fields["held-sha256"]:
            raise Refused("the held message is not the one the record was made for")
        fingerprint = verify_signature(record, signature, allowed_signers, by)
    except Refused as why:
        return st.Outcome("refused", str(why))
    out = store.release(fields["msgid"], by, now)
    if out.status == "released" and out.detail != "already":
        keep(store, record, fields["msgid"], by, fingerprint, now)
    return out


def show(store: st.Store, msgid: str) -> str:
    """The message exactly as it would be published, made safe to read in a terminal, with what the checker finds. Held mail is never shown raw."""
    data, row = held_bytes(store, msgid)
    d = im.examine(data)
    if not d.ok:
        raise Refused("the held message is not publishable")
    shown = im.normalise(d, st.iso(row["received"])).decode("utf-8")
    lines = [f"state: held | kind: {row['kind']} | flags: {row['flags'] or '-'} | held bytes: {len(data)} | sha256: {hashlib.sha256(data).hexdigest()}", "-" * 72, ipg.visible(shown)]
    findings = store.report(msgid)
    if findings:
        lines += ["-" * 72, "check_patch.py finds (advice, never a condition of release):"] + ["  " + ipg.visible(f) for f in findings]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", help="the store's directory; for answer-record its id")
    ap.add_argument("action", choices=["show", "record", "release-signed", "answer-record"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--by", default="")
    ap.add_argument("--state", default="answered")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--allowed-signers", default="")
    ap.add_argument("--maintainers", default=st.gm.DEFAULT)
    a = ap.parse_args(argv)
    now = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    try:
        if a.action == "answer-record":
            if len(a.args) != 2:
                ap.error("answer-record takes a message id and a file")
            with open(a.args[1], encoding="utf-8") as fh:
                sys.stdout.buffer.write(make_answer(a.root, a.args[0], a.by, a.state, fh.read(), now, a.hours))
            return 0
        store = st.Store(a.root, st.maintainers_from(a.maintainers))
        if a.action == "show" and len(a.args) == 1:
            sys.stdout.write(show(store, resolve_msgid(store, a.args[0])))
            return 0
        if a.action == "record" and len(a.args) == 1:
            sys.stdout.buffer.write(make_record(store, a.root, resolve_msgid(store, a.args[0]), a.by, now, a.hours))
            return 0
        if a.action == "release-signed" and len(a.args) == 2 and a.allowed_signers:
            with open(a.args[0], "rb") as fh:
                record = fh.read(MAX_RECORD + MAX_ANSWER + 1)
            with open(a.args[1], "rb") as fh:
                signature = fh.read(MAX_SIG + 1)
            out = carry_out(store, a.root, record, signature, a.allowed_signers, now)
            print(f"{out.status}{': ' + out.detail if out.detail else ''}")
            return 0 if out.status in ("released", "replied") else 1
    except Refused as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    ap.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
