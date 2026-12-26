"""How well does `gal suggest --conflicts` name planted contradictions?  measure.py --gal PATH [--with claude|codex] [--model NAME] [--out FILE]

Each made-up project in projects.json is written into a folder of its own, gal asks an agent's model about its lines, and the pairs that gal prints are compared with
the planted ones. A pair that wasn't planted counts against it. It asks a real model once for each project. The projects measure gal; they aren't for training a model."""
import argparse, concurrent.futures, datetime, json, pathlib, re, subprocess, tempfile

here = pathlib.Path(__file__).parent
args = argparse.ArgumentParser()
args.add_argument("--gal", required=True)
args.add_argument("--with", dest="agent", default="claude", choices=["claude", "codex"])
args.add_argument("--model")
args.add_argument("--out")
args = args.parse_args()


def run(project):
    with tempfile.TemporaryDirectory() as root:
        for name, text in project["files"].items():
            path = pathlib.Path(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        model = ["--model", args.model] if args.model else []
        out = subprocess.run([args.gal, "suggest", root, "--conflicts", "--with", args.agent, *model], capture_output=True, text=True, timeout=600)
    if out.returncode:
        raise RuntimeError(f"{project['name']}: {out.stderr.strip()}")
    # A pair is printed as two lines, "file:line  words", after its number.
    shown = lambda line: re.sub(r"^\s*(\d+\s+)?", "", line)
    found, lines = [], out.stdout.splitlines()
    for n, line in enumerate(lines):
        if re.match(r"^\s*\d+  \S+:\d+  ", line):
            found.append([shown(line), shown(lines[n + 1])])
    words = lambda shown_line: re.sub(r"^\S+:\d+\s+", "", shown_line)
    planted = [frozenset(words_of(x) for x in pair) for pair in project["planted"]]
    hits = [frozenset(words(x) for x in pair) for pair in found]
    cost = re.search(r"\$([0-9.]+) at list prices", out.stdout)
    return {"name": project["name"], "planted": len(planted), "found": sum(1 for p in planted if p in hits), "other": [pair for pair, h in zip(found, hits) if h not in planted],
            "cost": float(cost[1]) if cost else None}


def words_of(line):
    """A line as gal prints it: without the dash that begins it."""
    text = line.strip().lstrip("-* ")
    return line.strip() if text.startswith(".") else text


with concurrent.futures.ThreadPoolExecutor(4) as pool:
    rows = list(pool.map(run, json.load(open(here / "projects.json"))))
costs = [r["cost"] for r in rows if r["cost"] is not None]
result = {"date": datetime.date.today().isoformat(), "agent": args.agent, "model": args.model or "the agent's own", "projects": len(rows),
          "planted": sum(r["planted"] for r in rows), "found": sum(r["found"] for r in rows), "other pairs": sum(len(r["other"]) for r in rows),
          "cost at list prices": round(sum(costs), 2) if costs else None, "rows": rows}
for r in rows:
    print(f"{r['name']:12} planted {r['planted']}  found {r['found']}  other {len(r['other'])}", *(" | ".join(pair) for pair in r["other"]), sep="\n    " if r["other"] else "  ")
print({k: v for k, v in result.items() if k != "rows"})
if args.out:
    pathlib.Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
