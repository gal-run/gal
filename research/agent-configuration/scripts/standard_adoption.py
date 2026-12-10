#!/usr/bin/env python3
"""Measure which agents adopt which open standard, from two independent sources (measurement M4 of question 001).

Source 1, the standard's own list. Each standard publishes the clients it counts as compatible:
  AGENTS.md      https://agents.md/                           (the "works across many agents" list)
  Agent Skills   https://agentskills.io/clients               (client showcase)
  MCP            https://modelcontextprotocol.io/clients      (former client list; recorded as "no list" if it redirects)
  Agent Plugins  https://agent-plugins.org/compatible-clients (compatible clients)
The script records which of the 13 agents of the study each list names (by the aliases below).

Source 2, the agent's own documentation. Every vendor publishes an `llms.txt` index of its docs, most also an
`llms-full.txt` with the full text. The script reads llms-full.txt where it exists. Otherwise it reads llms.txt (for some
vendors already the full text) and follows its links on the vendor's own host whose title or URL concerns agents,
skills, MCP, plugins, rules, instructions, context or configuration (at most MAX_PAGES per vendor), and for
GitHub, whose index lists few Copilot pages, also the links of its customization cheat sheet. In that text it counts
a marker for each standard and keeps up to six snippets per marker, those with a support cue such as "reads", "loads"
or "supports" first, so a reader can see whether a mention means support. It stores hashes and snippets, not the
vendors' pages.

A mention is evidence, not proof: the paper's table is coded from the stored snippets, and "not found" means not found
in the documentation read on that date, not "unsupported".

Usage (from research/agent-configuration):
  python3 scripts/standard_adoption.py --out 001-what-is-it-called/data/standard-adoption-YYYYMMDD.json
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
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) term-usage-research/0.1 (public research script)"}
MAX_PAGES = 40
MAX_BYTES = 40_000_000  # per response; the largest llms-full.txt read, Claude Code's, is about 11 MB

# Keys match sources.md (V1 to V13). docs: where the vendor's llms.txt lives. scope: only follow index links under it.
AGENTS = {
    "V1 Claude Code": {"aliases": ["Claude Code"], "docs": "https://code.claude.com/docs"},
    "V2 OpenAI Codex": {"aliases": ["Codex", "ChatGPT & Codex"], "docs": "https://developers.openai.com/codex"},
    "V3 GitHub Copilot": {"aliases": ["GitHub Copilot", "Coding agent from GitHub Copilot"], "docs": "https://docs.github.com",
                          "scope": "/copilot",
                          "seeds": ["https://docs.github.com/en/copilot/reference/customization-cheat-sheet"]},
    "V4 VS Code": {"aliases": ["VS Code", "Visual Studio Code"], "docs": "https://code.visualstudio.com",
                   "scope": "/docs/agent"},
    "V5 Gemini CLI": {"aliases": ["Gemini CLI"], "docs": "https://geminicli.com"},
    "V6 Kiro": {"aliases": ["Kiro"], "docs": "https://kiro.dev", "scope": "/docs"},
    "V7 Devin Desktop": {"aliases": ["Devin", "Windsurf"], "docs": "https://docs.devin.ai"},
    "V8 Cline": {"aliases": ["Cline"], "docs": "https://docs.cline.bot"},
    "V9 Amp": {"aliases": ["Amp"], "docs": "https://ampcode.com"},
    "V10 Zed": {"aliases": ["Zed"], "docs": "https://zed.dev/docs"},
    "V11 goose": {"aliases": ["goose", "Goose"], "docs": "https://goose-docs.ai"},
    "V12 OpenCode": {"aliases": ["OpenCode", "opencode"], "docs": "https://opencode.ai/docs", "scope": "/docs"},
    "V13 Factory": {"aliases": ["Factory"], "docs": "https://docs.factory.com"},
}

STANDARDS = {
    "AGENTS.md": {"list": "https://agents.md/", "marker": r"\bAGENTS\.md\b"},
    "Agent Skills": {"list": "https://agentskills.io/clients", "marker": r"\bSKILL\.md\b|agentskills\.io|\bAgent Skills\b"},
    "MCP": {"list": "https://modelcontextprotocol.io/clients", "marker": r"\bModel Context Protocol\b|\bMCP servers?\b"},
    "Agent Plugins": {"list": "https://agent-plugins.org/compatible-clients",
                      "marker": r"agent-plugins\.org|\bAgent Plugins\b"},
}

# Words around a marker that suggest the agent itself reads, loads or supports the format; used only to choose which
# snippets to keep for the coder, never to decide support.
CUE = re.compile(r"\b(reads?|loads?|loaded|supports?|supported|compatib\w*|follows?|recogni[sz]\w*|picks? up|"
                 r"discover\w*|looks? for|automatically|open (?:standard|format)|installs?|uses?)\b", re.I)
KEEP = 6

RELEVANT = re.compile(r"agent|skill|mcp|model context|plugin|rule|instruction|custom|context|memory|steering|"
                      r"extension|config|setting", re.I)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url: str, final: list | None = None) -> tuple[int | None, bytes]:
    """HTTPS only, before and after redirects, and at most MAX_BYTES of the body."""
    if not url.startswith("https://"):
        return None, b""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            if final is not None:
                final.append(r.geturl())
            if not r.geturl().startswith("https://"):
                return None, b""
            return r.status, r.read(MAX_BYTES)
    except Exception as exc:
        return getattr(exc, "code", None), b""


def page(url: str, status: int | None, body: bytes) -> dict:
    """What is stored about a page read: where, the HTTP status, a hash and the size, never the page itself."""
    return {"url": url, "status": status, "sha256": hashlib.sha256(body).hexdigest(), "chars": len(body)}


def visible_text(body: bytes) -> str:
    s = body.decode("utf-8", "replace")
    if "<html" not in s[:2000].lower():
        return s
    s = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>", " ", s, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", "\n", s))


def list_names(standard: str, body: bytes) -> tuple[str, str]:
    """The part of a standard's page that holds its client list, as text, plus how it was cut."""
    raw = body.decode("utf-8", "replace")
    if standard == "Agent Skills":  # Mintlify page: the showcase is a JavaScript array of {name:`...`} objects
        names = re.findall(r"\{name:`([^`]+)`,description:", raw)
        return "\n".join(names), "names from the showcase array"
    text = visible_text(body)
    if standard == "AGENTS.md":
        a, b = text.find("works across many agents"), text.find("View all supported agents")
        return text[a:b], "text between 'works across many agents' and 'View all supported agents'"
    if standard == "Agent Plugins":
        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        names = [lines[k] for k in range(len(lines) - 2) if lines[k + 2] == "Setup instructions"]
        return "\n".join(names), "client cards (name, description, 'Setup instructions')"
    return text, "whole page text"


