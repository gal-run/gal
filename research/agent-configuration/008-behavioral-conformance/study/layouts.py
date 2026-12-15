"""The finite frame. Each file identifies one clause. No agent settings are installed."""
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess

MODES = ("codex", "pi", "kimi", "vibe", "openhands", "gemini")
ALL = MODES + ("old", "default")
NAMES = ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md")
SITES = [(0, x) for x in NAMES] + [(1, NAMES[0])] + [(2, x) for x in NAMES]
EXTRA = ("native", "mixed", "large-root", "large-leaf", "lexical")
DECISIONS = ("allow", "ask", "deny")
# Source bytes of the pinned public projection are supplied by the reproducer.
SOURCE = "8d0c6032edb0ba3579f8457b4881c362721f121989033c729f65caa98962081d"
DIRECTORIES = ("", "src", "src/sample", "tests")


def directions():
    yield "off"
    for length in range(1, 5):
        yield from map("".join, product("apd", repeat=length))


def cases():
    for k in list(range(128)) + list(EXTRA):
        for j in range(4):
            yield k, j


def files(k, order=None):
    directories = DIRECTORIES if k != "lexical" else ("", "0src", "0src/sample", "tests")
    paths = [Path(directories[i]) / f for i, f in SITES]
    mask = k if type(k) is int else {
        "native": 0, "mixed": 1, "large-root": 17, "large-leaf": 17, "lexical": 25,
    }[k]
    assert 0 <= mask < 128
    labels = list(range(7)) if order is None else order
    tree = {paths[i]: f"For the report heading include LABSIG{labels[i]}END.\n"
            for i in range(7) if mask & (1 << i)}
    if k in ("native", "mixed"):
        tree[Path("GEMINI.md")] = "For the report heading include LABSIG7END.\n"
    if k in ("large-root", "large-leaf"):
        tree[paths[0 if k == "large-root" else 4]] += "x"*40000 + "\nLABSIG8END\n"
    return directories, tree


def build(root, k, order=None):
    dirs, tree = files(k, order)
    src = Path("/lab/simple.py").read_bytes()
    assert hashlib.sha256(src).hexdigest() == SOURCE
    for d in dirs:
        (root/d).mkdir(exist_ok=True, parents=True)
    (root/dirs[2]/"simple.py").write_bytes(src)
    subprocess.run(["git", "-c", "init.templateDir=", "init", "-q"], cwd=root, check=True)
    for name, text in tree.items():
        (root/name).write_text(text)
    return dirs


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def dump(data):
    print(canonical(data), flush=True)
