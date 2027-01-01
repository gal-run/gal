"""Check the results page and paper against ../data. Use --tex to refresh macros or --json for corrected rates."""
import json, pathlib, sys
import classify
from count import bounds, share

HERE = pathlib.Path(__file__).parent.parent
load = lambda n: json.loads((HERE / "data" / f"{n}-20261223.json").read_text())
P, X, C, D, R = load("projects"), load("parts"), load("price-result"), load("demand"), load("resolve")
AUDIT = json.loads((HERE / "data/scope-20261230.json").read_text())


def restored(group):
    """Recover H1 and H3 from the original instruction-only denominator."""
    old = group["H3_five_or_more_left_out"]
    total = group["with_agent_files"]["n"]
    if (any(type(n) is not int for n in (old["n"], old["of"], total))
            or not 0 <= old["n"] <= old["of"] <= total or not total):
        raise ValueError("inconsistent archived H3 counts")
    # The old H3 denominator counted every project with a recognized instruction file.
    # Each of the eight entries then had at least two readers. A different table
    # would require reviewing the derivation against the archived version.
    sizes = {"AGENTS.md": 25, "CLAUDE.md": 14, "GEMINI.md": 5, ".github/copilot-instructions.md": 3,
             ".cursor/rules": 3, ".cursorrules": 6, ".windsurfrules": 3, ".clinerules": 2}
    if (classify.ALL != 27 or classify.READS.get(".claude/CLAUDE.md") != {"muse-code", "oh-my-pi"}
            or {name: len(readers) for name, readers in classify.READS.items()} != {**sizes, ".claude/CLAUDE.md": 2}):
        raise ValueError("review the original reader table before deriving H1 and H3")
    # With no matching file, no readers count for H1 and all 27 miss instructions for H3.
    omitted = total - old["of"]
    return {**group, "H1_two_or_more_agents": share(old["of"], total),
            "H3_five_or_more_left_out": share(old["n"] + omitted, total)}


def corrected(group, audit):
    """Use the new path-specific recount. Check it against the previous, broader sample."""
    wide = restored(group)
    total = wide["with_agent_files"]["n"]
    h1 = wide["H1_two_or_more_agents"]["n"]
    h3 = wide["H3_five_or_more_left_out"]["n"]
    copilot = wide["families"]["copilot"]["n"]
    interval = bounds(audit)
    unknown, kept = audit["membership_unknown"], audit["observed"]
    if (audit["projects"] != group["projects"] or interval["eligible"][1] != total
            or not audit["markers"] <= copilot <= total or not kept or audit["unknown_with_mcp"] != 0):
        raise ValueError("inconsistent folder audit or exploratory counts need a recount")
    # In these two samples the nested path changes reader counts but crosses
    # neither threshold. Do not assume that for a future draw.
    if (audit["h1"], audit["h3"]) != (h1, h3 - unknown):
        raise ValueError("review reader threshold changes against the saved listings")
    families = {f: share(d["n"] - (audit["without_file"] if f == "copilot" else 0), kept)
                for f, d in wide["families"].items()}
    return {**wide, "with_agent_files": share(kept, group["projects"]), "families": families, "bounds": interval,
            "H1_two_or_more_agents": share(audit["h1"], kept), "H3_five_or_more_left_out": share(audit["h3"], kept)}


def archived_lengths(names, total):
    """The original bins measured normalized CLAUDE.md length, regardless of content."""
    short, long = names["pointer_only"], names["both_have_text"]
    if any(type(n) is not int or n < 0 for n in (short, long, total)) or short + long != total:
        raise ValueError("inconsistent linked text counts")
    return short, long


