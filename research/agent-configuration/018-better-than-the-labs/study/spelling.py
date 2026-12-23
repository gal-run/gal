"""Does the check for misspelled settings raise false alarms? It runs the real scan on the settings of public projects: python3 spelling.py PATH_TO_GAL FOLDER_WITH_popular.json_AND_ordinary.json

The projects are those of study 014. Their names and texts stay out of this repository, so it prints the names of settings and counts only.
"""
import collections, json, pathlib, re, subprocess, sys, tempfile

gal, folder = sys.argv[1], pathlib.Path(sys.argv[2])
files, unreadable, found = 0, 0, collections.Counter()
for sample in ("popular", "ordinary"):
    d = json.loads((folder / f"{sample}.json").read_text())
    for project in d if isinstance(d, list) else d.get("projects", d.values()):
        text = project["texts"].get(".claude/settings.json")
        if text is None: continue
        files += 1
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            (root / ".git").mkdir(); (root / ".claude").mkdir(); (root / ".claude/settings.json").write_text(text)
            out = subprocess.run([gal, "scan", "--json", "--for", "claude"], cwd=root, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": t}, check=True)
        whats = [(f["what"], f.get("do", "")) for f in json.loads(out.stdout)["fixes"]]
        unreadable += any("can't be read" in w for w, _ in whats)
        found.update((m[1], re.search(r"Is it (\S+)\?", todo)[1]) for w, todo in whats if (m := re.search(r"has (\S+), which its documentation doesn't name", w)))
print(json.dumps({"settings files": files, "unreadable": unreadable, "told": [[a, b, n] for (a, b), n in found.most_common()]}, indent=1))