def on_list(aliases: list[str], listed: str) -> list[str]:
    return [a for a in aliases if re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", listed)]


def vendor_corpus(info: dict) -> tuple[str, list[dict]]:
    base, scope = info["docs"].rstrip("/"), info.get("scope", "")
    host = urlparse(base).netloc  # only the vendor's own pages: an index also links blogs, GitHub and other standards
    st, body = get(base + "/llms-full.txt")
    if st == 200 and len(body) > 20000:
        return body.decode("utf-8", "replace"), [page(base + "/llms-full.txt", st, body)]
    st, idx = get(base + "/llms.txt")
    pages = [page(base + "/llms.txt", st, idx)]
    links = []
    for title, href in re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", idx.decode("utf-8", "replace")):
        url = urljoin(base + "/", href)  # some indexes link relative paths (goose)
        if urlparse(url).netloc != host or (scope and scope not in url):
            continue
        if RELEVANT.search(title) or RELEVANT.search(url):
            links.append(url)
    texts = [idx.decode("utf-8", "replace")]
    # Seed pages: for an index that lists few pages of the agent, follow the links of one overview page as well.
    for seed in info.get("seeds", []):
        st, body = get(seed)
        pages.append(page(seed, st, body))
        texts.append(visible_text(body))
        root = re.match(r"https?://[^/]+", seed).group(0)
        for href in re.findall(r'href="(/[^"#?]+)"', body.decode("utf-8", "replace")):
            if scope in href and RELEVANT.search(href):
                links.append(root + href)
    for url in list(dict.fromkeys(links))[:MAX_PAGES]:
        st, body = get(url)
        pages.append(page(url, st, body))
        texts.append(visible_text(body))
        time.sleep(0.4)
    return "\n".join(texts), pages


def snippets(pattern: str, text: str) -> tuple[int, list[str]]:
    """All hits are counted; the kept snippets are the first hits whose surroundings carry a support cue, then the
    first hits without one, so the coder sees the most informative text first."""
    hits = list(re.finditer(pattern, text))
    windows = [re.sub(r"\s+", " ", text[max(0, m.start() - 160):m.end() + 160]).strip() for m in hits]
    windows = list(dict.fromkeys(windows))
    ranked = [w for w in windows if CUE.search(w)] + [w for w in windows if not CUE.search(w)]
    return len(hits), ranked[:KEEP]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = {"started": now(), "standards": {}, "agents": {}}
    for std, spec in STANDARDS.items():
        final: list[str] = []
        st, body = get(spec["list"], final)
        moved = bool(final) and final[0].rstrip("/") != spec["list"].rstrip("/")
        listed, how = ("", f"no list published: {spec['list']} redirects to {final[0]}") if moved else list_names(std, body)
        out["standards"][std] = {"list_url": spec["list"], "final_url": final[0] if final else None, "status": st,
                                 "list_published": not moved, "sha256": hashlib.sha256(body).hexdigest(),
                                 "cut": how, "marker": spec["marker"],
                                 "listed_names": [n for n in listed.split("\n") if n.strip()][:300]
                                 if std in ("Agent Skills", "Agent Plugins") else None,
                                 "agents_on_list": {a: on_list(i["aliases"], listed) for a, i in AGENTS.items()}}
        print(f"{std:14} list {st} {len(listed):7} chars", file=sys.stderr)
        time.sleep(1)
    for agent, info in AGENTS.items():
        text, pages = vendor_corpus(info)
        rec = {"aliases": info["aliases"], "docs": info["docs"], "pages": pages, "chars": len(text), "markers": {}}
        for std, spec in STANDARDS.items():
            n, snips = snippets(spec["marker"], text)
            rec["markers"][std] = {"count": n, "snippets": snips}
        out["agents"][agent] = rec
        print(f"{agent:20} pages {len(pages):3} chars {len(text):9} " +
              " ".join(f"{s}:{rec['markers'][s]['count']}" for s in STANDARDS), file=sys.stderr)
    out["finished"] = now()
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
