"""Part 5: a session like real work. 40 requests one after another in a project of 24 modules, each needing a look, a change and a run of its test.
    session.py A|G|AC|GC MODEL GAL OUT.json [MANY]      with C, the test of a file runs by itself after a change: as a hook of Claude Code in A, as an item of GAL in G"""
import json, os, pathlib, random, shutil, subprocess, sys, tempfile, time
import long, run
from requests import session

MORE = [("discounted{N}s", "takes rows and a percentage, and returns new rows whose `amount` is reduced by it and rounded to whole cents. The rows that it gets stay as they are", "assert.deepEqual(it.discounted{N}s([{{ name: 'a', amount: 105, count: 1 }}], 10), [{{ name: 'a', amount: 95, count: 1 }}])\n  const r = [{{ amount: 100 }}]; it.discounted{N}s(r, 50); assert.equal(r[0].amount, 100)"),
        ("biggest{N}", "takes rows, and returns the name of the row with the largest `total{N}` of its own (amount times count), the first one if there are several, and `undefined` without rows", "assert.equal(it.biggest{N}([{{ name: 'a', amount: 3, count: 1 }}, {{ name: 'b', amount: 1, count: 9 }}, {{ name: 'c', amount: 9, count: 1 }}]), 'b')\n  assert.equal(it.biggest{N}([]), undefined)")]


# Runs the tests that belong to the file that was written, and says in one line whether they pass. The same program for both ways.
CHECK = """#!/usr/bin/env python3
import json, os, re, subprocess, sys
d = json.load(sys.stdin); path = (d.get("tool_input") or {}).get("file_path") or next((e.get("target") for e in reversed(d.get("history") or []) if e.get("effect") == "write"), "") or ""
name = re.sub(r"(-\\d+)?(\\.test)?\\.js$", "", os.path.basename(path)); tests = sorted(f"test/{f}" for f in (os.listdir("test") if name else []) if re.fullmatch(re.escape(name) + r"(-\\d+)?\\.test\\.js", f))
if not tests: sys.exit()
p = subprocess.run(["node", "--test", *tests], capture_output=True, text=True, timeout=9); out = "\\n".join(l for l in p.stdout.splitlines() if re.search(r"not ok|Error|expected|actual|^\\s*[+-] ", l))[:1500]
text = f"{' and '.join(tests)}: " + ("all pass. Nothing more to run." if p.returncode == 0 else "fails.\\n" + out)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}) if "tool_input" in d else text)
"""


def requests(many, nouns, wrong):
    """(text, module, the source of a test that must pass afterwards)"""
    rows = [(f"The test of `{n}` fails: `node --test test/{n}.test.js`. Find out why, and repair `src/{n}.js`. Don't change the test.", n, long.test(n)) for n in nouns]
    for i in range(max(0, many - len(rows))):
        n = nouns[(i * 7) % len(nouns)]; name, what, check = MORE[i % 2]; N = n.capitalize(); name = name.format(N=N)
        rows.append((f"Add a function `{name}` to `src/{n}.js`. It {what.format(N=N)}. Write a test for it in `test/{n}-{i % 2}.test.js`, in the way of the test that is there, and run it.", n,
                     f'import test from "node:test"\nimport assert from "node:assert/strict"\nimport * as it from "../src/{n}.js"\ntest("{name}", () => {{\n  {check.format(N=N)}\n}})\n'))
    order = list(range(len(rows))); random.Random(5).shuffle(order); return [rows[i] for i in order][:many]


