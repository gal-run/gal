#!/usr/bin/env python3
"""Write the tables and the numbers of the paper from the data, so that no result is typed by hand.

  python3 -I paper/make_tables.py DATA_DIR OUT_DIR

Reads projects-20261220.json, results-20261220.json, results-sensitivity-20261220.json, gal-20261220.json and gal-after-guide-20261220.json
from DATA_DIR; writes tables.tex (the table bodies) and numbers.tex (one \\newcommand for each number the prose quotes). Standard library only.
"""
from __future__ import annotations

import json
import os
import sys



def num(x, places=2):
    return "n/a" if x is None else f"{x:.{places}f}"


def pct(x, places=1):
    return "n/a" if x is None else f"{100 * x:.{places}f}\\%"


def tex(s: str) -> str:
    return s.replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")


def load(data_dir: str, name: str):
    with open(os.path.join(data_dir, name), encoding="utf-8") as fh:
        return json.load(fh)


def project_rows(records: list[dict]) -> str:
    rows = []
    for r in sorted(records, key=lambda r: (r["stratum"], r["name"])):
        f = r["flow"]
        rows.append(" & ".join([tex(r["name"]), r["stratum"], str(r["count"]), pct(f["arrival"], 0), num(f["return_rate"]), str(f["cohort"]), pct(f["concentration"], 0)]) + " \\\\")
    return "\n".join(rows) + "\n"


def verdict_rows(res: dict) -> str:
    h1, h2, h3, h4, h5 = (res[h] for h in ("H1", "H2", "H3", "H4", "H5"))
    yes = lambda b: "supported" if b else "not supported"  # noqa: E731
    return "\n".join([
        f"H1 & written minimum & {yes(h1['supported'])} & README and licence {pct(h1['readme_and_license'], 1)}, guide {pct(h1['contributing'], 1)}, conduct {pct(h1['conduct'], 1)}, "
        f"owners {pct(h1['owners'], 1)}, environment {pct(h1['environment'], 1)} \\\\",
        f"H2 & writing it down, return & {yes(h2['supported'])} & $\\rho$ = {num(h2['rho'], 3)} over {h2['projects']} projects, interval {num(h2['interval95'][0], 3)} to {num(h2['interval95'][1], 3)} \\\\",
        f"H3 & a newcomer rarely stays & {yes(h3['supported'])} & median return {num(h3['median_return_rate'])} \\\\",
        f"H4 & work concentrates & {yes(h4['supported'])} & {pct(h4['share_with_top_tenth_at_least_half'], 1)} of projects \\\\",
        f"H5 & the new write less down & {yes(h5['supported'])} & medians {h5['median_count_A']} (A) and {h5['median_count_D']} (D) \\\\"]) + "\n"


def sensitivity_rows(var: dict) -> str:
    names = {"registered": "registered", "S1_deeper": "S1 deeper", "S2_committers_left_out": "S2 committers out", "S3_addresses_folded": "S3 addresses folded"}
    rows = []
    for key, label in names.items():
        v = var[key]
        verdicts = " & ".join("yes" if v[h]["supported"] else "no" for h in ("H1", "H2", "H3", "H4", "H5"))
        rows.append(f"{label} & {verdicts} & {num(v['H2']['rho'], 3)} & {num(v['H3']['median_return_rate'], 3)} & {v['H5']['median_count_A']} / {v['H5']['median_count_D']} \\\\")
    return "\n".join(rows) + "\n"


def gal_rows(gal: dict, after: dict) -> str:
    present = lambda x: ", ".join(sorted(a.replace("_", " ") for a, v in x["artifacts"].items() if v)) or "none"  # noqa: E731
    return "\n".join([
        f"public main & {gal['public_main']['count']} & {tex(present(gal['public_main']))} \\\\",
        f"with the open pull requests (registered count) & {gal['public_with_open_prs']['count']} & {tex(present(gal['public_with_open_prs']))} \\\\",
        f"after the guide gained one sentence & {after['public_with_open_prs']['count']} & {tex(present(after['public_with_open_prs']))} \\\\",
        f"closed monorepo (present or not, never a path) & {gal['closed_monorepo']['count']} & {tex(present(gal['closed_monorepo']))} \\\\"]) + "\n"


