#!/usr/bin/env python3
"""The numbers in README.md, from the data."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
page = " ".join((HERE / "README.md").read_text().split())
read = lambda name: json.loads((HERE / "data" / f"{name}.json").read_text())
language, install, before, after, web, builds = map(read, ("language", "install", "service-before", "service", "web", "builds"))
ORDER = ("Rust", "Go", "JavaScript", "Python")
REAL = "the gal command (Rust)"
bold = lambda text, when: f"**{text}**" if when else text


def row(title, cells):
    line = f"| {title} | {' | '.join(map(str, cells))} |"
    assert line in page, line


most = lambda cell: cell["95 of 100"]
row("5,000 files, 95 of 100 runs end within", [f"{most(language['milliseconds'][n]['5,000 files'])} ms" for n in ORDER])
row("the same as one file", [bold(f"{most(install[n]['5,000 files'])} ms", most(install[n]["5,000 files"]) > 100) for n in ORDER])
row("size of that file", [f"{install[n]['MB']} MB" for n in ORDER])
damaged = language["damaged settings files"]
row("2,000 damaged files: said *fine* and it isn't", [damaged[n]["said fine and it isn't"] for n in ORDER])
row("packages by other people", [install[n]["packages by others"] for n in ORDER])
row("built on this computer for how many of five systems", [sum(v == "built" for v in builds[n].values()) for n in ORDER])
assert all(install[n]["runs alone"] for n in (*ORDER, REAL))
assert damaged[REAL] == {"crashes": 0, "said fine and it isn't": 0, "said broken and it is fine": 0}
for text in (f"within {most(install[REAL]['5,000 files'])} ms, is one file of {install[REAL]['MB']} MB", f"has {install[REAL]['packages by others']} packages"):
    assert text in page, text

need = "1,000 projects"
for title, kind in (("the list of 1,000 projects", "the list"), ("one project", "one project"), ("a new report", "a new report")):
    cells = [run[need]["milliseconds"][kind][how]["95 of 100"] for run in (before, after) for how in ("one after the other", "16 at once")]
    row(title, [bold(f"{c} ms", c > 100) for c in cells])
    assert all(c <= 100 for c in cells[2:])
row("the list of 10,000 projects (not a need)", [f"{c:,.0f} ms" if c > 500 else f"{c} ms" for run in (before, after) for c in (most(run["10,000 projects"]["milliseconds"]["the list"][how]) for how in ("one after the other", "16 at once"))])
stops = after["hard stops"]
assert stops["stops"] == 200 and stops["projects that can't"] == stops["files left over"] == 0 and f"{stops[chr(39).join(('reports answered with ', 'kept', ''))]:,} times" in page
assert f"The first version left {before['hard stops']['files left over']}." in page

ours, template = web["the web app (Next.js)"], web["a template (Go)"]
row("what the browser gets", [f"{x['kB in all']} kB" for x in (ours, template)])
row("95 of 100 requests end within", [f"{most(x['200 requests, milliseconds'])} ms" for x in (ours, template)])
row("memory", [f"{x['memory at most, MB']} MB" for x in (ours, template)])
row("packages by other people", [x["packages by others"] for x in (ours, template)])
assert all(x["the script is shown as text"] and x["title of the page with a script in its names"] == "Project | GAL" for x in (ours, template))
assert f"a Go program of {len((HERE / 'study/template/main.go').read_text().splitlines())} lines" in page
print("016: the page says what the data says")
