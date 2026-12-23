"""Takes the field names out of the ten published schemas in data/sources.json, and writes data/names.json: python3 -I study/fields.py FOLDER

It downloads each file at the commit that we used, compares its checksum, and only reads it. The other scripts use the same folder.
"""
import ast
import collections
import hashlib
import json
import pathlib
import re
import sys
import urllib.request

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
R = pathlib.Path(sys.argv[1])
R.mkdir(parents=True, exist_ok=True)
for s in json.loads((DATA / "sources.json").read_text()):
    file = R / s["file"]
    if not file.exists():
        file.write_bytes(urllib.request.urlopen(f"https://raw.githubusercontent.com/{s['repository']}/{s['commit']}/{s['path']}", timeout=60).read())
    text = file.read_bytes()
    assert hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest() == s["blob"], f"{file} isn't the file that we used"
rows = []
def add(system, owner, name, about=""): rows.append((system, owner, name, re.sub(r"\s+", " ", about or "")[:90]))
def schema(system, file, keep=lambda t: True):
    d = json.loads((R / file).read_text()); defs = d.get("$defs") or d.get("definitions") or {}
    def walk(owner, s):
        if not isinstance(s, dict): return
        for n, p in (s.get("properties") or {}).items():
            add(system, owner, n, p.get("description", "") if isinstance(p, dict) else "")
            if isinstance(p, dict) and "properties" in p: walk(owner + "." + n, p)
        for k in ("allOf", "anyOf", "oneOf"):
            for x in s.get(k, []): walk(owner, x)
    for t, s in defs.items():
        if keep(t): walk(t, s)
    walk("(top)", d)
schema("ATIF 2.0", "atif2.json"); schema("ATIF 2.0", "atif2-common.json")
schema("ACP 2", "acp.json", lambda t: re.search(r"Session|ToolCall|Plan|Prompt|Usage|Permission|Content|Agent", t) and not re.search(r"Error|Capabilit", t))
schema("MCP", "mcp.json", lambda t: re.search(r"^(Tool|CallTool|Resource|Prompt|Sampling|Task|Elicit|Implementation|Annot|Progress|Root)", t) and "Capab" not in t)
t = (R / "a2a.proto").read_text(); owner = ""
for line in t.splitlines():
    if m := re.match(r"\s*message (\w+)", line): owner = m[1]
    elif (m := re.match(r"\s+(?:repeated |optional )?(?:map<[^>]+>|[\w.]+) (\w+) = \d+", line)) and not re.search(r"Security|OAuth|Push|Request$|List|Flow", owner): add("A2A", owner, m[1])
for m in re.finditer(r"- (?:id|key): (gen_ai\.[\w.]+)\n(?:(?!- (?:id|key)).*\n)*?\s+brief: *>?-?\s*\n?\s*(.*)", (R / "otel-genai.yaml").read_text()): add("OpenTelemetry", "gen_ai", m[1][7:], m[2])
def py(system, file, keep):
    for c in ast.walk(ast.parse((R / file).read_text())):
        if isinstance(c, ast.ClassDef) and re.search(keep, c.name):
            for n, x in enumerate(c.body):
                if isinstance(x, ast.AnnAssign) and isinstance(x.target, ast.Name) and not x.target.id.startswith("__"):
                    after = c.body[n + 1] if n + 1 < len(c.body) else None
                    d = after.value.value if isinstance(after, ast.Expr) and isinstance(after.value, ast.Constant) else ""
                    if not d and x.value is not None:
                        d = next((k.value.value for k in getattr(x.value, "keywords", []) if k.arg == "description" and isinstance(k.value, ast.Constant)), "")
                    add(system, c.name, x.target.id, str(d))
for f, k in (("agent", r"^Agent$|AgentBase|AgentToolStreamEvent|MCPConfig"), ("run_state", r"^RunState$"), ("model_settings", r"^ModelSettings$"), ("run_config", r"^RunConfig$"), ("items", r"Item|Response"), ("usage", r"Usage")): py("OpenAI Agents SDK", f"oai-{f}.py", k)
for f, k in (("event", r"^Event$"), ("event_actions", r"."), ("session", r"."), ("llm_agent", r"^LlmAgent$"), ("run_config", r"^RunConfig$"), ("base_agent", r"^BaseAgent$")): py("Google ADK", f"adk-{f}.py", k)
for f, k in (("checkpoint", r"Checkpoint|Metadata"), ("types", r"PregelTask|StateSnapshot|Interrupt|Command|Send|RetryPolicy|CachePolicy")): py("LangGraph", f"lg-{f}.py", k)
for f, k in (("agent_file", r"Schema$"), ("agent", r"^AgentState$"), ("block", r"^BaseBlock$|^Block$"), ("message", r"^Message$")):
    py("Letta .af", f"letta-{f}.py", k)
owner = ""
for line in (R / "codex-protocol.rs").read_text().splitlines():
    if m := re.match(r"\s*pub struct (\w+)", line): owner = m[1]
    elif line.startswith("}"): owner = ""
    elif owner and (m := re.match(r"\s+pub (?:r#)?(\w+): (.+),", line)): add("Codex", owner, m[1], m[2])
names = collections.defaultdict(set)
for system, _, name, _ in rows:
    names[name].add(system)
(DATA / "names.json").write_text(json.dumps({"fields": collections.Counter(r[0] for r in rows), "names": {n: sorted(s) for n, s in sorted(names.items())}}, indent=0) + "\n")
print(f"{len(rows):,} fields with {len(names):,} names in {len({r[0] for r in rows})} systems")
