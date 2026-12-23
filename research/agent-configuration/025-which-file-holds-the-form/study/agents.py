#!/usr/bin/env python3
"""Which format do the settings files of the 27 agents have?     python3 study/agents.py data/agents.json     From the coded documentation of study 002."""
import json, pathlib, re, sys
rows = [l.split("\t") for l in (pathlib.Path(__file__).resolve().parents[2] / "002-what-are-the-parts/data/mechanisms-coded-20261213.tsv").read_text().splitlines() if "|settings-file\t" in l]
agents = {}
for r in rows: agents[r[0].split("|")[0]] = sorted({{"yml": "yaml", "jsonc": "json", "json5": "json"}.get(e, e) for e in re.findall(r"\.(jsonc?5?|toml|ya?ml)\b", " ".join(r[2:]))}) if r[1] == "yes" else ["none documented"]
out = {"agents": len(agents), "formats": {f: sum(f in v for v in agents.values()) for f in ("json", "toml", "yaml", "none documented")}, "another kind": sum(not v for v in agents.values()), "by agent": agents}
pathlib.Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n"); print({k: v for k, v in out.items() if k != "by agent"}, {k: v for k, v in agents.items() if v != ["json"]})
