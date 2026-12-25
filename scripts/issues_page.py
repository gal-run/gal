#!/usr/bin/env python3
"""Write docs/process/open-issues.md: the open issues, for a reader who has no git-bug.

  python3 -I scripts/issues_page.py             write the page from the issues in this clone (`git bug pull` first)
  python3 -I scripts/issues_page.py --check     write nothing; exit 1 if the page does not say what the issues say

git-bug reads the issues; this program only lays out what it answers. The page depends on the issues alone: the same issues give the same page, on any day.
Needs git-bug v0.12.0 on the PATH, and nothing else but the standard library."""
import argparse
import datetime
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "docs/process/open-issues.md"
FIRST = "good-first-task"
HEAD = """# Open issues

What is broken and what needs doing. This page is a copy, made by `scripts/issues_page.py` from the issues that live in git:
[issues.md](issues.md) says how to pull them, how to report a bug and how to take one.
"""


def read() -> list[dict]:
    def bug(*args: str):
        return json.loads(subprocess.run(["git-bug", "bug", *args, "--format", "json"], cwd=PAGE.parent, check=True, stdout=subprocess.PIPE, text=True).stdout)
    return [bug("show", row["id"]) for row in bug("status:open") or []]


def entry(issue: dict) -> str:
    opened = datetime.datetime.fromtimestamp(issue["create_time"]["timestamp"], datetime.timezone.utc)
    facts = [f"`{issue['human_id']}`", *(name for name in issue["labels"] if name != FIRST), f"opened on {opened.day} {opened:%B %Y}"]
    first, *later = issue["comments"]
    title = re.sub(r"([\\`*_\[\]<>])", r"\\\1", issue["title"])
    return "\n\n".join([f"### {title}", " · ".join(facts), first["message"].strip(),
                        *(f"**{comment['author']['name']}** added:\n\n{comment['message'].strip()}" for comment in later)]) + "\n"


def page(issues: list[dict]) -> str:
    parts = [HEAD] if issues else [HEAD, "No issue is open.\n"]
    order = sorted(issues, key=lambda issue: (FIRST not in issue["labels"], issue["create_time"]["timestamp"], issue["id"]))
    for first, group in itertools.groupby(order, key=lambda issue: FIRST in issue["labels"]):
        parts += ["## Good for a first patch\n" if first else "## The others\n", *map(entry, group)]
    return "\n".join(parts)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    check, text = ap.parse_args(argv).check, page(read())
    if not check:
        PAGE.write_text(text, encoding="utf-8")
    elif not PAGE.exists() or PAGE.read_text(encoding="utf-8") != text:
        print(f"{PAGE.name} does not say what the issues say: run python3 -I scripts/issues_page.py")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
