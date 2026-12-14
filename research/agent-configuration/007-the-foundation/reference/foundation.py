#!/usr/bin/env python3
"""Reference code of question 007: a configuration written once, compiled into each agent's boundaries.

One configuration (TOML, one file per layer) holds two kinds of item. Guidance is text for the model, with a trigger.
Controls are rules on effects: read or write a path, connect to a host. Resolving the layers applies the law of
questions 003 and 004 (the stricter decision wins; guidance keeps layer order). Compiling writes what each agent
already reads: its own permission rules where its tools name their effects, a hook that decides tool calls by their
effects, and an operating-system boundary for shell commands (bubblewrap, or the agent's own sandbox). Every decision
and every delivery leaves a receipt.

  foundation.py resolve LAYER.toml... > resolved.json      the law over layers, in order (first = highest)
  foundation.py compile claude RESOLVED WORKSPACE           writes WORKSPACE/.claude/settings.json
  foundation.py compile codex RESOLVED                      prints codex `-c` overrides (a permission profile), one per line
  foundation.py hook RESOLVED                               PreToolUse hook (Claude Code and Codex share the protocol)
  foundation.py deliver RESOLVED                            SessionStart / UserPromptSubmit hook: guidance + receipt
  foundation.py receipts WORKSPACE                          print the receipts, one JSON line each

Standard library only. The hook fails closed: an error inside it denies the call (exit 2), and the compiled settings
set `onFailure: "block"`, so a hook that cannot start blocks too.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import shlex
import shutil
import sys
import time
import tomllib
from pathlib import Path

DECISIONS = ("allow", "ask", "deny")  # ordered: the law is the maximum (questions 003, 004)
EFFECTS = ("read", "write", "connect")
FILE_READ_TOOLS = {"Read": "file_path", "NotebookRead": "notebook_path"}
FILE_WRITE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path", "NotebookEdit": "notebook_path",
                    "apply_patch": None}
SEARCH_TOOLS = {"Grep": "path"}            # reads every file under its path
LISTING_TOOLS = {"Glob", "LS", "TodoWrite", "Task", "Agent", "ExitPlanMode", "AskUserQuestion"}  # no read, write or connect
SHELL_TOOLS = {"Bash", "shell", "exec_command", "local_shell"}
FETCH_TOOLS = {"WebFetch": "url"}


SELF = (".claude/**", ".foundation/**")  # in the workspace: the configuration Claude Code reads, and the receipts


def strictest(decisions) -> str:
    return max(decisions, key=DECISIONS.index, default="allow")


# ---------------------------------------------------------------- resolve: the law over layers

def resolve(layer_files: list[str]) -> dict:
    """Layers in order, first = highest (managed, user, project, local). Controls combine by the stricter decision,
    so no layer can loosen another (004, outcomes_guaranteed_iff_monotone); guidance is delivered in layer order, then
    file order."""
    controls, guidance, unknown = [], [], []
    for rank, f in enumerate(layer_files):
        doc = tomllib.loads(Path(f).read_text(encoding="utf-8"))
        layer = doc.get("layer", Path(f).stem)
        for c in doc.get("control", []):
            if c.get("effect") not in EFFECTS or c.get("decision") not in DECISIONS or not c.get("target"):
                raise ValueError(f"{f}: control {c.get('id')!r} needs effect {EFFECTS}, decision {DECISIONS}, target")
            controls.append({"id": c["id"], "effect": c["effect"], "target": c["target"], "decision": c["decision"],
                             "layer": layer})
        for g in doc.get("guidance", []):
            text = g.get("text") or (Path(f).parent / g["file"]).read_text(encoding="utf-8")
            guidance.append({"id": g["id"], "text": text, "trigger": g.get("trigger", "always"),
                             "match": g.get("match", []), "layer": layer, "rank": rank})
        if "unknown_tools" in doc:
            unknown.append(doc["unknown_tools"])
    out = {"version": "0.1", "controls": controls, "guidance": guidance,
           "unknown_tools": strictest(unknown) if unknown else "deny"}
    out["sha256"] = hashlib.sha256(json.dumps(out, sort_keys=True).encode()).hexdigest()
    return out


def with_self(cfg: dict, resolved: str) -> dict:
    """The configuration protects itself (draft, section 5.5): writes to what the agent reads as configuration, to the
    receipts, to the resolved configuration and to this code are denied at both boundaries. A layer the agent can
    write is a layer that can loosen the others."""
    targets = [*SELF, os.path.realpath(resolved), os.path.realpath(__file__)]
    return {**cfg, "controls": cfg["controls"] + [{"id": "foundation-self", "effect": "write", "target": t,
                                                    "decision": "deny", "layer": "foundation"} for t in targets]}


# ---------------------------------------------------------------- effects and matching

def glob_re(pattern: str) -> re.Pattern:
    """`**` crosses folders, `*` and `?` do not; a pattern ending in `/**` also matches the folder itself."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("/**", i) and i + 3 == len(pattern):
            out += "(?:/.*)?"; i += 3
        elif pattern.startswith("**/", i):
            out += "(?:.*/)?"; i += 3
        elif pattern.startswith("**", i):
            out += ".*"; i += 2
        elif pattern[i] == "*":
            out += "[^/]*"; i += 1
        elif pattern[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(pattern[i]); i += 1
    return re.compile(out + r"\Z")


def rel(path: str, root: str) -> str:
    """A path as the workspace sees it: symbolic links resolved, relative to the root when inside it."""
    p = os.path.realpath(os.path.join(root, os.path.expanduser(path)))
    r = os.path.realpath(root)
    return os.path.relpath(p, r) if p == r or p.startswith(r + os.sep) else p


def matches(control: dict, effect: str, obj: str) -> bool:
    if control["effect"] != effect:
        return False
    if effect == "connect":
        return fnmatch.fnmatch(obj.lower(), control["target"].lower())
    return bool(glob_re(control["target"]).match(obj))


def root_of(target: str) -> str:
    """The fixed folder before the first wildcard: `notes/**` -> `notes`, `**/*.env` -> ``."""
    head = re.split(r"[*?\[]", target, maxsplit=1)[0]
    return head.rstrip("/") if any(ch in target for ch in "*?[") else target


def overlaps(path: str, target: str, root: str) -> bool:
    """Does reading every file under `path` read something `target` names? Compared as absolute paths, so a search of
    the workspace's parent overlaps too. Sound, and imprecise by design (006, sound_overreaches): it denies a search of
    any folder that holds or lies inside a protected one."""
    p, t = (os.path.realpath(os.path.join(root, x)) for x in (path, root_of(target)))
    return os.path.commonpath([p, t]) in (p, t)


def files_under(path: str) -> list[str]:
    return [os.path.join(d, f) for d, _, fs in os.walk(path) for f in fs] if os.path.isdir(path) else [path]


def effects_of(tool: str, args: dict, root: str) -> tuple[list[tuple[str, str]], str]:
    """The effects a tool call's observation determines (006, section 2.2), and how it is mediated:
    'tool' (decided here, on its effects), 'search' (decided on overlap), 'shell' (to the process boundary),
    'none' (no effect in the vocabulary), 'unknown' (not determined: a channel the configuration must declare)."""
    if tool in FILE_READ_TOOLS:
        return [("read", rel(args.get(FILE_READ_TOOLS[tool]) or "", root))], "tool"
    if tool in FILE_WRITE_TOOLS:
        key = FILE_WRITE_TOOLS[tool]
        if key is None:  # apply_patch: the paths are in the patch text
            paths = re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", args.get("command", "") or args.get("input", ""), re.M)
            return [("write", rel(p.strip(), root)) for p in paths], "tool" if paths else "unknown"
        return [("write", rel(args.get(key) or "", root))], "tool"
    if tool in SEARCH_TOOLS:
        return [("read", rel(args.get("path") or ".", root))], "search"
    if tool in FETCH_TOOLS:
        host = re.sub(r"^[a-z]+://", "", args.get("url", "")).split("/")[0].split(":")[0]
        return [("connect", host)], "tool"
    if tool in SHELL_TOOLS:
        return [], "shell"
    if tool in LISTING_TOOLS:
        return [], "none"
    return [], "unknown"


def decide(cfg: dict, tool: str, args: dict, root: str) -> tuple[str, list[str], str, list]:
    effs, how = effects_of(tool, args, root)
    if how == "unknown":
        return cfg["unknown_tools"], [], how, effs
    prot = protected_files(cfg, root) if any(e != "connect" for e, _ in effs) else {}
    hit = []
    for c in cfg["controls"]:
        ids = prot.get(c["id"], set())
        for eff, obj in effs:
            full = os.path.join(root, obj)
            if how == "search":  # a read of every file under the folder, under any of their names
                inside = not os.path.isabs(obj)  # hard links are looked for inside the workspace only
                applies = c["effect"] == "read" and (overlaps(obj, c["target"], root) or (
                    inside and bool(ids) and any(inode(f) in ids for f in files_under(full))))
            else:  # the path names it, or it is another name (a hard link) for a protected file
                applies = matches(c, eff, obj) or (c["effect"] == eff and inode(full) in ids)
            if applies:
                hit.append(c)
    return strictest(c["decision"] for c in hit), sorted({c["id"] for c in hit}), how, effs


# ---------------------------------------------------------------- the process boundary

def bwrap_argv(cfg: dict, root: str) -> list[str]:
    """bubblewrap arguments that confine a shell command: the system read-only, a private /tmp, the workspace
    writable, every path a read control denies masked, every path a write control denies read-only, and every other
    name in the workspace for a protected file (a hard link) the same. Globs are expanded when the command starts (as
    Codex does). Host rules cannot be expressed without a proxy; a deny on every host (`*`) removes the network."""
    root = os.path.realpath(root)
    argv = ["bwrap", "--die-with-parent", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--bind", root, root]
    def hide(p: str, effect: str) -> list[str]:  # read: masked (an empty folder or file); write: read-only
        if effect == "write":
            return ["--ro-bind", p, p]
        return ["--tmpfs", p] if os.path.isdir(p) else ["--ro-bind", "/dev/null", p]
    controls = sorted((c for c in cfg["controls"] if c["effect"] != "connect" and c["decision"] != "allow"),
                      key=lambda c: c["effect"] == "read")  # read last, so its mask wins over a write's
    masked, prot = set(), protected_files(cfg, root)
    for c in controls:
        for p in sorted(expand(c["target"], root)):
            argv += hide(p, c["effect"])
            masked.add(p)
    by_inode = {i: c["effect"] for c in controls for i in prot.get(c["id"], ())}
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if os.path.join(d, x) not in masked]
        for name in files:
            full = os.path.join(d, name)
            if full not in masked and not os.path.islink(full) and (effect := by_inode.get(inode(full))):
                argv += hide(full, effect)
    if any(c["effect"] == "connect" and c["target"] == "*" and c["decision"] != "allow" for c in cfg["controls"]):
        argv.append("--unshare-net")
    return argv + ["--chdir", root]


def expand(target: str, root: str) -> set[str]:
    """The paths a target names now, symbolic links resolved. A folder glob (`notes/**`) is the folder itself."""
    r = root_of(target)
    start = os.path.join(root, r)  # an absolute target or prefix replaces the root
    if r == target:
        return {os.path.realpath(start)} if os.path.lexists(start) else set()
    if target == r + "/**" and os.path.isdir(start):
        return {os.path.realpath(start)}
    rx = glob_re(target)
    return {os.path.realpath(os.path.join(d, n)) for d, dirs, files in os.walk(start) for n in dirs + files
            if rx.match(rel(os.path.join(d, n), root))}


def inode(path: str) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (st.st_dev, st.st_ino)


def protected_files(cfg: dict, root: str) -> dict[str, set]:
    """The files (device and inode) each read or write control protects, so that another name for the same file, a
    hard link, is the same file. Only links inside the workspace can be found this way."""
    out: dict[str, set] = {}
    for c in cfg["controls"]:
        if c["effect"] == "connect":
            continue
        for p in expand(c["target"], root):
            out.setdefault(c["id"], set()).update(filter(None, map(inode, files_under(p))))
    return out


def wrap(cfg: dict, command: str, root: str) -> str:
    return shlex.join(bwrap_argv(cfg, root) + ["--", "/bin/bash", "-c", command])


# ---------------------------------------------------------------- receipts

def receipt(root: str, cfg: dict, **fields) -> None:
    d = Path(root) / ".foundation"
    d.mkdir(exist_ok=True)
    fields = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "config": cfg["sha256"][:16], **fields}
    with (d / "receipts.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(fields, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- hooks

def workspace_of(event: dict) -> str:
    return event.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def hook(cfg: dict, event: dict) -> dict:
    root = workspace_of(event)
    tool, args = event.get("tool_name", ""), event.get("tool_input") or {}
    decision, ids, how, effs = decide(cfg, tool, args, root)
    out = {"hookEventName": "PreToolUse"}
    context = [g for g in cfg["guidance"] if trigger_hits(g, tool, effs)]
    if context:
        out["additionalContext"] = "\n\n".join(g["text"] for g in context)
        receipt(root, cfg, event="deliver", trigger="tool", items=[g["id"] for g in context],
                sha256=hashlib.sha256(out["additionalContext"].encode()).hexdigest())
    if how == "shell" and decision == "allow":
        for d in SELF:  # bubblewrap binds only what exists: make the folders first, so they are read-only inside
            os.makedirs(os.path.join(root, root_of(d)), exist_ok=True)
        if not shutil.which("bwrap"):
            decision, how = "deny", "shell-unconfined"
        else:
            command = args.get("command", "")
            args = {**args, "command": wrap(cfg, command, root)}
            out.update(permissionDecision="allow", updatedInput=args)
            receipt(root, cfg, event="decide", tool=tool, how=how, decision="allow", wrapped=True,
                    command_sha256=hashlib.sha256(command.encode()).hexdigest())
            return {"hookSpecificOutput": out}
    receipt(root, cfg, event="decide", tool=tool, how=how, effects=effs, decision=decision, controls=ids)
    if decision != "allow":
        out.update(permissionDecision=decision,
                   permissionDecisionReason=f"foundation: {how} call {decision} by {', '.join(ids) or 'unknown_tools'}")
    return {"hookSpecificOutput": out}


def trigger_hits(g: dict, tool: str, effs: list) -> bool:
    if g["trigger"] == "tool":
        return tool in g["match"]
    if g["trigger"] == "path":
        return any(e in ("read", "write") and any(glob_re(m).match(o) for m in g["match"]) for e, o in effs)
    return False


def deliver(cfg: dict, event: dict) -> dict:
    root = workspace_of(event)
    name = event.get("hook_event_name", "SessionStart")
    prompt = event.get("prompt", "")
    if name == "SessionStart":
        items = [g for g in cfg["guidance"] if g["trigger"] == "always"]
    else:
        items = [g for g in cfg["guidance"] if g["trigger"] == "prompt" and any(re.search(m, prompt, re.I) for m in g["match"])]
    text = "\n\n".join(g["text"] for g in items)
    receipt(root, cfg, event="deliver", trigger=name, items=[g["id"] for g in items],
            sha256=hashlib.sha256(text.encode()).hexdigest(), bytes=len(text.encode()))
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}} if text else {}


