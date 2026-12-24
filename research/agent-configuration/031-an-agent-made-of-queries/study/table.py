#!/usr/bin/env python3
"""Every table of README.md, from data/. With --check, says whether README.md holds each of them."""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
load = lambda name: json.loads((HERE / f"data/{name}.json").read_text())
row = lambda *cells: "| " + " | ".join(str(c) for c in cells) + " |"
head = lambda *cells: row(*cells) + "\n" + "|---" * len(cells) + "|"
times = lambda a, b: f"{a / b:.1f}"


def job(file):
    return "\n".join([head("run", "way", "repaired", "named rightly in the report", "questions", "tokens read", "price")] + [row(r["run"], r["way"], f"{r['right']} of 24", f"{r['told']} of 24", r["questions"], f"{r['read']:,}", f"${r['dollars']:.4f}") for r in load(file)])


def tables():
    s = {r["way"]: r for r in load("session")}; tens = lambda r: [sum(r["read by each"][i:i + 10]) for i in range(0, 40, 10)]; name = {"A": "Claude Code as shipped", "G": "`gal ask`", "AC": "Claude Code, test after each change", "GC": "`gal ask`, test after each change"}
    yield "\n".join([head("", "right", "questions", "tokens read", "first ten requests", "last ten", "largest question", "price")] + [row(name[w], f"{r['right']} of {r['many']}", r["questions"], f"{r['read']:,}", f"{tens(r)[0]:,}", f"{tens(r)[-1]:,}", f"{r['largest']:,}", f"${r['dollars']:.3f}") for w, r in s.items()])
    f = [(r, "says \"it\"" if r["it"] else "", "new" if r.get("new") else "first") for r in load("forty-requests")]
    yield "\n".join([head("functions", "way", "right", "rules broken", "questions", "tokens read", "price")] + [row(", ".join(x for x in (new, it) if x), r["way"], f"{r['pass']} of {r['many']}", f"{r['broken']} of {r['of']}", r["questions"], f"{r['read']:,}", f"${r['dollars']:.3f}") for r, it, new in f])
    yield job("long")
    rows = load("tries")[1]["rows"]; ways = {"verdict": "only \"no\"", "consequence": "what is wanted instead", "guidance": "told before"}
    out = []
    for w in dict.fromkeys(r["way"] for r in rows):
        mine = [r for r in rows if r["way"] == w]; out.append(row(ways.get(w, w), f"{sum(r['right'] for r in mine)} of {len(mine)}", f"{sum(r['tries'] for r in mine if r['right']) / max(1, sum(r['right'] for r in mine)):.2f}"))
    yield "\n".join([head("what comes back", "right in the end", "tries, when right")] + out)
    r = load("real-sessions"); q = r["questions"]; mean = lambda k: r[k] // q
    yield "\n".join([head("a question holds", "tokens on average", "times less")] + [row("everything, as now", f"{mean('real'):,}", "")] + [row(t, f"{mean(k):,}", times(r["real"], r[k])) for t, k in (("the present request, and a record of the others", "turns"), ("the same, with short words and tools", "small"), ("the last steps, and a line for each before", "s8"), ("the same, with long outputs cut", "s8s"))])
    yield job("long-again")
    yield "\n".join([head("way", "right", "rules broken", "questions", "tokens read", "price")] + [row(t["way"], f"{t['pass']} of {t['many']}", f"{t['broken']} of {t['of']}", t["questions"], f"{t['read']:,}", f"${t['dollars']:.4f}") for t in load("ten-functions")])
    out = [head("pair", "way", "right", "questions", "tokens read", "of it new", "first ten requests", "last ten", "cost")]
    for r in load("raptor"):
        ten = [sum(r["read by each"][i:i + 10]) for i in (0, 30)] if r["done"] == 40 else ["", ""]
        out.append(row(r["pair"], {"P": "Raptor as it is", "R": "with the switch on"}[r["way"]], f"{r['right']} of {r['done']}", r["questions"], f"{r['read']:,}", f"{r['read'] - r['from the cache']:,}",
                       *(f"{x:,}" if x else "" for x in ten), f"{r['cost']:.0%}"))
    yield "\n".join(out)
    new = {"A": "Claude Code as shipped", "O": "asks when surprised"}
    yield "\n".join([head("", "right", "questions", "tokens read", "tokens written", "price", "seconds")] + [row(new[r["way"]], f"{r['right']} of {r['many']}", r["questions"], f"{r['read']:,}", f"{r['wrote']:,}", f"${r['dollars']:.3f}", r["seconds"]) for r in load("once")])
    out = [head("for each fault", "right", "questions", "tokens read", "tokens written", "price", "seconds")]
    for w in "AO":
        mine = [r for r in load("deep") if r["way"] == w]; mean = lambda k: sum(r[k] for r in mine) / len(mine); out.append(row(new[w], f"{sum(r['right'] for r in mine)} of {len(mine)}", f"{mean('questions'):.1f}", f"{mean('read'):,.0f}", f"{mean('wrote'):,.0f}", f"${mean('dollars'):.4f}", f"{mean('seconds'):.0f}"))
    yield "\n".join(out)
    out = [head("for each fault", "right", "questions", "tokens read", "tokens written", "price", "seconds")]
    for w, name in (("A", "Claude Code as shipped"), ("B", "Claude Code, told to think little"), ("L", "thinks when it is surprised")):
        mine = [r for r in load("less") if r["way"] == w]; mean = lambda k: sum(r[k] for r in mine) / len(mine); out.append(row(name, f"{sum(r['right'] for r in mine)} of {len(mine)}", f"{mean('questions'):.1f}", f"{mean('read'):,.0f}", f"{mean('wrote'):,.0f}", f"${mean('dollars'):.4f}", f"{mean('seconds'):.0f}"))
    yield "\n".join(out)
    out = [head("30 requests that", "`gal ask`", "right", "questions", "tokens read", "tokens written", "price", "seconds")]
    for how in ("name their file", "name no file"):
        for gal in ("0.3.2", "with parts 8 to 10"):
            mine = [r for r in load("product") if (r["requests"], r["gal"]) == (how, gal)]; sum_ = lambda k: sum(r[k] for r in mine)
            out.append(row(how, gal, f"{sum_('right')} of {sum_('many')}", sum_("questions"), f"{sum_('read'):,}", f"{sum_('wrote'):,}", f"${sum_('dollars'):.3f}", sum_("seconds")))
    yield "\n".join(out)


if __name__ == "__main__":
    if "--check" in sys.argv:
        text = (HERE / "README.md").read_text(); missing = [t for t in tables() if t not in text]; print("tables checked" if not missing else "not in README.md:\n" + "\n\n".join(missing)); sys.exit(bool(missing))
    print("\n\n".join(tables()))
