#!/usr/bin/env python3
"""Render the public patch list as static pages: an index of threads and one page for each thread.

  python3 -I scripts/intake_pages.py LIST.git OUT_DIR

LIST.git is the public repository of `scripts/intake_store.py` (one commit for each message, the message in a file `m`). The pages are plain
HTML with one inline stylesheet and nothing else: no script, no image, no font, no form, no external address, and a content security policy that
allows none of them. What outsiders wrote is text and stays text: every field is escaped, nothing in a message becomes a link, and a character that
hides or moves text is shown as a visible marker such as [U+202E]. File names are hashes of message identifiers, never the identifiers. The output
is the same bytes for the same list. A message that cannot be read is shown as unreadable and never stops the build. Standard library only.
"""
from __future__ import annotations

import email
import email.policy
import hashlib
import html
import os
import re
import subprocess
import sys
import unicodedata

NOTICE = ("Everything sent to patches@lists.gal.run is published here once a maintainer has read it, with the sender's name and address as sent. "
          "A message is never removed from the record: a maintainer can add a note that it was withdrawn.")
CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
STYLE = ("body{font:16px/1.5 system-ui,sans-serif;max-width:52rem;margin:1rem auto;padding:0 1rem;color:#1a1a1a;background:#fff}"
         "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f6;padding:.75rem;border-radius:4px}"
         "article{border-top:1px solid #ccc;margin-top:1rem;padding-top:.5rem}.meta{color:#555;font-size:.9rem}"
         "@media (prefers-color-scheme:dark){body{color:#eee;background:#161616}pre{background:#222}.meta{color:#aaa}article{border-color:#444}a{color:#8ab4ff}}")
HIDDEN = {"Cf", "Cc", "Zl", "Zp", "Co"}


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
            msg = email.message_from_bytes(git(repo, "show", f"{commit}:m"), policy=email.policy.default)
            first = lambda name: " ".join(str(msg.get(name, "")).split())  # noqa: E731
            payload = msg.get_payload(decode=True) if not msg.is_multipart() else b""
            body = (payload or b"").decode(msg.get_content_charset() or "utf-8", "replace")
            out.append({"id": first("Message-ID"), "from": first("From"), "date": first("Date"), "subject": first("Subject"), "parent": re.sub(r"\s.*", "", first("In-Reply-To")),
                        "received": first("X-Received"), "body": body, "error": False})
        except Exception:  # whatever is in the repository, the pages are still built
            out.append({"id": f"<unreadable-{n}@list.invalid>", "from": "", "date": "", "subject": "(unreadable message)", "parent": "", "received": "", "body": "", "error": True})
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


def page(title: str, body: str) -> str:
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{html.escape(CSP, quote=False)}">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{visible(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n'
            f'<header><h1>{visible(title)}</h1><p class="meta">{visible(NOTICE)}</p></header>\n{body}\n'
            f'<footer><p class="meta">A read-only record of the patch list of GAL Runtime. Replies are messages in it.</p></footer>\n</body>\n</html>\n')


def message_html(m: dict, depth: int) -> str:
    cls = "reply" if depth else ""
    style = f' style="margin-left:{1.25 * depth:.2f}rem"' if depth else ""
    return (f'<article id="m-{slug(m["id"])}" class="{cls}"{style}>\n<h2>{visible(m["subject"] or "(no subject)")}</h2>\n'
            f'<p class="meta">From {visible(m["from"])} on {visible(m["date"] or m["received"])}</p>\n<pre>{visible(m["body"])}</pre>\n</article>')


def render(messages: list[dict], out_dir: str) -> int:
    os.makedirs(os.path.join(out_dir, "t"), exist_ok=True)
    groups = threads(messages)
    rows = []
    for group in groups:
        root = group[0][0]
        name = slug(root["id"])
        body = "\n".join(message_html(m, d) for m, d in group)
        with open(os.path.join(out_dir, "t", f"{name}.html"), "w", encoding="utf-8") as fh:
            fh.write(page(root["subject"] or "(no subject)", f'<nav><a href="../index.html">All threads</a></nav>\n{body}'))
        rows.append(f'<li><a href="t/{name}.html">{visible(root["subject"] or "(no subject)")}</a> <span class="meta">{len(group)} message{"" if len(group) == 1 else "s"}</span></li>')
    listing = "<ul>\n" + "\n".join(rows) + "\n</ul>" if rows else "<p>No messages yet.</p>"
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("Patch list of GAL Runtime", listing))
    return len(groups)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    n = render(read_list(argv[0]), argv[1])
    print(f"{n} thread(s) written to {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
