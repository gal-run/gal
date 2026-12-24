"""Tests the tests: a right solution passes each of them, and a wrong one doesn't. No model is asked."""
import json, pathlib, subprocess, tempfile
import long, session, work

RIGHT = {
    "roomsLeft": "(r, b) => { if (r < 0) throw 1; return Math.max(0, r - b.reduce((s, x) => s + x.rooms, 0)) }", "lateFee": "(d) => { if (d < 0) throw 1; return Math.max(0, d - B) * A }",
    "cheapest": "(l) => { if (!Array.isArray(l)) throw 1; return l.reduce((m, x) => (!m || x.price < m.price ? x : m), undefined)?.shop }", "orderCode": "(y, n) => { if (n < 0) throw 1; return y + '-' + String(n).padStart(4, '0') }",
    "stars": "(l) => { if (!Array.isArray(l)) throw 1; return l.length ? Math.round(l.reduce((s, x) => s + x, 0) / l.length * 10) / 10 : 0 }", "packs": "(n) => { if (n < 0) throw 1; return Math.ceil(n / B) }",
    "openNow": "(h) => { if (h < 0 || h > 23) throw 1; return h >= B && h < 19 }", "withoutDoubles": "(l) => { if (!Array.isArray(l)) throw 1; return [...new Set(l)] }",
    "totalByMonth": "(l) => { if (!Array.isArray(l)) throw 1; const o = {}; for (const p of l) o[p.date.slice(0, 7)] = (o[p.date.slice(0, 7)] ?? 0) + p.amount; return o }", "minutesText": "(m) => { if (m < 0) throw 1; const h = Math.floor(m / 60); return (h ? h + ' h ' : '') + m % 60 + ' min' }"}
MORE = {"discounted": "(rows, p) => rows.map((r) => ({ ...r, amount: Math.round(r.amount * (100 - p) / 100) }))", "biggest": "(rows) => rows.reduce((b, r) => (!b || r.amount * r.count > b.amount * b.count ? r : b), undefined)?.name"}
node = lambda cwd, *a: subprocess.run(["node", *a], cwd=cwd, capture_output=True, text=True)

with tempfile.TemporaryDirectory() as folder:
    top = pathlib.Path(folder); [(top / d).mkdir() for d in ("src", "test")]; (top / "package.json").write_text('{"type":"module"}')
    # forty short requests
    rows = work.tasks(40, named=False, kinds=work.NEW); (top / "tests.json").write_text(json.dumps(rows)); (top / "judge.mjs").write_text(work.JUDGE)
    def judged(change):
        for i, r in enumerate(rows):
            turn = i // 10; (top / f"src/{r['file']}.js").write_text(f"const A = {100 + 50 * (turn + i % 3)}, B = {7 + turn}\nexport const {r['name']} = {change(RIGHT[work.NEW[i % 10][0]])}\n" + (f"export const label = () => {json.dumps(r['label'])}\n" if r["label"] else ""))
        return len(json.loads(node(top, "judge.mjs", "tests.json", str(top)).stdout))
    assert judged(lambda s: s) == 40 and judged(lambda s: "() => 'x'") == 0
    # the long job and the session: every fault is found, and the healthy file passes
    N = long.NOUNS[0]; (top / f"test/{N}.test.js").write_text(long.test(N))
    for wrong in range(-1, len(long.FAULTS)):
        (top / f"src/{N}.js").write_text(long.source(0, N, wrong)); assert (node(top, "--test", f"test/{N}.test.js").returncode == 0) == (wrong < 0), wrong
    asked = session.requests(40, long.NOUNS, {}); new = [r for r in asked if r[0].startswith("Add")]; assert len(asked) == 40 and len(new) == 16
    for text, n, check in new:
        name = text.split("`")[1]; body = next(b for k, b in MORE.items() if name.startswith(k)); (top / "test/judge.test.js").write_text(check)
        for code, passes in ((body, True), ("() => undefined", False)):
            (top / f"src/{n}.js").write_text(long.source(0, n, -1) + f"\nexport const {name} = {code}\n"); assert (node(top, "--test", "test/judge.test.js").returncode == 0) == passes, name
print("the tests find what is wrong, and pass what is right")
