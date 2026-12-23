#!/usr/bin/env python3
"""Which instruction files reach each of six clients, from question 008, as one rule per client that a program can apply.

Question 008 started six clients in four folders of 128 small projects and recorded which files reached the client, in order. This
script writes one rule per client that gives every one of those observations, and checks it against all of them. It also checks what
questions 009, 011 and 012 counted from the same observations, computed from the rules alone.

  python3 scripts/loading.py build   write 008-behavioral-conformance/data/loading-20261215.json
  python3 scripts/loading.py check   rebuild in memory, compare with the file, every observation, and the counts of 009, 011 and 012

A rule holds for what was observed: three file names, folders up to two levels deep, one version of each client, on Linux. For Kimi CLI
the study saw a long file cut and did not measure where the cut starts, so the table says only at which size it was seen.

Standard library only. Run from research/agent-configuration.
"""
import hashlib
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTION = os.path.join(HERE, "..", "008-behavioral-conformance")
OBSERVED = os.path.join(QUESTION, "data", "observations-20261215.jsonl")
OUT = os.path.join(QUESTION, "data", "loading-20261215.json")
CHAINS = os.path.join(HERE, "..", "011-configuration-evolution", "data", "chains-20261215.json")

A, O, C = "AGENTS.md", "AGENTS.override.md", "CLAUDE.md"
# files: the names, first choice first. pick: "first" takes one name in each folder, "each" takes every name once.
# folders: "down" goes from the project's root to the start folder; "start-then-root" looks only in those two. order: how the texts are joined.
# bytes: the total after which text is cut, or null. cut_seen_at: a size at which the study saw a cut without measuring its start.
CLIENTS = [
    {"mode": "codex", "agent": "openai-codex", "name": "Codex CLI", "version": "0.177.4", "observed": "the first request", "files": [O, A], "pick": "first", "folders": "down", "order": "folder", "bytes": 32768, "cut_seen_at": None, "only_if": None},
    {"mode": "pi", "agent": "pi", "name": "Pi", "version": "1.10.0", "observed": "the project context loader", "files": [O, A, C], "pick": "first", "folders": "down", "order": "folder", "bytes": None, "cut_seen_at": None, "only_if": None},
    {"mode": "kimi", "agent": "kimi-code-cli", "name": "Kimi CLI", "version": "1.52.0", "observed": "the merged text", "files": [A], "pick": "first", "folders": "down", "order": "folder", "bytes": None, "cut_seen_at": 40000, "only_if": None},
    {"mode": "vibe", "agent": "mistral-vibe", "name": "Mistral Vibe", "version": "3.2.3", "observed": "the trusted walk", "files": [A], "pick": "first", "folders": "down", "order": "folder", "bytes": None, "cut_seen_at": None, "only_if": None},
    {"mode": "openhands", "agent": "openhands", "name": "OpenHands SDK", "version": "1.71.1", "observed": "the unconditional project skills", "files": [A, C], "pick": "each", "folders": "start-then-root", "order": "folder", "bytes": None, "cut_seen_at": None, "only_if": None},
    {"mode": "gemini", "agent": "gemini-cli", "name": "Gemini CLI", "version": "0.73.0", "observed": "the configured memory", "files": [A], "pick": "first", "folders": "down", "order": "path", "bytes": None, "cut_seen_at": None, "only_if": "its settings name AGENTS.md; by default it read none of these files"},
]
SITES = [A, O, C, "src/" + A, "src/sample/" + A, "src/sample/" + O, "src/sample/" + C]
STARTS = ["", "src", "src/sample", "tests"]


def reads(client, present, start):
    """The files that reach a client started in `start`, in order. This is the whole rule."""
    parts = start.split("/") if start else []
    folders = [start, ""] if client["folders"] == "start-then-root" else ["/".join(parts[:i]) for i in range(len(parts) + 1)]
    found, taken = [], set()
    for folder in dict.fromkeys(folders):
        for name in client["files"]:
            path = f"{folder}/{name}" if folder else name
            if path in present and not (client["pick"] == "each" and name in taken):
                found.append(path)
                taken.add(name)
                if client["pick"] == "first":
                    break
    return sorted(found) if client["order"] == "path" else found


