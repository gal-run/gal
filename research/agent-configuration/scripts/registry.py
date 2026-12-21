#!/usr/bin/env python3
"""The registry of agent configuration files from question 001, and a reference reader for it.

Question 001 coded, for each of 27 coding agents, the instruction file and the settings file its documentation names
(M5) and which of four open standards it reads (M4). Those two dated tables are the evidence. This script turns them into
one machine-readable registry, checks that the registry still matches them, and reads a directory with it.

  python3 scripts/registry.py build   [--date YYYYMMDD]   write 001-what-is-it-called/data/registry-DATE.json
  python3 scripts/registry.py check   [--date YYYYMMDD]   rebuild in memory, compare with the file, print the tallies
  python3 scripts/registry.py scan [DIR] [--home DIR] [--json] [--include-generic]
                                                          list the registry's files found under DIR (default: .)

The two halves come from 001's answer (section 3.3): an instruction file is guidance (text the model reads); a settings
file is a control (values the harness enforces). The registry holds each file as the documentation names it on the day it
was read; "none" in the coded table means no file of that kind was named, not that the agent has none.

`scan` lists names and sizes only. It never opens a file, so it cannot be steered by what a file says, and a file it finds
is a file the documentation names for that agent: it does not show that the agent loaded the file or followed it.

Standard library only. Run from research/agent-configuration.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "001-what-is-it-called", "data")
DEFAULT_DATE = "20261210"  # the day question 001's documentation was read (M4 and M5)

# 001, section 3.3: guidance is what the model reads; controls are what the harness enforces.
HALVES = {"instruction": "guidance", "settings": "controls"}
STANDARDS = ["AGENTS.md", "Agent Skills", "MCP", "Agent Plugins"]
# Names that many tools use for their own files: reported by `scan` only on request.
GENERIC_NAMES = {"settings.json", "config.toml", "config.json", "config.yaml", "config.yml"}


def tsv_rows(path, fields=None):
    """The rows of a coded table: comment lines start with '#'. Without `fields`, the first other line is the header;
    a table whose header is itself a comment line (the standards table) gives its fields."""
    with open(path, encoding="utf-8", newline="") as f:
        lines = [line for line in f if not line.startswith("#")]
    reader = csv.reader(lines, delimiter="\t")
    header = fields or next(reader)
    return [dict(zip(header, row)) for row in reader if row]


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def split_agent(label):
    """'V1 Claude Code' -> ('V1', 'Claude Code')."""
    ref, _, name = label.partition(" ")
    if not re.fullmatch(r"V\d+", ref) or not name:
        raise ValueError(f"unexpected agent label: {label!r}")
    return ref, name


def build(date):
    files_tsv = os.path.join(DATA, f"agent-files-coded-{date}.tsv")
    standards_tsv = os.path.join(DATA, f"standard-adoption-coded-{date}.tsv")
    agents = {}
    for row in tsv_rows(files_tsv):
        ref, name = split_agent(row["agent"])
        agent = agents.setdefault(ref, {"ref": ref, "id": slug(name), "name": name, "files": [], "no_file_of_kind": []})
        if row["file"] == "none":
            agent["no_file_of_kind"].append(row["kind"])
            continue
        if row["kind"] not in HALVES:
            raise ValueError(f"unknown kind {row['kind']!r} for {row['agent']}")
        mentions = re.match(r"(\d+) mentions", row["evidence"])
        path = row["file"]
        agent["files"].append({
            "kind": row["kind"],
            "half": HALVES[row["kind"]],
            "path": path,
            "base": "home" if path.startswith("~/") else "project",
            "is_dir": path.endswith("/"),
            "generic": "/" not in path and path in GENERIC_NAMES,
            "mentions": int(mentions.group(1)) if mentions else None,
        })
    for row in tsv_rows(standards_tsv, ["agent", "standard", "code", "evidence"]):
        ref, name = split_agent(row["agent"])
        if ref not in agents:
            raise ValueError(f"{row['agent']} has a standards row but no file row")
        if row["standard"] not in STANDARDS:
            raise ValueError(f"unknown standard {row['standard']!r}")
        agents[ref].setdefault("standards", {})[row["standard"]] = row["code"]
    ordered = [agents[ref] for ref in sorted(agents, key=lambda r: int(r[1:]))]
    for agent in ordered:
        agent["standards"] = {s: agent.get("standards", {}).get(s) for s in STANDARDS}
    return {
        "schema": 1,
        "study": "001",
        "documentation_read": f"{date[:4]}-{date[4:6]}-{date[6:]}",
        "derived_from": {os.path.basename(p): sha256_file(p) for p in (files_tsv, standards_tsv)},
        "halves": HALVES,
        "standard_codes": {
            "S": "the documentation describes the agent reading or loading the format",
            "P": "only when a setting names it",
            "M": "mentioned, but not as something the agent reads",
            "N": "not found in the documentation read that day",
            "null": "no row in the coded table",
        },
        "agents": ordered,
    }


def render(registry):
    return json.dumps(registry, ensure_ascii=False, indent=1) + "\n"


def registry_path(date):
    return os.path.join(DATA, f"registry-{date}.json")


def cmd_build(args):
    with open(registry_path(args.date), "w", encoding="utf-8") as f:
        f.write(render(build(args.date)))
    print(f"wrote {os.path.relpath(registry_path(args.date))}")
    return 0


def tallies(registry):
    agents = registry["agents"]
    files = [f for a in agents for f in a["files"]]
    out = {
        "agents": len(agents),
        "files": len(files),
        "guidance_files": sum(f["half"] == "guidance" for f in files),
        "controls_files": sum(f["half"] == "controls" for f in files),
        "agents_without_instruction_file": [a["id"] for a in agents if "instruction" in a["no_file_of_kind"]],
        "agents_without_settings_file": [a["id"] for a in agents if "settings" in a["no_file_of_kind"]],
    }
    for s in STANDARDS:
        codes = [a["standards"][s] for a in agents]
        out[s] = {c if c is not None else "none": codes.count(c) for c in sorted(set(codes), key=str)}
    return out


def cmd_check(args):
    expected = render(build(args.date))
    path = registry_path(args.date)
    with open(path, encoding="utf-8") as f:
        actual = f.read()
    if actual != expected:
        print(f"STALE: {os.path.relpath(path)} differs from what the coded tables give; run `registry.py build`", file=sys.stderr)
        return 1
    registry = json.loads(actual)
    ids = [a["id"] for a in registry["agents"]]
    assert len(ids) == len(set(ids)), "agent ids must be unique"
    print(json.dumps(tallies(registry), indent=1))
    print("ok: the registry matches the coded tables")
    return 0


def load_registry(date):
    with open(registry_path(date), encoding="utf-8") as f:
        return json.load(f)


def scan(registry, root, home=None, include_generic=False):
    """The registry's files that exist under root (project paths) or home (home paths). Names and sizes only."""
    found = {}
    for agent in registry["agents"]:
        for entry in agent["files"]:
            if entry["generic"] and not include_generic:
                continue
            if entry["base"] == "home":
                if home is None:
                    continue
                full = os.path.join(home, entry["path"][2:])
            else:
                full = os.path.join(root, entry["path"])
            if entry["is_dir"]:
                if not (os.path.isdir(full) and os.listdir(full)):
                    continue
                size = None
            elif os.path.isfile(full):
                size = os.stat(full).st_size
            else:
                continue
            key = (entry["kind"], entry["base"], entry["path"])
            hit = found.setdefault(key, {"half": entry["half"], "kind": entry["kind"], "base": entry["base"],
                                         "path": entry["path"], "size": size, "agents": [], "conditional": []})
            hit["agents"].append(agent["id"])
    # AGENTS.md is read by every agent whose documentation says so, not only by the ones that name it as their own file.
    for hit in found.values():
        if hit["path"] == "AGENTS.md":
            hit["agents"] = [a["id"] for a in registry["agents"] if a["standards"]["AGENTS.md"] == "S"]
            hit["conditional"] = [a["id"] for a in registry["agents"] if a["standards"]["AGENTS.md"] == "P"]
    return sorted(found.values(), key=lambda h: (h["half"], h["path"]))


