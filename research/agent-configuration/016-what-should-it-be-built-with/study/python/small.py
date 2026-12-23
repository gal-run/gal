"""The part of `gal scan` that costs time: walk a folder, read the settings files and the skills' headers, print a line for each file."""
import json
import os
import sys
import tomllib

SKIP = {"node_modules", ".git", "dist", "target"}


def walk(folder, name, depth, files):
    try:
        entries = sorted(os.scandir(folder), key=lambda e: e.name)
    except OSError:
        return
    for entry in entries:
        if len(files) == 5000:
            return
        path = f"{name}/{entry.name}" if name else entry.name
        if entry.is_file(follow_symlinks=False):
            files.append(path)
        elif entry.is_dir(follow_symlinks=False) and depth < 8 and entry.name not in SKIP:
            walk(entry.path, path, depth + 1, files)


def skill(text):
    if not text.startswith("---\n"):
        return "no name"
    header = text[4:].split("\n---", 1)[0]
    has = lambda key: any(line.startswith(key) and line[len(key):].strip() for line in header.split("\n"))
    return "no name" if not has("name:") else "ok" if has("description:") else "no description"


def answer(root, path):
    def read():
        with open(os.path.join(root, path), encoding="utf-8", errors="replace", newline="") as file:
            return file.read()

    try:
        if path.endswith(".json"):
            json.loads(read())
        elif path.endswith(".toml"):
            tomllib.loads(read())
        elif path.rsplit("/", 1)[-1] == "SKILL.md":
            return skill(read())
        else:
            return "-"
    except (ValueError, RecursionError):
        return "can't be read"
    return "ok"


files = []
walk(sys.argv[1], "", 0, files)
sys.stdout.write("".join(f"{path}\t{answer(sys.argv[1], path)}\n" for path in files))
