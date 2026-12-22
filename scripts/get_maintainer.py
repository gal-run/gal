#!/usr/bin/env python3
"""Say who to ask about a file, from MAINTAINERS. The counterpart of the kernel's scripts/get_maintainer.pl.

  python3 -I scripts/get_maintainer.py PATH...                 the areas that cover each path, with who to write to
  python3 -I scripts/get_maintainer.py --diff FILE             the areas a patch touches

MAINTAINERS uses the kernel's format: a section is a title line followed by tagged lines (M: maintainer, R: reviewer, L: list,
S: status, F: files, X: excluded files, P: profile, W: web page); sections are separated by a blank line. A path belongs to every
section with an F: pattern it matches (`*` stays within a directory, a trailing `/` covers everything below) and no X: pattern.
Standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "MAINTAINERS")


class MaintainersError(ValueError):
    """MAINTAINERS is malformed. Nothing is guessed: a wrong route is worse than a refusal."""


TAGGED = re.compile(r"^([A-Z]):[ \t]*(.*)$")


def clean_path(value: str, tag: str, number: int) -> str:
    """An F: or X: entry is a relative path: no traversal, no home, no backslash, no empty part. Every reader of this file applies the
    same rules, so one MAINTAINERS means the same to all of them."""
    path = value.strip()
    while path.startswith("./"):
        path = path[2:]
    if path.startswith(("/", "~")) or "\\" in path:
        raise MaintainersError(f"line {number}: {tag}: not a relative path: {path}")
    if any(part in ("", ".", "..") for part in path.rstrip("/").split("/")):
        raise MaintainersError(f"line {number}: {tag}: unsafe path: {path}")
    return path


def parse(text: str) -> list[dict]:
    """The sections that own files. A title is a line in capitals at the start of a section; a tagged line outside a section, or under a
    title that is not in capitals, is an error, not something to skip; a title starts a new section even with no blank line before it."""
    sections, cur = [], None
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            cur = None
            continue
        if line.lstrip().startswith("#"):
            continue
        m = TAGGED.match(line)
        if m:
            tag, value = m.group(1), m.group(2).strip()
            if cur is None:
                raise MaintainersError(f"line {number}: {tag}: is outside a section (a section starts with a title in capitals)")
            cur.setdefault(tag, []).append(clean_path(value, tag, number) if tag in ("F", "X") else value)
        elif not line.startswith((" ", "\t")) and line == line.upper() and re.search(r"[A-Z]", line):
            cur = {"title": line.strip()}
            sections.append(cur)
    return [s for s in sections if "F" in s]


def match(pattern: str, path: str) -> bool:
    if pattern.endswith("/"):
        return path.startswith(pattern)
    rx = re.escape(pattern).replace(r"\*", "[^/]*")
    return re.fullmatch(rx, path) is not None


def areas_for(sections: list[dict], path: str) -> list[dict]:
    """The sections a path belongs to. THE REST, the catch-all, counts only when nothing else covers the path (as in the kernel)."""
    out = []
    for s in sections:
        if any(match(p, path) for p in s.get("F", [])) and not any(match(p, path) for p in s.get("X", [])):
            out.append(s)
    named = [s for s in out if s["title"] != "THE REST"]
    return named or out


def paths_of_diff(text: str) -> list[str]:
    return sorted(set(re.findall(r"^diff --git a/\S+ b/(\S+)$", text, re.M)) | set(re.findall(r"^\+\+\+ b/(.+)$", text, re.M)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--diff", metavar="FILE")
    ap.add_argument("--file", default=DEFAULT, help="the MAINTAINERS file to read")
    args = ap.parse_args(argv)
    paths = list(args.paths)
    if args.diff:
        with open(args.diff, encoding="utf-8", errors="replace") as fh:
            paths += paths_of_diff(fh.read())
    if not paths:
        ap.print_usage(sys.stderr)
        return 2
    try:
        with open(args.file, encoding="utf-8") as fh:
            sections = parse(fh.read())
    except MaintainersError as e:
        print(f"get_maintainer: {args.file}: {e}", file=sys.stderr)
        return 2
    status = 0
    for p in paths:
        found = areas_for(sections, p)
        print(p)
        if not found:
            print("  no area covers this path; write to the patch list")
            status = 1
        for s in found:
            who = ", ".join(s.get("M", []) + ["reviewer " + r for r in s.get("R", [])]) or "(none)"
            print(f"  {s['title']}: {who}; list {', '.join(s.get('L', ['(none)']))}; status {', '.join(s.get('S', ['(none)']))}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
