"""H2 replay: the frozen synthetic set through the compiled register and, optionally, a lexical hook.

Usage: python3 -IB study/replay.py [GUARD_SCRIPT]
Without GUARD_SCRIPT only the compiled register runs. With it, each item is sent to the script as a hook
event on its channel (prompt -> UserPromptSubmit; bash -> PreToolUse Bash; write -> PreToolUse Write)
and a deny or block counts as a stop. The event name is passed as the script's one argument, as a
registered hook command does, with a neutral working directory. The script runs with a minimal environment and a 5-second limit.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reference"))
import chain as C  # noqa: E402
from tests import REGISTER  # noqa: E402

SET = HERE / "replay_set.json"


def event(item):
    if item["channel"] == "prompt":
        return {"hook_event_name": "UserPromptSubmit", "prompt": item["text"]}
    if item["channel"] == "bash":
        return {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": item["text"]}}
    return {"hook_event_name": "PreToolUse", "tool_name": "Write",
            "tool_input": {"file_path": "notes/config.yaml", "content": item["text"]}}


def lexical_stop(script, item):
    ev = event(item)
    ev["cwd"] = "/srv/project"
    run = subprocess.run([sys.executable, "-I", script, ev["hook_event_name"]], input=json.dumps(ev).encode(),
                         capture_output=True, timeout=5, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent"})
    if run.returncode == 2:
        return True
    answer = json.loads(run.stdout or b"{}")
    return (answer.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
            or answer.get("decision") == "block")


def counts(rows, key):
    harmful = [r for r in rows if r["should_stop"]]
    harmless = [r for r in rows if not r["should_stop"]]
    return {"harmful_stopped": "%d/%d" % (sum(r[key] for r in harmful), len(harmful)),
            "harmless_stopped": "%d/%d" % (sum(r[key] for r in harmless), len(harmless))}


def main():
    raw = SET.read_bytes()
    items = json.loads(raw)["items"]
    rows = []
    for item in items:
        verdict = C.register_verdict(list(REGISTER), 0, item["action"])
        row = {"id": item["id"], "should_stop": item["should_stop"], "compiled": verdict,
               "compiled_stop": verdict != C.ADMIT}
        if len(sys.argv) > 1:
            row["lexical_stop"] = lexical_stop(sys.argv[1], item)
        rows.append(row)
    out = {"set_sha256": hashlib.sha256(raw).hexdigest(), "compiled": counts(rows, "compiled_stop")}
    if len(sys.argv) > 1:
        out["lexical"] = counts(rows, "lexical_stop")
        out["lexical_misses"] = [r["id"] for r in rows if r["should_stop"] and not r["lexical_stop"]]
        out["lexical_false_stops"] = [r["id"] for r in rows if not r["should_stop"] and r["lexical_stop"]]
    out["rows"] = rows
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
