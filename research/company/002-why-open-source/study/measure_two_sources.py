#!/usr/bin/env python3
"""H1 of study 002: what keeping a closed tree beside an open one costs, measured from two Git trees.

Usage: measure_two_sources.py CLOSED_REPO CLOSED_COMMIT OPEN_REPO OPEN_COMMIT > measurements.json

H1a counts the Git blobs present in both trees (the same bytes kept in two places), split into licence texts and everything
else. H1b counts the files, and the lines in text files, that exist only to keep licence and provenance boundaries in the
closed tree. Their paths are selected by BOUNDARY below, which was committed before this script first ran. Only counts and
paths leave the closed tree; no file content is printed.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

# Fixed before the first run (preregistration H1b). A path is boundary machinery when it is
#  - a script or its test whose file name names a licence, a relicensing, an exact-source check, an import-isolation check,
#    or the provenance-ref restore and bundle tools; or
#  - a licensing document, an exact-source index or commit map, the provenance manifest, or the recorded archive merges.
# Archived snapshots (archive/) are history, not maintained machinery, and are excluded.
BOUNDARY = re.compile(
    r"^(?!archive/)("
    r"(.*/)?scripts/(tests/)?[^/]*(licen[cs]e?|licensing|relicen|exact_source|zenux_core_policy|demo_studio_policy"
    r"|active_[a-z_]*import|escalate_cloud_import|archive_import_merges|provenance_refs|provenance_bundle)[^/]*"
    r"|docs/licensing/.*"
    r"|docs/[^/]*exact-source[^/]*"
    r"|docs/provenance-refs\.json"
    r"|docs/archive-import-merges-[^/]*"
    r")$"
)
LICENCE_TEXT = re.compile(r"(^|/)(LICEN[CS]E|COPYING|NOTICE)([.-][^/]*)?$", re.IGNORECASE)
EMPTY_BLOB = "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def blobs(repo: str, commit: str) -> dict[str, list[str]]:
    """blob id -> the paths holding it, for every regular file in the commit's tree."""
    found: dict[str, list[str]] = {}
    for line in git(repo, "ls-tree", "-r", "--full-tree", commit).splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, oid = meta.split()
        if kind == "blob" and mode in ("100644", "100755"):
            found.setdefault(oid, []).append(path)
    return found


def text_lines(repo: str, oid: str) -> int | None:
    data = subprocess.run(["git", "-C", repo, "cat-file", "blob", oid], capture_output=True, check=True).stdout
    if b"\0" in data[:8000]:
        return None  # binary
    return data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)


def main() -> int:
    closed_repo, closed_commit, open_repo, open_commit = sys.argv[1:5]
    closed, opened = blobs(closed_repo, closed_commit), blobs(open_repo, open_commit)
    common = sorted(set(closed) & set(opened) - {EMPTY_BLOB})
    licence = [oid for oid in common if all(LICENCE_TEXT.search(p) for p in opened[oid])]
    other = [oid for oid in common if oid not in licence]

    boundary = sorted((path, oid) for oid, paths in closed.items() for path in paths if BOUNDARY.match(path))
    lines, binary = 0, 0
    for _, oid in boundary:
        n = text_lines(closed_repo, oid)
        if n is None:
            binary += 1
        else:
            lines += n
    groups: dict[str, int] = {}
    for path, _ in boundary:
        key = "scripts" if "/scripts/" in f"/{path}" else "docs"
        groups[key] = groups.get(key, 0) + 1

    json.dump({
        "closed_commit": git(closed_repo, "rev-parse", closed_commit).strip(),
        "open_commit": git(open_repo, "rev-parse", open_commit).strip(),
        "closed_files": sum(len(p) for p in closed.values()),
        "open_files": sum(len(p) for p in opened.values()),
        "h1a_common_blobs": len(common),
        "h1a_common_licence_texts": len(licence),
        "h1a_common_other": len(other),
        "h1a_common_other_open_paths": sorted(p for oid in other for p in opened[oid]),
        "h1b_boundary_files": len(boundary),
        "h1b_boundary_files_by_group": groups,
        "h1b_boundary_text_lines": lines,
        "h1b_boundary_binary_files": binary,
        "h1b_boundary_paths": [path for path, _ in boundary],
        "rule": BOUNDARY.pattern,
    }, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
