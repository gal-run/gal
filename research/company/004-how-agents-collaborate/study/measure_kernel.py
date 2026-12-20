#!/usr/bin/env python3
"""Measure hypotheses H1, H2 and H3 of study 004 on the Linux kernel's mainline history.

  python3 -I study/measure_kernel.py GIT_DIR OUT.json [--cycles N]

Reads commits only (never file contents) from a bare clone of torvalds/linux, over the N most recent completed release
cycles (default 2), identified by release tags: a completed cycle is a pair of consecutive release tags vX.Y, and the
latest tag is the end of the latest completed cycle. It counts, per cycle:

  H1a  the share of non-merge commits with two or more different Signed-off-by identities (identity = e-mail, lower case)
  H1b  the share with a Reviewed-by, Acked-by or Tested-by trailer
  H2   the share with a Link: trailer whose host is lore.kernel.org (the alias lkml.kernel.org/r/ is counted separately and
       is not part of the registered test)
  H3   the share of first-parent merge commits into mainline dated no later than the tag of the cycle's first release
       candidate (the merge window)

Amendment 1 (prereg-amendment-1.md) adds, reported next to the registered ones and tested only on cycles read after it was
registered (--skip 2 leaves out the two cycles first read):

  H2p  the share of non-merge commits with a Link: trailer to the list archive under any of its addresses: lore.kernel.org,
       lkml.kernel.org/r/ or patch.msgid.link
  H3p  the share of non-merge commits that arrive through a first-parent merge dated no later than the first release
       candidate's tag

Amendment 2 (prereg-amendment-2.md) adds, tested only on cycles read after it was registered (--skip 4):

  H8   the share of first-parent merge commits into mainline that merge a signed tag (the merge commit carries a `mergetag`
       header whose tag holds a PGP or SSH signature): the kernel's rule that a pull request names a signed tag
  H9   reported, not tested: the share of non-merge commits with a `Cc: stable@` trailer, and with a `Fixes:` trailer (the
       marks the stable path reads)

A trailer is what git itself calls one: a "Key: value" line in the last paragraph of the message (git's `%(trailers)`).
The output file records the commits read and the verdict on each hypothesis against the thresholds registered in prereg.md.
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
from urllib.parse import urlparse

THRESHOLDS = {"H1a": 0.90, "H1b": 0.40, "H2": 0.50, "H3": 0.85}
AMENDED = {"H2p": 0.50, "H3p": 0.75}
AMENDED2 = {"H8": 0.90}
REVIEW_KEYS = {"reviewed-by", "acked-by", "tested-by"}
RS, US = "\x1e", "\x1f"
RELEASE = re.compile(r"^v(\d+)\.(\d+)$")


def git(git_dir: str, *args: str) -> str:
    done = subprocess.run(["git", "--git-dir", git_dir, *args], capture_output=True, text=True, check=True)
    return done.stdout


def release_tags(git_dir: str) -> list[str]:
    tags = [t for t in git(git_dir, "tag", "-l", "v*").split() if RELEASE.match(t)]
    return sorted(tags, key=lambda t: tuple(int(x) for x in RELEASE.match(t).groups()))


def identity(value: str) -> str:
    m = re.search(r"<([^>]+)>", value)
    return (m.group(1) if m else value).strip().lower()


def parse_trailers(block: str) -> list[tuple[str, str]]:
    out = []
    for line in block.split("\n"):
        key, sep, value = line.partition(":")
        if sep and key.strip() and " " not in key.strip():
            out.append((key.strip().lower(), value.strip()))
    return out


def link_kind(value: str) -> str | None:
    host = urlparse(value.split()[0] if value.split() else "").hostname or ""
    if host == "lore.kernel.org":
        return "lore"
    if host == "lkml.kernel.org" and "/r/" in value:
        return "lkml-alias"
    if host == "patch.msgid.link":
        return "msgid-alias"
    return None


def link_host(value: str) -> str:
    return urlparse(value.split()[0] if value.split() else "").hostname or "(none)"


SIGNATURE = re.compile(r"-----BEGIN (PGP|SSH) SIGNATURE-----")


def mergetag_block(header: str) -> str:
    """The text of the `mergetag` header of a commit: its first line and the continuation lines that start with a space.
    (A commit's own `gpgsig` header is another header and is not part of it.)"""
    out, inside = [], False
    for line in header.split("\n"):
        if line.startswith("mergetag "):
            inside = True
        elif not line.startswith(" "):
            inside = False
        if inside:
            out.append(line)
    return "\n".join(out)


def signed_tag_merges(git_dir: str, shas: list[str]) -> int:
    """How many of the merge commits carry a mergetag header whose tag holds a signature."""
    if not shas:
        return 0
    batch = subprocess.run(["git", "--git-dir", git_dir, "cat-file", "--batch"], input="".join(f"{s}\n" for s in shas),
                           capture_output=True, text=True, check=True).stdout
    signed, pos = 0, 0
    while pos < len(batch):
        end = batch.index("\n", pos)
        size = int(batch[pos:end].split()[2])
        body = batch[end + 1:end + 1 + size]
        pos = end + 1 + size + 1
        signed += bool(SIGNATURE.search(mergetag_block(body.split("\n\n", 1)[0])))
    return signed


def commits(git_dir: str, rev_range: str) -> list[list[tuple[str, str]]]:
    raw = git(git_dir, "log", "--no-merges", f"--format=%H{US}%(trailers:only,unfold){RS}", rev_range)
    out = []
    for rec in raw.split(RS):
        rec = rec.strip("\n")
        if not rec:
            continue
        _, _, block = rec.partition(US)
        out.append(parse_trailers(block))
    return out


def cycle(git_dir: str, prev: str, tag: str) -> dict:
    rows = commits(git_dir, f"{prev}..{tag}")
    n = len(rows)
    chain = sum(len({identity(v) for k, v in t if k == "signed-off-by"}) >= 2 for t in rows)
    review = sum(any(k in REVIEW_KEYS for k, _ in t) for t in rows)
    lore = sum(any(k == "link" and link_kind(v) == "lore" for k, v in t) for t in rows)
    alias = sum(any(k == "link" and link_kind(v) == "lkml-alias" for k, v in t) for t in rows)
    archive = sum(any(k == "link" and link_kind(v) is not None for k, v in t) for t in rows)
    rc1 = f"{tag}-rc1"
    rc1_date = git(git_dir, "for-each-ref", "--format=%(creatordate:iso-strict)", f"refs/tags/{rc1}").strip()
    merges = git(git_dir, "log", "--first-parent", "--merges", "--format=%H %cI", f"{prev}..{tag}").strip().split("\n")
    merges = [m.split(" ", 1) for m in merges if m]
    in_window = None
    if rc1_date:
        cutoff = datetime.datetime.fromisoformat(rc1_date)
        in_window = sum(datetime.datetime.fromisoformat(d) <= cutoff for _, d in merges)
    share = lambda a, b: (a / b) if b else None  # noqa: E731
    stable = sum(any(k == "cc" and re.match(r"stable@", v.strip().split("<")[-1].lstrip("<"), re.I) for k, v in t) for t in rows)
    fixes = sum(any(k == "fixes" for k, _ in t) for t in rows)
    signed = signed_tag_merges(git_dir, [h for h, _ in merges])
    # Exploratory, not registered: where the Link: trailers point, and how many commits arrive through merges made in the window.
    hosts = collections.Counter(link_host(v) for t in rows for k, v in t if k == "link")
    via = {"in_window": 0, "after_rc1": 0}
    if rc1_date:
        for h, d in merges:
            brought = int(git(git_dir, "rev-list", "--count", "--no-merges", f"{h}^1..{h}"))
            via["in_window" if datetime.datetime.fromisoformat(d) <= cutoff else "after_rc1"] += brought
    exploratory = {"link_hosts_top12": hosts.most_common(12), "link_trailers": sum(hosts.values()),
                   "commits_via_window_merges": via["in_window"], "commits_via_later_merges": via["after_rc1"],
                   "commits_not_via_a_merge": n - via["in_window"] - via["after_rc1"]}
    return {
        "from": prev, "to": tag, "rc1_tag": rc1, "rc1_tag_date": rc1_date or None,
        "tip": git(git_dir, "rev-parse", f"{tag}^{{commit}}").strip(),
        "non_merge_commits": n, "two_or_more_signoffs": chain, "with_review_trailer": review,
        "with_lore_link": lore, "with_lkml_alias_link": alias, "with_archive_link": archive,
        "first_parent_merges": len(merges), "merges_in_window": in_window,
        "H1a": share(chain, n), "H1b": share(review, n), "H2": share(lore, n), "H2_with_alias": share(lore + alias, n),
        "H3": share(in_window, len(merges)) if in_window is not None else None,
        "H2p": share(archive, n), "H3p": share(via["in_window"], n) if rc1_date else None,
        "signed_tag_merges": signed, "H8": share(signed, len(merges)),
        "with_cc_stable": stable, "with_fixes": fixes, "H9_cc_stable": share(stable, n), "H9_fixes": share(fixes, n),
        "exploratory": exploratory,
    }


def verdict(cycles: list[dict], thresholds: dict | None = None) -> dict:
    return {h: all(c[h] is not None and c[h] >= t for c in cycles) for h, t in (thresholds or THRESHOLDS).items()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("git_dir")
    ap.add_argument("out")
    ap.add_argument("--cycles", type=int, default=2)
    ap.add_argument("--skip", type=int, default=0, help="leave out this many of the most recent cycles")
    args = ap.parse_args()
    tags = release_tags(args.git_dir)
    if len(tags) < args.cycles + args.skip + 1:
        sys.exit(f"need {args.cycles + args.skip + 1} release tags, found {len(tags)}")
    pairs = [(tags[-i - 2 - args.skip], tags[-i - 1 - args.skip]) for i in range(args.cycles)][::-1]
    cycles = [cycle(args.git_dir, a, b) for a, b in pairs]
    result = {
        "study": "004", "hypotheses": "H1, H2, H3", "thresholds": THRESHOLDS,
        "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "git": git(args.git_dir, "--version").strip(), "skip": args.skip, "cycles": cycles, "supported": verdict(cycles),
        "amended_thresholds": AMENDED, "supported_amended": verdict(cycles, AMENDED),
        "amended2_thresholds": AMENDED2, "supported_amended2": verdict(cycles, AMENDED2),
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    for c in cycles:
        pct = lambda v: "n/a" if v is None else f"{100 * v:.1f}%"  # noqa: E731
        print(f"{c['from']}..{c['to']}: {c['non_merge_commits']} commits; H1a {pct(c['H1a'])}, H1b {pct(c['H1b'])}, "
              f"H2 {pct(c['H2'])} (with alias {pct(c['H2_with_alias'])}), H3 {pct(c['H3'])} of {c['first_parent_merges']} merges; "
              f"amended: H2p {pct(c['H2p'])}, H3p {pct(c['H3p'])}; amendment 2: H8 {pct(c['H8'])}, "
              f"Cc stable {pct(c['H9_cc_stable'])}, Fixes {pct(c['H9_fixes'])}")
    print("supported:", result["supported"], "amended:", result["supported_amended"], "amendment 2:", result["supported_amended2"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