def cmd_scan(args):
    registry = load_registry(args.date)
    root = os.path.abspath(args.dir)
    home = os.path.abspath(os.path.expanduser(args.home)) if args.home else None
    hits = scan(registry, root, home, args.include_generic)
    if args.json:
        print(json.dumps({"root": root, "home": home, "registry": f"registry-{args.date}.json", "found": hits}, indent=1))
        return 0
    for h in hits:
        readers = ", ".join(h["agents"]) + (f" (and, if a setting names it: {', '.join(h['conditional'])})" if h["conditional"] else "")
        print(f"{h['half']:9} {h['kind']:11} {('~/' if h['base'] == 'home' else '') + h['path'].removeprefix('~/'):42} {readers}")
    if not hits:
        print("no file from the registry found")
    print("\nA file found here is a file the documentation names for that agent; it does not show that the agent loaded it "
          "or followed it.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("build", "check", "scan"):
        p = sub.add_parser(name)
        p.add_argument("--date", default=DEFAULT_DATE, help="the day the documentation was read (default: %(default)s)")
        if name == "scan":
            p.add_argument("dir", nargs="?", default=".")
            p.add_argument("--home", help="also look for the registry's ~/ files under this directory")
            p.add_argument("--json", action="store_true")
            p.add_argument("--include-generic", action="store_true",
                           help="also report names many tools use (settings.json, config.toml, ...)")
    args = parser.parse_args(argv)
    return {"build": cmd_build, "check": cmd_check, "scan": cmd_scan}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
