"""Prints the licences of everything that is inside the gal command. Reads what `cargo metadata` prints."""
import json
import pathlib
import sys

meta = json.load(sys.stdin)
nodes = {n["id"]: n for n in meta["resolve"]["nodes"]}
packages = {p["id"]: p for p in meta["packages"]}
# What the program is made of: not what only the tests or the build use.
seen, left = set(), [meta["resolve"]["root"]]
while left:
    one = left.pop()
    if one not in seen:
        seen.add(one)
        left += [d["pkg"] for d in nodes[one]["deps"] if any(k["kind"] is None for k in d["dep_kinds"])]
texts = {}
for package in sorted((packages[i] for i in seen if i != meta["resolve"]["root"]), key=lambda p: (p["name"], p["version"])):
    folder = pathlib.Path(package["manifest_path"]).parent
    found = sorted(f for f in folder.iterdir() if f.is_file() and f.name.upper().startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE", "UNLICENSE")))
    if not found and not package["license"]:
        sys.exit(f"{package['name']} {package['version']} names no licence")
    name = f"{package['name']} {package['version']} ({package['license'] or 'see below'}) {package['repository'] or ''}".strip()
    print(name)
    for file in found:
        texts.setdefault(file.read_text(encoding="utf-8", errors="replace").strip(), []).append(f"{package['name']} {package['version']}")
print("Rust's standard library (MIT OR Apache-2.0) https://github.com/rust-lang/rust")
print("musl, in the programs for Linux (MIT) https://musl.libc.org")
print("The runtime of zig (MIT) https://ziglang.org")
for text, names in texts.items():
    print("\n" + "-" * 80 + "\n" + ", ".join(names) + "\n\n" + text)
