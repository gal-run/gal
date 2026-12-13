#!/usr/bin/env python3
"""Measure which agents adopt which open standard, from two independent sources (measurement M4 of question 001).

Source 1, the standard's own list. Each standard publishes the clients it counts as compatible:
  AGENTS.md      https://agents.md/                           (the "works across many agents" list)
  Agent Skills   https://agentskills.io/clients               (client showcase)
  MCP            https://modelcontextprotocol.io/clients      (former client list; "no list" if it redirects)
  Agent Plugins  https://agent-plugins.org/compatible-clients (compatible clients)
The script records which of the 27 agents of the study each list names (by the aliases below).

Source 2, the agent's own documentation. Most vendors publish an `llms.txt` index of their docs, many also an
`llms-full.txt` with the full text. The script reads llms-full.txt where it exists. Otherwise it reads llms.txt (for
some vendors already the full text) and follows its links on the vendor's own host whose title or URL concerns agents,
skills, MCP, plugins, rules, instructions, context or configuration (at most MAX_PAGES per vendor), and for GitHub,
whose index lists few Copilot pages, also the links of its customization cheat sheet. A vendor whose llms-full.txt
covers far more than the agent (skip_full) is read by the llms.txt route; an agent documented in its own repository is
read from the Markdown files of its documentation there, without translations. In that text it counts
a marker for each standard and keeps up to six snippets per marker, those with a support cue such as "reads", "loads"
or "supports" first, so a reader can see whether a mention means support. It stores hashes and snippets, not the
vendors' pages.

A mention is evidence, not proof: the paper's table is coded from the stored snippets, and "not found" means not found
in the documentation read on that date, not "unsupported".

Usage (from research/agent-configuration):
  python3 scripts/standard_adoption.py --out 001-what-is-it-called/data/standard-adoption-YYYYMMDD.json
  # re-read some agents into an earlier file (the lists are read again for all); each re-read agent gets its own time
  python3 scripts/standard_adoption.py --update FILE --only "V16 Muse Code" --why "a page the first read missed"
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urljoin, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from check_hidden_text import is_hidden  # noqa: E402  the repository's one definition of a character nobody sees

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) term-usage-research/0.1 (public research script)"}
MAX_PAGES = 40
MAX_BYTES = 200_000_000  # per response; the largest page read on 10 Dec 2026 (geminicli.com/extensions) is 49.5 MB

# Keys match sources.md (V1 to V27). docs: where the vendor's llms.txt lives. scope: only follow index links under it.
# seeds: overview pages read as well, with their links (for an index that lists few of the agent's pages).
AGENTS = {
    "V1 Claude Code": {"aliases": ["Claude Code"], "docs": "https://code.claude.com/docs"},
    "V2 OpenAI Codex": {"aliases": ["Codex", "ChatGPT & Codex"], "docs": "https://developers.openai.com/codex"},
    "V3 GitHub Copilot": {"aliases": ["GitHub Copilot", "Coding agent from GitHub Copilot"],
                          "docs": "https://docs.github.com",
                          "scope": "/copilot",
                          "seeds": ["https://docs.github.com/en/copilot/reference/customization-cheat-sheet"]},
    "V4 VS Code": {"aliases": ["VS Code", "Visual Studio Code"], "docs": "https://code.visualstudio.com",
                   "scope": "/docs/agent"},
    "V5 Gemini CLI": {"aliases": ["Gemini CLI"], "docs": "https://geminicli.com"},
    "V6 Kiro": {"aliases": ["Kiro"], "docs": "https://kiro.dev", "scope": "/docs"},
    "V7 Devin Desktop": {"aliases": ["Devin", "Windsurf", "Devin CLI"], "docs": "https://docs.devin.ai"},
    "V8 Cline": {"aliases": ["Cline"], "docs": "https://docs.cline.bot"},
    "V9 Amp": {"aliases": ["Amp"], "docs": "https://ampcode.com"},
    "V10 Zed": {"aliases": ["Zed"], "docs": "https://zed.dev/docs"},
    "V11 goose": {"aliases": ["goose", "Goose"], "docs": "https://goose-docs.ai"},
    "V12 OpenCode": {"aliases": ["OpenCode", "opencode"], "docs": "https://opencode.ai/docs", "scope": "/docs"},
    "V13 Factory": {"aliases": ["Factory"], "docs": "https://docs.factory.com"},
    # Added 10 Dec 2026 by the sampling rule in question 001, section 2.1: every harness the Artificial Analysis Coding
    # Agent Index benchmarks, the ten coding harnesses most used through OpenRouter, and Antigravity CLI. skip_full: the
    # vendor's llms-full.txt covers far more than the agent. github: the agent is documented in its own repository.
    "V14 Antigravity CLI": {"aliases": ["Antigravity", "Google Antigravity", "Antigravity CLI"],
                            "docs": "https://antigravity.google", "scope": "/docs"},
    "V15 Grok Build": {"aliases": ["Grok Build", "Cursor"], "docs": "https://docs.grok.com", "scope": "/build",
                       "skip_full": True},
    "V16 Muse Code": {"aliases": ["Muse Code"], "docs": "https://dev.meta.ai", "scope": "/docs/muse-code",
                      "seeds": ["https://dev.meta.ai/docs/muse-code/extending.md"]},  # its index title: "Extending"
    "V17 DeepSeek Harness": {"aliases": ["DeepSeek Harness"], "docs": "https://github.com/deepseek-ai/deepseek-harness",
                             "github": ("deepseek-ai/deepseek-harness", ["README.md", "docs/"])},
    "V18 Mistral Vibe": {"aliases": ["Mistral Vibe", "Vibe"], "docs": "https://docs.mistral.ai/llms/vibe/code"},
    "V19 Pi": {"aliases": ["Pi"], "docs": "https://github.com/earendil-works/pi",
               "github": ("earendil-works/pi", ["packages/coding-agent/README.md", "packages/coding-agent/docs/"])},
    "V20 ZCode": {"aliases": ["ZCode"], "docs": "https://zcode.z.ai", "scope": "/en/docs", "skip_full": True,
                  "seeds": ["https://zcode.z.ai/en/docs"]},
    "V21 Kimi Code CLI": {"aliases": ["Kimi Code", "Kimi CLI", "Kimi Code CLI"],
                          "docs": "https://moonshotai.github.io/kimi-cli", "scope": "/kimi-cli/en/"},
    "V22 Qwen Code": {"aliases": ["Qwen Code"], "docs": "https://qwenlm.github.io/qwen-code-docs", "scope": "/en/"},
    "V23 mini-swe-agent": {"aliases": ["mini-swe-agent", "mini-SWE-agent"],
                           "docs": "https://github.com/SWE-agent/mini-swe-agent",
                           "github": ("SWE-agent/mini-swe-agent", ["README.md", "docs/"])},
    "V24 Hermes Agent": {"aliases": ["Hermes Agent", "Hermes"], "docs": "https://hermesagent.com/docs"},
    "V25 Kilo Code": {"aliases": ["Kilo Code", "Kilo"], "docs": "https://kilo.ai/docs"},
    "V26 Oh My Pi": {"aliases": ["Oh My Pi", "omp"], "docs": "https://omp.sh"},
    "V27 OpenHands": {"aliases": ["OpenHands"], "docs": "https://docs.openhands.dev"},
}

STANDARDS = {
    "AGENTS.md": {"list": "https://agents.md/", "marker": r"\bAGENTS\.md\b"},
    "Agent Skills": {"list": "https://agentskills.io/clients",
                     "marker": r"\bSKILL\.md\b|agentskills\.io|\bAgent Skills\b"},
    "MCP": {"list": "https://modelcontextprotocol.io/clients",
            "marker": r"\bModel Context Protocol\b|\bMCP servers?\b"},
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


class Response(NamedTuple):
    status: int | None
    body: bytes
    final_url: str | None = None
    truncated: bool = False
    error: str | None = None


class HttpsOnly(urllib.request.HTTPRedirectHandler):
    """Follows a redirect only to another https:// URL, so a plain-HTTP request is never sent."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise urllib.error.HTTPError(newurl, code, "redirect to a URL that is not HTTPS refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(HttpsOnly)


