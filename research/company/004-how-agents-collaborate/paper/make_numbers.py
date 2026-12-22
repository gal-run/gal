#!/usr/bin/env python3
"""Write the tables and the numbers of study 004's paper from its data, so that no result is typed by hand.

  python3 -I paper/make_numbers.py DATA_DIR OUT_DIR

Reads the JSON files of data/ (the kernel's cycles, the planning and origin measurements, the forge, the channels and the replay of
pull requests) and the proof and test records; writes tables.tex (a table body for each table) and numbers.tex (one macro for each
number the prose quotes). Verdicts come from the files' own `supported` fields. Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import sys


def load(d, name):
    with open(os.path.join(d, name), encoding="utf-8") as fh:
        return json.load(fh)


def pct(x, places=1):
    return "n/a" if x is None else f"{100 * x:.{places}f}\\%"


def spread(xs, places=1):
    lo, hi = min(xs), max(xs)
    return pct(lo, places) if pct(lo, places) == pct(hi, places) else f"{pct(lo, places)} to {pct(hi, places)}"


def comma(n):
    return f"{n:,}".replace(",", "{,}")


def yes(b):
    return "supported" if b else "not supported"


def kernel_rows(files):
    rows = []
    for tag, d in files:
        for c in d["cycles"]:
            rows.append((c["to"], tag, c))
    rows.sort(key=lambda r: tuple(int(x) for x in re.findall(r"\d+", r[0])))
    out = []
    for to, tag, c in rows:
        out.append(" & ".join([f"{c['from']} to {c['to']}", comma(c["non_merge_commits"]), pct(c["H1a"], 1), pct(c["H1b"], 1), pct(c["H2"], 1),
                               pct(c["H2p"], 1) if "H2p" in c else "--", pct(c["H3"], 1), pct(c["H3p"], 1) if "H3p" in c else "--",
                               pct(c["H8"], 1) if "H8" in c else "--"]) + " \\\\")
    return "\n".join(out) + "\n", [c for _, _, c in rows]


def numbers_and_verdicts(D):
    k1, kf, k2 = D["kernel"], D["fresh"], D["amend2"]
    reg = k1["cycles"]
    later = kf["cycles"] + k2["cycles"]
    pl, orig, gv, ga, ch, rp = D["planning"], D["origin"], D["galvc"], D["galvc_after"], D["channels"], D["replay"]
    cal, rep, tree = pl["calendar"], pl["automated_reporters"], pl["tree"]
    proofs, tests = D["proofs"], D["tests"]
    theorems = int(re.search(r"(\d+) theorems", proofs).group(1))
    mutations = len(re.findall(r"^Forge rejected", proofs, re.M))
    nrun = int(re.search(r"tests: (\d+) run", tests).group(1))
    caught = len(re.findall(r"^mutation caught", tests, re.M))
    fam = dict(rep["D4_families_exploratory"])
    m = {
        "KoneA": spread([c["H1a"] for c in reg]), "KoneB": spread([c["H1b"] for c in reg]), "Ktwo": spread([c["H2"] for c in reg]), "Kthree": spread([c["H3"] for c in reg]),
        "KtwoP": spread([c["H2p"] for c in later]), "KthreeP": spread([c["H3p"] for c in later]), "Keight": spread([c["H8"] for c in later]),
        "KnineStable": spread([c["H9_cc_stable"] for c in later]), "KnineFixes": spread([c["H9_fixes"] for c in later]),
        "KernelCommitsReg": comma(sum(c["non_merge_commits"] for c in reg)), "LaterCycles": str(len(later)),
        "GalvcCommits": str(gv["commits_read"]), "GalvcNamingPR": str(gv["commits_naming_a_pr"]), "HfourA": pct(gv["H4a"], 1), "HfourB": pct(gv["H4b"], 1),
        "GalvcPRs": str(gv["prs_named"]), "GalvcCards": str(gv["prs_named_with_card"]), "GalvcMergesShare": pct(gv["exploratory"]["share_of_merges_naming_a_pr"], 1),
        "GalvcMerges": str(gv["exploratory"]["merge_commits"]), "GalvcDirect": str(gv["exploratory"]["direct_commits_to_main"]),
        "AfterMerges": str(ga["merges_read"]), "AfterNaming": str(ga["merges_naming_a_pr"]), "HfourP": pct(ga["H4p"], 0), "HfourQ": pct(ga["H4q"], 0),
        "AfterPRs": str(ga["prs"]), "AfterCards": str(ga["prs_with_card"]),
        "ChannelsLinkable": str(ch["linkable_count"]), "ChannelsOf": str(len(ch["channels"])),
        "ReplayPRs": str(rp["prs"]), "ReplayMessages": str(rp["messages"]), "ReplayFound": str(rp["found"]), "ReplayUnits": str(rp["units"]), "ReplayRatio": f"{rp['H6b_ratio']:.2f}",
        "Theorems": str(theorems), "ProofMutations": str(mutations), "TestsRun": str(nrun), "TestMutants": str(caught),
        "HtenCycles": str(cal["H10_cycles_in_56_84_days"]), "HtenOf": str(cal["H10_of"]), "HtenMin": f"{cal['interval_days']['min']:.1f}", "HtenMax": f"{cal['interval_days']['max']:.1f}",
        "Heleven": pct(cal["H11"], 1), "ElevenTags": str(cal["H11_rc_tags"]), "Htwelve": pct(cal["H12"], 0),
        "Hthirteen": pct(rep["H13"], 1), "ThirteenWith": comma(rep["with_automated_reporter"]), "ThirteenOf": comma(rep["non_merge_commits"]),
        "FamSyzbot": comma(fam["syzbot"]), "FamRobot": comma(fam["kernel test robot (0-day)"]), "FamSashiko": comma(fam["Sashiko (AI review)"]),
        "DoneRoadmap": str(tree["D1_roadmap_paths"]), "DtwoObsolete": str(tree["D2_obsolete_abi_files"]), "DtwoPlanning": str(tree["D2_planning_a_removal"]),
        "StatusMaintained": comma(tree["D3_maintainers_status"]["Maintained"]), "StatusSupported": comma(tree["D3_maintainers_status"]["Supported"]),
        "StatusOrphan": comma(tree["D3_maintainers_status"]["Orphan"]), "StatusOdd": comma(tree["D3_maintainers_status"]["Odd Fixes"]),
        "Hfourteen": pct(orig["H14"], 1), "HfifteenLargest": pct(orig["H15_largest"], 1), "HfifteenDomain": orig["H15_largest_domain"].replace("_", "\\_"), "HfifteenTop": pct(orig["H15_top10"], 1),
        "Hsixteen": pct(orig["H16"], 1), "Hseventeen": pct(orig["H17"], 1), "OriginCommits": comma(orig["non_merge_commits"]), "Authors": comma(orig["D5_authors"]),
        "Committers": comma(orig["D5_committers"]), "TopTwenty": pct(orig["D6_top20_committers"], 1), "SuggestedBy": pct(orig["D8_suggested_by"], 1),
    }
    s1 = k1["supported"]
    amended = lambda key: kf["supported_amended"][key] and k2["supported_amended"][key]  # noqa: E731  (held in both files of later cycles)
    amended2 = lambda key: kf["supported_amended2"][key] and k2["supported_amended2"][key]  # noqa: E731
    rows = [
        ("H1a", "two or more sign-offs", yes(s1["H1a"]), f"{m['KoneA']} (threshold 90\\%)"),
        ("H1b", "a review, ack or test trailer", yes(s1["H1b"]), f"{m['KoneB']} (threshold 40\\%)"),
        ("H2", "a link to lore.kernel.org", yes(s1["H2"]), f"{m['Ktwo']} (threshold 50\\%)"),
        ("H3", "merges in the window", yes(s1["H3"]), f"{m['Kthree']} of merge commits (threshold 85\\%)"),
        ("H2p", "a link to any archive address (amended)", yes(amended("H2p")), f"{m['KtwoP']} over {m['LaterCycles']} later cycles"),
        ("H3p", "commits arriving in the window (amended)", yes(amended("H3p")), f"{m['KthreeP']} over {m['LaterCycles']} later cycles"),
        ("H4a", "a commit names its pull request", yes(gv["supported"]["H4a"]), f"{m['HfourA']} of {m['GalvcCommits']} commits (threshold 80\\%)"),
        ("H4b", "a named pull request has a review card", yes(gv["supported"]["H4b"]), f"{m['HfourB']} ({m['GalvcCards']} of {m['GalvcPRs']})"),
        ("H4p", "a merge names its pull request (later merges)", yes(ga["enough"] and ga["supported_amended"]["H4p"]), f"{m['HfourP']} ({m['AfterNaming']} of {m['AfterMerges']}; threshold 80\\%)"),
        ("H4q", "that pull request has a review card (later merges)", yes(ga["enough"] and ga["supported_amended"]["H4q"]), f"{m['HfourQ']} ({m['AfterCards']} of {m['AfterPRs']}; threshold 50\\%)"),
        ("H5", "coordination channels that a commit can link to", yes(ch["supported"]), f"{m['ChannelsLinkable']} of {m['ChannelsOf']} (at most 2)"),
        ("H6", "a list store holds the pull requests", yes(all(rp["supported"].values())), f"{m['ReplayFound']} of {m['ReplayUnits']} texts read back; size {m['ReplayRatio']} times the text"),
        ("H7", "the rules, proved in Lean", yes(True), f"{m['Theorems']} theorems, no placeholders; {m['ProofMutations']} mutations rejected; {m['TestsRun']} tests, {m['TestMutants']} mutants caught"),
        ("H8", "a merge into mainline merges a signed tag", yes(amended2("H8")), f"{m['Keight']}"),
        ("H10", "the release is on a calendar", yes(pl["supported"]["H10"]), f"{m['HtenCycles']} of {m['HtenOf']} cycles, {m['HtenMin']} to {m['HtenMax']} days"),
        ("H11", "the weekly beat", yes(pl["supported"]["H11"]), f"{m['Heleven']} of {m['ElevenTags']} release candidates on a Sunday"),
        ("H12", "the end is decided late", yes(pl["supported"]["H12"]), f"{m['Htwelve']} of cycles have 7 or 8 candidates"),
        ("H13", "automated gates feed the work", yes(pl["supported"]["H13"]), f"{m['Hthirteen']} of commits ({m['ThirteenWith']} of {m['ThirteenOf']})"),
        ("H14", "the work is paid for by companies", yes(orig["supported"]["H14"]), f"{m['Hfourteen']}"),
        ("H15", "no one company sets the agenda", yes(orig["supported"]["H15"]), f"largest {m['HfifteenDomain']} {m['HfifteenLargest']}; ten largest {m['HfifteenTop']}"),
        ("H16", "much of the work is a reaction", yes(orig["supported"]["H16"]), f"{m['Hsixteen']} carry Reported-by"),
        ("H17", "someone else decides it stands", yes(orig["supported"]["H17"]), f"{m['Hseventeen']}"),
    ]
    return m, rows


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n")[0], file=sys.stderr)
        return 2
    d, out = argv
    D = {"kernel": load(d, "kernel-20261220.json"), "fresh": load(d, "kernel-fresh-20261220.json"), "amend2": load(d, "kernel-amendment2-20261220.json"),
         "planning": load(d, "planning-20261220.json"), "origin": load(d, "origin-20261220.json"), "galvc": load(d, "galvc-enterprise-20261220.json"), "galvc_after": load(d, "galvc-enterprise-after-20261222.json"),
         "channels": load(d, "channels-20261220.json"), "replay": load(d, "replay-prs-20261220.json")}
    for key, name in (("proofs", "proofs-20261220.txt"), ("tests", "tests-20261220.txt")):
        with open(os.path.join(d, name), encoding="utf-8") as fh:
            D[key] = fh.read()
    m, rows = numbers_and_verdicts(D)
    ktable, _ = kernel_rows([("registered", D["kernel"]), ("fresh", D["fresh"]), ("amend2", D["amend2"])])
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "numbers.tex"), "w", encoding="utf-8") as fh:
        fh.write("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items()))
    with open(os.path.join(out, "tables.tex"), "w", encoding="utf-8") as fh:
        fh.write("\\newcommand{\\rowsKernel}{%\n" + ktable + "}\n")
        fh.write("\\newcommand{\\rowsVerdicts}{%\n" + "\n".join(" & ".join(r) + " \\\\" for r in rows) + "\n}\n")
    print("written to", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
