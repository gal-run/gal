#!/usr/bin/env python3
"""Store the navigation of each vendor's documentation, so that the umbrella word can be coded from how the vendor
groups its mechanisms.

Part of measurement M3 of question 001. For each vendor in vendor_docs.PAGES it renders, in a headless Chrome, every
page listed there and the pages in EXTRA (the first page of a navigation group whose pages are not in PAGES), and stores
each page's own h1 to h3 headings outside the navigation: an overview page shows there which mechanisms it gathers. For
the first page and the EXTRA pages it also stores every navigation element (nav or aside) holding at least five links,
as an indented outline: one line per link or label, indented by nesting, labels that are not links marked "# ", and the
link the page marks as current (aria-current, such as the open tab) marked "* ". Many sites render their sidebar with
JavaScript, which is why a browser renders the page. Groups that the page shows collapsed are kept, since they are part
of the navigation; a cookie dialog's headings can be stored with the page's (Kiro's are), and the coder ignores them.

It also stores the outline of the vendor's llms.txt, which several sites publish as an index of their documentation: its
"#" headings, and the titles of the pages listed under them, indented one step below their heading. Fenced code is
skipped, and only the index is read: some sites append their whole documentation, and the index ends at the first "---"
line or second level-1 heading, where the first page begins (the output records the line). A response that is an HTML
page is recorded as an error, not as an llms.txt. Only navigation labels and headings are stored, never page text.

For every page it records where the HTTP redirects ended (final_url, from a plain request made just before
rendering; a redirect made by the page's script is not seen) and, when the browser fails, exits with an error or times
out, the error, so that a failed page is never stored as an empty one.

Needs a Chrome or Chromium binary that supports --headless and --dump-dom; set CHROME to its path (the run of 10
December 2026 used Chrome for Testing's headless shell, whose version the output records). The browser runs third-party
pages and their JavaScript, with one fresh profile in a temporary folder for the whole run (so a page's storage is
visible to the vendors' later pages), and their scripts can reach the local network; it keeps its sandbox; on a host
where the sandbox cannot start (no unprivileged user namespaces), CHROME_NO_SANDBOX=1 turns it off, and the output
records that it was off.

Later captures for this project are made in the maintainer's own browser, through its extension, not with a separate
browser binary; this script documents and reproduces the capture of 10 December 2026, which is kept as recorded.

It exits 1, after writing the output, when a page failed to render (each failure is printed and recorded in the page's
"error"), so a run with failures is not mistaken for a complete one.

Usage (from research/agent-configuration):
  python3 scripts/vendor_nav.py --out 001-what-is-it-called/data/vendor-nav-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from standard_adoption import get, now, write_json  # noqa: E402
from vendor_docs import PAGES  # noqa: E402

CHROME = os.environ.get("CHROME", "")
NEST = {"ul", "ol", "details", "section"}
VOID = {"area", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP = {"script", "style", "noscript", "svg", "template"}
MAX_LINES = 3000  # a safety limit; no outline of 10 December 2026 reached it
EXTRA = {  # a group label seen in the navigation whose pages are not in PAGES: the group's first page
    "V21 Kimi Code CLI": ["https://moonshotai.github.io/kimi-cli/en/customization/mcp.html"],  # its "Customization" tab
}
LLMS_TXT = {  # where each vendor's llms.txt index is, when it has one (the M4 reading used the same files)
    "V1 Claude Code": "https://code.claude.com/docs/llms.txt",
    "V2 OpenAI Codex": "https://developers.openai.com/codex/llms.txt",
    "V3 GitHub Copilot": "https://docs.github.com/llms.txt",
    "V4 VS Code": "https://code.visualstudio.com/llms.txt",
    "V5 Gemini CLI": "https://geminicli.com/llms.txt",
    "V6 Kiro": "https://kiro.dev/llms.txt",
    "V7 Devin Desktop": "https://docs.devin.ai/llms.txt",
    "V8 Cline": "https://docs.cline.bot/llms.txt",
    "V9 Amp": "https://ampcode.com/llms.txt",
    "V10 Zed": "https://zed.dev/docs/llms.txt",
    "V11 goose": "https://goose-docs.ai/llms.txt",
    "V12 OpenCode": "https://opencode.ai/docs/llms.txt",
    "V13 Factory": "https://docs.factory.com/llms.txt",
    "V14 Antigravity CLI": "https://antigravity.google/llms.txt",
    "V15 Grok Build": "https://docs.grok.com/llms.txt",
    "V16 Muse Code": "https://dev.meta.ai/llms.txt",
    "V18 Mistral Vibe": "https://docs.mistral.ai/llms/vibe/code/llms.txt",
    "V20 ZCode": "https://zcode.z.ai/llms.txt",
    "V21 Kimi Code CLI": "https://moonshotai.github.io/kimi-cli/llms.txt",
    "V22 Qwen Code": "https://qwenlm.github.io/qwen-code-docs/llms.txt",
    "V24 Hermes Agent": "https://hermesagent.com/docs/llms.txt",
    "V25 Kilo Code": "https://kilo.ai/docs/llms.txt",
    "V26 Oh My Pi": "https://omp.sh/llms.txt",
    "V27 OpenHands": "https://docs.openhands.dev/llms.txt",
}


class Navs(HTMLParser):
    """Every nav and aside element, as (depth, is_link, text) pieces; a nav inside a nav belongs to both."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, dict]] = []
        self.navs: list[dict] = []
        self.open: list[tuple[int, int]] = []
        self.heads: list[str] = []
        self.in_head = 0
        self.current: set[str] = set()

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        self.stack.append((tag, a))
        if tag in ("h1", "h2", "h3") and not self.open:
            self.heads.append(tag + " ")
            self.in_head = len(self.stack)
        if tag in ("nav", "aside"):
            self.navs.append({"label": a.get("aria-label") or "", "links": 0, "items": []})
            self.open.append((len(self.navs) - 1, len(self.stack)))
        if tag == "a" and not (a.get("href") or "#").startswith("#"):
            if a.get("aria-current") not in (None, "false"):
                self.current.add(a["href"])
            for i, _ in self.open:
                self.navs[i]["links"] += 1

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == tag:
                del self.stack[k:]
                break
        self.open = [(i, d) for i, d in self.open if d <= len(self.stack)]
        if self.in_head > len(self.stack):
            self.in_head = 0

    def handle_data(self, data):
        text = re.sub(r"\s+", " ", data).strip()
        if not text or any(s[0] in SKIP for s in self.stack):
            return
        if self.in_head:
            self.heads[-1] = (self.heads[-1] + " " + text).replace("  ", " ")
        if not self.open:
            return
        for i, d0 in self.open:
            inner = self.stack[d0 - 1:]
            depth = sum(1 for s in inner if s[0] in NEST)
            link = next((s[1].get("href") for s in reversed(inner) if s[0] == "a"), None)
            items = self.navs[i]["items"]
            if link is not None and items and items[-1][:3] == (depth, True, link):
                items[-1] = (depth, True, link, items[-1][3] + " " + text)  # one link's text split by tags
            else:
                items.append((depth, link is not None, link, text))


