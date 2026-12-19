"""Measure where a signed agent-memory log sits in a code monorepo, from git alone. Counts only: no note is read.

usage: python3 -IB study/measure.py CODE_REPO MAIN_REF MEMORY_REF LOG_REPO
  CODE_REPO   a full-history clone of the code monorepo (blobs may be missing; only commits and trees are read)
  MAIN_REF    its main branch as a ref in that clone
  MEMORY_REF  the memory branch as a ref in that clone
  LOG_REPO    the memory transport repository with every object (used only for on-disk sizes)
Prints one JSON object. The numbers in data/measurements-20261219.json were produced this way on 19 December 2026.
"""
import collections
import json
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def lines(repo, *args):
    return [l for l in git(repo, *args).splitlines() if l]


code, main, memory, log = sys.argv[1:5]

days = collections.Counter(d for d in lines(code, "log", "--format=%cd", "--date=short", memory))
in_main = int(git(code, "rev-list", "--count", f"{memory}", f"^{main}").strip())
total = int(git(code, "rev-list", "--count", memory).strip())
root = lines(code, "rev-list", "--max-parents=0", memory)[0]
root_in_main = subprocess.run(["git", "-C", code, "merge-base", "--is-ancestor", root, main]).returncode == 0
entries = lines(code, "ls-tree", "-r", "--long", memory)
snapshot = [p for p in lines(code, "ls-tree", "-d", "--name-only", main, "archive/remote-branch-snapshots/") if p.rsplit("/", 1)[-1] == "memory"]
workflows = [p for p in lines(code, "ls-tree", "--name-only", main, ".gitea/workflows/") if p.endswith((".yml", ".yaml"))]
full_history = [p for p in workflows if "fetch-depth: 0" in git(code, "show", f"{main}:{p}")]
recent = sorted(days)[-6:]

print(json.dumps({
    "memory_commits": total,
    "memory_commits_in_main": total - in_main,
    "memory_root_in_main_history": root_in_main,
    "memory_first_commit": lines(code, "log", "--reverse", "--format=%cI", memory)[0],
    "memory_last_commit": lines(code, "log", "-1", "--format=%cI", memory)[0],
    "commits_per_day_last_6": {d: days[d] for d in recent},
    "mean_commits_per_day_last_6": round(sum(days[d] for d in recent) / len(recent), 1),
    "memory_tree_files": len(entries),
    "memory_tree_kib": sum(int(e.split()[3]) for e in entries if e.split()[3] != "-") // 1024,
    "main_holds_memory_snapshot": snapshot,
    "workflows": len(workflows),
    "workflows_fetching_all_history": len(full_history),
    "log_repo_disk_kib": int(git(log, "rev-list", "--objects", "--all", "--disk-usage").strip()) // 1024,
}, indent=1, sort_keys=True))
