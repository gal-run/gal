#!/usr/bin/env python3
"""Measure M1 and M2 of study 005: what a project writes down for a newcomer, and how it is laid out.

  python3 -I study/measure_artifacts.py REPO PIN_COMMIT OUT.json

Reads the file list of one commit (`git ls-tree`) and, for the one file the first-contribution phrase needs, its contents (`git show`).
`classify` is pure (a list of paths and a function that reads a file in, a dict out) and is what the tests exercise; the nine artifacts and
how each is matched are those of prereg.md, and the matching is on the path, case-insensitive. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

DOC_FOLDERS = ("docs", "doc", "documentation")
PLACES = (".github",) + DOC_FOLDERS  # where an artifact may sit besides the root
PHRASES = ("first contribution", "first patch", "first pull request", "getting started", "good first issue", "newcomer", "new contributor")
NAMES = {
    "contributing": re.compile(r"(contributing|hacking|contribute|developing)([._-].*)?\Z"),
    "conduct": re.compile(r"(code[_-]of[_-]conduct|conduct)([._-].*)?\Z"),
    "owners": re.compile(r"(maintainers|owners|codeowners)([._-].*)?\Z"),
    "governance": re.compile(r"(governance|charter|steering)([._-].*)?\Z"),
    "security": re.compile(r"security([._-].*)?\Z"),
}
ENVIRONMENT = re.compile(r"(makefile|gnumakefile|justfile|taskfile.*|dockerfile([._-].*)?|\.devcontainer|flake\.nix|shell\.nix)\Z")
TEMPLATE = re.compile(r"(issue_template|issue_templates|pull_request_template|merge_request_templates)([._-].*)?\Z")
ARCHITECTURE_ROOT = re.compile(r"(architecture|design)([._-].*)?\Z")
ARCHITECTURE_DOCS = re.compile(r"(architecture|design|internals)([._-].*)?\Z")
README = re.compile(r"readme([._-].*)?\Z")
LICENSE = re.compile(r"(licen[sc]e|copying|unlicense)([._-].*)?\Z")
ARTIFACTS = ("contributing", "conduct", "owners", "governance", "environment", "templates", "architecture", "security", "first_contribution_phrase")


def first_match(paths: list[str], accept) -> str | None:
    for path in sorted(paths):
        parts = path.lower().split("/")
        if accept(parts, path.lower()):
            return path
    return None


def at_root_or(parts: list[str], rx, places=PLACES) -> bool:
    return bool(rx.match(parts[0])) or (len(parts) >= 2 and parts[0] in places and bool(rx.match(parts[1])))


EXCLUDED_FOLDERS = {"vendor", "third_party", "node_modules", "testdata", "test", "tests", "examples", "fixtures", "deps"}
DEEPER = {"contributing": NAMES["contributing"], "conduct": NAMES["conduct"], "owners": NAMES["owners"], "governance": NAMES["governance"],
          "security": NAMES["security"], "architecture": ARCHITECTURE_ROOT}


def elsewhere(paths: list[str]) -> dict:
    """Amendment 1, S1: for six artifacts, the first path (at most three parts, outside the excluded folders) with a part named like the artifact."""
    found: dict = {name: None for name in DEEPER}
    for path in sorted(paths):
        parts = path.lower().split("/")
        if len(parts) > 3 or any(d in EXCLUDED_FOLDERS for d in parts[:-1]):
            continue
        for name, rx in DEEPER.items():
            if found[name] is None and any(rx.match(part) for part in parts):
                found[name] = path
    return found


def classify(paths: list[str], read) -> dict:
    """The nine artifacts (each the first matching path, or None), README and licence, and the layout counts."""
    found = {
        "contributing": first_match(paths, lambda p, low: at_root_or(p, NAMES["contributing"]) or low.startswith("documentation/process/")),
        "conduct": first_match(paths, lambda p, low: at_root_or(p, NAMES["conduct"])),
        "owners": first_match(paths, lambda p, low: at_root_or(p, NAMES["owners"])),
        "governance": first_match(paths, lambda p, low: at_root_or(p, NAMES["governance"], DOC_FOLDERS)),
        "environment": first_match(paths, lambda p, low: bool(ENVIRONMENT.match(p[0]))),
        "templates": first_match(paths, lambda p, low: len(p) >= 2 and p[0] in (".github", ".gitlab") and bool(TEMPLATE.match(p[1]))),
        "architecture": first_match(paths, lambda p, low: bool(ARCHITECTURE_ROOT.match(p[0])) or (len(p) >= 2 and p[0] in DOC_FOLDERS and bool(ARCHITECTURE_DOCS.match(p[1])))),
        "security": first_match(paths, lambda p, low: at_root_or(p, NAMES["security"])),
    }
    phrase = None
    guide = found["contributing"]
    if guide:  # the guide, or its first file when a folder matched
        in_folder = guide.lower().startswith("documentation/process/")
        first_file = min(p for p in paths if p.lower().startswith("documentation/process/")) if in_folder else guide
        if any(s in (read(first_file) or "").lower() for s in PHRASES):
            phrase = first_file
    found["first_contribution_phrase"] = phrase
    root = {p.split("/")[0] for p in paths}
    files = len(paths)
    return {
        "artifacts": found, "count": sum(1 for a in ARTIFACTS if found[a]),
        "readme": any(README.match(r.lower()) for r in root), "license": any(LICENSE.match(r.lower()) for r in root),
        "layout": {"root_entries": len(root), "files": files,
                   "test_share": (sum(1 for p in paths if any(s.lower() in ("test", "tests") for s in p.split("/")[:-1])) / files) if files else None,
                   "docs_share": (sum(1 for p in paths if p.split("/")[0].lower() in DOC_FOLDERS) / files) if files else None},
    }


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")  # file names and texts need not be UTF-8


def measure(repo: str, pin: str) -> dict:
    names = git(repo, "ls-tree", "-r", "-z", "--name-only", pin).split("\0")
    paths = [n for n in names if n]
    def read(path):
        try:
            return git(repo, "show", f"{pin}:{path}")
        except subprocess.CalledProcessError:
            return ""
    return {"pin": pin, **classify(paths, read)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo")
    ap.add_argument("pin")
    ap.add_argument("out")
    a = ap.parse_args(argv)
    result = measure(a.repo, a.pin)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(f"{a.repo}: {result['count']} of 9; readme {result['readme']}, licence {result['license']}; {result['layout']['files']} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
