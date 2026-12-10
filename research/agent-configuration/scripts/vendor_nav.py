#!/usr/bin/env python3
"""Store the navigation of each vendor's documentation, so that the umbrella word can be coded from how the vendor
groups its mechanisms.

Part of measurement M3 of question 001. For each vendor in vendor_docs.PAGES it renders, in a headless Chrome, every
page listed there and the pages in EXTRA (the first page of a navigation group whose pages are not in PAGES), and stores
each page's own h1 to h3 headings outside the navigation: an overview page shows there which mechanisms it gathers. For
the first page and the EXTRA pages it also stores every navigation element (nav or aside) holding at least five links,
as an indented outline: one line per link or label, indented by nesting, labels that are not links marked "# ", and the
link the page marks as current (aria-current, such as the open tab) marked "* ". Many sites render their sidebar with
JavaScript, which is why a browser renders the page. It also stores the outline of the vendor's llms.txt (its "#"
headings and the titles of the pages listed under them), which several sites publish as an index of their documentation.
Only navigation labels and headings are stored, never page text.

Needs a Chrome or Chromium binary that supports --headless and --dump-dom; set CHROME to its path (default: the headless
shell that Playwright installs; the run of 10 December 2026 used Chrome for Testing's headless shell, whose version the
output records). The browser runs with a fresh profile in a temporary folder and keeps its sandbox; on a host where the
sandbox cannot start (no unprivileged user namespaces), CHROME_NO_SANDBOX=1 turns it off, and the output records that it
was off.

Usage (from research/agent-configuration):
  python3 scripts/vendor_nav.py --out 001-what-is-it-called/data/vendor-nav-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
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

CHROME = os.environ.get("CHROME") or str(Path.home() / ".cache/ms-playwright/chromium_headless_shell-1255"
                                         / "chrome-headless-shell-linux64/chrome-headless-shell")
NEST = {"ul", "ol", "details", "section"}
VOID = {"area", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP = {"script", "style", "noscript", "svg", "template"}
MAX_LINES = 600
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
        if n["links"] < 5:
            continue
        base = min(d for d, *_ in n["items"])
        lines = [("  " * (d - base)) + ("* " if href in p.current else "" if is_link else "# ") + t[:100]
                 for d, is_link, href, t in n["items"]]
        out.append({"label": n["label"][:80], "links": n["links"], "lines": lines[:MAX_LINES],
                    "truncated": len(lines) > MAX_LINES})
    return out, heads


NO_SANDBOX = os.environ.get("CHROME_NO_SANDBOX") == "1"


def render(url: str, profile: str) -> bytes:
    flags = ["--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
             "--virtual-time-budget=10000", "--dump-dom"] + (["--no-sandbox"] if NO_SANDBOX else [])
    run = subprocess.run([CHROME, *flags, url], capture_output=True, timeout=90)
    return run.stdout


def llms_outline(url: str) -> dict:
    r = get(url)
    rec = {"url": url, "status": r.status}
    if r.error or not r.body:
        rec["error"] = r.error or "empty"
        return rec
    text = r.body.decode("utf-8", "replace")
    rec["sha256"] = hashlib.sha256(r.body).hexdigest()
    lines = []
    for ln in text.split("\n"):
        if m := re.match(r"(#{1,4})\s+(.*)", ln):
            lines.append("  " * (len(m.group(1)) - 1) + "# " + m.group(2).strip()[:100])
        elif m := re.match(r"\s*[-*]\s+\[([^\]]+)\]\(", ln):
            lines.append("    " + m.group(1).strip()[:100])
    rec["lines"] = lines[:MAX_LINES]
    rec["truncated"] = len(lines) > MAX_LINES
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if not Path(CHROME).is_file():
        sys.exit(f"no browser at {CHROME}; set CHROME")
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
                    at, dom = now(), render(url, profile)
                    navs, heads = outlines(dom)
                    page = {"url": url, "at": at, "dom_sha256": hashlib.sha256(dom).hexdigest(), "dom_bytes": len(dom),
                            "headings": heads}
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
