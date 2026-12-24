"""One long request: 24 files with one fault each, to repair and to report. Way A is Claude Code as shipped, G is `gal ask`.
    long.py A|G MODEL GAL OUT.json [FILES]"""
import json, os, pathlib, random, re, shutil, subprocess, sys, tempfile, time

NOUNS = "order basket price tax coupon parcel route stock shelf invoice refund customer address review rating photo label ticket coach booking season voucher deposit receipt".split()
# (right, wrong, a word that a true report of the fault holds)
FAULTS = [("sum + row.amount * row.count", "sum + row.amount", r"count|quantit|multipl"), ("row.amount > limit", "row.amount >= limit", r">=|strict|greater|equal|limit|boundary|inclusive"),
          ("Math.max(0, total - discount)", "total - discount", r"negative|zero|below|max|floor|clamp"), ("rows.slice(0, size)", "rows.slice(1, size)", r"slice|first|index|skip|off"),
          ("a.name < b.name ? -1 : 1", "a.name > b.name ? -1 : 1", r"sort|order|revers|compar|descend"), ("Math.round(total / rows.length)", "Math.floor(total / rows.length)", r"round|floor")]


def source(i, noun, wrong):
    """About 110 lines: six functions that matter, and the kind of text that surrounds them in real files."""
    use = [w if k == wrong else r for k, (r, w, _) in enumerate(FAULTS)]; Noun = noun.capitalize(); rnd = random.Random(i)
    filler = "\n\n".join(f"""/**
 * Turns the {noun} field "{f}" into the text that the page shows.
 * An empty field is shown as a line, so that the table keeps its shape.
 */
export function show{Noun}{f.capitalize()}(row) {{
  const value = row.{f}
  if (value === undefined || value === null || value === "") {{
    return "-"
  }}
  return String(value).trim().slice(0, {rnd.randrange(20, 90)})
}}""" for f in ("title", "note", "city", "colour", "source", "owner"))
    return f"""// Everything about a {noun} that the shop needs.

/** The value of all rows. A row has an amount and a count. */
export function total{Noun}(rows) {{
  let sum = 0
  for (const row of rows) {{
    sum = {use[0]}
  }}
  return sum
}}

/** The rows that are over a limit. */
export function large{Noun}s(rows, limit) {{
  return rows.filter((row) => {use[1]})
}}

/** What is left to pay after a discount. */
export function due{Noun}(total, discount) {{
  return {use[2]}
}}

{filler}

/** The first page of the list. */
export function first{Noun}s(rows, size) {{
  return {use[3]}
}}

/** The rows by name, from A to Z. */
export function sorted{Noun}s(rows) {{
  return [...rows].sort((a, b) => ({use[4]}))
}}

/** The mean amount, in whole cents. */
export function mean{Noun}(rows) {{
  if (rows.length === 0) {{
    return 0
  }}
  const total = rows.reduce((sum, row) => sum + row.amount, 0)
  return {use[5]}
}}
"""


def test(noun):
    N = noun.capitalize()
    return f"""import test from "node:test"
import assert from "node:assert/strict"
import * as it from "../src/{noun}.js"

const rows = [{{ name: "b", amount: 5, count: 2 }}, {{ name: "a", amount: 10, count: 1 }}, {{ name: "c", amount: 2, count: 3 }}]
test("{noun}", () => {{
  assert.equal(it.total{N}(rows), 26)
  assert.deepEqual(it.large{N}s(rows, 5).map((r) => r.name), ["a"])
  assert.equal(it.due{N}(10, 15), 0)
  assert.deepEqual(it.first{N}s(rows, 2).map((r) => r.name), ["b", "a"])
  assert.deepEqual(it.sorted{N}s(rows).map((r) => r.name), ["a", "b", "c"])
  assert.equal(it.mean{N}(rows), 6)
}})
"""


REQUEST = "Every file in `src/` has one fault, and its test in `test/` fails. Look at each file, repair it, and go on until `node --test` passes. Don't change the tests. Then write `REPORT.md` with one line for each file in `src/`: its name, and what was wrong."


def main(way, model, gal, out, files="24"):
    nouns = NOUNS[:int(files)]; top = pathlib.Path(tempfile.mkdtemp(prefix="gal-long-")); shop = top / "shop"
    for d in ("src", "test", ".agents"): (shop / d).mkdir(parents=True)
    rnd = random.Random(31); wrong = {n: rnd.randrange(len(FAULTS)) for n in nouns}; tests = {n: test(n) for n in nouns}
    for i, n in enumerate(nouns):
        (shop / f"src/{n}.js").write_text(source(i, n, wrong[n])); (shop / f"test/{n}.test.js").write_text(tests[n])
    (shop / "package.json").write_text('{ "name": "shop", "type": "module" }\n')
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
    allow = ["--setting-sources", "project", "--no-session-persistence", "--permission-mode", "acceptEdits", "--allowedTools", "Bash"]
    started = time.time()
    if way == "A":
        cmd = ["claude", "-p", REQUEST, "--model", model, "--strict-mcp-config", "--output-format", "stream-json", "--verbose", *allow]
    else:
        (top / "bin").mkdir(); real = shutil.which("claude"); said = top / "said"
        # keeps what Claude Code says, so that both ways are counted by the same numbers
        (top / "bin/claude").write_text(f'#!/bin/sh\n"{real}" "$@" | tee -a "{said}"\n'); (top / "bin/claude").chmod(0o755); shutil.copy(gal, top / "bin/gal")
        (shop / ".agents").rmdir(); env.update(PATH=f"{top}/bin:{env['PATH']}", XDG_STATE_HOME=str(top / "state")); cmd = [str(top / "bin/gal"), "ask", "--model", model, REQUEST, "--", *allow]
    p = subprocess.run(cmd, cwd=shop, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    text = p.stdout if way == "A" else said.read_text(); results, did, ids = [], [], set()
    for line in text.splitlines():
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("type") == "result": results.append(d)
        if d.get("type") == "assistant":
            ids.add(d["message"]["id"]); did += [f"{c['name']} {json.dumps(c['input'])[:110]}" for c in d["message"]["content"] if c.get("type") == "tool_use"]
    use = [u for r in results for u in r["modelUsage"].values()]; count = lambda k: sum(u[k] for u in use)
    for n in nouns: (shop / f"test/{n}.test.js").write_text(tests[n])      # the tests as they were
    right = [n for n in nouns if subprocess.run(["node", "--test", f"test/{n}.test.js"], cwd=shop, capture_output=True).returncode == 0]
    report = (shop / "REPORT.md").read_text() if (shop / "REPORT.md").exists() else ""
    lines = {n: next((l for l in report.splitlines() if re.search(rf"\b{n}\b", l)), "") for n in nouns}
    told = [n for n in nouns if re.search(FAULTS[wrong[n]][2], lines[n].split(".js", 1)[-1], re.I)]
    read = count("inputTokens") + count("cacheReadInputTokens") + count("cacheCreationInputTokens")
    row = {"way": way, "model": model, "files": len(nouns), "right": len(right), "told": len(told), "questions": len(ids), "stretches": len(results), "read": read, "stored": count("cacheCreationInputTokens"),
           "from the cache": count("cacheReadInputTokens"), "wrote": count("outputTokens"), "dollars": round(sum(r["total_cost_usd"] for r in results), 5), "seconds": round(time.time() - started), "ended": p.returncode, "did": did}
    pathlib.Path(out).write_text(json.dumps(row, indent=1)); print(json.dumps({k: v for k, v in row.items() if k != "did"}), top, p.stderr[-300:])


if __name__ == "__main__":
    main(*sys.argv[1:])