def build():
    return {
        "question": "008",
        "observed_on": "2026-12-15",
        "source": "data/" + os.path.basename(OBSERVED),
        "source_sha256": hashlib.sha256(open(OBSERVED, "rb").read()).hexdigest(),
        "note": "One rule per client that gives every observation of the study. Written by scripts/loading.py; never edited by hand.",
        "clients": [{k: v for k, v in c.items() if k != "mode"} for c in CLIENTS],
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def layout(mask):
    return {site for i, site in enumerate(SITES) if mask >> i & 1}


def expected(client, case, start):
    """What the rule says for one observation, as the study writes it: digits for the sites, 7 for GEMINI.md, 8 for the end of a long file."""
    moved = {p: p.replace("src", "0src", 1) for p in SITES} if case == "lexical" else {p: p for p in SITES}
    present = {moved[p] for p in layout(case if isinstance(case, int) else {"lexical": 25, "large-root": 17, "large-leaf": 17}[case])}
    found = reads(client, present, start.replace("src", "0src", 1) if case == "lexical" else start)
    digit = {moved[p]: str(i) for i, p in enumerate(SITES)}
    long = {"large-root": A, "large-leaf": "src/sample/" + A}.get(case)
    if client["cut_seen_at"] and long in found:  # Kimi: the deepest file is served first, and a long one loses its end
        found = found[found.index(long):]
        return "".join(digit[p] for p in found)
    if client["bytes"] and long in found:  # Codex: the total is counted from the root, and nothing follows the cut
        return "".join(digit[p] for p in found[:found.index(long) + 1])
    return "".join(digit[p] + ("8" if p == long else "") for p in found)


def check():
    table, problems, compared = build(), [], 0
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the rules give: run build")
    for run in map(json.loads, open(OBSERVED, encoding="utf-8")):
        client = next((c for c in CLIENTS if c["mode"] == run["mode"]), None)
        for row in run["rows"] if client else []:
            if row["mask"] in ("native", "mixed"):  # GEMINI.md is outside the three names
                continue
            compared += 1
            want = expected(client, row["mask"], STARTS[row["cwd"]])
            if want != row["tags"]:
                problems.append(f"{client['name']}, layout {row['mask']}, from {STARTS[row['cwd']] or 'the root'}: observed {row['tags']!r}, the rule gives {want!r}")
    if compared != 6 * 2 * (128 + 3) * 4:
        problems.append(f"{compared} observations compared")
    view = {(c["mode"], m): [reads(c, layout(m), s) for s in STARTS] for c in CLIENTS for m in range(128)}
    modes = [c["mode"] for c in CLIENTS]
    same = sum(view[a, m] == view[b, m] for a, b in itertools.permutations(modes, 2) for m in range(128))
    if same != 1352:
        problems.append(f"009 counts 1,352 of 3,840 cases that survive a copy, the rules give {same}")
    seen = lambda mode, m: set().union(*view[mode, m])  # 012: what a client reads now, and what it can read once other files are deleted
    alone = {(mode, i) for mode in modes for i in range(7) if view[mode, 1 << i] != [[]] * 4}
    now = {mode: sum(len(seen(mode, m)) for m in range(128)) for mode in modes}
    later = {mode: sum((mode, i) in alone for m in range(128) for i in range(7) if m >> i & 1) for mode in modes}
    if now != dict(zip(modes, (256, 288, 192, 192, 320, 192))) or later != dict(zip(modes, (320, 448, 192, 192, 320, 192))):
        problems.append(f"012's counts per client are not what the rules give: {now} {later}")
    limit = next(c["bytes"] for c in CLIENTS if c["mode"] == "codex")  # 011: too long together, although no file is too long alone
    together = json.load(open(CHAINS, encoding="utf-8"))["cumulative_only"]
    if not together or not all(max(sizes) <= limit < sum(sizes) for _, _, sizes in together):
        problems.append(f"011's chains that are only too long together do not fit the limit of {limit}: {together}")
    groups = [g for n in range(1, 7) for g in itertools.combinations(modes, n)]
    total = [sum(len(set().union(*(seen(mode, m) for mode in g))) for g in groups for m in range(128)), sum(any((mode, i) in alone for mode in g) for g in groups for m in range(128) for i in range(7) if m >> i & 1)]
    if total != [22656, 24384]:
        problems.append(f"012 counts 22,656 and 24,384 over 63 groups, the rules give {total}")
    print(f"{compared} observations; {same} of 3840 cases survive a copy (009); files needed now {now}, after deletions {later} (012)")
    for p in problems[:12]:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(dump(build()))
        sys.exit(check())
    if sys.argv[1:] == ["check"]:
        sys.exit(check())
    sys.exit(__doc__)