def get(url: str) -> Response:
    """GET over HTTPS only, redirects included, reading at most MAX_BYTES of the body."""
    if not url.startswith("https://"):
        return Response(None, b"", error="not an HTTPS URL")
    try:
        with OPENER.open(urllib.request.Request(url, headers=UA), timeout=60) as r:
            body = r.read(MAX_BYTES + 1)
            return Response(r.status, body[:MAX_BYTES], r.geturl(), len(body) > MAX_BYTES)
    except Exception as exc:
        return Response(getattr(exc, "code", None), b"", error=repr(exc)[:300])


def page(url: str, r: Response) -> dict:
    """What is stored about a page read: where, the HTTP status, a hash and the size, never the page itself."""
    rec = {"url": url, "status": r.status, "sha256": hashlib.sha256(r.body).hexdigest(), "chars": len(r.body)}
    if r.final_url and r.final_url != url:
        rec["final_url"] = r.final_url
    if r.truncated:
        rec["truncated"] = True
    return rec


def write_json(obj, path: str) -> None:
    """Write obj as JSON, every character a reader cannot see written as a JSON escape: vendor text carries some (an
    emoji's variation selector, a zero-width space), and an escape keeps them in the data without hiding them."""
    def visible(m: re.Match) -> str:
        return json.dumps(m.group(0))[1:-1] if is_hidden(m.group(0)) else m.group(0)

    text = re.sub(r"[^\x00-\x7e]", visible, json.dumps(obj, ensure_ascii=False, indent=1))  # DEL is hidden too
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")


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
    # case-insensitive: the Agent Skills showcase lists Pi as "pi"
    return [a for a in aliases if re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", listed, re.I)]


def is_text(body: bytes) -> bool:
    """False for an HTML page served where a plain-text index belongs (some sites answer every path with their app)."""
    return not body.lstrip()[:15].lower().startswith((b"<!doctype", b"<html"))


def github_corpus(repo: str, paths: list[str]) -> tuple[str, list[dict]]:
    """For an agent documented in its own repository: the Markdown files under `paths` on the default branch, without
    translations, read from raw.githubusercontent.com. Files named in `paths` come first, then those whose path
    concerns agents, skills, MCP, plugins, rules, instructions, context or configuration, at most MAX_PAGES in all."""
    meta = get(f"https://api.github.com/repos/{repo}")
    branch = json.loads(meta.body or b"{}").get("default_branch", "main")
    tree_url = f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1"
    tree = get(tree_url)
    pages = [page(tree_url, tree)]
    files = [e["path"] for e in json.loads(tree.body or b"{}").get("tree", []) if e.get("type") == "blob"
             and e["path"].endswith((".md", ".mdx")) and any(e["path"].startswith(p) for p in paths)
             and not re.search(r"\.[a-z]{2}(?:-[a-z]{2,4})?\.mdx?$", e["path"], re.I)]  # translations: x.zh.md
    texts = []
    for path in sorted(files, key=lambda f: (f not in paths, not RELEVANT.search(f), f))[:MAX_PAGES]:
        url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
        r = get(url)
        pages.append(page(url, r))
        texts.append(r.body.decode("utf-8", "replace"))
        time.sleep(0.2)
    return "\n".join(texts), pages


def vendor_corpus(info: dict, relevant: re.Pattern = RELEVANT, max_pages: int = MAX_PAGES) -> tuple[str, list[dict]]:
    """The text of an agent's documentation and what was read. `relevant` picks the index links to follow (question 002
    widens it to hooks, permissions, sandboxes, commands and modes); `max_pages` caps them."""
    if "github" in info:
        return github_corpus(*info["github"])
    base, scope = info["docs"].rstrip("/"), info.get("scope", "")
    host = urlparse(base).netloc  # only the vendor's own pages: an index also links blogs, GitHub and other standards
    if not info.get("skip_full"):
        full = get(base + "/llms-full.txt")
        if full.status == 200 and len(full.body) > 20000 and is_text(full.body):
            return full.body.decode("utf-8", "replace"), [page(base + "/llms-full.txt", full)]
    r = get(base + "/llms.txt")
    idx = r.body if is_text(r.body) else b""
    pages = [page(base + "/llms.txt", r)]
    links = []
    for title, href in re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", idx.decode("utf-8", "replace")):
        url = urljoin(base + "/", href)  # some indexes link relative paths (goose)
        if urlparse(url).netloc != host or (scope and scope not in url):
            continue
        if relevant.search(title) or relevant.search(url):
            links.append(url)
    texts = [idx.decode("utf-8", "replace")]
    # Seed pages: for an index that lists few pages of the agent, follow the links of one overview page as well.
    for seed in info.get("seeds", []):
        r = get(seed)
        pages.append(page(seed, r))
        texts.append(visible_text(r.body))
        root = re.match(r"https?://[^/]+", seed).group(0)
        for href in re.findall(r'href="(/[^"#?]+)"', r.body.decode("utf-8", "replace")):
            if scope in href and relevant.search(href):
                links.append(root + href)
    for url in list(dict.fromkeys(links))[:max_pages]:
        r = get(url)
        pages.append(page(url, r))
        texts.append(visible_text(r.body))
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


def start_run(doc: str, fresh: dict, reread: dict | None = None) -> tuple[argparse.Namespace, dict]:
    """The command line of this script and agent_files.py: --out FILE for a full run, or --update FILE --only AGENT...
    to re-read some agents into an earlier output, which records when and why in "rereads" (with `reread`). Returns
    the arguments and the output to fill: the earlier one, or a new one holding `fresh`."""
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="the file to write")
    ap.add_argument("--update", metavar="FILE", help="with --only: an earlier output, updated in place")
    ap.add_argument("--only", nargs="+", metavar="AGENT", help="with --update: re-read only these agents")
    ap.add_argument("--why", default="", help="with --update: the reason, recorded in the file")
    args = ap.parse_args()
    if bool(args.only) != bool(args.update) or bool(args.out) == bool(args.update):
        ap.error("give --out, or --update with --only")
    if args.only and not set(args.only) <= set(AGENTS):
        ap.error(f"unknown agents: {sorted(set(args.only) - set(AGENTS))}")
    if args.update:
        out = json.load(open(args.update, encoding="utf-8"))
        out.setdefault("rereads", []).append({"at": now(), "agents": args.only, "why": args.why, **(reread or {})})
        return args, out
    return args, {"started": now(), **fresh, "agents": {}}


