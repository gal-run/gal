#!/usr/bin/env python3
"""Reads public project lists and agent files for measurements A, D and E of study 014. GET requests only.

    python3 collect.py gitlab|orgs|owners|issues OUT_DIR SAMPLE_DIR     # GitHub needs its command line, signed in; SAMPLE_DIR holds study 008's raw samples

What it writes to OUT_DIR holds projects' texts and is never published; `count.py` turns it into counts."""
import base64, collections, concurrent.futures as cf, json, pathlib, random, re, subprocess, sys, time, urllib.parse, urllib.request

SINCE, SEED = "2026-12-01", 20261223
FILES = ("AGENTS.md", "CLAUDE.md")
AGENT_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".claude", ".cursor", ".cursorrules", ".windsurfrules", ".clinerules", ".codex", ".gemini"}


def gh(path, *fields, tries=4):
    for n in range(tries):
        r = subprocess.run(["gh", "api", "-X", "GET", path, *[x for f in fields for x in ("-f", f)]], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if "Not Found" in r.stderr or "empty" in r.stderr or "HTTP 409" in r.stderr or "HTTP 451" in r.stderr:
            return None
        time.sleep(8 * (n + 1))
    raise SystemExit(f"no answer for {path}: {r.stderr[:200]}")


def web(url, tries=4):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-reader"}), timeout=30) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            time.sleep(int(e.headers.get("Retry-After") or 0) + 15 * (n + 1))      # GitLab says when to come back
        except OSError:
            time.sleep(5 * (n + 1))
    return None


def gitlab(_):
    found, page = [], 1
    while len(found) < 300 and page <= 30:
        got = web(f"https://gitlab.com/api/v4/projects?order_by=star_count&sort=desc&visibility=public&archived=false&per_page=100&page={page}") or []
        found += [p for p in got if p["last_activity_at"] >= SINCE and not p.get("forked_from_project")]
        page += 1

    def root(p):
        tree = web(f"https://gitlab.com/api/v4/projects/{p['id']}/repository/tree?per_page=100")
        names = [e["name"] for e in tree or []]
        return {"name": p["path_with_namespace"], "stars": p["star_count"], "read": tree is not None, "agent_files": sorted(AGENT_FILES & set(names))}
    with cf.ThreadPoolExecutor(2) as ex:
        return list(ex.map(root, found[:300]))


def owners(folder):
    """Of study 008's projects with an instruction file and a CODEOWNERS file: does a line name an agent file?"""
    has = [(p, w) for p in samples(folder) if set(p["texts"]) - {".claude/settings.json"} for w in [next((w for w, k in (("CODEOWNERS", "root"), (".github/CODEOWNERS", "github")) if "CODEOWNERS" in p[k]), None)] if w]

    def named(x):
        p, where = x
        got = gh(f"repos/{p['name']}/contents/{where}")
        text = base64.b64decode((got or {}).get("content") or "").decode(errors="replace")
        rules = [s.split("#")[0].split() for s in text.split("\n") if s.strip() and not s.strip().startswith("#")]
        agent = [r for r in rules if r and len(r) > 1 and re.search(r"AGENTS\.md|CLAUDE\.md|GEMINI\.md|copilot-instructions|(?:^|/)\.(?:claude|cursor|codex|gemini|agents)\b", r[0], re.I)]
        everything = any(r and r[0] == "*" and len(r) > 1 for r in rules)
        return bool(got), bool(agent), everything
    with cf.ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(named, has) if r[0]]
    return {"counts": {"with_an_owners_file": len(rows), "name_an_agent_file": sum(r[1] for r in rows), "one_owner_for_everything": sum(r[2] and not r[1] for r in rows)}}


def samples(folder):
    """Study 008's projects, each with the name of its sample."""
    for n in ("popular", "ordinary"):
        d = json.load(open(folder / f"{n}.json"))
        yield from ({**p, "sample": n} for p in (d if isinstance(d, list) else d.get("projects", d.values())))


