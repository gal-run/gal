#!/usr/bin/env python3
"""Measure hypothesis H4 of study 004 on a GAL VC repository: where the review that happened is recorded.

  python3 -I study/measure_galvc.py GIT_DIR REV OUT.json [--repo galvc/enterprise] [--commits 400] [--delay 0.3]

Reads commit messages from GIT_DIR at REV (pinned in the output) and, for each pull request they name, the pull request's
comments through the forge's API (`galvc api`, read-only, one call a request with a delay between calls).

Registered (prereg.md, H4), on the last N non-merge commits reachable from REV:
  H4a  the share whose message names a pull request number: a "#N" in the subject line, or a pull request URL in the message
  H4b  among the pull requests those commits name, the share that carry a review card: a comment by the review service whose
       text opens with "## GAL Review"

Exploratory, not registered, over the last N first-parent entries of REV: how many are merge commits and how many are direct
commits to main; the share of merge commits that name a pull request ("Merge GAL VC PR #N (title)"); and the share of those
pull requests that carry a review card.
Amendment 1 (prereg-amendment-1.md), tested only on merges made after it was registered:

  python3 -I study/measure_galvc.py GIT_DIR REV OUT.json --after COMMIT [--merges 50]

reads the first N first-parent merge commits after COMMIT and reports
  H4p  the share that name a pull request ("Merge GAL VC PR #N (title)")
  H4q  the share of those pull requests that carry a review card

Standard library only; needs git and, for the API, the `galvc` command.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
import time

REVIEW_USER = "galvc-review"
CARD_OPENING = "## GAL Review"
THRESHOLDS = {"H4a": 0.80, "H4b": 0.50}
AMENDED = {"H4p": 0.80, "H4q": 0.50}
RS, US = "\x1e", "\x1f"
SUBJECT_PR = re.compile(r"#(\d+)")
URL_PR = re.compile(r"/pulls?/(\d+)")
MERGE_PR = re.compile(r"^Merge GAL VC PR #(\d+)")


def git(git_dir: str, *args: str) -> str:
    return subprocess.run(["git", "--git-dir", git_dir, *args], capture_output=True, text=True, check=True).stdout


def named_prs(subject: str, body: str) -> set[int]:
    return {int(n) for n in SUBJECT_PR.findall(subject)} | {int(n) for n in URL_PR.findall(subject + "\n" + body)}


def recent_commits(git_dir: str, rev: str, n: int) -> list[tuple[str, str, str]]:
    raw = git(git_dir, "log", "--no-merges", "-n", str(n), f"--format=%H{US}%s{US}%b{RS}", rev)
    out = []
    for rec in raw.split(RS):
        rec = rec.strip("\n")
        if rec:
            sha, subject, body = rec.split(US, 2)
            out.append((sha, subject, body))
    return out


def first_parent_entries(git_dir: str, rev: str, n: int) -> list[tuple[str, int, str]]:
    raw = git(git_dir, "log", "--first-parent", "-n", str(n), f"--format=%H{US}%P{US}%s{RS}", rev)
    out = []
    for rec in raw.split(RS):
        rec = rec.strip("\n")
        if rec:
            sha, parents, subject = rec.split(US, 2)
            out.append((sha, len(parents.split()), subject))
    return out


def has_card(comments: list[dict]) -> bool:
    return any(c["user"]["login"] == REVIEW_USER and c["body"].lstrip().startswith(CARD_OPENING) for c in comments)


def api_comments(repo: str, number: int) -> list[dict]:
    done = subprocess.run(["galvc", "api", f"repos/{repo}/issues/{number}/comments"], capture_output=True, text=True, check=True)
    text = "\n".join(line for line in done.stdout.splitlines() if "vault token" not in line)
    return json.loads(text)


def card_share(numbers: set[int], provider) -> tuple[int, int]:
    return sum(has_card(provider(n)) for n in sorted(numbers)), len(numbers)


def merges_after(git_dir: str, after: str, rev: str, n: int) -> list[tuple[str, str]]:
    """The first n first-parent merge commits after `after`, oldest first."""
    raw = git(git_dir, "log", "--first-parent", "--merges", "--reverse", f"--format=%H{US}%s{RS}", f"{after}..{rev}")
    out = []
    for rec in raw.split(RS):
        rec = rec.strip("\n")
        if rec:
            sha, subject = rec.split(US, 1)
            out.append((sha, subject))
    return out[:n]


def measure_after(git_dir: str, after: str, rev: str, n: int, provider) -> dict:
    merges = merges_after(git_dir, after, rev, n)
    prs = {int(m.group(1)) for _, subj in merges if (m := MERGE_PR.match(subj))}
    named = sum(bool(MERGE_PR.match(subj)) for _, subj in merges)
    carded, total = card_share(prs, provider)
    share = lambda a, b: (a / b) if b else None  # noqa: E731
    result = {"after": git(git_dir, "rev-parse", after).strip(), "rev": git(git_dir, "rev-parse", rev).strip(),
              "merges_read": len(merges), "merges_wanted": n, "enough": len(merges) >= n,
              "merges_naming_a_pr": named, "prs": total, "prs_with_card": carded,
              "H4p": share(named, len(merges)), "H4q": share(carded, total)}
    result["supported_amended"] = {h: (result[h] is not None and result[h] >= t) for h, t in AMENDED.items()}
    return result


def measure(git_dir: str, rev: str, n: int, provider) -> dict:
    commits = recent_commits(git_dir, rev, n)
    naming = [(s, named_prs(subj, body)) for s, subj, body in commits]
    named = {p for _, ps in naming if ps for p in ps}
    with_pr = sum(bool(ps) for _, ps in naming)
    c_named, t_named = card_share(named, provider)
    entries = first_parent_entries(git_dir, rev, n)
    merges = [(s, subj) for s, parents, subj in entries if parents > 1]
    merge_prs = {int(m.group(1)) for _, subj in merges if (m := MERGE_PR.match(subj))}
    naming_merges = sum(bool(MERGE_PR.match(subj)) for _, subj in merges)
    c_merge, t_merge = card_share(merge_prs, provider)
    share = lambda a, b: (a / b) if b else None  # noqa: E731
    result = {
        "rev": git(git_dir, "rev-parse", rev).strip(), "commits_read": len(commits),
        "commits_naming_a_pr": with_pr, "prs_named": len(named), "prs_named_with_card": c_named,
        "H4a": share(with_pr, len(commits)), "H4b": share(c_named, t_named),
        "exploratory": {
            "first_parent_entries": len(entries), "merge_commits": len(merges), "direct_commits_to_main": len(entries) - len(merges),
            "merge_commits_naming_a_pr": naming_merges, "prs_in_merges": len(merge_prs), "prs_in_merges_with_card": c_merge,
            "share_of_merges_naming_a_pr": share(naming_merges, len(merges)),
            "share_of_merged_prs_with_card": share(c_merge, t_merge),
        },
    }
    result["supported"] = {h: (result[h] is not None and result[h] >= t) for h, t in THRESHOLDS.items()}
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("git_dir")
    ap.add_argument("rev")
    ap.add_argument("out")
    ap.add_argument("--repo", default="galvc/enterprise")
    ap.add_argument("--commits", type=int, default=400)
    ap.add_argument("--delay", type=float, default=0.3)
    ap.add_argument("--after", help="measure the first --merges merges after this commit (amendment 1) instead")
    ap.add_argument("--merges", type=int, default=50)
    args = ap.parse_args()
    cache: dict[int, list[dict]] = {}

    def provider(n: int) -> list[dict]:
        if n not in cache:
            if cache:
                time.sleep(args.delay)          # one request at a time, with a pause: the forge is small
            cache[n] = api_comments(args.repo, n)
        return cache[n]

    result = {"study": "004", "hypothesis": "H4", "repo": args.repo, "thresholds": THRESHOLDS,
              "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    if args.after:
        result.update(measure_after(args.git_dir, args.after, args.rev, args.merges, provider))
        result["amended_thresholds"] = AMENDED
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=1)
            f.write("\n")
        print(f"{args.repo}: {result['merges_read']} of {result['merges_wanted']} merges after {result['after'][:12]}: "
              f"H4p {result['H4p']}, H4q {result['H4q']}; enough merges: {result['enough']}; {result['supported_amended']}")
        return 0
    result.update(measure(args.git_dir, args.rev, args.commits, provider))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    x = result["exploratory"]
    pct = lambda v: "n/a" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    print(f"{args.repo} at {result['rev'][:12]}: H4a {pct(result['H4a'])} of {result['commits_read']} commits name a PR; "
          f"H4b {pct(result['H4b'])} of {result['prs_named']} PRs named carry a card; supported {result['supported']}")
    print(f"exploratory: {x['merge_commits']} merges + {x['direct_commits_to_main']} direct commits in the last "
          f"{x['first_parent_entries']} first-parent entries; {pct(x['share_of_merges_naming_a_pr'])} of merges name a PR; "
          f"{pct(x['share_of_merged_prs_with_card'])} of {x['prs_in_merges']} merged PRs carry a card")
    return 0


if __name__ == "__main__":
    sys.exit(main())
