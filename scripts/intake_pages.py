#!/usr/bin/env python3
"""Render the public patch list as static pages: an index of threads that says where each one stands, one page for each thread, and a feed.

  python3 -I scripts/intake_pages.py LIST.git OUT_DIR
  python3 -I scripts/intake_pages.py --arrivals INDEX.sqlite OUT_FILE     the page that tells a sender whether a mail arrived

LIST.git is the public repository of `scripts/intake_store.py` (one commit for each message, the message in a file `m`). The pages are plain
HTML with one inline stylesheet and nothing else: no script, no image, no font, no form, no external address, and a content security policy that
allows none of them. What outsiders wrote is text and stays text: every field is escaped, nothing in a message becomes a link, and a character that
hides or moves text is shown as a visible marker such as [U+202E]. Where a thread stands is read from `X-State`, which only the store writes, on a
maintainer's own message: nothing a sender writes sets it. `feed.atom` holds the newest messages for a feed reader. File names are hashes of
message identifiers, never the identifiers. The output
is the same bytes for the same list. A message that cannot be read is shown as unreadable and never stops the build.

The mail host sends no mail, so a sender gets no answer that a message arrived. `--arrivals` writes a page that says so: for each of the newest
mails the minute it came and what became of it, with the reason when it was refused. INDEX.sqlite is private; the page reads a time and a state
from it and nothing else, so no name, address, subject or word of a message can reach it. Standard library only.
"""
from __future__ import annotations

import email
import email.policy
import email.utils
import hashlib
import html
import os
import re
import sqlite3
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_message as im  # noqa: E402
import intake_series as sr  # noqa: E402
import intake_store as st  # noqa: E402

SITE = "https://patches.gal.run/"
FEED_MAX = 50
NOTICE = ("Everything sent to patches@lists.gal.run is published here once a maintainer has read it, with the sender's name and address as sent. "
          "A message is never removed from the record: a maintainer can add a note that it was withdrawn.")
CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
STYLE = ("body{font:16px/1.5 system-ui,sans-serif;max-width:52rem;margin:1rem auto;padding:0 1rem;color:#1a1a1a;background:#fff}"
         "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f6;padding:.75rem;border-radius:4px}"
         "article{border-top:1px solid #ccc;margin-top:1rem;padding-top:.5rem}.meta{color:#555;font-size:.9rem}"
         "@media (prefers-color-scheme:dark){body{color:#eee;background:#161616}pre{background:#222}.meta{color:#aaa}article{border-color:#444}a{color:#8ab4ff}}")
HIDDEN = {"Cf", "Cc", "Zl", "Zp", "Co"}
STATES = {   # what the index says, and what the thread's page says to the person who sent it; {} is the commit
    "waiting": ("waiting for a maintainer", "Waiting for a maintainer to answer."),
    "answered": ("answered", "A maintainer has answered: read the replies."),
    "changes": ("changes asked", "A maintainer asked for a change: read the replies and send a new version."),
    "accepted": ("accepted as {}", "Accepted. It is in main as commit {}."),
    "declined": ("declined", "Declined: the reason is in the replies."),
    "withdrawn": ("withdrawn", "Withdrawn."),
    "removed": ("removed", "Removed by a maintainer: the reason is in the replies."),
}
ARRIVALS_MAX = 50
FATE = {   # the store's state of a mail, as its sender reads it
    "held": "waiting for a maintainer to read it",
    "released": "in the list",
    "discarded": "read by a maintainer, and not put in the list",
    "taken-down": "removed from the list by a maintainer",
}
REFUSED = {   # why a mail was dropped; the rarer reasons share the last line of `fate`
    "too-big": f"it was larger than {im.LIMITS['bytes'] // 1_048_576} MB",
    "no-plain-text": "it had no plain text",
    "attachment-not-allowed": "it held something other than plain text and pictures: another file, or HTML with no plain text beside it",
    "empty": "it had no text",
    "bad-encoding": "its text could not be read",
    "bad-from": "it had no sender address",
    "too-many-parts": f"it had more than {im.LIMITS['parts']} parts",
    "rate-limited-sender": f"its sender had sent {st.LIMITS['per_sender_hour']} within an hour",
    "rate-limited-day": f"{st.LIMITS['per_day']} mails had come within a day",
    "held-queue-full": "too many mails were waiting",
}


def visible(text: str) -> str:
    """The text with every character that hides or moves text replaced by its code point, then HTML-escaped."""
    out = []
    for ch in text:
        if (unicodedata.category(ch) in HIDDEN or 0xE0000 <= ord(ch) <= 0xE007F) and ch not in "\t\n\r":
            out.append(f"[U+{ord(ch):04X}]")
        else:
            out.append(ch)
    return html.escape("".join(out), quote=True)


