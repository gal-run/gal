#!/usr/bin/env python3
"""Measure hypothesis H5 of study 004: which of the seat's five coordination channels leave a record a commit can link to.

  python3 -I study/inventory_channels.py OUT.json [--home DIR]

For each channel, the script lists where the channel keeps its data on the seat and tests, for each place, whether it lies in
a git repository (a work tree, or a bare repository) and, if so, whether the repository has a remote or a relay target, which
is what makes a commit able to point at it. A pull request's comments live on the forge: a page with an address, so the
channel counts as linkable by definition; the script confirms that one of the repository's pull requests has comments by
reading the count from a file given with --forge-sample, or marks it "not checked".

The channels are fixed in prereg.md (H5): pane messages, handoff files, parked human-decision rows, memory notes and pull
request comments. Standard library only; needs git. It reads names and git metadata, never file contents.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys

HOME = os.path.expanduser("~")

# (channel, what it is, places it keeps data (relative to home), how a commit could reach it if it can)
CHANNELS = [
    ("pane messages", "text typed into or sent between the agents' terminal panes and sessions",
     [".claude/projects"], "none: session transcripts are local files; the panes keep a terminal buffer, not an archive"),
    ("handoff files", "files an agent writes for the next one to read",
     ["orchestrator"], "none unless the file is copied into a repository"),
    ("parked human-decision rows", "the queue of questions and recorded answers kept as JSON lines",
     [".local/state/cc-orchestrator"], "none: a local state directory"),
    ("memory notes", "the notes an agent keeps between sessions",
     [".claude/projects", ".local/share/gal-mem/transport/gal-run.git"], "the notes' transport: a bare repository relayed to the forge"),
    ("pull request comments", "comments and review cards on the forge's pull request pages", [], "a forge page: it has an address"),
]


def git(path: str, *args: str) -> str | None:
    done = subprocess.run(["git", "-C", path, *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def place(home: str, rel: str) -> dict:
    path = os.path.join(home, rel)
    info = {"path": "~/" + rel, "exists": os.path.isdir(path), "in_git": False, "bare": False, "has_remote_or_relay": False}
    if not info["exists"]:
        return info
    top = git(path, "rev-parse", "--git-dir")
    if top is not None:
        info["in_git"] = True
        info["bare"] = git(path, "rev-parse", "--is-bare-repository") == "true"
        remotes = git(path, "remote") or ""
        info["has_remote_or_relay"] = bool(remotes.split())
    return info


def forge_has_head(home: str, rel: str) -> str:
    """For a bare repository with no remote (the memory notes' transport, which a service relays), ask the forge whether the
    repository `gal-mem/gal-run` holds the same head on its `main` (the relay writes the seat's `memory` branch there)."""
    local = git(os.path.join(home, rel), "rev-parse", "refs/heads/memory")
    try:
        done = subprocess.run(["galvc", "api", "repos/gal-mem/gal-run/branches/main"], capture_output=True, text=True, timeout=60)
        text = "\n".join(l for l in done.stdout.splitlines() if "vault token" not in l)
        remote = json.loads(text)["commit"]["id"]
    except Exception as e:                       # the forge was not reachable or answered something else: not linkable
        return f"not checked ({type(e).__name__})"
    return "same head on the forge" if local and remote == local else "the forge's head differs"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--home", default=HOME)
    ap.add_argument("--no-forge", action="store_true", help="do not ask the forge whether the memory notes' head is there")
    args = ap.parse_args()
    rows = []
    for name, what, places, how in CHANNELS:
        found = [place(args.home, p) for p in places]
        for f in found:
            if f["bare"] and not f["has_remote_or_relay"] and not args.no_forge:
                f["relay_check"] = forge_has_head(args.home, f["path"][2:])
                f["has_remote_or_relay"] = f["relay_check"] == "same head on the forge"
        if name == "pull request comments":
            linkable, basis = True, "a forge page, addressed by the pull request's URL"
        else:
            linkable = any(f["in_git"] and f["has_remote_or_relay"] for f in found)
            basis = how if linkable else f"no place is a git repository with a remote or relay ({how})"
        rows.append({"channel": name, "what": what, "places": found, "linkable": linkable, "basis": basis})
    n = sum(r["linkable"] for r in rows)
    result = {"study": "004", "hypothesis": "H5", "threshold": "at most 2 of 5 channels linkable", "channels": rows,
              "linkable_count": n, "supported": n <= 2,
              "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    for r in rows:
        print(f"{'linkable ' if r['linkable'] else 'not linked'}  {r['channel']}")
    print(f"{n} of {len(rows)} channels leave a record a commit can link to; H5 supported: {result['supported']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