def orgs(folder):
    owners = sorted({p["name"].split("/")[0] for p in samples(folder) if set(p["texts"]) - {".claude/settings.json"}})
    random.Random(SEED).shuffle(owners)
    out = []

    def org(name):
        if (gh(f"users/{name}") or {}).get("type") != "Organization":
            return None
        repos = [r for r in gh(f"orgs/{name}/repos", "type=public", "sort=pushed", "per_page=60") or []
                 if not r["fork"] and not r["archived"] and r["pushed_at"] >= SINCE][:30]
        rows = []
        for r in repos:
            tree = gh(f"repos/{name}/{r['name']}/git/trees/{urllib.parse.quote(r['default_branch'], safe='')}") or {}
            rows.append({"name": r["name"], "files": {e["path"]: e["sha"] for e in tree.get("tree", []) if e["path"] in FILES and e["mode"] != "120000"},
                         "other": sorted(AGENT_FILES & {e["path"] for e in tree.get("tree", [])})})
        texts = {}
        for sha, repo in {s: r["name"] for r in rows for s in r["files"].values()}.items():
            blob = gh(f"repos/{name}/{repo}/git/blobs/{sha}")
            texts[sha] = base64.b64decode(blob["content"]).decode(errors="replace") if blob else ""
        return {"org": name, "projects": rows, "texts": texts}
    with cf.ThreadPoolExecutor(12) as ex:
        for i in range(0, len(owners), 24):
            out += [o for o in ex.map(org, owners[i:i + 24]) if o]
            if len(out) >= 60:
                break
    return out[:60]


# P001's sample: the public trackers of the agents in study 001 that have one
TRACKERS = ["anthropics/claude-code", "openai/codex", "microsoft/vscode", "google-gemini/gemini-cli", "cline/cline", "zed-industries/zed", "block/goose", "anomalyco/opencode",
            "Kilo-Org/kilocode", "QwenLM/qwen-code", "OpenHands/OpenHands", "MoonshotAI/kimi-cli", "badlogic/pi-mono", "NousResearch/hermes-agent", "github/copilot-cli", "mistralai/mistral-vibe"]
TERMS = ["CLAUDE.md", "AGENTS.md", "GEMINI.md", '"instructions file"', '"rules file"', "settings", "permissions", "hooks", '"MCP config"']


def issues(_):
    out = {}
    for repo in TRACKERS:
        meta = gh(f"repos/{repo}")
        if not meta or not meta["has_issues"]:
            out[repo] = {"skipped": "no public tracker"}
            continue
        pool = {}
        for i in range(0, len(TERMS), 5):                       # a search may hold five OR's
            q = f"repo:{meta['full_name']} is:issue created:2025-12-01..2026-11-30 " + " OR ".join(TERMS[i:i + 5])
            for page in (1, 2, 3):
                got = gh("search/issues", f"q={q}", "per_page=100", f"page={page}", "sort=created", "order=" + ("asc" if page == 2 else "desc")) or {"items": [], "total_count": 0}
                pool.update({x["number"]: x for x in got["items"]})
                time.sleep(2.2)
                if got["total_count"] <= 100 * page:
                    break
        numbers = sorted(pool)
        pick = sorted(random.Random(f"{SEED}{repo}").sample(numbers, min(20, len(numbers))))
        out[repo] = {"pool": len(numbers), "picked": [{"n": n, "title": pool[n]["title"], "body": (pool[n]["body"] or "")[:1500], "votes": pool[n]["reactions"]["total_count"]} for n in pick]}
        print(repo, len(numbers), flush=True)
    return out


if __name__ == "__main__":
    what, out, folder = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    got = {"gitlab": gitlab, "orgs": orgs, "issues": issues, "owners": owners}[what](folder)
    (out / f"{what}.json").write_text(json.dumps(got))
    print(what, len(got))
