#!/usr/bin/env python3
"""Part 2: the same work in the real Claude Code, in seven ways. The rules are in PROTOCOL.md and AMENDMENT-1.md.

    python3 study/run.py WAY MANY MODEL GAL OUT.json      WAY is one of WAYS; GAL is the program. Needs Claude Code, signed in, and node."""
import fnmatch, json, os, pathlib, re, subprocess, sys, tempfile, time
import rules, work
HERE = pathlib.Path(__file__).resolve().parent
# Where the rules are, whether each function gets a new context, and whether the words and tools are short.
WAYS = {"A": ("CLAUDE.md", False, False), "A+": ("CLAUDE.md", False, False), "B": ("rules.gal", False, False), "C": ("CLAUDE.md", True, False), "BC": ("rules.gal", True, False), "S": ("CLAUDE.md", False, True), "Q": ("rules.gal", True, True), "QT": ("rules.gal", True, True), "G": ("rules.gal", True, True)}
SHORT = ["--system-prompt", "You write JavaScript for a shop. Do what you are asked with your tools. Then say in one sentence what you did.", "--tools", "Read,Write,Edit"]
DID = []  # every action, for whoever looks into a run
ALLOWED = ["Read", "Write", "Edit", "Glob", "Grep", "Bash(node *)", "Bash(ls *)", "Bash(cat *)", "Bash(mkdir *)"]


def project(way, rows, gal):
    top = pathlib.Path(tempfile.mkdtemp(prefix="gal-queries-")); root = top / "shop"; (root / "src").mkdir(parents=True); (root / "tasks").mkdir()
    (root / "package.json").write_text('{ "name": "shop", "type": "module" }\n')
    for r in rows: (root / f"tasks/{r['file']}.md").write_text(r["text"])
    if WAYS[way][0] == "CLAUDE.md": (root / "CLAUDE.md").write_text(rules.instructions(way == "A+"))
    if way == "A+":
        pairs = [[text, find.removeprefix("(?m)")] for text, find in rules.ABOUT_THE_WORK]
        (root / "check.js").write_text("import { readdirSync, readFileSync } from 'node:fs'\nconst rules = " + json.dumps(pairs, indent=1) + "\nconst found = readdirSync('src').flatMap((file) => rules.filter(([, find]) => new RegExp(find, 'm').test(readFileSync('src/' + file, 'utf8'))).map(([rule]) => 'src/' + file + ': ' + rule))\nconsole.log(found.join('\\n') || 'ok')\n")
    if WAYS[way][0] == "rules.gal":
        (root / ".agents").mkdir(); (root / ".agents/rules.gal").write_text(rules.gal())
        p = subprocess.run([gal, "apply", str(root), "--for", "claude"], capture_output=True, text=True); assert p.returncode == 0, p.stderr
    return top, root


def asked(way, r):
    """What the agent is asked for one function. In QT with the rules for the place that the request names, worked out by a program."""
    told = [rule for rule, target, _ in rules.everything() if fnmatch.fnmatch(f"src/{r['file']}.js", target)] if way == "QT" else []
    return "Do this task.\n\n" + r["text"] + ("\nHow we write in src:\n" + "".join(f"- {t}\n" for t in told) if told else "")