def numbers(records: list[dict], res: dict, var: dict, gal: dict, after: dict) -> str:
    by = {r["name"]: r for r in records}
    rates = [(r["flow"]["return_rate"], r["name"]) for r in records if r["flow"]["return_rate"] is not None]
    lo, hi = min(rates), max(rates)
    arrivals = [r["flow"]["arrival"] for r in records]
    m = {
        "HoneReadme": pct(res["H1"]["readme_and_license"], 1), "HoneGuide": pct(res["H1"]["contributing"], 1), "HoneConduct": pct(res["H1"]["conduct"], 1),
        "HoneOwners": pct(res["H1"]["owners"], 1), "HoneEnv": pct(res["H1"]["environment"], 1),
        "HtwoRho": num(res["H2"]["rho"], 3), "HtwoLow": num(res["H2"]["interval95"][0], 3), "HtwoHigh": num(res["H2"]["interval95"][1], 3), "HtwoN": str(res["H2"]["projects"]),
        "HthreeMedian": num(res["H3"]["median_return_rate"]), "HfourShare": pct(res["H4"]["share_with_top_tenth_at_least_half"], 1),
        "HfiveA": str(res["H5"]["median_count_A"]), "HfiveD": str(res["H5"]["median_count_D"]), "CorpusMedian": str(res["count_median"]),
        "ReturnMin": num(lo[0]), "ReturnMinName": tex(lo[1]), "ReturnMax": num(hi[0]), "ReturnMaxName": tex(hi[1]),
        "ArrivalAbove": str(sum(1 for a in arrivals if a > 0.5)), "Projects": str(len(records)),
        "KernelReturn": num(by["linux"]["flow"]["return_rate"]), "KernelCount": str(by["linux"]["count"]),
        "SoneRho": num(var["S1_deeper"]["H2"]["rho"], 3), "SoneLow": num(var["S1_deeper"]["H2"]["interval95"][0], 3), "SoneHigh": num(var["S1_deeper"]["H2"]["interval95"][1], 3),
        "SoneConduct": pct(var["S1_deeper"]["H1"]["conduct"], 1), "SoneOwners": pct(var["S1_deeper"]["H1"]["owners"], 1),
        "SoneFiveA": str(var["S1_deeper"]["H5"]["median_count_A"]), "SoneFiveD": str(var["S1_deeper"]["H5"]["median_count_D"]),
        "SthreeRho": num(var["S3_addresses_folded"]["H2"]["rho"], 3), "SthreeMedian": num(var["S3_addresses_folded"]["H3"]["median_return_rate"], 3),
        "GalMain": str(gal["public_main"]["count"]), "GalPrs": str(gal["public_with_open_prs"]["count"]), "GalAfter": str(after["public_with_open_prs"]["count"]),
        "GalClosed": str(gal["closed_monorepo"]["count"]),
    }
    return "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    data_dir, out = argv
    records, res = load(data_dir, "projects-20261220.json"), load(data_dir, "results-20261220.json")
    var, gal, after = load(data_dir, "results-sensitivity-20261220.json"), load(data_dir, "gal-20261220.json"), load(data_dir, "gal-after-guide-20261220.json")
    os.makedirs(out, exist_ok=True)
    tables = {"projects": project_rows(records), "verdicts": verdict_rows(res), "sensitivity": sensitivity_rows(var), "gal": gal_rows(gal, after)}
    with open(os.path.join(out, "tables.tex"), "w", encoding="utf-8") as fh:
        for name, body in tables.items():
            fh.write(f"\\newcommand{{\\rows{name.capitalize()}}}{{%\n{body}}}\n")
    with open(os.path.join(out, "numbers.tex"), "w", encoding="utf-8") as fh:
        fh.write(numbers(records, res, var, gal, after))
    print("tables and numbers written to", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
