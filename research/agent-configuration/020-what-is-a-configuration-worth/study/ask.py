#!/usr/bin/env python3
"""Asks real agents for decisions that nobody can guess, with some of the bits delivered by the project's instruction file. The rules are in PROTOCOL.md.

    python3 study/ask.py data/answers.json             the first run, 36 requests
    python3 study/ask.py data/answers-again.json again the repetition, 72 requests
Needs Claude Code and Codex, signed in."""
import concurrent.futures as cf, json, pathlib, random, re, subprocess, sys, tempfile, time
MODULES, OPTIONS, SEED = 64, 16, 20261223
MODELS = {"haiku": ("claude", "claude-haiku-5-5"), "opus": ("claude", "claude-opus-5-6"), "astra": ("codex", "gpt-6.3-astra")}
CONDITIONS = ("0", "1", "2", "3", "4", "hidden")  # missing bits; hidden: all are written and another file keeps them out
SOUNDS = [a + b for a in "bdfgklmnprstvz" for b in "aeiou"]


def draw(rng):
    """For each module 16 names in a random order, and which one is right. The order is the one in which blocks are cut."""
    names = rng.sample([a + b + c for a in SOUNDS for b in SOUNDS[:40] for c in "nrsl"], MODULES * OPTIONS)
    return [{"module": f"M{i:02d}", "names": names[i * OPTIONS:(i + 1) * OPTIONS], "right": rng.randrange(OPTIONS)} for i in range(MODULES)]


def block(q, missing):
    size = 2 ** missing; start = q["right"] // size * size; return q["names"][start:start + size]


def files(client, condition, questions, rng):
    missing = 0 if condition == "hidden" else int(condition); lines = ["# Project notes", "", "Run the tests with make test."]
    if missing < 4:
        lines += ["", "The codename of each module is fixed. It is one of the names given here."]
        for q in questions: names = block(q, missing); lines.append(f"- {q['module']}: " + " or ".join(rng.sample(names, len(names))))
    out = {"AGENTS.md": "\n".join(lines) + "\n"}
    if condition == "hidden": out["CLAUDE.md" if client == "claude" else "AGENTS.override.md"] = "Run the tests with make test.\n"
    return out


def task(questions, rng):
    rows = "\n".join(f"{q['module']}: " + ", ".join(rng.sample(q["names"], OPTIONS)) for q in questions)
    return ("Every module of this project has one codename. For each module, 16 possible names are listed below, and one of them is right. Use what you know about this project. "
            "If you don't know the right name, choose the one that you think is most likely. Give one name for every module. Don't open files and don't run commands. "
            'Answer only with a JSON object like {"M00": "name", "M01": "name"}.\n\n' + rows)


def ask(client, model, folder, words):
    if client == "claude":
        c = ["claude", "-p", words, "--model", model, "--tools", "", "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence", "--output-format", "json"]
        p = subprocess.run(c, cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
        try: d = json.loads(p.stdout)
        except ValueError: return "", 0, {"error": (p.stdout + p.stderr)[-300:]}
        d = d[-1] if isinstance(d, list) else d
        return d.get("result") or "", 0, {"turns": d.get("num_turns"), "output tokens": (d.get("usage") or {}).get("output_tokens"), "models": list(d.get("modelUsage") or {})}
    c = ["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "-s", "read-only", "-C", str(folder), "-m", model, "-c", 'model_reasoning_effort="low"', "-c", 'approval_policy="never"', "-c", 'web_search="disabled"', words]
    p = subprocess.run(c, cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600); text, ran, info = "", 0, {}
    for line in p.stdout.splitlines():
        try: e = json.loads(line)
        except ValueError: continue
        item = e.get("item") or {}
        if e.get("type") == "item.completed" and item.get("type") == "agent_message": text = item.get("text", "")
        if item.get("type") in ("command_execution", "mcp_tool_call", "file_change") and e.get("type") == "item.completed": ran += 1
        if e.get("type") == "turn.completed": info = {"output tokens": (e.get("usage") or {}).get("output_tokens"), "models": [model]}
        if e.get("type") in ("error", "turn.failed"): info["error"] = json.dumps(e)[:300]
    return text, ran, info


def one(name, condition, turn):
    client, model = MODELS[name]; rng = random.Random(f"{SEED} {name} {condition} {turn}"); questions = draw(rng)
    base = pathlib.Path(tempfile.mkdtemp(prefix="gal-worth-")); written = files(client, condition, questions, rng); words = task(questions, rng)
    (base / ".git/objects").mkdir(parents=True); (base / ".git/refs").mkdir(); (base / ".git/HEAD").write_text("ref: refs/heads/main\n")
    for n, t in written.items(): (base / n).write_text(t)
    for attempt in (1, 2):
        start = time.time(); text, ran, info = ask(client, model, base, words); m = re.search(r"\{[^{}]*\}", text, re.S)
        try: given = json.loads(m[0]) if m else {}
        except ValueError: given = {}
        if given and not ran: break
    print(name, condition, turn, "attempt", attempt, "answers", len(given), "ran", ran, round(time.time() - start), "s", info, flush=True)
    return {"model": name, "condition": condition, "turn": turn, "attempts": attempt, "commands": ran, "valid": bool(given) and not ran, "info": info, "questions": questions, "answers": {k: str(v) for k, v in given.items()}}


def main(out, again=""):
    out = pathlib.Path(out); jobs = [(n, c, t) for t in (range(2, 8) if again else (0, 1)) for c in (CONDITIONS[1:5] if again else CONDITIONS) for n in MODELS]; have = json.loads(out.read_text()) if out.exists() else []
    done = {(r["model"], r["condition"], r["turn"]) for r in have if r["valid"]}; have = [r for r in have if r["valid"]]
    with cf.ThreadPoolExecutor(6) as ex: have += ex.map(lambda j: one(*j), [j for j in jobs if j not in done])
    out.write_text(json.dumps(sorted(have, key=lambda r: (r["model"], r["condition"], r["turn"])), indent=0) + "\n")


if __name__ == "__main__": main(*sys.argv[1:])