def slug(msgid: str) -> str:
    return hashlib.sha256(msgid.encode("utf-8", "replace")).hexdigest()[:16]


def git(repo: str, *args: str) -> bytes:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


def read_list(repo: str) -> list[dict]:
    """Every message of the list, oldest first, as a dict of its fields; an unreadable one has `error` set."""
    done = subprocess.run(["git", "-C", repo, "rev-list", "--reverse", "refs/heads/master"], capture_output=True)
    commits = done.stdout.decode().split() if done.returncode == 0 else []
    out = []
    for n, commit in enumerate(commits, 1):
        try:
            raw = git(repo, "show", f"{commit}:m")
            msg = email.message_from_bytes(raw, policy=email.policy.default)
            first = lambda name: " ".join(str(msg.get(name, "")).split())  # noqa: E731
            state = first("X-State")
            payload = msg.get_payload(decode=True) if not msg.is_multipart() else b""
            body = (payload or b"").decode(msg.get_content_charset() or "utf-8", "replace")
            out.append({"id": first("Message-ID"), "from": first("From"), "date": first("Date"), "subject": first("Subject"), "parent": re.sub(r"\s.*", "", first("In-Reply-To")),
                        "received": first("X-Received"), "body": body, "error": False, "pictures": int(first("X-Pictures-Left-Out") or 0), "version": (sr.Msg(raw).parsed or (0,))[0],
                        "state": state if st.STATE.match(state) or state == "removed" else ""})
        except Exception:  # whatever is in the repository, the pages are still built
            out.append({"id": f"<unreadable-{n}@list.invalid>", "from": "", "date": "", "subject": "(unreadable message)", "parent": "", "received": "", "body": "", "error": True, "pictures": 0, "version": 0, "state": ""})
    return out


def threads(messages: list[dict]) -> list[list[tuple[dict, int]]]:
    """Messages grouped in threads by In-Reply-To, each as (message, depth) in reading order; a reply to something unknown starts its own thread."""
    by_id = {m["id"]: m for m in messages}
    root_of: dict[str, str] = {}
    depth: dict[str, int] = {}
    for m in messages:
        p = m["parent"]
        if p and p in by_id and p != m["id"]:
            root_of[m["id"]] = root_of.get(p, p)
            depth[m["id"]] = depth.get(p, 0) + 1
        else:
            root_of[m["id"]] = m["id"]
            depth[m["id"]] = 0
    groups: dict[str, list[tuple[dict, int]]] = {}
    for m in messages:
        groups.setdefault(root_of[m["id"]], []).append((m, min(depth[m["id"]], 6)))
    return [groups[r] for r in groups]


def words(state: str) -> tuple[str, str]:
    word, _, commit = state.partition(" ")
    label, line = STATES[word]
    return label.format(commit[:12]), line.format(commit[:12])


def standing(group: list[tuple[dict, int]]) -> tuple[int, str]:
    """(version, state) of a thread, from its messages in the order they were published: a new version waits again, and a plain answer never takes back a decision."""
    version, state = 1, "waiting"
    for m, _ in group:
        if m["version"] > version:
            version, state = m["version"], "waiting"
        elif m["state"] and (m["state"] != "answered" or state == "waiting"):
            state = m["state"]
    return version, state


def feed(messages: list[dict], groups: list[list[tuple[dict, int]]]) -> str:
    """The newest messages as an Atom feed, newest first. A message the list holds but nobody can read is left out."""
    text = lambda s: re.sub("[\ud800-\udfff\ufffe\uffff]", "\ufffd", visible(s))  # noqa: E731  what XML 1.0 cannot carry
    url = {m["id"]: f"{SITE}t/{slug(group[0][0]['id'])}.html#m-{slug(m['id'])}" for group in groups for m, _ in group}
    newest = [m for m in reversed(messages) if not m["error"]][:FEED_MAX]
    entries = "".join(f'<entry>\n<id>{url[m["id"]]}</id>\n<title>{text(m["subject"] or "(no subject)")}</title>\n<updated>{text(m["received"])}</updated>\n'
                      f'<author><name>{text(email.utils.parseaddr(m["from"])[0] or "(no name)")}</name></author>\n'
                      f'<link rel="alternate" type="text/html" href="{url[m["id"]]}"/>\n<content type="text">{text(m["body"])}</content>\n</entry>\n' for m in newest)
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f'<id>{SITE}</id>\n<title>Patch list of GAL Runtime</title>\n<updated>{text(newest[0]["received"]) if newest else "1970-01-01T00:00:00Z"}</updated>\n'
            f'<link rel="self" type="application/atom+xml" href="{SITE}feed.atom"/>\n<link rel="alternate" type="text/html" href="{SITE}"/>\n{entries}</feed>\n')


