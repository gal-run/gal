#!/usr/bin/env python3
"""Census of the standards for agent configuration: who publishes them, what they define, who adopts them
(measurement M10 of question 005).

Question 002 found 19 kinds of configuration mechanism, and question 004 found that what the model reads moves between
agents while what the harness runs does not. This script reads every candidate standard's normative text and its
governance documents from the candidate's own repository, pinned to the commit it reads, and records:

  - the repository's owner, owner type (an organization or one person), license, creation date and last push;
  - every file read, with its SHA-256 (the text itself is not stored here; --keep-text writes it outside the
    repository, for the coder);
  - for each of 002's 19 kinds (mechanisms.KINDS) and four requirements a portable control needs (004, section 4:
    a set of events, a vocabulary of actions, a decision protocol, a law of combination), the number of windows in the
    normative text where the marker matches, and up to five of them;
  - which of the 27 agents' documentation, as read by measurement M8 (004), names the candidate (--agents-text DIR).

A candidate is a specification for one of 002's kinds, or for the protocol across which an agent's harness asks for a
decision, found by one of three sources: the Agentic AI Foundation's project list (001, S6); the standards the 27 agents'
own documentation names; and searches made on 14 December 2026 for a standard for each kind the first two leave without
one (005, sources.md). The marker counts are leads for the coder; what a specification defines is coded from its text,
in 005-who-standardizes-what/data/standards-coded-YYYYMMDD.tsv.

GitHub is read through `gh api` (read-only; `gh` signed in) when available, otherwise through its public API; file
contents come from raw.githubusercontent.com at the pinned commit.

Usage (from research/agent-configuration):
  python3 scripts/standards.py --out 005-who-standardizes-what/data/standards-YYYYMMDD.json \
      --agents-text /tmp/m8-text --keep-text /tmp/m10-text
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mechanisms import KINDS, snippets  # noqa: E402
from standard_adoption import AGENTS, get, now, write_json  # noqa: E402

# What a control needs to move with its effect (004, section 4). Wide markers; the coder decides.
REQUIREMENTS = {
    "event-set": r"\bevents?\b|\blifecycle\b|\binterception points?\b|\bhook points?\b|\bPreToolUse\b|"
                 r"\bpre[_-]?tool[_-]?(?:use|call)\b|\bbefore\w* (?:a |the )?tool\b",
    "action-vocabulary": r"\btool[_ ]?names?\b|\baction (?:types?|kinds?|names?|vocabular\w*)\b|\bnormali[sz]ed actions?\b|"
                         r"\bresource types?\b|\btool[_ ]?kinds?\b|\bkind of (?:tool|action)\b",
    "decision-protocol": r"\bverdicts?\b|\bdecisions?\b|\bpermission ?(?:request|decision|outcome)s?\b|"
                         r"\brequest_permission\b|\b(?:allow|deny|block|ask|approve|reject)\b",
    "combination-law": r"\bcompos(?:e|es|ed|ing|ition)\b|\bcombin\w+\b|\bprecedence\b|\bdeny[- ]wins\b|\bstrictest\b|"
                       r"\bmost restrictive\b|\bfirst match\w*\b|\bmerg\w+\b|\boverrid\w+\b",
}
ITEMS = {**KINDS, **REQUIREMENTS}

# source: aaif (001, S6), agents (named in the 27 agents' documentation), search (005, sources.md).
# spec / gov: patterns over the repository's file paths at the pinned commit. name: how agents' documentation names it.
CANDIDATES = {
    "C1 AGENTS.md": {"source": "aaif, agents", "repo": "agentsmd/agents.md",
                     "spec": r"^README\.md$|^components/(?:About|Compatibility|FAQ|Hero|HowToUse|Why)Section\.tsx$|"
                             r"^components/Hero\.tsx$", "gov": r"^$", "name": r"\bAGENTS\.md\b"},
    "C2 Agent Skills": {"source": "aaif, agents", "repo": "agentskills/agentskills",
                        "spec": r"^docs/specification\.mdx$", "gov": r"^(?:GOVERNANCE|MAINTAINERS|CONTRIBUTING)\.md$",
                        "name": r"\bAgent Skills\b|agentskills\.io"},
    "C3 Model Context Protocol": {"source": "aaif, agents", "repo": "modelcontextprotocol/modelcontextprotocol",
                                  "spec": r"^docs/specification/2026-07-28/.+\.mdx$",
                                  "gov": r"^GOVERNANCE\.md$|^docs/community/(?:governance|sep-guidelines)\.mdx$",
                                  "name": r"\bModel Context Protocol\b|\bMCP\b"},
    "C4 Agent Plugins": {"source": "agents", "repo": "agentplugins/agent-plugins-spec", "spec": r"^spec/1\.1\.0\.md$",
                         "gov": r"^(?:GOVERNANCE|MAINTAINERS|FUTURE_CONSIDERATIONS)\.md$",
                         "name": r"\bAgent Plugins\b|agent-plugins\.org"},
    "C5 Agent Client Protocol": {"source": "agents", "repo": "agentclientprotocol/agent-client-protocol",
                                 "spec": r"^docs/protocol/v1/[a-z-]+\.mdx$",
                                 "gov": r"^(?:GOVERNANCE|MAINTAINERS)\.md$|^docs/rfds/about\.mdx$",
                                 "name": r"\bAgent Client Protocol\b|\bACP\b"},
    "C6 Language Server Protocol": {"source": "agents", "repo": "microsoft/language-server-protocol",
                                    "spec": r"^_specifications/lsp/3\.18/.+\.md$|^_includes/messages/3\.18/.+\.md$",
                                    "gov": r"^$",
                                    "name": r"\bLanguage Server Protocol\b|\bLSP\b"},
    "C7 Development Containers": {"source": "agents", "repo": "devcontainers/spec",
                                  "spec": r"^docs/specs/devcontainer(?:json)?-reference\.md$", "gov": r"^CONTRIBUTING\.md$",
                                  "name": r"\b[Dd]ev [Cc]ontainers?\b|devcontainer\.json|containers\.dev"},
    "C8 Agent Hooks Protocol": {"source": "search", "repo": "agenthooksprotocol/agent-hooks-protocol",
                                "spec": r"^spec/draft/.+\.md$",
                                "gov": r"^(?:GOVERNANCE|MAINTAINERS)\.md$|^governance/AHP-PROCESS\.md$",
                                "name": r"\bAgent Hooks Protocol\b|agenthooksprotocol"},
    "C9 Agent Hooks (AGENT-HOOKS-0.1)": {"source": "search", "repo": "responsibleai/agent-hooks",
                                         "spec": r"^spec/0\.1/AGENT-HOOKS-0\.1\.md$",
                                         "gov": r"^(?:GOVERNANCE|VERSIONING)\.md$",
                                         "name": r"AGENT-HOOKS-0|responsibleai/agent-hooks"},
    "C10 Agent Control Standard": {"source": "search", "repo": "GenAI-Security-Project/agent-control-standard",
                                   "spec": r"^docs/spec/(?:[^/]+|instrument/[^/]+|protect/[^/]+|inspect/[^/]+)\.md$",
                                   "gov": r"^(?:GOVERNANCE|SPEC_REVIEW_PRINCIPLES)\.md$",
                                   "name": r"\bAgent Control Standard\b|agent-control-standard|"
                                           r"\bAgent Observability Standard\b"},
    "C11 AgentHook": {"source": "search", "repo": "agentic-thinking/agenthook", "spec": r"^SPEC\.md$",
                      "gov": r"^(?:GOVERNANCE|CHARTER|MAINTAINERS)\.md$", "name": r"\bAgentHook\b"},
    "C12 Open Agent Specification": {"source": "search", "repo": "oracle/agent-spec",
                                     "spec": r"^docs/pyagentspec/source/agentspec/language_spec_26_3_1\.rst$",
                                     "gov": r"^CONTRIBUTING\.md$", "name": r"\bOpen Agent Spec\w*|\bAgent Spec\b"},
    "C13 Standard Agent Specification": {"source": "search", "repo": "standardagents/spec",
                                         "spec": r"^content/0\.2\.0/specification/.+\.md$", "gov": r"^README\.md$",
                                         "name": r"\bStandard Agent Spec\w*|standardagentspec"},
    "C14 agent-perms": {"source": "search", "repo": "Mearman/agent-permissions",
                        "spec": r"^docs/rules\.md$|^README\.md$|^agent-permissions\.schema\.json$",
                        "gov": r"^CONTRIBUTING\.md$", "name": r"\bagent-perms\b|agent-permissions|\.agents/permissions\.json"},
    "C15 Portable Memory": {"source": "search", "repo": "MacPaw/portable-memory",
                            "spec": r"^Spec/portable-memory-spec\.md$", "gov": r"^(?:GOVERNANCE|MAINTAINERS)\.md$",
                            "name": r"\bPortable Memory\b"},
    "C16 policy-mcp": {"source": "search", "repo": "microsoft/policy-mcp", "spec": r"^README\.md$|^schema/v1\.json$",
                       "gov": r"^CONTRIBUTING\.md$", "name": r"\bpolicy-mcp\b"},
    "C17 Agent Identity Protocol": {"source": "search", "repo": "openagentidentityprotocol/agentidentityprotocol",
                                    "spec": r"^docs/specs/aip-v1alpha3\.mdx$|^docs/layer-2-enforcement/policy-reference\.mdx$",
                                    "gov": r"^CONTRIBUTING\.md$", "name": r"\bAgent Identity Protocol\b|agentidentityprotocol"},
}
MAX_FILES = 120


def gh(path: str) -> dict:
    """A read-only GitHub API call: through `gh api` when it is installed (authenticated, so not capped at 60 an hour),
    otherwise the public API."""
    if shutil.which("gh"):
        out = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, text=True, timeout=60)
        if out.returncode == 0:
            return json.loads(out.stdout)
    r = get("https://api.github.com/" + path)
    if r.status != 200:
        raise RuntimeError(f"GitHub API {path}: {r.status}")
    return json.loads(r.body)


def read_candidate(spec: dict, keep: Path | None, key: str) -> dict:
    meta = gh(f"repos/{spec['repo']}")
    tree = gh(f"repos/{spec['repo']}/git/trees/{meta['default_branch']}?recursive=1")
    commit = gh(f"repos/{spec['repo']}/commits/{meta['default_branch']}")["sha"]
    paths = [t["path"] for t in tree["tree"] if t["type"] == "blob"]
    files, texts = {}, {"spec": [], "gov": []}
    for part in ("spec", "gov"):
        for p in [p for p in paths if re.search(spec[part], p)][:MAX_FILES]:
            r = get(f"https://raw.githubusercontent.com/{spec['repo']}/{commit}/{p}")
            body = r.body.decode("utf-8", errors="replace")
            files[p] = {"part": part, "status": r.status, "sha256": hashlib.sha256(r.body).hexdigest(), "chars": len(body)}
            texts[part].append(f"\n\n===== {p} =====\n\n{body}")
    spec_text, gov_text = "".join(texts["spec"]), "".join(texts["gov"])
    if keep:
        (keep / f"{key}.txt").write_text(spec_text, encoding="utf-8")
        (keep / f"{key}.gov.txt").write_text(gov_text, encoding="utf-8")
    items = {}
    for item, pattern in ITEMS.items():
        n, snips = snippets(pattern, spec_text)
        items[item] = {"count": n, "snippets": snips}
    return {"source": spec["source"], "repo": spec["repo"], "commit": commit, "read_at": now(),
            "owner": meta["owner"]["login"], "owner_type": meta["owner"]["type"],
            "license": (meta.get("license") or {}).get("spdx_id"), "created": meta["created_at"],
            "pushed": meta["pushed_at"], "stars": meta["stargazers_count"], "archived": meta["archived"],
            "files_in_repository": len(paths), "files": files, "spec_chars": len(spec_text),
            "gov_chars": len(gov_text), "items": items}


def named_by(pattern: str, agents_text: Path) -> dict[str, int]:
    """For each agent whose documentation text (as kept by M8) names the candidate, the number of mentions."""
    out = {}
    for agent in AGENTS:
        f = agents_text / (agent.split()[0] + ".txt")
        if f.exists():
            n = len(re.findall(pattern, f.read_text(encoding="utf-8", errors="replace")))
            if n:
                out[agent] = n
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--agents-text", type=Path, help="M8's kept documentation text, one V<n>.txt per agent")
    ap.add_argument("--keep-text", type=Path, help="also write each candidate's text here (never commit it)")
    ap.add_argument("--only", nargs="+", metavar="CANDIDATE", help="read only these candidates (keys of CANDIDATES)")
    ap.add_argument("--update", action="store_true", help="with --only: re-read them into the existing --out file")
    ap.add_argument("--why", default="", help="with --update: the reason, recorded in the file")
    args = ap.parse_args()
    if args.keep_text:
        args.keep_text.mkdir(parents=True, exist_ok=True)
    if args.update:
        if not args.only:
            ap.error("--update needs --only")
        out = json.load(open(args.out, encoding="utf-8"))
        out.setdefault("rereads", []).append({"at": now(), "candidates": args.only, "why": args.why})
    else:
        out = {"started": now(), "items": ITEMS, "candidates": {}}
    for key, spec in CANDIDATES.items():
        if args.only and key not in args.only:
            continue
        rec = read_candidate(spec, args.keep_text, key.split()[0])
        rec["name_pattern"] = spec["name"]
        if args.agents_text:
            rec["named_by_agents"] = named_by(spec["name"], args.agents_text)
        out["candidates"][key] = rec
        print(f"{key:36} {rec['owner_type'][:3]} {rec['license'] or '-':12} files {len(rec['files']):3} "
              f"spec {rec['spec_chars']:8} named by {len(rec.get('named_by_agents', {})):2}", file=sys.stderr, flush=True)
    if not args.update:  # a re-read leaves the run's times; each candidate carries its own read_at
        out["finished"] = now()
    write_json(out, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
