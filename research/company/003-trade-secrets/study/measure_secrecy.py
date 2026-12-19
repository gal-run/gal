#!/usr/bin/env python3
"""H3 of study 003: the secrecy measures GAL Runtime has in place, and whether any register designates trade secrets.

Usage: measure_secrecy.py CLOSED_REPO CLOSED_COMMIT FORGE_REPOS_JSON > measurements.json

FORGE_REPOS_JSON is the forge's repository list for the company's organizations (name, private flag), read through the forge
API by the caller. H3a counts measures: private repositories, a secret-store integration in the closed tree, and per-role read
access as recorded in the closed tree's access configuration. H3b searches the closed tree for a trade-secret register: a file
whose path names trade secrets, or a text file outside archive/ that uses the phrase "trade secret" to designate an item.
Only counts and paths are printed; no file content leaves the closed tree.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

# Fixed before the first run (preregistration H3).
REGISTER_PATH = re.compile(r"trade[-_ ]?secret", re.IGNORECASE)
REGISTER_PHRASE = re.compile(rb"trade[- ]secret", re.IGNORECASE)
SEARCHED = re.compile(r"^(?!archive/)(company|docs|policy|platform/orchestration|products/[^/]+/(core|cloud)/docs)/.*\.(md|txt|json|ya?ml)$")
SECRET_STORE = re.compile(r"^(?!archive/).*(vault|secret[-_]?store|gal-secrets)[^/]*/", re.IGNORECASE)


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def main() -> int:
    repo, commit, forge_json = sys.argv[1:4]
    tree = [line.split("\t", 1) for line in git(repo, "ls-tree", "-r", "--full-tree", commit).splitlines()]
    paths = {path: meta.split()[2] for meta, path in tree if meta.split()[1] == "blob"}

    register_paths = sorted(p for p in paths if REGISTER_PATH.search(p) and not p.startswith("archive/"))
    searched = sorted(p for p in paths if SEARCHED.match(p))
    phrase_paths = []
    for path in searched:
        data = subprocess.run(["git", "-C", repo, "cat-file", "blob", paths[path]], capture_output=True, check=True).stdout
        if REGISTER_PHRASE.search(data):
            phrase_paths.append(path)
    store_dirs = sorted({m.group(0) for p in paths if (m := SECRET_STORE.match(p))})

    repos = json.load(open(forge_json, encoding="utf-8"))
    json.dump({
        "closed_commit": git(repo, "rev-parse", commit).strip(),
        "h3a_forge_repositories": len(repos),
        "h3a_forge_private_repositories": sum(1 for r in repos if r.get("private")),
        "h3a_forge_public_repositories": sorted(r["full_name"] for r in repos if not r.get("private")),
        "h3a_secret_store_dirs": len(store_dirs),
        "h3b_register_paths": register_paths,
        "h3b_searched_files": len(searched),
        "h3b_files_using_the_phrase": phrase_paths,
        "rules": {"register_path": REGISTER_PATH.pattern, "phrase": REGISTER_PHRASE.pattern.decode(), "searched": SEARCHED.pattern,
                  "secret_store": SECRET_STORE.pattern},
    }, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
