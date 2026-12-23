#!/usr/bin/env python3
"""Finds decisions with a closed choice in real instruction files, by written patterns and without a model.

    python3 study/find.py RAW OUT.json     RAW: the folder with popular.json and ordinary.json. OUT names projects: keep it private."""
import json, pathlib, re, sys
C = r"(?:^|[\s`$(\"'])"  # where a command can start
# kind: (what is asked, {choice: pattern}). A project counts for a kind when its instruction files match exactly one of the choices.
KINDS = {
    "JavaScript package manager": ("Which package manager do its instructions tell people to use?", {
        "npm": C + r"npm (?:install|ci|run|test|i)\b", "pnpm": C + r"pnpm\b", "yarn": C + r"yarn\b", "bun": C + r"bunx? (?:install|run|test|add|x)\b"}),
    "Python tool": ("Which tool do its instructions tell people to use to install and run Python code?", {
        "uv": C + r"uvx? (?:run|sync|pip|add|tool|venv|lock)\b", "poetry": C + r"poetry (?:install|run|add)\b", "pip": C + r"(?:python3? -m )?pip3? install\b", "conda": C + r"(?:conda|mamba) (?:install|activate|env|create)\b"}),
    "JavaScript test runner": ("Which test runner do its instructions name?", {"vitest": r"(?i)\bvitest\b", "jest": r"(?i)\bjest\b", "mocha": r"(?i)\bmocha\b", "node:test": r"node:test|node --test\b", "bun test": C + r"bun test\b"}),
    "Indentation": ("Which indentation do its instructions ask for?", {
        "2 spaces": r"(?i)\b(?:2|two)[- ]spaces?\b", "4 spaces": r"(?i)\b(?:4|four)[- ]spaces?\b", "tabs": r"(?i)\b(?:use|with|by|uses|indent\w*:?) (?:hard |real )?tabs\b|\btabs (?:for indentation|, not spaces|not spaces|, never spaces)|\btab[- ]indent"}),
    "Quotes": ("Which quotes do its instructions ask for in code?", {"single": r"(?i)\bsingle[- ]quot", "double": r"(?i)\bdouble[- ]quot"}),
    "Line length": ("Which longest line, in characters, do its instructions give?", {
        n: rf"(?i)(?:line[- ]?(?:length|width|limit)|print ?width|max(?:imum)?[- ](?:line|width|len\w*)|\bcolumns?\b|\bwrap\w*)[^\n.]{{0,30}}\b{n}\b|\b{n}[- ](?:char\w*|col\w*)[^\n.]{{0,20}}(?:line|limit|max|wide|width)" for n in ("79", "80", "88", "100", "120")}),
}


NOT = re.compile(r"(?i)\b(?:not|never|no|don't|avoid|instead of|rather than|without)\b[^.;:\n]{0,25}$")


def names(text, pattern):
    """Whether the text names this choice, and not only to forbid it."""
    return any(not NOT.search(text[max(0, m.start() - 40):m.start() + 1]) for m in re.finditer(pattern, text, re.M))


def main(raw, out):
    found = []
    for sample in ("popular", "ordinary"):
        for p in json.loads((pathlib.Path(raw) / f"{sample}.json").read_text()):
            text = "\n".join(p["texts"].values())
            for kind, (_, choices) in KINDS.items() if text else ():
                named = [c for c, pattern in choices.items() if names(text, pattern)]
                if len(named) == 1: found.append({"sample": sample, "project": p["name"], "language": p["language"], "files": sorted(p["root"]), "kind": kind, "choice": named[0]})
    pathlib.Path(out).write_text(json.dumps(found, indent=0) + "\n")
    for kind in KINDS:
        mine = [f["choice"] for f in found if f["kind"] == kind]; print(f"{kind}: {len(mine)}", {c: mine.count(c) for c in KINDS[kind][1]})


if __name__ == "__main__": main(*sys.argv[1:])