def outlines(dom: bytes) -> tuple[list[dict], list[str]]:
    p = Navs()
    p.feed(dom.decode("utf-8", "replace"))
    heads = [h.strip()[:120] for h in p.heads if len(h.strip()) > 3][:200]
    out = []
    for n in p.navs:
        if n["links"] < 5 or not n["items"]:  # an icon-only bar of links holds no text
            continue
        base = min(d for d, *_ in n["items"])
        lines = [("  " * (d - base)) + ("* " if href in p.current else "" if is_link else "# ") + t[:100]
                 for d, is_link, href, t in n["items"]]
        out.append({"label": n["label"][:80], "links": n["links"], "lines": lines[:MAX_LINES],
                    "truncated": len(lines) > MAX_LINES})
    return out, heads


NO_SANDBOX = os.environ.get("CHROME_NO_SANDBOX") == "1"


def render(url: str, profile: str) -> tuple[bytes, str | None]:
    """The rendered DOM, and an error when the browser timed out, failed or returned nothing."""
    flags = ["--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
             "--virtual-time-budget=10000", "--dump-dom"] + (["--no-sandbox"] if NO_SANDBOX else [])
    try:
        run = subprocess.run([CHROME, *flags, url], capture_output=True, timeout=90)
    except subprocess.TimeoutExpired:
        return b"", "browser timed out after 90 s"
    if run.returncode != 0:
        return run.stdout, f"browser exited {run.returncode}: " + run.stderr.decode("utf-8", "replace")[-200:].strip()
    return run.stdout, None if run.stdout.strip() else "browser returned an empty DOM"