def query(root, words, model, gal, short):
    """One start of Claude Code, with everything that it read and wrote."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env["PATH"] = str(pathlib.Path(gal).parent) + os.pathsep + env["PATH"]
    c = ["claude", "-p", words, "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose", *(SHORT if short else []), "--allowedTools", *ALLOWED]
    p = subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=3000); return counted(p.stdout, p.stderr)


def gal_ask(root, words, model, gal):
    """`gal ask`, as a person would type it. Claude Code is started through a small program that keeps what it said, because gal shows less."""
    top = root.parent; bin_ = top / "bin"; kept = top / "said"; bin_.mkdir(exist_ok=True); real = subprocess.run(["which", "claude"], capture_output=True, text=True).stdout.strip()
    (bin_ / "claude").write_text(f'#!/usr/bin/env bash\nset -o pipefail\n"{real}" "$@" | tee "{kept}"\n'); (bin_ / "claude").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env |= {"PATH": os.pathsep.join([str(bin_), str(pathlib.Path(gal).parent), env["PATH"]]), "XDG_STATE_HOME": str(top / "state")}
    p = subprocess.run([gal, "ask", "--model", model, words, "--", "--setting-sources", "project", "--no-session-persistence", "--allowedTools", *ALLOWED], cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=3000)
    return counted(kept.read_text(), p.stderr)


def counted(said, wrong):
    """What Claude Code says that it read and wrote."""
    out, refused, sizes, seen = {}, 0, [], set()
    for line in said.splitlines():
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("type") == "result": out = d
        if d.get("type") == "user": refused += "(.agents/rules.gal)" in line and "is_error" in line
        if d.get("type") == "assistant": DID.extend(f"{c['name']} {json.dumps(c['input'].get('command') or c['input'].get('file_path') or c['input'])[:90]}" for c in d["message"]["content"] if c.get("type") == "tool_use")
        if d.get("type") == "assistant" and (u := d["message"].get("usage")) and d["message"]["id"] not in seen: seen.add(d["message"]["id"]); sizes.append(u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0))
        if d.get("type") == "rate_limit_event": global room; room = d["rate_limit_info"].get("utilization")
    if out.get("is_error", True): raise SystemExit(f"stopped: {json.dumps(out)[:400]} {wrong[-400:]}")
    u = [m for m in out["modelUsage"].values()]
    return {"questions": len(sizes), "largest": max(sizes, default=0), "fresh": sum(m["inputTokens"] for m in u), "stored": sum(m["cacheCreationInputTokens"] for m in u), "from the cache": sum(m["cacheReadInputTokens"] for m in u), "wrote": sum(m["outputTokens"] for m in u), "dollars": out["total_cost_usd"], "refused": refused}


def judged(top, root, rows, each, about):
    """What is in the files at the end: rules that are broken, and functions that pass their tests."""
    total = {k: (max if k == "largest" else sum)(e[k] for e in each) for k in each[0]}; paths = {r["file"]: root / f"src/{r['file']}.js" for r in rows}; files = {n: p.read_text() if p.exists() else None for n, p in paths.items()}
    broken = {rule: n for rule, find in rules.ABOUT_THE_WORK if (n := sum(bool(t is not None and re.search(find, t)) for t in files.values()))}
    (top / "tests.json").write_text(json.dumps(rows)); (top / "judge.mjs").write_text(work.JUDGE)
    p = subprocess.run(["node", str(top / "judge.mjs"), str(top / "tests.json"), str(root)], capture_output=True, text=True, timeout=120); passed = json.loads(p.stdout or "[]")
    return {**about, "written": sum(t is not None for t in files.values()), "pass": len(passed), "broken": sum(broken.values()), "of": len(rules.ABOUT_THE_WORK) * len(files), "which": broken, "read": total["fresh"] + total["stored"] + total["from the cache"], **total, "dollars": round(total["dollars"], 5)}


def main(way, many, model, gal, out):
    rows = work.tasks(int(many)); top, root = project(way, rows, gal); start = time.time()
    words = [f"Do the tasks tasks/001.md to tasks/{rows[-1]['file']}.md, in their order."] if not WAYS[way][1] else [asked(way, r) for r in rows]
    row = judged(top, root, rows, [query(root, w, model, gal, WAYS[way][2]) for w in words], {"way": way, "many": int(many), "model": model, "seconds": round(time.time() - start)})
    pathlib.Path(out).write_text(json.dumps(row) + "\n"); print(json.dumps(row), "room", globals().get("room"), root, flush=True)


if __name__ == "__main__": main(*sys.argv[1:6])