def end_run(args: argparse.Namespace, out: dict) -> None:
    if not args.update:  # a re-read leaves the first run's times, and stamps each agent it read
        out["finished"] = now()
    write_json(out, args.out or args.update)


def main() -> int:
    args, out = start_run(__doc__, {"standards": {}}, {"lists": "read again for every agent"})
    for std, spec in STANDARDS.items():
        r = get(spec["list"])
        moved = bool(r.final_url) and r.final_url.rstrip("/") != spec["list"].rstrip("/")
        listed, how = ("", f"no list published: {spec['list']} redirects to {r.final_url}") if moved \
            else list_names(std, r.body)
        out["standards"][std] = {"list_url": spec["list"], "final_url": r.final_url, "status": r.status,
                                 "list_published": not moved, "sha256": hashlib.sha256(r.body).hexdigest(),
                                 "cut": how, "marker": spec["marker"],
                                 "listed_names": [n for n in listed.split("\n") if n.strip()][:300]
                                 if std in ("Agent Skills", "Agent Plugins") else None,
                                 "agents_on_list": {a: on_list(i["aliases"], listed) for a, i in AGENTS.items()}}
        print(f"{std:14} list {r.status} {len(listed):7} chars", file=sys.stderr)
        time.sleep(1)
    for agent, info in AGENTS.items():
        if args.only and agent not in args.only:
            continue
        text, pages = vendor_corpus(info)
        rec = {"aliases": info["aliases"], "docs": info["docs"], "pages": pages, "chars": len(text), "markers": {}}
        if args.update:
            rec["read_at"] = now()
        for std, spec in STANDARDS.items():
            n, snips = snippets(spec["marker"], text)
            rec["markers"][std] = {"count": n, "snippets": snips}
        out["agents"][agent] = rec
        print(f"{agent:20} pages {len(pages):3} chars {len(text):9} " +
              " ".join(f"{s}:{rec['markers'][s]['count']}" for s in STANDARDS), file=sys.stderr)
    end_run(args, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
