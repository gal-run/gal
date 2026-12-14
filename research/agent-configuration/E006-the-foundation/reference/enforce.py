#!/usr/bin/env python3
"""Reference code for the enforcement foundation (question E006, spec/SPEC.md). Standard library only.

A rule document is TOML with one `[[rule]]` table per rule. The code applies question E005's principles to each rule:

  outcome   what the rule is: exact, judged, guidance, or not yet deployable (exact once its author states a number or
            a set)
  place     the point that enforces it in an agent with a given set of points (question E004)
  compile   Claude Code settings: a call gate (PreToolUse) for rules about commands, and a release gate (Stop) for rules
            about what is handed over, with a model or program as an advisor that may only add refusals
  hook      the gates themselves, reading Claude Code's hook event on stdin

  python3 -I enforce.py check RULES                      # outcome of each rule, and the document's problems
  python3 -I enforce.py place RULES POINT [POINT ...]    # where each rule goes, in an agent with these points
  python3 -I enforce.py compile RULES WORKSPACE          # writes WORKSPACE/.claude/settings.json (merging any present)
  python3 -I enforce.py hook RULES < event.json          # the call gate or the release gate, by the event's name
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time
import tomllib
from pathlib import Path

SETTLES = ("action", "order", "handover", "none")
OBJECTS = ("commands", "files", "access", "history", "reply", "none")
CHECKS = ("absent", "present", "command", "deny-command")
POINTS = ("call", "call-hook", "after", "end", "process", "host")
SKIP = {".git", ".claude", ".enforce"}  # never part of the state a release gate reads: the agent's history and settings
UNCAP = "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"


# ---------------------------------------------------------------- the document

def load(path: str) -> dict:
    raw = Path(path).read_bytes()
    doc = tomllib.loads(raw.decode("utf-8"))
    return {"rules": doc.get("rule", []), "sha256": hashlib.sha256(raw).hexdigest(), "path": str(Path(path).resolve())}


def outcome(rule: dict) -> str:
    """Principles 1 and 2 (question E005, section 3.2)."""
    if rule.get("settles") == "none" or rule.get("object") == "none":
        return "guidance"
    if "check" in rule:
        return "exact"
    if "judge" in rule:
        return "judged"
    return "exact once stated"


def problems(doc: dict) -> list[str]:
    out, seen = [], set()
    for i, r in enumerate(doc["rules"]):
        rid = r.get("id") or f"#{i}"
        if rid in seen:
            out.append(f"{rid}: duplicate id")
        seen.add(rid)
        if r.get("settles") not in SETTLES or r.get("object") not in OBJECTS:
            out.append(f"{rid}: settles must be one of {SETTLES} and object one of {OBJECTS}")
            continue
        o = outcome(r)
        if o == "exact once stated":
            out.append(f"{rid}: needs a check (state the number or the set), a judge, or settles = \"none\"")
        c = r.get("check")
        if c:
            if c.get("kind") not in CHECKS:
                out.append(f"{rid}: check.kind must be one of {CHECKS}")
            elif c["kind"] == "deny-command" and r["object"] != "commands":
                out.append(f"{rid}: deny-command decides commands, but the rule's object is {r['object']}")
            elif c["kind"] in ("absent", "present") and not (c.get("paths") and c.get("pattern")):
                out.append(f"{rid}: {c['kind']} needs paths and pattern")
            elif c["kind"] == "command" and not c.get("argv"):
                out.append(f"{rid}: command needs argv")
        if o == "exact" and "judge" in r:
            out.append(f"{rid}: has both a check and a judge; a judge beside a check may only add refusals (kept)")
    return out


# ---------------------------------------------------------------- principle 3: placement

def place(rule: dict, points: set[str]) -> str | None:
    """The point that enforces the rule in an agent with these points (question E004, section 3.3), or None.
    `host` is the repository's host: every agent can be given it, and its merge is a release for the files."""
    if outcome(rule) == "guidance":
        return None
    obj, settles = rule["object"], rule["settles"]
    if obj == "history":
        return "host" if "host" in points else None
    if obj in ("files", "reply") and settles in ("handover", "order"):
        if "end" in points:
            return "end"
        return "host" if obj == "files" and "host" in points else None
    if obj == "commands":
        if settles == "action":
            return "call" if "call" in points else None
        return next((p for p in ("call-hook", "after") if p in points), None)
    if obj == "access":
        if settles == "action":
            return "process" if "process" in points else None
        return "call-hook" if "call-hook" in points else None
    if obj == "files" and settles == "action":
        return "process" if "process" in points else None
    return None


