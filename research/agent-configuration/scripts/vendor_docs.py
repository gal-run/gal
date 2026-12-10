#!/usr/bin/env python3
"""Snapshot the vendor documentation pages of question 001 and count the umbrella words in them.

Measurement M3 of question 001. For each page in PAGES it stores the requested and final URL, HTTP status, fetch time,
SHA-256 of the body, the page title, and how often each umbrella word family occurs in (a) the whole visible text and
(b) the page's title, headings and navigation. It also keeps the heading and navigation lines that contain a family
word, which is what a reader sees as the documentation's own grouping.

The full pages are NOT stored (they belong to the vendors); the hash lets anyone tell whether a page changed since.
Pages that render their text with JavaScript come back nearly empty; the script records the text length so that is
visible instead of being read as "the word is not used".

Usage (from research/agent-configuration):
  python3 scripts/vendor_docs.py --out 001-what-is-it-called/data/vendor-docs-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) term-usage-research/0.1 (public research script)"}

# Keys match sources.md (V1 to V13). The first page of each vendor is the one that carries its umbrella grouping.
PAGES = {
    "V1 Claude Code": ["https://code.claude.com/docs/en/features-overview", "https://code.claude.com/docs/en/settings",
                       "https://code.claude.com/docs/en/memory"],
    "V2 OpenAI Codex": ["https://learn.chatgpt.com/codex/customization/overview",
                        "https://learn.chatgpt.com/docs/agent-configuration/agents-md",
                        "https://learn.chatgpt.com/codex/config-file/config-basic"],
    "V3 GitHub Copilot": ["https://docs.github.com/en/copilot/reference/customization-cheat-sheet",
                          "https://docs.github.com/en/copilot/concepts/customizations/comparing-customizations"],
    "V4 VS Code": ["https://code.visualstudio.com/docs/copilot/customization/overview"],
    "V5 Gemini CLI": ["https://geminicli.com/docs"],
    "V6 Kiro": ["https://kiro.dev/docs", "https://kiro.dev/docs/configuration/", "https://kiro.dev/docs/steering/"],
    "V7 Devin Desktop": ["https://docs.devin.ai/desktop/devin-local/customizations"],
    "V8 Cline": ["https://docs.cline.bot/customization/cline-rules"],
    "V9 Amp": ["https://ampcode.com/manual"],
    "V10 Zed": ["https://zed.dev/docs/ai"],
    "V11 goose": ["https://goose-docs.ai/docs/guides/context-engineering/"],
    "V12 OpenCode": ["https://opencode.ai/docs", "https://opencode.ai/docs/config", "https://opencode.ai/docs/instructions"],
    "V13 Factory": ["https://docs.factory.com/"],
    "Cursor (not counted in the paper)": ["https://cursor.com/docs"],
    "JetBrains (not counted in the paper)": ["https://www.jetbrains.com/help/ai-assistant/"],
}

FAMILIES = {
    "customiz": r"\bcustomi[sz](?:e|es|ed|ing|ation|ations)\b",
    "configur": r"\bconfigur(?:e|es|ed|ing|ation|ations)\b",
    "extend/extension": r"\b(?:extend|extends|extending|extension|extensions)\b",
    "context engineering": r"\bcontext engineering\b",
    "harness": r"\bharness(?:es)?\b",
    "settings": r"\bsettings?\b",
}


class Text(HTMLParser):
    """Collects visible text, and separately the text inside title, headings and nav elements."""

    SKIP = {"script", "style", "noscript", "svg", "template"}
    STRUCT = {"title", "h1", "h2", "h3", "nav"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.all: list[str] = []
        self.struct: list[str] = []
        self.title = ""

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "img", "meta", "link", "input", "hr"):
            return
        self.stack.append(tag)
        if tag in ("h1", "h2", "h3", "li", "a", "p", "div", "title") and any(t in self.STRUCT for t in self.stack):
            self.struct.append("\n")

    def handle_endtag(self, tag):
        while self.stack:
            if self.stack.pop() == tag:
                break

    def handle_data(self, data):
        if any(t in self.SKIP for t in self.stack):
            return
        self.all.append(data)
        if any(t in self.STRUCT for t in self.stack):
            self.struct.append(data)
        if self.stack and self.stack[-1] == "title":
            self.title += data


def fetch(url: str) -> dict:
    rec = {"url": url, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            body = r.read()
            rec.update(status=r.status, final_url=r.geturl())
    except Exception as exc:
        rec.update(status=getattr(exc, "code", None), error=repr(exc)[:300])
        return rec
    rec["sha256"] = hashlib.sha256(body).hexdigest()
    p = Text()
    p.feed(body.decode("utf-8", "replace"))
    text = re.sub(r"\s+", " ", html.unescape(" ".join(p.all)))
    struct_lines = [re.sub(r"\s+", " ", ln).strip() for ln in "".join(p.struct).split("\n")]
    struct_lines = [ln for ln in struct_lines if ln]
    rec["title"] = re.sub(r"\s+", " ", p.title).strip()
    rec["text_chars"] = len(text)
    rec["counts_text"] = {k: len(re.findall(v, text, re.I)) for k, v in FAMILIES.items()}
    rec["counts_structure"] = {k: sum(bool(re.search(v, ln, re.I)) for ln in struct_lines) for k, v in FAMILIES.items()}
    rec["structure_lines_with_family_words"] = sorted(
        {ln[:120] for ln in struct_lines if any(re.search(v, ln, re.I) for v in FAMILIES.values())})[:40]
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = {"families": FAMILIES, "vendors": {}}
    for vendor, urls in PAGES.items():
        out["vendors"][vendor] = []
        for url in urls:
            rec = fetch(url)
            out["vendors"][vendor].append(rec)
            c = rec.get("counts_text", {})
            print(f"{vendor:34} {rec.get('status')} {rec.get('text_chars', 0):7} "
                  f"cust {c.get('customiz', '-'):>4} conf {c.get('configur', '-'):>4} {url}", file=sys.stderr)
            time.sleep(1)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
