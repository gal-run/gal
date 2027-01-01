"""Count both samples in RAW_DIR. Keep new aggregates separate from the original observations."""
import collections, json, pathlib, random, statistics, sys
import classify as c

SEED = 20261223


def share(n, of):
    return {"n": n, "of": of, "percent": round(100 * n / of, 1) if of else None}


def scope_audit(projects):
    """Reconcile the old .github/instructions marker using directory listings alone."""
    markers = [p for p in projects if "instructions" in p["github"]]
    without_file = [p for p in markers if "copilot-instructions.md" not in p["github"]]
    unknown = [p for p in without_file if not c.families(p)]
    nested = [p for p in projects if "CLAUDE.md" in p["claude"]]
    # Known projects with an uninspected folder can gain readers too.
    marked = [c.left_out(p) for p in markers if c.families(p)]
    observed = [c.left_out(p) for p in projects if c.families(p)]
    return {"projects": len(projects), "markers": len(markers), "without_file": len(without_file),
            "membership_unknown": len(unknown), "unknown_with_mcp": sum(".mcp.json" in p["root"] for p in unknown),
            "nested": len(nested), "nested_without_root": sum("CLAUDE.md" not in p["root"] for p in nested),
            "observed": len(observed), "h1": sum(c.ALL - n >= 2 for n in observed),
            "h3": sum(n >= 5 for n in observed), "possible_h1_gains": sum(c.ALL - n < 2 for n in marked),
            "possible_h3_losses": sum(n >= 5 for n in marked)}


def bounds(audit):
    """Additional instruction paths can only increase the union of documented readers."""
    known, unknown = audit["observed"], audit["membership_unknown"]
    h1, h3 = audit["h1"], audit["h3"]
    gain, loss = audit["possible_h1_gains"], audit["possible_h3_losses"]
    total = known + unknown
    if (any(type(n) is not int or n < 0 for n in audit.values())
            or not unknown <= audit["without_file"] <= audit["markers"] <= total <= audit["projects"]
            or not audit["nested_without_root"] <= audit["nested"] <= known
            or audit["unknown_with_mcp"] > unknown or not h1 <= known or not h3 <= known
            or not gain <= loss <= min(audit["markers"] - unknown, h3) or gain > known - h1):
        raise ValueError("inconsistent scope or reader counts")
    # Each endpoint can include all unknowns. At the lower endpoint none
    # contribute to that numerator. At the upper endpoint all contribute.
    return {"eligible": [known, total],
            "H1_two_or_more_agents": [share(h1, total), share(h1 + gain + unknown, total)],
            "H3_five_or_more_left_out": [share(h3 - loss, total), share(h3 + unknown, total)]}


def tally(projects):
    projects = list(projects)
    rows = [c.classify(p) for p in projects]
    some = [r for r in rows if r["families"]]
    missed = [r["left_out"] for r in some]
    pairs = collections.Counter(r["pair"] for r in rows if r["pair"])
    denies = collections.Counter(r["deny"] for r in rows if r["deny"])
    fam = collections.Counter(f for r in some for f in r["families"])
    audit = scope_audit(projects)
    return {
        "projects": len(rows), "with_agent_files": share(len(some), len(rows)),
        "scope_audit": audit, "bounds": bounds(audit),
        "H1_two_or_more_agents": share(sum(c.ALL - n >= 2 for n in missed), len(some)),
        "families": {f: share(fam[f], len(some)) for f in c.FAMILIES},
        "H2_two_texts": share(pairs["two"], sum(pairs.values())), "pairs": dict(sorted(pairs.items())),
        "H3_five_or_more_left_out": share(sum(n >= 5 for n in missed), len(some)),
        "left_out_median": statistics.median(missed) if missed else None,
        "H4_deny_without_sandbox": share(denies["no sandbox"], sum(denies.values())),
    }


def load_sample(raw):
    sample = json.loads((raw / "sample.json").read_text())
    drawn = sample.get("drawn") or sample.get("at")
    if not drawn:
        raise ValueError("missing sample timestamp")
    both, sizes = {}, {}
    for k in ("popular", "ordinary"):
        group = sample[k]
        projects = json.loads((raw / f"{k}.json").read_text())
        expected = group["projects"] if isinstance(group, dict) else group
        if not expected or [[v["name"], v["stars"], v["commit"]] for v in projects] != expected:
            raise ValueError("sample and raw observations disagree")
        both[k] = projects
        # In recorded mode the draw consists of exactly the listed commits.
        sizes[k] = {f: group[f] if isinstance(group, dict) else len(expected) for f in ("found", "read", "kept")}
        if not sizes[k]["found"] == sizes[k]["read"] >= sizes[k]["kept"] == len(projects):
            raise ValueError("inconsistent sample sizes")
    return drawn, sizes, both


def save_counts(raw, name, counts):
    # Exclusive creation also rejects a link to an archived result.
    with (raw / name).open("x", encoding="utf-8") as stream:
        json.dump(counts, stream, indent=1)
        stream.write("\n")


if __name__ == "__main__":
    raw = pathlib.Path(sys.argv[1])
    drawn, sizes, both = load_sample(raw)
    if "--hand" in sys.argv:                     # twenty projects to check by eye, never published
        pool = [p for ps in both.values() for p in ps if c.families(p)]
        for p in random.Random(SEED).sample(pool, 20):
            print(json.dumps({"name": p["name"], "commit": p["commit"][:12], **c.classify(p)}))
        raise SystemExit
    out = {"drawn": drawn, "seed": SEED, **{k: {**sizes[k], **tally(v)} for k, v in both.items()}}
    save_counts(raw, "projects.json", out)
    print(json.dumps(out, indent=1))
