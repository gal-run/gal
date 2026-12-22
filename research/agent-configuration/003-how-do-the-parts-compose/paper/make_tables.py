#!/usr/bin/env python3
"""Write the paper's table and numbers from the study's data, so that no result is typed by hand.

  python3 paper/make_tables.py build    write tables.tex and numbers.tex
  python3 paper/make_tables.py check    fail if either differs from what the data gives

The codes coder A gave before the disagreements were settled are not a file of their own. Where settling changed one, the note column of the settled
file keeps it ("settled: B ... (A <first code>, B <code>)", or "neither coder"), so the agreement before settling is computed from there. Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import code_composition as cc  # noqa: E402
from registry import tsv_rows  # noqa: E402

CODED = DATA / "composition-coded-20261214.tsv"
CODER_B = DATA / "composition-coder-b-20261214.tsv"
CHANGED = re.compile(r"settled: (?:B|neither coder)\b.*\(A ([\w-]+), B [\w-]+\)$")
# How each way of combining reads in the table. The law and whether a control holds come from compose-20261214.json.
SAID = {
    "instruction-load": ("Several instruction files", {"concatenated": "all go to the model", "one-wins": "one is used"}),
    "instruction-conflict": ("Two instructions disagree", {"model-settles": "the model settles it", "position": "the later one wins", "stated-precedence": "one is said to win"}),
    "settings-precedence": ("One setting, several scopes", {"ordered": "highest of three or more scopes", "partial": "higher of two scopes"}),
    "list-merge": ("One list, several scopes", {"merged": "lists are combined", "replaced": "the higher list replaces the others"}),
    "permission-conflict": ("Allow and deny both match", {"deny-wins": "the strictest wins", "ordered-match": "the order of the rules decides"}),
    "managed-precedence": ("The organization sets it", {"absolute": "above every other scope", "with-exceptions": "above the others, with exceptions"}),
    "hook-combination": ("Several hooks, one event", {"all-run-any-blocks": "all run, any block wins", "all-run": "all run, how they combine is not stated", "chain": "in order, a block stops the rest"}),
    "name-collision": ("Two definitions, one name", {"scope-precedence": "one scope's is used", "error-or-both": "both are kept"}),
}


def agreement(a: dict, b: dict, of) -> tuple[str, str]:
    pairs = [(of(a[k]), of(b[k])) for k in sorted(a)]
    return f"{100 * sum(x == y for x, y in pairs) / len(pairs):.1f}\\%", f"{cc.kappa(pairs):.3f}"


def results() -> tuple[str, str]:
    rows = tsv_rows(CODED)
    a, b = {r["row"]: r["code"] for r in rows}, cc.load(str(CODER_B))
    if set(a) != set(b):
        raise SystemExit("the two coders did not code the same rows")
    first = dict(a)
    for r in rows:
        if m := CHANGED.search(r["note"]):
            first[r["row"]] = m.group(1)
    disagreements, changed = sum(first[k] != b[k] for k in a), sum(first[k] != a[k] for k in a)
    settled = sum("settled:" in r["note"] for r in rows)
    if settled != disagreements:
        raise SystemExit(f"{settled} settled rows, {disagreements} disagreements")

    count = Counter((k.split("|")[1], code) for k, code in a.items())
    lines, table = [], json.loads((DATA / "compose-20261214.json").read_text(encoding="utf-8"))
    if [d["id"] for d in table["dimensions"]] != list(SAID):
        raise SystemExit("the dimensions in the paper are not the dimensions in the data")
    silent = {}
    for d in table["dimensions"]:
        title, said = SAID[d["id"]]
        if [c["code"] for c in d["codes"]] != list(said):
            raise SystemExit(f"{d['id']}: the codes in the paper are not the codes in the data")
        silent[d["id"]] = count[d["id"], "not-documented"]
        for i, c in enumerate(d["codes"]):
            lines.append(" & ".join([title if i == 0 else "", said[c["code"]], str(count[d["id"], c["code"]]), c["law"] or "--", c["holds"] or "--"]) + " \\\\")
        lines.append(f" & not documented & {silent[d['id']]} & & \\\\\n\\addlinespace")
    lines[-1] = lines[-1].removesuffix("\n\\addlinespace")

    n = lambda d, c: count[d, c]  # noqa: E731
    yes_all, kappa_yes = agreement(first, b, cc.documented)
    codes_all, kappa_codes = agreement(first, b, lambda c: c)
    numbers = {
        "Agents": len({k.split("|")[0] for k in a}), "Dimensions": len(SAID), "Pairs": len(a), "Quotes": sum(cc.documented(c) for c in a.values()),
        "Silent": sum(silent.values()), "AgreeYes": yes_all, "KappaYes": kappa_yes, "AgreeCodes": codes_all, "KappaCodes": kappa_codes,
        "Disagreements": disagreements, "Changed": changed, "Stood": disagreements - changed,
        "AllText": n("instruction-load", "concatenated"), "WithText": n("instruction-load", "concatenated") + n("instruction-load", "one-wins"),
        "TextSilent": silent["instruction-conflict"], "ModelSettles": n("instruction-conflict", "model-settles"), "Position": n("instruction-conflict", "position"),
        "StatedText": n("instruction-conflict", "stated-precedence"),
        "Strictest": n("permission-conflict", "deny-wins"), "OrderDecides": n("permission-conflict", "ordered-match"),
        "RulesStated": n("permission-conflict", "deny-wins") + n("permission-conflict", "ordered-match"), "RulesSilent": silent["permission-conflict"],
        "Merged": n("list-merge", "merged"), "Replaced": n("list-merge", "replaced"), "ListsSilent": silent["list-merge"],
        "HooksAll": n("hook-combination", "all-run") + n("hook-combination", "all-run-any-blocks"), "HooksBlock": n("hook-combination", "all-run-any-blocks"),
        "HooksUnstated": n("hook-combination", "all-run"), "HooksChain": n("hook-combination", "chain"), "HooksSilent": silent["hook-combination"],
        "Values": n("settings-precedence", "ordered") + n("settings-precedence", "partial"), "NamesOne": n("name-collision", "scope-precedence"),
        "Narrow": sum(bool(r["stated"]) for g in table["agents"] for r in g["rules"].values()),
        "ManagedAbsolute": n("managed-precedence", "absolute"), "ManagedExceptions": n("managed-precedence", "with-exceptions"),
    }
    return "\n".join(lines) + "\n", "".join(f"\\newcommand{{\\N{k}}}{{{v}}}\n" for k, v in numbers.items())


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("build", "check"):
        print(__doc__)
        return 2
    wrong = 0
    for name, text in zip(("tables.tex", "numbers.tex"), results()):
        path = HERE / name
        if sys.argv[1] == "build":
            path.write_text(text, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            print(f"{name} does not match the data; run make_tables.py build")
            wrong = 1
    if not wrong:
        print("tables.tex and numbers.tex match the data" if sys.argv[1] == "check" else "written")
    return wrong


if __name__ == "__main__":
    raise SystemExit(main())
