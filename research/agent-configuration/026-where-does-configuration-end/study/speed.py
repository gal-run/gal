"""How long does one step of `gal follow` take, in a session with this many events? It starts the real program, as an agent does.

    python3 speed.py PATH_TO_GAL [history/target/release/history]

It measured the program as it was before study 030, which kept JSON lines. For today's program use study/speed.py of study 030.

The second program reads the same history in two forms: JSON lines, and the form of study 024 in TOML. It writes data/speed.json.
"""
import json
import os
import pathlib
import platform
import statistics
import subprocess
import sys
import tempfile
import time

ITEMS = """
[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are slow."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]
after = { effect = "read", target = "customers/*" }
on = { effect = "connect" }
decide = "deny"

[[control]]
just = { effect = "write", target = "*.sql" }
on = { effect = "run" }
decide = "ask"

[[control]]
events = 1000000
decide = "deny"

[end]
"""
SIZES = [0, 100, 1_000, 10_000, 100_000]
TIMES = 40


def event(n):
    kinds = [("read", f"src/part{n % 97}/file{n}.py"), ("run", f"python3 -m tests.case{n}"), ("write", f"src/part{n % 97}/file{n}.py")]
    effect, target = kinds[n % 3]
    return {"by": "model", "effect": effect, "target": target, "allowed": True}


def as_toml(events):
    line = lambda e: "[[event]]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in e.items()) + "\n"
    return "".join(map(line, events))


def ms(times):
    return round(statistics.median(times) * 1000, 3)


def main():
    gal, forms = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        root, state = pathlib.Path(folder, "shop"), pathlib.Path(folder, "state")
        (root / ".agents").mkdir(parents=True)
        (root / ".agents/rules.gal").write_text(ITEMS)
        lists = state / "gal/history"
        lists.mkdir(parents=True)
        env = {"PATH": os.environ["PATH"], "HOME": folder, "XDG_STATE_HOME": str(state)}
        call = lambda path: json.dumps({"hook_event_name": "PreToolUse", "session_id": "one", "cwd": str(root), "tool_name": "Read", "tool_input": {"file_path": path}})
        for size in SIZES:
            events = [event(n) for n in range(size)]
            text = "".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events)
            (lists / "one.jsonl").write_text(text)
            times = []
            for _ in range(TIMES):
                start = time.perf_counter()
                out = subprocess.run([gal, "follow", "claude"], input=call("src/a.py"), capture_output=True, text=True, env=env)
                times.append(time.perf_counter() - start)
                assert out.returncode == 0 and "deny" not in out.stdout, out
            # It has to do its work, or the time says nothing.
            (lists / "one.jsonl").write_text(text)
            out = subprocess.run([gal, "follow", "claude"], input=call("secrets/k"), capture_output=True, text=True, env=env)
            assert '"deny"' in out.stdout, out
            row = {"events": size, "step_ms": ms(times), "json_bytes": len(text)}
            if forms:
                (root / "h.jsonl").write_text(text)
                (root / "h.toml").write_text(as_toml(events))
                row["toml_bytes"] = (root / "h.toml").stat().st_size
                row.update(json.loads(subprocess.run([forms, root / "h.jsonl", root / "h.toml"], capture_output=True, text=True, check=True).stdout))
            rows.append(row)
            print(row, flush=True)
        # A program that does nothing, to know what only starting one costs.
        times = []
        for _ in range(TIMES):
            start = time.perf_counter()
            subprocess.run(["true"], input="", capture_output=True, text=True, env=env, check=True)
            times.append(time.perf_counter() - start)
    data = {"computer": f"{platform.system()} {platform.machine()}, {os.cpu_count()} cores", "runs_each": TIMES, "nothing_ms": ms(times), "rows": rows}
    out = pathlib.Path(__file__).parent.parent / "data/speed.json"
    out.write_text(json.dumps(data, indent=1) + "\n")
    print("only starting a program:", data["nothing_ms"], "ms")


main()
