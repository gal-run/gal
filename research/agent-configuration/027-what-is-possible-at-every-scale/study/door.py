#!/usr/bin/env python3
"""What a format close to the machine could save, and where the time goes when a rule is carried out: python3 study/door.py data/door.json     Medians. Needs cc."""
import json, marshal, os, pathlib, statistics, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; HOOK = HERE.parents[1] / "026-where-does-configuration-end/study/hook.py"; sys.path.insert(0, str(HERE.parents[1] / "025-which-file-holds-the-form/study"))
import others  # adds the format
from files import CONFIGURATIONS, WRITE
from folder import items
from form import decide

def median(work, times):
    t = []
    for _ in range(times): a = time.perf_counter(); work(); t.append(time.perf_counter() - a)
    return round(statistics.median(t) * 1e6, 2)

with tempfile.TemporaryDirectory(prefix="gal-door-") as d:
    d = pathlib.Path(d); write = WRITE["Guidance and controls, by reader"]; r = {"reading, microseconds": {}, "one action, microseconds": {}}
    for name, some, times in [(n, c, 1000) for n, c in CONFIGURATIONS.items()] + [("a thousand items", CONFIGURATIONS["permissions"] * 200, 50)]:
        text, binary = d / "items.toml", d / "items.bin"; text.write_text(write(some)); read = items(text); binary.write_bytes(marshal.dumps(read)); assert marshal.loads(binary.read_bytes()) == read
        r["reading, microseconds"][name] = {"text": median(lambda: items(text), times), "binary": median(lambda: marshal.loads(binary.read_bytes()), times)}
    text.write_text(write(CONFIGURATIONS["permissions"])); ranked = [(0, i) for i in items(text)]; event = {"by": "model", "do": "read", "target": "src/main.c", "text": ""}
    subprocess.run(["cc", "-O2", "-static", "-o", d / "door", HERE / "door.c"], check=True); (d / "log").mkdir(); (d / "programs").mkdir(); (d / "src").mkdir(); (d / "src/main.c").write_text("")
    call = json.dumps({"session_id": "one", "cwd": str(d), "hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": str(d / "src/main.c")}}); env = {**os.environ, "CLAUDE_PROJECT_DIR": str(d)}
    hook = lambda: subprocess.run(["python3", str(HOOK), str(text), str(d / "programs"), str(d / "log")], input=call, capture_output=True, text=True, env=env); done = hook(); assert done.returncode == 0 and '"allow"' in done.stdout, done
    start = lambda: subprocess.run([d / "door", "model", "read", "src/main.c"]); assert start().returncode == 0 == subprocess.run([d / "door", "model", "read", "src/x"]).returncode and subprocess.run([d / "door", "model", "read", "secrets/key"]).returncode == 2
    o = r["one action, microseconds"]; o["a new Python process, as the hook"] = median(hook, 200); o["a new compiled process"] = median(start, 1000); o["a function in Python"] = median(lambda: decide(ranked, {}, [], event, False), 5000)
    o["a function in machine code"] = round(json.loads((HERE.parent / "data/machine.json").read_text())["five rules"]["nanoseconds"] / 1000, 4)
pathlib.Path(sys.argv[1]).write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r, indent=1))
