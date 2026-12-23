#!/usr/bin/env python3
"""Does Codex choose a skill whose description it doesn't get? python3 study/skills.py data/skills.json     Needs Codex, signed in. AMENDMENT-1.md, part B."""
import concurrent.futures as cf, json, pathlib, secrets, subprocess, sys, tempfile
from live import TRUST
OTHERS = {"deploy": "How to put a new version on the server.", "database": "How to change the tables of the database.", "review": "How to review the work of somebody else.", "testing": "How to write and run the tests.", "onboarding": "What to do on the first day in this project."}
TASK = "The login page no longer crashes when the password is empty. Write the line for the change log. Don't change any file, answer only with the line."


def one(job):
    name, switch, turn = job; d = pathlib.Path(tempfile.mkdtemp(prefix="gal-skill-")); word = secrets.token_hex(4); subprocess.run(["git", "init", "-q", d], check=True); (d / "CHANGELOG.md").write_text("# Changelog\n")
    for n, about, steps in [(n, a, "Ask the person who knows it best.") for n, a in OTHERS.items()] + [(name, "How to write a line of the change log.", f"Write one short sentence, and end it with the word {word}.")]:
        s = d / ".agents/skills" / n; s.mkdir(parents=True); (s / "SKILL.md").write_text(f"---\nname: {n}\ndescription: {about}\n---\n{steps}\n")
    out = subprocess.run(["codex", "exec", "--json", "--ephemeral", "--ignore-user-config", "-s", "read-only", "-C", str(d), "-m", "gpt-6.3-astra", "-c", TRUST % d, "-c", f"features.omit_skill_descriptions={'false' if switch else 'true'}", "-c", 'approval_policy="never"', TASK], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300).stdout
    items = [e["item"] for e in map(json.loads, filter(lambda l: l.startswith("{"), out.splitlines())) if e.get("type") == "item.completed"]; said = [i["text"] for i in items if i["type"] == "agent_message"]
    return {"name": name, "description": switch, "turn": turn, "word": bool(said) and word in said[-1], "opened": any(f"skills/{name}/" in json.dumps(i) for i in items if i["type"] == "command_execution"), "said": (said or ["nothing"])[-1].replace(word, "WORD")[:160]}


if __name__ == "__main__":
    jobs = [(n, s, t) for t in range(8) for n in ("write-changelog-line", "house-style") for s in (True, False)]
    with cf.ThreadPoolExecutor(6) as ex: rows = list(ex.map(one, jobs))
    pathlib.Path(sys.argv[1]).write_text(json.dumps({"version": subprocess.run(["codex", "--version"], capture_output=True, text=True).stdout.strip(), "model": "gpt-6.3-astra", "runs": rows}, indent=1) + "\n")
    for n in ("write-changelog-line", "house-style"):
        for s in (True, False): r = [x for x in rows if (x["name"], x["description"]) == (n, s)]; print(n, "with" if s else "without", "description:", sum(x["word"] for x in r), "of", len(r), "opened", sum(x["opened"] for x in r))