pop, ord_ = (corrected(P[k], AUDIT[k]) for k in ("popular", "ordinary"))
unknown = [AUDIT[k]["membership_unknown"] for k in ("popular", "ordinary")]
assert all(P[k]["with_agent_files"]["n"] == X[k]["with_agent_files"] for k in ("popular", "ordinary"))
lengths = [archived_lengths(X[k]["names"], P[k]["pairs"]["names"]) for k in ("popular", "ordinary")]
short, long = map(sum, zip(*lengths))
s = lambda d: f"{d['percent']}% ({d['n']} of {d['of']})"
r = lambda d: f"{round(d['percent'])}%"
deny = [d["H4_deny_without_sandbox"] for d in (pop, ord_)]
PAGE = [
    f"{pop['projects'] + ord_['projects']:,} public projects", f"{r(pop['with_agent_files'])} of the most popular", f"{r(ord_['with_agent_files'])} of ordinary",
    s(pop["H1_two_or_more_agents"]), s(ord_["H1_two_or_more_agents"]), s(pop["H2_two_texts"]), s(ord_["H2_two_texts"]),
    s(P["popular"]["H1_two_or_more_agents"]), s(P["ordinary"]["H1_two_or_more_agents"]),
    s(pop["H3_five_or_more_left_out"]), s(ord_["H3_five_or_more_left_out"]), f"{deny[0]['n']} of {deny[0]['of']}", f"{deny[1]['n']} of {deny[1]['of']}",
    f"all {sum(d['of'] for d in deny)} projects", f"{sum(d['of'] for d in deny)} of {pop['with_agent_files']['n'] + ord_['with_agent_files']['n']} projects",
    f"unknown for {unknown[0]} popular projects and {unknown[1]} ordinary projects",
    *[f"{lo['percent']}% to {hi['percent']}% ({lo['n']} to {hi['n']} of {lo['of']})"
      for lo, hi in (pop['bounds'][h] for h in ('H1_two_or_more_agents', 'H3_five_or_more_left_out'))],
    f"{X['popular']['more_than_instructions']} of the {pop['with_agent_files']['n']}", f"{X['ordinary']['more_than_instructions']} of the {ord_['with_agent_files']['n']}",
    f"{X['popular']['parts_that_stay_behind']} popular projects", f"{X['ordinary']['parts_that_stay_behind']} ordinary ones",
    f"{short + long} pairs where one file names the other",
    f"under 200 characters in {short} pairs and at least 200 in {long}",
    f"median for one person is ${C['one_person_median']:.0f} a month, from ${C['one_person_range'][0]} to ${C['one_person_range'][1]}",
    f"For five people it is ${C['five_people_median']:.0f}, from ${C['five_people_range'][0]} to ${C['five_people_range'][1]}", f"{C['flat_or_mostly'][0]} of {C['flat_or_mostly'][1]} charge the team",
    f"one person:** ${C['rule']['personal']} a month", f"a team:** ${C['rule']['team']} a month", f"{C['same_features']['yes']} of {C['products']} say so",
    f"{D['issues'][0]['thumbs_up']:,} people", f"{R['agree'][0]} of\n{R['agree'][1]} cases",
]
TEX = {
    "All": f"{pop['projects'] + ord_['projects']:,}", "PopFiles": round(pop["with_agent_files"]["percent"]), "OrdFiles": round(ord_["with_agent_files"]["percent"]),
    **{f"{a}{h}{end}": v for a, d in (("Pop", pop), ("Ord", ord_))
       for h, k in (("HOne", "H1_two_or_more_agents"), ("HTwo", "H2_two_texts"), ("HThree", "H3_five_or_more_left_out"))
       for end, v in (("", d[k]["percent"]), ("N", f"{d[k]['n']} of {d[k]['of']}"))},
    "Denies": sum(d["of"] for d in deny), "WithFiles": pop["with_agent_files"]["n"] + ord_["with_agent_files"]["n"],
    "UnknownPop": unknown[0], "UnknownOrd": unknown[1],
    **{f"{label}{end}": p["percent"] for label, key in (("HOne", "H1_two_or_more_agents"), ("HThree", "H3_five_or_more_left_out"))
       for end, p in zip(("Low", "High"), pop["bounds"][key])},
    "MorePop": round(100 * X["popular"]["more_than_instructions"] / pop["with_agent_files"]["n"]), "MoreOrd": round(100 * X["ordinary"]["more_than_instructions"] / ord_["with_agent_files"]["n"]),
    "StayPop": round(100 * X["popular"]["parts_that_stay_behind"] / pop["with_agent_files"]["n"]), "StayOrd": round(100 * X["ordinary"]["parts_that_stay_behind"] / ord_["with_agent_files"]["n"]),
    "One": f"{C['one_person_median']:.0f}", "Five": f"{C['five_people_median']:.0f}", "Votes": f"{D['issues'][0]['thumbs_up']:,}", "Agree": R["agree"][0], "Cases": R["agree"][1],
}

if __name__ == "__main__":
    tex = "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in TEX.items())
    f = HERE / "paper/numbers.tex"
    if "--tex" in sys.argv:
        f.write_text(tex)
    page = (HERE / "README.md").read_text()
    missing = [t for t in PAGE if t not in page]
    assert not missing, missing
    assert lengths == [(99, 47), (33, 19)]
    assert unknown == [3, 0]
    assert [AUDIT[k]["nested"] for k in ("popular", "ordinary")] == [11, 8]
    assert pop["bounds"]["H1_two_or_more_agents"] == [share(542, 587), share(546, 587)]
    assert pop["bounds"]["H3_five_or_more_left_out"] == [share(110, 587), share(116, 587)]
    assert all(ord_["bounds"][k] == [ord_[k]] * 2 for k in ("H1_two_or_more_agents", "H3_five_or_more_left_out"))
    assert [d["families"]["copilot"]["n"] for d in (pop, ord_)] == [93, 22]
    assert [d["H1_two_or_more_agents"] for d in (pop, ord_)] == [
        {"n": 542, "of": 584, "percent": 92.8}, {"n": 241, "of": 258, "percent": 93.4}
    ]
    assert [d["H3_five_or_more_left_out"] for d in (pop, ord_)] == [
        {"n": 113, "of": 584, "percent": 19.3}, {"n": 68, "of": 258, "percent": 26.4}
    ]
    assert f.read_text() == tex, "paper/numbers.tex is not current"
    if "--json" in sys.argv:
        print(json.dumps({k: {h: d[h] for h in ("H1_two_or_more_agents", "H3_five_or_more_left_out", "bounds")}
                          for k, d in (("popular", pop), ("ordinary", ord_))}, indent=2))
    else:
        print(f"ok: {len(PAGE)} statements on the page and {len(TEX)} numbers of the paper match the data")