def main(way, model, gal, out, many="40"):
    nouns = long.NOUNS; top = pathlib.Path(tempfile.mkdtemp(prefix="gal-session-")); root = top / "shop"
    for d in ("src", "test", ".agents"): (root / d).mkdir(parents=True)
    rnd = random.Random(31); wrong = {n: rnd.randrange(len(long.FAULTS)) for n in nouns}
    for i, n in enumerate(nouns): (root / f"src/{n}.js").write_text(long.source(i, n, wrong[n])); (root / f"test/{n}.test.js").write_text(long.test(n))
    (root / "package.json").write_text('{ "name": "shop", "type": "module" }\n'); (root / ".agents").rmdir(); subprocess.run(["git", "init", "-q", root])
    if "C" in way:
        check = root / (".agents/programs/check" if way == "GC" else ".claude/check"); check.parent.mkdir(parents=True); check.write_text(CHECK); check.chmod(0o755)
        if way == "AC": (root / ".claude/settings.json").write_text(json.dumps({"hooks": {"PostToolUse": [{"matcher": "Write|Edit", "hooks": [{"type": "command", "command": '"$CLAUDE_PROJECT_DIR"/.claude/check'}]}]}}))
        else:
            (root / ".agents/rules.gal").write_text('[[guidance]]\njust = { effect = "write", target = "*.js" }\nsay = { program = "check" }\n\n[end]\n')
            subprocess.run([gal, "apply", "--for", "claude"], cwd=root, check=True, capture_output=True, env={**os.environ, "XDG_STATE_HOME": str(top / "state")})
    rows = requests(int(many), nouns, wrong); start = time.time()
    if way[0] == "A": each = session(root, [r[0] for r in rows], model, gal)
    else:
        (top / "bin").mkdir(); shutil.copy(gal, top / "bin/gal"); said = top / "said"; (top / "bin/claude").write_text(f'#!/bin/sh\n"{shutil.which("claude")}" "$@" | tee -a "{said}"\n'); (top / "bin/claude").chmod(0o755)
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env.update(PATH=f"{top}/bin:{env['PATH']}", XDG_STATE_HOME=str(top / "state")); each = []
        for text, _, _ in rows:
            p = subprocess.run([str(top / "bin/gal"), "ask", "--model", model, text, "--", "--setting-sources", "project", "--no-session-persistence", "--allowedTools", *run.ALLOWED], cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            one = dict(questions=0, largest=0, dollars=0, fresh=0, stored=0, wrote=0, stretches=0, ended=p.returncode); one["from the cache"] = 0; seen = set()
            for line in said.read_text().splitlines():
                try: d = json.loads(line)
                except ValueError: continue
                if d.get("type") == "assistant" and d["message"]["id"] not in seen:
                    seen.add(d["message"]["id"]); u = d["message"]["usage"]; one["questions"] += 1; one["largest"] = max(one["largest"], u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0))
                if d.get("type") == "rate_limit_event": run.room = d["rate_limit_info"].get("utilization")
                if d.get("type") == "result":
                    one["stretches"] += 1; one["dollars"] += d["total_cost_usd"]
                    for u in d["modelUsage"].values():
                        for name, key in (("fresh", "inputTokens"), ("stored", "cacheCreationInputTokens"), ("from the cache", "cacheReadInputTokens"), ("wrote", "outputTokens")): one[name] += u[key]
            said.write_text(""); each.append(one)
    right = 0
    for i, (_, n, check) in enumerate(rows):
        (root / f"test/judge-{i}.test.js").write_text(check); right += subprocess.run(["node", "--test", f"test/judge-{i}.test.js"], cwd=root, capture_output=True).returncode == 0
    total = {k: sum(e.get(k, 0) for e in each) for k in ("questions", "fresh", "stored", "from the cache", "wrote", "stretches")}
    row = {"way": way, "model": model, "many": len(rows), "right": right, **total, "read": total["fresh"] + total["stored"] + total["from the cache"], "dollars": round(sum(e["dollars"] for e in each), 5), "largest": max(e["largest"] for e in each),
           "seconds": round(time.time() - start), "room": getattr(run, "room", None), "read by each": [e["fresh"] + e["stored"] + e["from the cache"] for e in each]}
    pathlib.Path(out).write_text(json.dumps(row) + "\n"); print(json.dumps(row), root, flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