def page(title: str, body: str) -> str:
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{html.escape(CSP, quote=False)}">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{visible(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n'
            f'<header><h1>{visible(title)}</h1><p class="meta">{visible(NOTICE)}</p></header>\n{body}\n'
            f'<footer><p class="meta">A read-only record of the patch list of GAL Runtime. Replies are messages in it.</p></footer>\n</body>\n</html>\n')


def message_html(m: dict, depth: int) -> str:
    cls = "reply" if depth else ""
    style = f' style="margin-left:{1.25 * depth:.2f}rem"' if depth else ""
    return (f'<article id="m-{slug(m["id"])}" class="{cls}"{style}>\n<h2>{visible(m["subject"] or "(no subject)")}</h2>\n'
            f'<p class="meta">From {visible(m["from"])} on {visible(m["date"] or m["received"])}{" · " + words(m["state"])[0] if m["state"] else ""}{f" · {m['pictures']} picture{'' if m['pictures'] == 1 else 's'} left out" if m["pictures"] else ""}</p>\n<pre>{visible(m["body"])}</pre>\n</article>')


def render(messages: list[dict], out_dir: str) -> int:
    os.makedirs(os.path.join(out_dir, "t"), exist_ok=True)
    groups = threads(messages)
    rows = []
    for group in groups:
        root = group[0][0]
        name = slug(root["id"])
        version, state = standing(group)
        label, line = words(state)
        body = f'<p>{f"Version {version}. " if version > 1 else ""}{line}</p>\n' + "\n".join(message_html(m, d) for m, d in group)
        with open(os.path.join(out_dir, "t", f"{name}.html"), "w", encoding="utf-8") as fh:
            fh.write(page(root["subject"] or "(no subject)", f'<nav><a href="../index.html">All threads</a></nav>\n{body}'))
        rows.append(f'<li><a href="t/{name}.html">{visible(root["subject"] or "(no subject)")}</a> '
                    f'<span class="meta">{f"version {version} · " if version > 1 else ""}{len(group)} message{"" if len(group) == 1 else "s"} · {label}</span></li>')
    listing = "<ul>\n" + "\n".join(rows) + "\n</ul>" if rows else "<p>No messages yet.</p>"
    listing += '\n<p class="meta"><a href="arrivals.html">Did my mail arrive?</a> · <a href="feed.atom">Follow this list in a feed reader</a></p>'
    with open(os.path.join(out_dir, "feed.atom"), "w", encoding="utf-8") as fh:
        fh.write(feed(messages, groups))
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("Patch list of GAL Runtime", listing))
    return len(groups)


def fate(what: str) -> str:
    """What the page says about one mail: `what` is the store's state of it, or the reason why it was dropped."""
    return FATE.get(what) or "refused, because " + REFUSED.get(what, "it was not a mail that we can read")


def arrivals(index: str, now: int) -> str:
    """The newest mails, newest first: the minute each came and what became of it. The query takes two values a row, and no more leaves the private index."""
    minute = lambda at: time.strftime("%d %B %Y, %H:%M", time.gmtime(at)).lstrip("0")  # noqa: E731
    db = sqlite3.connect(Path(index).absolute().as_uri() + "?mode=ro", uri=True, timeout=10)
    try:
        rows = db.execute("SELECT received, state FROM messages WHERE held_commit IS NOT NULL UNION ALL SELECT at, reason FROM drops ORDER BY 1 DESC LIMIT ?", (ARRIVALS_MAX,)).fetchall()
    finally:
        db.close()
    lines = "\n".join(f"<li>{minute(at)}: {fate(what)}</li>" for at, what in rows)
    return page("Did my mail arrive?", '<nav><a href="index.html">All threads</a></nav>\n'
                "<p>Every mail to patches@lists.gal.run gets a line here within a few minutes: when it came, and what became of it. "
                "The line shows no name, no subject and nothing of what you wrote.</p>\n"
                f"<p>We last looked for new mail on {minute(now)}. All times are UTC.</p>\n"
                + (f"<ul>\n{lines}\n</ul>" if rows else "<p>No mail yet.</p>")
                + f'\n<p class="meta">These are the newest {ARRIVALS_MAX}. If yours is not here, it did not reach us: your own mail service may have told you why.</p>')


def write_arrivals(index: str, out: str, now: int) -> None:
    """Replace the page in one step, readable by the web server; when it cannot be made, the old one stays."""
    text = arrivals(index, now)
    with open(out + ".new", "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(out + ".new", 0o644)
    os.replace(out + ".new", out)


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "--arrivals":
        write_arrivals(argv[1], argv[2], int(time.time()))
        return 0
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    n = render(read_list(argv[0]), argv[1])
    print(f"{n} thread(s) written to {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