def llms_outline(url: str) -> dict:
    r = get(url)
    rec = {"url": url, "status": r.status}
    if r.error or not r.body:
        rec["error"] = r.error or "empty"
        return rec
    rec["sha256"] = hashlib.sha256(r.body).hexdigest()
    if r.final_url and r.final_url != url:
        rec["final_url"] = r.final_url
    text = r.body.decode("utf-8", "replace")
    if re.match(r"\s*<(!doctype html|html)", text[:1000], re.I):
        rec["error"] = "an HTML page, not an llms.txt"
        return rec
    lines, level, fence, titles = [], 0, "", 0
    for n, ln in enumerate(text.split("\n"), 1):
        if m := re.match(r"\s*(`{3,}|~{3,})", ln):  # a fence opens, or closes the one open
            fence = "" if fence and m.group(1).startswith(fence) else fence or m.group(1)
            continue
        if fence:
            continue
        titles += ln.startswith("# ")
        if ln.strip() == "---" or titles > 1:  # the first appended page begins: the index has ended
            rec["index_ends_at_line"] = n
            break
        if m := re.match(r"(#{1,6})\s+(.*)", ln):
            level = len(m.group(1))
            lines.append("  " * (level - 1) + "# " + m.group(2).strip()[:100])
        elif m := re.match(r"(\s*)[-*]\s+\[([^\]]+)\]\(", ln):  # a page, one step below its heading
            lines.append("  " * (level + len(m.group(1)) // 2) + m.group(2).strip()[:100])
    rec["lines"] = lines[:MAX_LINES]
    rec["truncated"] = len(lines) > MAX_LINES
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if not Path(CHROME).is_file():  # also when CHROME is unset: Path("") is not a file
        sys.exit(f"no browser at {CHROME!r}; set CHROME to a Chrome or Chromium binary")
    version = subprocess.run([CHROME, "--version"], capture_output=True, text=True).stdout.strip()
    out = {"started": now(), "browser": version, "sandbox": not NO_SANDBOX, "vendors": {}}
    with tempfile.TemporaryDirectory() as profile:
        for vendor, urls in PAGES.items():
            rec: dict = {"url": urls[0], "at": now()}
            if urls[0].startswith("https://raw.githubusercontent.com/"):
                rec["note"] = "documented in its repository: no navigation; its headings are in vendor-docs"
            else:
                rec["pages"] = []
                extra = EXTRA.get(vendor, [])
                for url in urls + extra:
                    at, final_url = now(), get(url).final_url
                    dom, error = render(url, profile)
                    navs, heads = outlines(dom)
                    page = {"url": url, "at": at, "dom_sha256": hashlib.sha256(dom).hexdigest(), "dom_bytes": len(dom),
                            "headings": heads}
                    if final_url and final_url != url:
                        page["final_url"] = final_url
                    if error:
                        page["error"] = error
                    if url == urls[0] or url in extra:  # the pages whose navigation is stored
                        page["navs"] = navs
                    rec["pages"].append(page)
            if vendor in LLMS_TXT:
                rec["llms_txt"] = llms_outline(LLMS_TXT[vendor])
            out["vendors"][vendor] = rec
            print(f"{vendor:36} navs {sum(len(p.get('navs', [])) for p in rec.get('pages', [])):2}  llms.txt "
                  f"{len(rec.get('llms_txt', {}).get('lines', [])):4} lines", file=sys.stderr)
    out["finished"] = now()
    write_json(out, args.out)
    failed = [(v, p["url"], p["error"]) for v, r in out["vendors"].items() for p in r.get("pages", []) if "error" in p]
    for vendor, url, error in failed:
        print(f"FAILED {vendor}: {url}: {error}", file=sys.stderr)
    return 1 if failed else 0  # the output is written either way; a failed page is recorded in it


if __name__ == "__main__":
    sys.exit(main())
