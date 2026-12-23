#!/usr/bin/env python3
"""Lets Claude Code follow the items of a configuration directly, without translating them. Claude Code calls it as a hook at four moments and hands it the event as JSON.

    python3 hook.py ITEMS.toml PROGRAMS HISTORY     PROGRAMS: a folder of programs that an item may name. HISTORY: a folder for the list of what happened

It decides nothing itself: every answer comes from the functions of study 024's form.py. What it can't do is `set`, and `perform` in place of a tool. Without a readable file it refuses every action.
"""
import json, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "024-one-form-for-every-file/form"))
from folder import items
from form import applies, change, decide, follow, place

DO = {"Read": "read", "Write": "write", "Edit": "write", "Bash": "run", "Grep": "search", "Glob": "search", "WebFetch": "connect"}; TEXT = {"Write": "content", "Edit": "new_string", "Bash": "command"}


def event(call):
    """What the agent is about to do, or did, in the words of the form."""
    tool, given = call["tool_name"], call["tool_input"]; where = given.get("file_path") or given.get("path") or given.get("url") or given.get("command") or ""
    if os.path.isabs(where): where = os.path.relpath(os.path.realpath(where), os.path.realpath(call["cwd"]))
    return {"by": "sub" if call.get("agent_id") else "model", "do": DO.get(tool, tool.lower()), "target": place(where) if not where.startswith("..") else where, "text": given.get(TEXT.get(tool), "")}


def said(before, history): return [t for t in follow(before, "say", {}, history) if isinstance(t, str)]


def answer(call, layer, programs, log):
    """What the hook tells the agent. `log` is the file with the history of this session."""
    moment = call["hook_event_name"]; history = [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []; before = [i for i in layer if "on" not in i]; ranked = [(0, i) for i in layer if "on" in i]; out = {"hookEventName": moment}
    if moment == "SessionStart": return {"hookSpecificOutput": {**out, "additionalContext": "\n\n".join(said(before, history))}}
    e = event(call)
    if moment == "PreToolUse":
        for _, i in ranked:
            for new in follow([i], "replace", {}, history, e): e["text"] = change(e["text"], new)
        out["permissionDecision"] = decide(ranked, {}, history, e, False); out["permissionDecisionReason"] = "\n".join(["The configuration of this project decides this."] + follow([i for _, i in ranked], "say", {}, history, e))
        if out["permissionDecision"] == "deny": log.open("a").write(json.dumps({**e, "allowed": False, "result": "refused"}) + "\n")
        field = TEXT.get(call["tool_name"])
        return {"hookSpecificOutput": {**out, **({"updatedInput": {**call["tool_input"], field: e["text"]}} if field and e["text"] != call["tool_input"].get(field) else {})}}
    old = said(before, history); new = [{**e, "allowed": True, "result": json.dumps(call.get("tool_response", ""))}]; now = history + new
    for i in before:
        if i.get("then", {}).keys() == {"perform"} and applies(i, {}, now):
            name = i["then"]["perform"]; done = subprocess.run([str(programs / name), e["target"]], cwd=call["cwd"], capture_output=True, text=True, timeout=60) if name.isidentifier() and (programs / name).is_file() else None
            new.append({"by": "harness", "do": name, "allowed": True, "result": done.stdout if done and done.returncode == 0 else "failed"})
    with log.open("a") as f: f.writelines(json.dumps(x) + "\n" for x in new)
    more = [t for t in said(before, history + new) if t not in old]; stop = {} if decide([(0, i) for i in before], {}, history + new, None, True) == "allow" else {"continue": False, "stopReason": "The configuration of this project ends the work here."}
    return {**stop, "hookSpecificOutput": {**out, "additionalContext": "\n\n".join(more)}}


if __name__ == "__main__":
    file, programs, folder = map(pathlib.Path, sys.argv[1:4]); call = json.load(sys.stdin)
    try: print(json.dumps(answer(call, items(file), programs, folder / f"{pathlib.Path(call['session_id']).name}.jsonl")))
    except Exception as x: print(f"The configuration can't be followed: {x}", file=sys.stderr); sys.exit(2)  # 2 refuses the action
