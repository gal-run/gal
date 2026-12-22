#!/usr/bin/env python3
"""Measure hypotheses H10 to H13 of study 004 (amendment 3): how the kernel plans ahead.

  python3 -I study/measure_planning.py GIT_DIR OUT.json [--release-cycles 20] [--trailer-cycles 8]

From a bare clone of torvalds/linux, over the last N completed release cycles (release tags vX.Y):
  H10  the share of cycles whose interval from the previous release tag is 56 to 84 days
  H11  the share of release-candidate tags created on a Sunday in the timezone recorded in the tag
  H12  the share of cycles with 7 or 8 release candidates
  H13  over the last M cycles, the share of non-merge commits with a Reported-by trailer naming an automated reporter
and, reported without a test: D1 the paths named roadmap at the latest tag, D2 the obsolete ABI entries that plan a removal, D3 the
status values in MAINTAINERS, D4 the most frequent automated reporters.
Standard library only; needs git.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import re
import subprocess
import sys

THRESHOLDS = {"H10_min_cycles": 18, "H10_of": 20, "H11": 0.90, "H12": 0.80, "H13": 0.05}
BOT = re.compile(r"syzbot|kernel test robot|kbuild test robot|kernelci|lkp@intel\.com|\[bot\]|bot@", re.I)
# Exploratory (D4): the variants of one reporter's name counted as one family.
FAMILIES = [("syzbot", re.compile(r"syzbot", re.I)),
            ("kernel test robot (0-day)", re.compile(r"kernel test robot|kbuild test robot|lkp@intel\.com", re.I)),
            ("Sashiko (AI review)", re.compile(r"sashiko", re.I)), ("KernelCI", re.compile(r"kernelci", re.I))]
RELEASE = re.compile(r"^v(\d+)\.(\d+)$")
RC = re.compile(r"^v(\d+)\.(\d+)-rc(\d+)$")
RS, US = "\x1e", "\x1f"


def git(git_dir: str, *args: str) -> str:
    return subprocess.run(["git", "--git-dir", git_dir, *args], capture_output=True, text=True, check=True).stdout


def tag_dates(git_dir: str) -> dict[str, datetime.datetime]:
    out = {}
    for line in git(git_dir, "for-each-ref", "--format=%(refname:strip=2)%09%(creatordate:iso-strict)", "refs/tags/v*").splitlines():
        name, _, date = line.partition("\t")
        if date and (RELEASE.match(name) or RC.match(name)):
            out[name] = datetime.datetime.fromisoformat(date)
    return out


def releases(dates: dict) -> list[str]:
    return sorted((t for t in dates if RELEASE.match(t)), key=lambda t: tuple(int(x) for x in RELEASE.match(t).groups()))


def calendar(dates: dict, n: int) -> dict:
    rel = releases(dates)[-(n + 1):]
    cycles = []
    for prev, tag in zip(rel, rel[1:]):
        days = (dates[tag] - dates[prev]).total_seconds() / 86400
        rcs = sorted((int(RC.match(t).group(3)), t) for t in dates if RC.match(t) and t.rsplit("-rc", 1)[0] == tag)
        sundays = sum(dates[t].weekday() == 6 for _, t in rcs)        # the date keeps the tag's own offset
        cycles.append({"from": prev, "to": tag, "days": round(days, 2), "rcs": rcs[-1][0] if rcs else 0,
                       "rc_tags": len(rcs), "rc_on_sunday": sundays})
    in_range = sum(56 <= c["days"] <= 84 for c in cycles)
    rc_tags = sum(c["rc_tags"] for c in cycles)
    sun = sum(c["rc_on_sunday"] for c in cycles)
    seven_eight = sum(c["rcs"] in (7, 8) for c in cycles)
    return {"cycles": cycles, "H10_cycles_in_56_84_days": in_range, "H10_of": len(cycles),
            "H11": (sun / rc_tags) if rc_tags else None, "H11_rc_tags": rc_tags, "H12": seven_eight / len(cycles) if cycles else None,
            "interval_days": {"min": min(c["days"] for c in cycles), "max": max(c["days"] for c in cycles)} if cycles else None}


def family(value: str) -> str:
    for name, rx in FAMILIES:
        if rx.search(value):
            return name
    return re.sub(r"\s*<[^>]*>", "", value).strip()


def reporters(git_dir: str, rev_range: str) -> tuple[int, int, collections.Counter, collections.Counter]:
    raw = git(git_dir, "log", "--no-merges", f"--format=%H{US}%(trailers:key=Reported-by,valueonly,unfold){RS}", rev_range)
    n = bot = 0
    names: collections.Counter = collections.Counter()
    fams: collections.Counter = collections.Counter()
    for rec in raw.split(RS):
        rec = rec.strip("\n")
        if not rec:
            continue
        n += 1
        values = [v for v in rec.partition(US)[2].split("\n") if v.strip()]
        found = [v for v in values if BOT.search(v)]
        if found:
            bot += 1
            for v in set(found):
                names[re.sub(r"\s*<[^>]*>", "", v).strip()] += 1
            fams.update({family(v) for v in found})
    return n, bot, names, fams


def trailers(git_dir: str, dates: dict, m: int) -> dict:
    rel = releases(dates)[-(m + 1):]
    total = bot = 0
    names: collections.Counter = collections.Counter()
    fams: collections.Counter = collections.Counter()
    for prev, tag in zip(rel, rel[1:]):
        n, b, c, f = reporters(git_dir, f"{prev}..{tag}")
        total, bot = total + n, bot + b
        names.update(c)
        fams.update(f)
    return {"cycles": list(zip(rel, rel[1:])), "non_merge_commits": total, "with_automated_reporter": bot,
            "H13": (bot / total) if total else None, "D4_top_reporters": names.most_common(10),
            "D4_families_exploratory": fams.most_common(10)}


def tree_facts(git_dir: str, tag: str) -> dict:
    paths = git(git_dir, "ls-tree", "-r", "--name-only", tag).splitlines()
    road = [p for p in paths if "roadmap" in p.lower()]
    obsolete = [p for p in paths if p.startswith("Documentation/ABI/obsolete/")]
    planned = 0
    for p in obsolete:
        text = git(git_dir, "show", f"{tag}:{p}")
        planned += bool(re.search(r"removal|will be removed|removed in", text, re.I))
    status = collections.Counter()
    maint = subprocess.run(["git", "--git-dir", git_dir, "show", f"{tag}:MAINTAINERS"], capture_output=True, text=True)
    for line in maint.stdout.splitlines():
        m = re.match(r"^S:\s+(Supported|Maintained|Odd Fixes|Orphan|Obsolete)\b", line)
        if m:
            status[m.group(1)] += 1
    return {"tag": tag, "D1_roadmap_paths": len(road), "D1_first_five": road[:5], "D2_obsolete_abi_files": len(obsolete),
            "D2_planning_a_removal": planned, "D3_maintainers_status": dict(status)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("git_dir")
    ap.add_argument("out")
    ap.add_argument("--release-cycles", type=int, default=20)
    ap.add_argument("--trailer-cycles", type=int, default=8)
    args = ap.parse_args()
    dates = tag_dates(args.git_dir)
    cal = calendar(dates, args.release_cycles)
    tr = trailers(args.git_dir, dates, args.trailer_cycles)
    tree = tree_facts(args.git_dir, releases(dates)[-1])
    supported = {
        "H10": cal["H10_cycles_in_56_84_days"] >= THRESHOLDS["H10_min_cycles"] * cal["H10_of"] / THRESHOLDS["H10_of"],
        "H11": cal["H11"] is not None and cal["H11"] >= THRESHOLDS["H11"],
        "H12": cal["H12"] is not None and cal["H12"] >= THRESHOLDS["H12"],
        "H13": tr["H13"] is not None and tr["H13"] >= THRESHOLDS["H13"],
    }
    result = {"study": "004", "amendment": 3, "thresholds": THRESHOLDS,
              "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "calendar": cal, "automated_reporters": tr, "tree": tree, "supported": supported}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    pct = lambda v: "n/a" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    print(f"H10 {cal['H10_cycles_in_56_84_days']} of {cal['H10_of']} cycles in 56-84 days (min {cal['interval_days']['min']}, max "
          f"{cal['interval_days']['max']}); H11 {pct(cal['H11'])} of {cal['H11_rc_tags']} rc tags on a Sunday; H12 {pct(cal['H12'])} "
          f"with 7 or 8 rcs; H13 {pct(tr['H13'])} of {tr['non_merge_commits']} commits; supported {supported}")
    print(f"D1 roadmap paths {tree['D1_roadmap_paths']}; D2 {tree['D2_planning_a_removal']} of {tree['D2_obsolete_abi_files']} obsolete ABI files "
          f"plan a removal; D3 {tree['D3_maintainers_status']}; D4 {tr['D4_top_reporters'][:3]}; families {tr['D4_families_exploratory'][:4]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