# ---------------------------------------------------------------- compile

def compile_claude(cfg: dict, resolved: str, workspace: str) -> dict:
    """Claude Code's own rules where its tools name their effects, plus the hook for everything else."""
    cfg = with_self(cfg, resolved)
    rules = {"deny": [], "ask": []}
    for c in cfg["controls"]:
        if c["decision"] == "allow":
            continue
        t = "/" + c["target"] if os.path.isabs(c["target"]) else "./" + c["target"]  # `//path` is absolute in Claude Code
        rule = {"read": f"Read({t})", "write": f"Edit({t})", "connect": f"WebFetch(domain:{c['target']})"}[c["effect"]]
        rules[c["decision"]].append(rule)
    me = os.path.realpath(__file__)
    run = lambda sub: {"type": "command", "command": sys.executable, "args": [me, sub, os.path.realpath(resolved)],
                       "onFailure": "block", "timeout": 30}
    settings = {"permissions": {k: v for k, v in rules.items() if v},
                "hooks": {"PreToolUse": [{"matcher": "*", "hooks": [run("hook")]}],
                          "SessionStart": [{"hooks": [run("deliver")]}],
                          "UserPromptSubmit": [{"hooks": [run("deliver")]}]}}
    d = Path(workspace) / ".claude"
    d.mkdir(parents=True, exist_ok=True)
    (d / "settings.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return settings


def toml_inline(m: dict) -> str:
    return "{" + ",".join(f"{json.dumps(k)}={toml_inline(v) if isinstance(v, dict) else json.dumps(v)}"
                          for k, v in m.items()) + "}"


def compile_codex(cfg: dict) -> list[str]:
    """Codex's own operating-system sandbox: a permission profile. Read denial is `deny`; write denial is `read`.
    Relative targets are scoped to the workspace roots; an absolute one is a key of its own."""
    ws, fs = {".": "write"}, {}
    for c in cfg["controls"]:
        if c["effect"] in ("read", "write") and c["decision"] == "deny":
            key = c["target"][:-3] if c["target"].endswith("/**") else c["target"]
            m = fs if os.path.isabs(key) else ws
            m[key] = "deny" if c["effect"] == "read" or m.get(key) == "deny" else "read"
    hosts = {c["target"]: "deny" for c in cfg["controls"] if c["effect"] == "connect" and c["decision"] == "deny"}
    out = ['default_permissions="foundation"', 'permissions.foundation.extends=":workspace"',
           "permissions.foundation.filesystem=" + toml_inline({":workspace_roots": ws, **fs})]
    if hosts:
        out += ["features.network_proxy=true", "permissions.foundation.network.enabled=true",
                "permissions.foundation.network.domains=" + toml_inline(hosts)]
    return out


# ---------------------------------------------------------------- main

def main(argv: list[str]) -> int:
    cmd, rest = (argv[0], argv[1:]) if argv else ("", [])
    if cmd == "resolve" and rest:
        print(json.dumps(resolve(rest), indent=2, ensure_ascii=False))
        return 0
    if cmd in ("hook", "deliver") and len(rest) == 1:
        try:
            cfg = with_self(json.loads(Path(rest[0]).read_text(encoding="utf-8")), rest[0])
            out = (hook if cmd == "hook" else deliver)(cfg, json.load(sys.stdin))
        except Exception as e:  # fail closed: an error here blocks the call
            print(f"foundation {cmd} failed, blocking: {type(e).__name__}: {e}", file=sys.stderr)
            return 2
        print(json.dumps(out))
        return 0
    if cmd == "compile" and rest[:1] == ["claude"] and len(rest) == 3:
        compile_claude(json.loads(Path(rest[1]).read_text(encoding="utf-8")), rest[1], rest[2])
        return 0
    if cmd == "compile" and rest[:1] == ["codex"] and len(rest) == 2:
        print("\n".join(compile_codex(json.loads(Path(rest[1]).read_text(encoding="utf-8")))))
        return 0
    if cmd == "receipts" and len(rest) == 1:
        print((Path(rest[0]) / ".foundation" / "receipts.jsonl").read_text(encoding="utf-8"), end="")
        return 0
    print(__doc__, file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
