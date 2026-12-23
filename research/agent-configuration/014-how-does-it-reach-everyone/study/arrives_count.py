"""Makes the public counts from what arrives.py wrote. No project is named.

    python3 study/arrives_count.py PRIVATE.json data/arrives-20261223.json"""
import collections, json, math, pathlib, subprocess, sys
THREE, CLAUDE, CODEX = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md"), "Claude Code", "Codex"


def share(k, n, z=1.959964):
    """A count with its 95% interval (Wilson)."""
    p, d = k / n, 1 + z * z / n; mid, half = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return {"projects": k, "of": n, "percent": round(100 * p, 1), "from": round(100 * (mid - half), 1), "to": round(100 * (mid + half), 1)}


def count(rows):
    has = lambda r, n: r["arrives"][CODEX].get(n) not in (None, "empty"); own = lambda r: [n for n in THREE if has(r, n)]
    got = lambda r, a, n: r["arrives"][a][n]; A = [r for r in rows if has(r, "AGENTS.md")]; B = [r for r in rows if own(r)]
    lost = [r for r in A if got(r, CLAUDE, "AGENTS.md") != "whole"]; cut = [r for r in A if got(r, CODEX, "AGENTS.md") != "whole"]
    none = lambda a: [r for r in B if all(got(r, a, n) == "no" for n in own(r))]
    either = {id(r) for r in lost + cut + none(CODEX) + none(CLAUDE)}
    return {"projects": len(rows), "with one of the three files": len(B), "with AGENTS.md": len(A),
        "AGENTS.md doesn't reach Claude Code whole": share(len(lost), len(A)), "of those, CLAUDE.md names the file": sum(r["names AGENTS.md"] for r in lost),
        "AGENTS.md doesn't reach Codex whole": share(len(cut), len(A)), "Codex gets none of the three files": share(len(none(CODEX)), len(B)), "Claude Code gets none of the three files": share(len(none(CLAUDE)), len(B)),
        "a team with both agents misses something": share(len(either), len(B))}


def main(private, out):
    rows = json.load(open(private)); assert all(all(r["ran"].values()) for r in rows)
    says = collections.Counter()
    for r in rows:
        for a in (CLAUDE, CODEX):
            for n in THREE:
                real, ours = r["arrives"][a].get(n), r["gal says"][a].get(n)
                if real in (None, "empty") or ours is None: continue
                # CLAUDE.md that only names the other file: the scan says "partly", because the model may open it. At the start it isn't there.
                same = {"whole": "yes"}.get(real, real) == ours or (real == "no" and ours == "partly" and r["names AGENTS.md"])
                says["agree" if same else "differ"] += 1
    version = lambda p: subprocess.run([p, "--version"], capture_output=True, text=True).stdout.strip()
    data = {"versions": [version("claude"), version("codex")], "all": count(rows), **{s: count([r for r in rows if r["sample"] == s]) for s in ("popular", "ordinary")}, "gal scan against the two agents": dict(says)}
    pathlib.Path(out).write_text(json.dumps(data, indent=1) + "\n"); print(json.dumps(data, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