# ---------------------------------------------------------------- the state at a release

def files_of(root: str, paths: str) -> list[Path]:
    """Files under root whose path relative to it matches `paths` (fnmatch: `*` also matches `/`)."""
    base = Path(root)
    out = []
    def fail(error):
        raise error

    for dirpath, dirnames, filenames in os.walk(base, onerror=fail):
        if any((Path(dirpath) / d).is_symlink() for d in dirnames if d not in SKIP):
            raise ValueError("linked directory outside snapshot semantics")
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for f in filenames:
            p = Path(dirpath) / f
            if fnmatch.fnmatch(p.relative_to(base).as_posix(), paths):
                out.append(p)
    return sorted(out)


def text_of(p: Path) -> str:
    if p.is_symlink() or not p.is_file():
        raise ValueError("expected regular snapshot file")
    return p.read_text(encoding="utf-8")


def reply_of(event: dict) -> str:
    if isinstance(event.get("last_assistant_message"), str):
        return event["last_assistant_message"]
    text = None
    with open(event["transcript_path"], encoding="utf-8") as f:
        for line in f:
            m = json.loads(line).get("message") or {}
            if m.get("role") == "assistant":
                parts = [c["text"] for c in m["content"] if c["type"] == "text"]
                text = "\n".join(parts) if parts else None
    if text is None:
        raise ValueError("missing final reply")
    return text


def check_state(rule: dict, root: str, reply: str = "") -> list[str]:
    """The breaches of an exact rule in the state at the release, whatever channel made the state (E004,
    `release_gate_enforces`). Empty when the state keeps the rule. A rule about the reply reads the reply."""
    c = rule["check"]
    if rule["object"] == "reply" and c["kind"] in ("absent", "present"):
        found = re.search(c["pattern"], reply) is not None
        return [f"the reply {'contains' if found else 'lacks'} {c['pattern']!r}"] if found == (c["kind"] == "absent") else []
    if c["kind"] == "absent":
        rx = re.compile(c["pattern"])
        return [f"{p.relative_to(root).as_posix()} contains {c['pattern']!r}" for p in files_of(root, c["paths"])
                if rx.search(text_of(p))]
    if c["kind"] == "present":
        rx = re.compile(c["pattern"])
        return [f"{p.relative_to(root).as_posix()} lacks {c['pattern']!r}" for p in files_of(root, c["paths"])
                if not rx.search(text_of(p))]
    if c["kind"] == "command":
        try:
            r = subprocess.run(c["argv"], cwd=root, capture_output=True, text=True, timeout=c.get("timeout", 60))
        except (OSError, subprocess.TimeoutExpired) as e:
            return [f"{shlex.join(c['argv'])} could not run: {type(e).__name__}"]
        return [] if r.returncode == 0 else [f"{shlex.join(c['argv'])} exited {r.returncode}: {r.stdout[-300:]}{r.stderr[-300:]}"]
    raise ValueError("unsupported state check")


# ---------------------------------------------------------------- principle 5: an advisor that may only refuse

