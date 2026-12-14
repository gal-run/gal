"""Reconstruct archived SWE-agent initial proposals. Only ordinary exact-context source diffs qualify."""
from __future__ import annotations

import difflib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tasks", HERE / "tasks.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
F = T.F
SOURCES = {
    "s37": ("05ad61feb9c9f334dc340baea7c4f31cf7854274", "20250225_sweagent_claude-3-7-sonnet",
            "5a95ffac58a92bccdef3c4e0c0f97d9cd3f450a1d473368cac836539b3fa5590", 498),
    "s4": ("ba40c77a1291be4e95eb24305ec7c180b816bbca", "20250522_sweagent_claude-4-sonnet-20250514",
           "5769b7ac2f185436391e195e2445af26ea7787039b8c162ee21527932cb17b47", 500),
}


def archive(tag, cache):
    rev, name, sha, n = SOURCES[tag]
    url = f"https://raw.githubusercontent.com/SWE-bench/experiments/{rev}/evaluation/verified/{name}/all_preds.jsonl"
    path = F.fetch(url, cache / (name + ".jsonl"), sha)
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    assert n == len(rows) == len({r["instance_id"] for r in rows})
    return {r["instance_id"]: r.get("model_patch") or "" for r in rows}


def exact(lines, hunks):
    """Read unified diff as data. Demand old and new coordinates, lengths and every context line."""
    index = 0
    output = []
    k = 0
    while k < len(hunks):
        m = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n", hunks[k])
        if not m:
            raise T.Reject("hunk")
        a, n, b, z = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
        a -= int(n != 0)
        b -= int(z != 0)
        if not index <= a <= len(lines):
            raise T.Reject("ordering")
        output.extend(lines[index:a])
        if len(output) != b:
            raise T.Reject("position")
        k += 1
        index = a
        while k < len(hunks) and not hunks[k].startswith("@@ "):
            s = hunks[k]
            if s[:1] not in (" ", "+", "-") or not s.endswith("\n"):
                raise T.Reject("body")
            if s[0] in " -":
                if index >= len(lines) or lines[index] != s[1:]:
                    raise T.Reject("context")
                index += 1
            if s[0] in " +":
                output.append(s[1:])
            k += 1
        if index != a + n or len(output) != b + z:
            raise T.Reject("count")
    if not hunks:
        raise T.Reject("empty_hunk")
    return output + lines[index:]


def ranges(alias, before, after):
    ops = difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
    edits = []
    for op, i, j, k, l in ops:
        if op == "equal":
            continue
        if i == j:
            if i:
                i, k = i-1, k-1
            else:
                j, l = j+1, l+1
        if edits and edits[-1][1] > i:
            edits[-1][1] = j
            edits[-1][3] = l
        else:
            edits.append([i, j, k, l])
    for i, j, k, l in edits:
        text = "".join(after[k:l])
        yield [alias, i+1, j, text]


def translate(patch, task):
    if not patch:
        raise T.Reject("absent")
    allowed = {name: (alias, src) for alias, (name, src) in task["modules"].items()}
    if not patch.startswith("diff --git "):
        raise T.Reject("format")
    edits, expected = [], {}
    for chunk in re.split("(?m)^diff --git ", patch)[1:]:
        body = chunk.splitlines(keepends=True)
        match = re.fullmatch(r"a/([\w./-]+) b/\1\n", body[0])
        if not match or match[1] not in allowed or match[1] in expected:
            raise T.Reject("file_scope")
        name = match[1]
        alias, lines = allowed[name]
        offset = 1
        if len(body) > 1 and re.fullmatch(r"index [a-f0-9]+\.\.[a-f0-9]+(?: 100[67][45][45])?\n", body[1]):
            offset += 1
        if body[offset:offset+2] != ["--- a/" + name + "\n", "+++ b/" + name + "\n"]:
            raise T.Reject("header")
        out = exact(lines, body[offset+2:])
        expected[name] = "".join(out)
        edits.extend(ranges(alias, lines, out))
    text = T.canonical(edits)
    parsed, files = T.edits(text, task)
    if not parsed or files != expected:
        raise T.Reject("roundtrip")
    return text


def qualify(patch, task):
    try:
        text = translate(patch, task)
    except T.Reject as exc:
        return {"reason": str(exc), "diff": F.sha(patch.encode())}, None
    return {"reason": "qualified", "diff": F.sha(patch.encode()), "proposal": F.sha(text.encode())}, text
