"""Render a short walkthrough or look up one layout in the dated Study 008 data.

Paths name the study fixtures. They are never opened as local files.
"""
import argparse
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "study"))
import layouts
import reduce as study


SOURCE = "559a10e263e466205c8568aa5641f2c3f0e1176f5d8aeaace76230737c2da2d3"
FOLDERS = ("root", *layouts.DIRECTORIES[1:])
FILES = tuple((Path(layouts.DIRECTORIES[d]) / f).as_posix() for d, f in layouts.SITES)
CLIENTS = {
    "codex": "Codex CLI 0.177.4",
    "pi": "Pi 1.10.0",
    "kimi": "Kimi CLI 1.52.0",
    "vibe": "Mistral Vibe 3.2.3 (trusted)",
    "openhands": "OpenHands SDK 1.71.1",
    "gemini": "Gemini CLI Core 0.73.0 (AGENTS.md enabled)",
}


def readings():
    if hashlib.sha256(study.PRIMARY.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Expected the public observations from 15 December 2026.")
    bars = study.load()
    if tuple(CLIENTS) != layouts.MODES:
        raise ValueError("Profile order changed.")
    for mode in CLIENTS:
        if bars[mode, 0] != bars[mode, 1]:
            raise ValueError("The two passes disagree.")
    return study.observations(bars)


def result(rows, folder, files):
    if len(set(files)) != len(files):
        raise ValueError("Each file can occur only once.")
    mask = sum(1 << FILES.index(path) for path in files)
    directory = FOLDERS.index(folder)
    return {
        name: tuple(FILES[int(tag)] for tag in rows[mode][mask][directory])
        for mode, name in CLIENTS.items()
    }


def table(rows, folder, files):
    lines = [
        "| Client profile | Markers in observed order |",
        "|---|---|",
    ]
    for name, sequence in result(rows, folder, files).items():
        names = " → ".join(f"`{path}`" for path in sequence)
        lines.append(f"| {name} | {names or 'None'} |")
    return "\n".join(lines)


def walkthrough(rows):
    return f"""# Which instructions get through?

[GAL · Agent Configuration Research · 008](README.md) · 15 December 2026

A rule can stay in the same file and disappear from a request. Try the links below to switch
between measured examples. Each file contains a different marker. You do not need an account
or a checkout to compare these tables.

## With an override

Start at the project root with `AGENTS.md`, `AGENTS.override.md` and `CLAUDE.md`. Follow the
marker in `AGENTS.md`. Codex and Pi select the override. The other four profiles keep the
original marker.

**[Remove the override](#without-an-override)** · [Try a nested folder](#nested-folder) · [Try one file](#one-file)

{table(rows, "root", FILES[:3])}

## Without an override

Keep the same working directory and both ordinary files. The original marker now appears
in every profile. OpenHands also includes the marker in `CLAUDE.md`.

**[Restore the override](#with-an-override)** · [Keep only CLAUDE.md](#one-file)

{table(rows, "root", (FILES[0], FILES[2]))}

## One file

Leave only `CLAUDE.md` in the project root. Pi and OpenHands include its marker. The
filename here describes the input. Claude Code is outside this comparison.

**[Add AGENTS.md](#without-an-override)** · [Try nested files](#nested-folder)

{table(rows, "root", (FILES[2],))}

## Nested folder

Place the three root files above in both the root and `src/sample`. Add `src/AGENTS.md`.
Start in `src/sample`. Which local markers will remain if you move to `tests`?

**[Move to the sibling folder](#sibling-folder)** · [Return to the first layout](#with-an-override)

{table(rows, "src/sample", FILES)}

## Sibling folder

Keep all seven files. Change only the working directory to `tests`. No profile now
includes a marker from `src/sample`.

**[Move back to src/sample](#nested-folder)** · [Return to the first layout](#with-an-override)

{table(rows, "tests", FILES)}

## Try another layout

From this study directory in a repository checkout, use Python 3.12 to look up any of
the 128 layouts in four working directories. Each name selects an entry in the public
data. The command does not open your instruction files, call an agent or send a request.

```sh
python3 -IB simulation/example.py --cwd src/sample AGENTS.md src/AGENTS.md src/sample/CLAUDE.md
```

Use `--help` for all seven names. Omitting the names selects the empty layout. To verify
this page against both recorded passes, run `python3 -IB simulation/example.py --check`.

## What the markers mean

For Codex the recorder observed the first assembled request. For the other five profiles
the study observed the loader or merged context. A marker only tells us that text was present
at the measured point. It cannot establish that a model followed an instruction or that
a release gate enforced it. The tables cover the short files and versions shown.

[Protocol](PROTOCOL.md) · [Recorded observations](data/observations-20261215.jsonl) ·
[Table generator](simulation/example.py) · [Limits and controls](README.md#replication-and-limits)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", choices=FOLDERS, default="root")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--check", action="store_true", help="Check the published walkthrough.")
    output.add_argument("--guide", action="store_true", help="Print the complete walkthrough.")
    parser.add_argument("files", nargs="*", help="Choose unique names from " + ", ".join(FILES))
    args = parser.parse_args()
    if any(path not in FILES for path in args.files) or len(set(args.files)) != len(args.files):
        parser.error("Use each supported fixture name at most once. See --help.")
    if (args.guide or args.check) and (args.files or args.cwd != "root"):
        parser.error("Choose a layout or a whole-guide command, not both.")
    rows = readings()
    if args.check:
        expected = walkthrough(rows).encode("utf-8")
        if expected != (HERE.parent / "example.md").read_bytes():
            raise SystemExit("The guide differs from the observations.")
        print("The five tables match both recorded passes.")
    elif args.guide:
        sys.stdout.buffer.write(walkthrough(rows).encode("utf-8"))
    else:
        print(table(rows, args.cwd, args.files))


if __name__ == "__main__":
    main()