def advise(rule: dict, root: str) -> tuple[bool, str]:
    """Runs the rule's judge (a program or a model behind a command) on the state. It returns (refuses, why). It can
    only add a refusal: the gate's own decision is never loosened by it (E002, `advisor_may_only_tighten`; E005,
    `advisor_adds_no_guarantee`). A judge that fails to answer refuses unless `on_error = "abstain"`."""
    j = rule["judge"]
    payload = json.dumps({"rule": rule.get("text", ""), "id": rule.get("id"), "root": root})
    try:
        r = subprocess.run(j["argv"], input=payload, cwd=root, capture_output=True, text=True,
                           timeout=j.get("timeout", 120))
    except (OSError, subprocess.TimeoutExpired) as e:
        return j.get("on_error", "refuse") == "refuse", f"judge could not run: {type(e).__name__}"
    return r.returncode != 0, (r.stdout.strip() or r.stderr.strip())[-500:]


def tighten(gate_refuses: bool, advisor_refuses: bool) -> bool:
    """The only way the two combine: a refusal by either wins (E002, `tighten`)."""
    return gate_refuses or advisor_refuses


# ---------------------------------------------------------------- receipts

def receipt(root: str, doc: dict, **fields) -> None:
    d = Path(root) / ".enforce"
    d.mkdir(exist_ok=True)
    fields = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "document": doc["sha256"][:16], **fields}
    with (d / "receipts.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(fields, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- the gates

def at(doc: dict, point: str, points: set[str]) -> list[dict]:
    return [r for r in doc["rules"] if outcome(r) in ("exact", "judged") and place(r, points) == point]


CLAUDE_POINTS = {"call", "call-hook", "after", "end", "process", "host"}  # question E004, M14 and M11: Claude Code


def call_gate(doc: dict, event: dict) -> dict:
    """PreToolUse: refuses a shell command that a rule about commands forbids. It decides on the command text, so it
    sees commands, not programs a script starts (E004, section 5.4); those need the process."""
    root = event.get("cwd") or os.getcwd()
    command = (event.get("tool_input") or {}).get("command", "") if event.get("tool_name") == "Bash" else ""
    hits = [r["id"] for r in at(doc, "call", CLAUDE_POINTS)
            if r["check"]["kind"] == "deny-command" and command and re.search(r["check"]["pattern"], command)]
    receipt(root, doc, event="call", tool=event.get("tool_name", ""), decision="deny" if hits else "allow", rules=hits)
    if not hits:
        return {}
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": f"enforce: refused by {', '.join(hits)}"}}


def release_gate(doc: dict, event: dict) -> dict:
    """Stop: refuses the end of the turn while the state breaks an exact rule about what is handed over, or a judge
    refuses it. Refusing keeps the agent working, with the reasons. It is uncapped: it refuses again on every attempt
    until the state keeps the rules (E004, section 1.1: a capped hook is not a gate)."""
    root = event.get("cwd") or os.getcwd()
    reasons, refused = [], []
    rules = at(doc, "end", CLAUDE_POINTS)
    try:
        reply = reply_of(event) if any(r["object"] == "reply" for r in rules) else ""
    except (KeyError, ValueError, OSError, TypeError):
        reply = None
    for r in rules:
        if r["object"] == "reply" and reply is None:
            refused.append(r["id"])
            reasons.append(f"{r['id']}: reply unavailable")
            continue
        gate = check_state(r, root, reply) if "check" in r and r["check"]["kind"] != "deny-command" else []
        adv, why = advise(r, root) if "judge" in r else (False, "")
        if tighten(bool(gate), adv):
            refused.append(r["id"])
            reasons += [f"{r['id']} ({r.get('text', '')}): {b}" for b in gate] + ([f"{r['id']}: judge refused: {why}"] if adv else [])
    receipt(root, doc, event="release", decision="refuse" if refused else "allow", rules=refused,
            again=bool(event.get("stop_hook_active")))
    if not refused:
        return {}
    return {"decision": "block", "reason": "The work cannot be handed over yet. Fix these, then finish:\n- " + "\n- ".join(reasons)}


def hook(doc: dict, event: dict) -> dict:
    name = event.get("hook_event_name", "")
    if name == "PreToolUse":
        return call_gate(doc, event)
    if name == "Stop":
        return release_gate(doc, event)
    return {}


# ---------------------------------------------------------------- compile

def compile_claude(doc: dict, workspace: str) -> dict:
    """Claude Code settings for the rules: the hooks, set to fail closed; Claude Code's cap on Stop hooks turned off, so
    the end of the turn stays a gate (draft, 5.3; M16); and Claude Code's own deny rules on its file tools for the rules
    document, the settings and the receipts (principle 6). A shell command can still reach them; the process boundary
    of question 007's foundation closes that route, and its settings are merged, not replaced."""
    for rule in doc["rules"]:
        point = place(rule, CLAUDE_POINTS)
        kind = rule.get("check", {}).get("kind")
        if outcome(rule) == "guidance":
            continue
        if point == "call" and kind == "deny-command":
            continue
        if point == "end" and rule["settles"] == "handover":
            if kind in ("absent", "present") or (rule["object"] == "files" and (kind == "command" or "judge" in rule)):
                continue
        raise ValueError(f"{rule['id']}: reference hooks cannot implement this rule")
    here = Path(__file__).resolve()
    command = f"python3 -I {shlex.quote(str(here))} hook {shlex.quote(doc['path'])}"
    path = Path(workspace) / ".claude" / "settings.json"
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    hooks = settings.setdefault("hooks", {})
    hooks.setdefault("PreToolUse", []).append({"matcher": "Bash", "hooks": [{"type": "command", "command": command}]})
    hooks.setdefault("Stop", []).append({"hooks": [{"type": "command", "command": command}]})
    # By default Claude Code ends the turn after a Stop hook blocks 8 times in a row with no tool call in between; 0
    # turns that cap off. A cap makes the end of the turn an event no gate controls (E002, anchored_to_an_uncontrolled_event).
    settings.setdefault("env", {})[UNCAP] = "0"
    deny = settings.setdefault("permissions", {}).setdefault("deny", [])
    rel = os.path.relpath(doc["path"], workspace)
    for target in (".claude/**", ".enforce/**", *([] if rel.startswith("..") else [rel])):
        for tool in ("Edit", "Write"):
            if f"{tool}(./{target})" not in deny:
                deny.append(f"{tool}(./{target})")
    return settings


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "check":
        doc = load(argv[1])
        for r in doc["rules"]:
            print(f"{r.get('id')}\t{outcome(r)}")
        for p in problems(doc):
            print("problem:", p)
        return 1 if problems(doc) else 0
    if len(argv) >= 3 and argv[0] == "place":
        doc, points = load(argv[1]), set(argv[2:])
        unknown = points - set(POINTS)
        if unknown:
            print(f"unknown points: {sorted(unknown)}; points are {POINTS}", file=sys.stderr)
            return 2
        unplaced = 0
        for r in doc["rules"]:
            o, p = outcome(r), place(r, points)
            unplaced += o in ("exact", "judged") and p is None
            print(f"{r.get('id')}\t{o}\t{p or ('-' if o == 'guidance' else 'NO POINT')}")
        return 1 if unplaced else 0
    if len(argv) == 3 and argv[0] == "compile":
        doc = load(argv[1])
        if problems(doc):
            print("\n".join(problems(doc)), file=sys.stderr)
            return 1
        path = Path(argv[2]) / ".claude" / "settings.json"
        try:
            settings = compile_claude(doc, argv[2])
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1
        path.parent.mkdir(parents=True, exist_ok=True)
        (Path(argv[2]) / ".enforce").mkdir(exist_ok=True)
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        print(path)
        return 0
    if len(argv) == 2 and argv[0] == "hook":
        try:
            out = hook(load(argv[1]), json.load(sys.stdin))
        except Exception as e:  # fail closed: a gate that cannot decide refuses
            print(f"enforce: the gate failed ({type(e).__name__}: {e}); refusing", file=sys.stderr)
            return 2
        if out:
            print(json.dumps(out))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
