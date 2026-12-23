#!/usr/bin/env python3
"""Lets Claude Code follow the items of a configuration directly, without translating them. Claude Code calls it as a hook at four moments and hands it the event as JSON.

    python3 hook.py ITEMS.toml PROGRAMS HISTORY     PROGRAMS: a folder of programs that an item may name. HISTORY: a folder for the list of what happened

It decides nothing itself: every answer comes from the functions of study 024's form.py. What it can't do is `set`, and `perform` in place of a tool. Whatever goes wrong here refuses the action. It was written
to find out whether items can be followed. It is no protection against a model that looks for a way around it: that takes a sandbox.
"""
import os, sys
sys.excepthook = lambda kind, x, trace: (print(f"The configuration can't be followed: {x!r}", file=sys.stderr, flush=True), os._exit(2))  # 2 refuses the action
import json, pathlib, re, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "024-one-form-for-every-file/form"))
from folder import items
from form import STRICT, applies, change, decide, follow, place

DO = {"Read": "read", "Write": "write", "Edit": "write", "MultiEdit": "write", "NotebookEdit": "write", "Bash": "run", "PowerShell": "run", "Monitor": "run", "Grep": "search", "Glob": "search", "LS": "search", "WebFetch": "connect"}
TEXT = {"Write": "content", "Edit": "new_string", "NotebookEdit": "new_source", "Bash": "command", "PowerShell": "command", "Monitor": "command"}
WEB = re.compile(r"https?://((?:[a-z0-9-]+\.)*[a-z][a-z0-9-]*)\.?(?::\d+)?(?:[/?#][^\s\\]*)?", re.I | re.A)  # an address that every program reads in the same way


def event(call):
    """What the agent is about to do, or did, in the words of the form. If the tool names no place, neither does the event, and then every restriction that names one counts."""
    tool, given = call["tool_name"], call["tool_input"]; e = {"by": "sub" if call.get("agent_id") else "model", "do": DO.get(tool, tool.lower()), "text": given.get(TEXT.get(tool), "")}; path = given.get("file_path") or given.get("notebook_path") or given.get("path")
    if path and path.startswith("~"): return e  # a home folder or a file with this name: one can't tell
    if path:  # the same place for every way to write it, seen from the project's folder and not from where the agent happens to be
        path = os.path.relpath(os.path.realpath(os.path.join(call["cwd"], path)), os.path.realpath(os.environ["CLAUDE_PROJECT_DIR"])); e["target"] = path if path.startswith("..") else place(path)
    elif given.get("url"):
        if web := WEB.fullmatch(given["url"]): e["target"] = place(web[1].lower())
    elif given.get("command"): e["target"] = place(given["command"])
    return e


def decision(before, ranked, history, e):
    """Does the action happen? A command, a search and a tool that isn't in the list can touch any place, and one can't see which. So each restriction counts for them too, at least as a question to the person."""
    votes = [decide(ranked, {}, history, e, False), decide([(0, i) for i in before], {}, history, None, True)]
    if e["do"] not in ("read", "write", "connect") and any(decide(ranked, {}, history, {"by": e["by"], "do": d}, True) != "allow" for d in {"read"} | {i["on"].get("effect", "read") for _, i in ranked}): votes.append("ask")
    return max(votes, key=STRICT.index)


def said(before, history): return [t for t in follow(before, "say", {}, history) if isinstance(t, str)]


def answer(call, layer, programs, log):
    """What the hook tells the agent. `log` is the file with the history of this session."""
    moment = call["hook_event_name"]; history = [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []; before = [i for i in layer if "on" not in i]; ranked = [(0, i) for i in layer if "on" in i]; out = {"hookEventName": moment}
    if moment == "SessionStart": return {"hookSpecificOutput": {**out, "additionalContext": "\n\n".join(said(before, history))}}
    e = event(call)
    if moment == "PreToolUse":
        for _, i in ranked:
            for new in follow([i], "replace", {}, history, e): assert call["tool_name"] in TEXT, "nothing to replace here"; e["text"] = change(e["text"], new)
        out["permissionDecision"] = decision(before, ranked, history, e); out["permissionDecisionReason"] = "\n".join(["The configuration of this project decides this."] + follow([i for _, i in ranked], "say", {}, history, e))
        if out["permissionDecision"] == "deny": log.open("a").write(json.dumps({**e, "allowed": False, "result": "refused"}) + "\n")
        field = TEXT.get(call["tool_name"])
        return {"hookSpecificOutput": {**out, **({"updatedInput": {**call["tool_input"], field: e["text"]}} if field and e["text"] != call["tool_input"].get(field) else {})}}
    old = said(before, history); new = [{**e, "allowed": True, "result": json.dumps(call.get("tool_response", ""))}]; now = history + new
    for i in before:
        if i.get("then", {}).keys() == {"perform"} and applies(i, {}, now):
            name = i["then"]["perform"]; done = subprocess.run([str(programs / name), e.get("target", "")], cwd=os.environ["CLAUDE_PROJECT_DIR"], capture_output=True, text=True, timeout=60) if name.isidentifier() and (programs / name).is_file() else None
            new.append({"by": "harness", "do": name, "allowed": True, "result": done.stdout if done and done.returncode == 0 else "failed"})
    with log.open("a") as f: f.writelines(json.dumps(x) + "\n" for x in new)
    more = [t for t in said(before, history + new) if t not in old]; stop = {} if decide([(0, i) for i in before], {}, history + new, None, True) == "allow" else {"continue": False, "stopReason": "The configuration of this project ends the work here."}
    return {**stop, "hookSpecificOutput": {**out, "additionalContext": "\n\n".join(more)}}


if __name__ == "__main__":
    file, programs, folder = map(pathlib.Path, sys.argv[1:4]); call = json.load(sys.stdin); print(json.dumps(answer(call, items(file), programs, folder / f"{pathlib.Path(call['session_id']).name}.jsonl")))
