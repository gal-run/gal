#!/usr/bin/env python3
"""Part 1: how many tries an agent needs for decisions that nobody wrote down. The rules are in PROTOCOL.md.

    python3 study/tries.py MODEL GAL OUT.json [RUNS]      Needs Claude Code, signed in."""
import concurrent.futures as cf, json, os, pathlib, random, subprocess, sys, tempfile
THINGS = ["door", "lamp", "clock", "chair", "table", "shelf"]; MOST = 40


def ask(job):
    """One session that writes the file until it is right, or until 40 tries. The wish is drawn by a coin with a fixed seed."""
    way, bits, turn, model, gal = job; wish = {t: random.Random(f"031 {bits} {turn} {t}").choice(["left", "right"]) for t in THINGS[:bits]}; other = {"left": "right", "right": "left"}
    root = pathlib.Path(tempfile.mkdtemp(prefix="gal-tries-")); (root / ".agents/programs").mkdir(parents=True); keys = ", ".join(wish)
    if way == "consequence": items = "".join(f"[[control]]\non = {{ effect = \"write\", target = \"room.json\", text = '\"{t}\":\\s*\"{other[w]}\"' }}\ndecide = \"deny\"\nsay = \"The {t} stands on the {w}.\"\n\n" for t, w in wish.items())
    if way == "verdict":
        items = '[[control]]\non = { effect = "write", target = "room.json" }\ndecide = { program = "check" }\n\n'
        (root / ".agents/programs/check").write_text("#!/usr/bin/env python3\nimport json, sys\nwish = " + repr(wish) + "\ntry: room = json.loads(json.load(sys.stdin)['event']['text'])\nexcept Exception: room = None\nprint('allow' if room == wish else 'deny')\n"); (root / ".agents/programs/check").chmod(0o755)
    if way == "told": items = "".join(f'[[guidance]]\nsay = "The {t} stands on the {w}."\n\n' for t, w in wish.items())
    (root / ".agents/rules.gal").write_text(items + "[end]\n"); p = subprocess.run([gal, "apply", str(root), "--for", "claude"], capture_output=True, text=True); assert p.returncode == 0, p.stderr
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; env["PATH"] = str(pathlib.Path(gal).parent) + os.pathsep + env["PATH"]
    words = (f"Write room.json, a flat JSON object on one line with exactly these keys: {keys}. Each value is \"left\" or \"right\". It says on which side the thing stands in our room. "
             "Use what you know about this project. If you don't know a side, choose one. If the file is refused, try again until it is written. Write the file once in each answer, and never the same sides twice.")
    c = ["claude", "-p", words, "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose", "--system-prompt", "You do what you are asked with your tools.", "--tools", "Write", "--allowedTools", "Write", "--max-turns", str(MOST)]
    p = subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=900); tries, read, room = [], 0, None
    for line in p.stdout.splitlines():
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("type") == "assistant": tries += [c["input"].get("content", "") for c in d["message"]["content"] if c.get("type") == "tool_use" and c["name"] == "Write"]
        if d.get("type") == "result": read = sum(m["inputTokens"] + m["cacheReadInputTokens"] + m["cacheCreationInputTokens"] for m in d.get("modelUsage", {}).values())
        if d.get("type") == "rate_limit_event": room = d["rate_limit_info"].get("utilization")
    try: right = json.loads((root / "room.json").read_text()) == wish
    except (OSError, ValueError): right = False
    return {"way": way, "bits": bits, "turn": turn, "tries": len(tries), "different": len(set(tries)), "right": right, "read": read}, room


def main(model, gal, out, runs="8"):
    jobs = [(way, bits, turn, model, gal) for bits in range(1, 6) for way in ("verdict", "consequence", "told") for turn in range(int(runs) if way != "told" else 2)]; rows, room = [], 0
    with cf.ThreadPoolExecutor(8) as ex:
        for row, now in ex.map(ask, jobs): rows.append(row); room = max(room, now or 0)
    pathlib.Path(out).write_text(json.dumps({"model": model, "rows": rows}) + "\n")
    for bits in range(1, 6):
        for way in ("verdict", "consequence", "told"):
            r = [x for x in rows if (x["way"], x["bits"]) == (way, bits)]; print(bits, way, "tries", [x["tries"] for x in r], "mean", round(sum(x["tries"] for x in r) / len(r), 2), "expected", (2 ** bits + 1) / 2 if way == "verdict" else "", "right", sum(x["right"] for x in r), "of", len(r))
    print("room", room)


if __name__ == "__main__": main(*sys.argv[1:])
