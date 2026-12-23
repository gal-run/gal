"""How long does a step take in a long session (U1), and how long does it take to read everything again (E3)?

    python3 study/speed.py PATH_TO_GAL PATH_TO_READERS

It starts the real `gal follow`, as an agent does, and the program in study/readers, which reads the same steps from each form. It writes data/speed.json.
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

from cases import Atif, block

RULES = """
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
SIZES, TIMES = [0, 100, 1_000, 10_000, 100_000], 40


def event(n):
    effect, target = [("read", f"src/part{n % 97}/file{n}.py"), ("run", f"python3 -m tests.case{n}"), ("write", f"src/part{n % 97}/file{n}.py")][n % 3]
    return {"by": "model", "effect": effect, "target": target, "allowed": True}


def ms(times):
    return round(statistics.median(times) * 1000, 3)


def main():
    gal, readers = map(os.path.abspath, sys.argv[1:3])
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        root, state = pathlib.Path(folder, "shop"), pathlib.Path(folder, "state")
        (root / ".agents").mkdir(parents=True)
        (root / ".agents/rules.gal").write_text(RULES)
        lists = state / "gal/history"
        lists.mkdir(parents=True)
        env = {"PATH": os.environ["PATH"], "HOME": folder, "XDG_STATE_HOME": str(state)}

        def step(session="one", tool="Read", **given):
            call = {"hook_event_name": "PreToolUse", "session_id": session, "cwd": str(root), "tool_name": tool, "tool_input": given or {"file_path": "src/a.py"}}
            start = time.perf_counter()
            out = subprocess.run([gal, "follow", "claude"], input=json.dumps(call), capture_output=True, text=True, env=env)
            took = time.perf_counter() - start
            assert out.returncode == 0, out
            return took, json.loads(out.stdout)["hookSpecificOutput"].get("permissionDecision")

        for size in SIZES:
            events = [event(n) for n in range(size)]
            text = "".join(map(block, events))
            log, kept = lists / "one.gal", lists / "one.state"
            log.write_text(text)
            kept.unlink(missing_ok=True)
            step()
            usual, again = [], []
            for n in range(TIMES):
                with open(log, "a") as f:
                    f.write(block(event(size + n)))
                usual.append(step())
            for _ in range(TIMES):
                kept.unlink()
                again.append(step())
            assert all(word is None for _, word in usual + again)
            # It has to have read the list, or the time says nothing: what stands in its middle decides.
            middle = events[: size // 2] + [{"by": "model", "effect": "read", "target": "customers/a.csv", "allowed": True}] + events[size // 2:]
            (lists / f"all{size}.gal").write_text("".join(map(block, middle)))
            assert step(f"all{size}", "WebFetch", url="https://example.org/")[1] == "deny"
            row = {"steps": size, "step_ms": ms([t for t, _ in usual]), "all_again_ms": ms([t for t, _ in again])}
            other = Atif.__new__(Atif)
            other.session = "one"
            forms = {"gal": text, "lines": "".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events), "atif": other.start() + "".join(map(other.line, events))}
            for name, form in forms.items():
                (root / name).write_text(form)
                row[f"{name}_bytes"] = len(form.encode())
            row |= json.loads(subprocess.run([readers, *(root / name for name in forms)], capture_output=True, text=True, check=True).stdout)
            rows.append(row)
            print(row, flush=True)
        times = []
        for _ in range(TIMES):
            start = time.perf_counter()
            subprocess.run(["true"], input="", capture_output=True, text=True, env=env, check=True)
            times.append(time.perf_counter() - start)
    data = {"computer": f"{platform.system()} {platform.machine()}, {os.cpu_count()} cores", "runs_each": TIMES, "only_starting_a_program_ms": ms(times), "rows": rows}
    (pathlib.Path(__file__).resolve().parent.parent / "data/speed.json").write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
