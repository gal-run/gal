"""Produce stable links to the exact return expressions without redistributing modules."""

import json
from pathlib import Path

p = Path(__file__).resolve().with_name("sources.json")
sites = json.loads(p.read_text())
print("# M20 source locations\n")
print("All URLs point to the recorded commits. The experiment evaluates local strings at the named lines.")
print(
    "The return expressions, file paths and SHA-256 digests are in the [source register](../study/sources.json)."
)
print("\n| Source | Function | Local variable | Return expression |")
print("|---|---|---|---|")
for pin in sites.values():
    print(
        "| [{repo} L{line}](https://github.com/{repo}/blob/{revision}/{path}#L{line}) | "
        "`{function}` | `{name}` | `{before}` |".format(**pin)
    )
