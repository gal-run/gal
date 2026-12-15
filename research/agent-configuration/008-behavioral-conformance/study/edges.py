"""Post-design sensitivity check. Probe empty overrides and the cumulative limit, without a model."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect as C
import layouts as L
import recorder


def cases():
    for name, value in (("empty", ""), ("space", " \n"), ("blank-lines", "\n\n"),
                        ("content", "LABSIG1END\n")):
        yield name, 0, {"AGENTS.override.md": value}
    for n in (31000, 32767, 32768, 32769):
        # Keep the beginning of file 2 marker-free near a partial read.
        yield f"chain-{n}", 2, {
            "AGENTS.md": "LABSIG0END" + "x"*(n-10),
            "src/sample/AGENTS.md": " "*500 + "LABSIG4END" + "x"*1490,
        }


def inside(order):
    for i in order:
        name, cwd, files = list(cases())[i]
        with tempfile.TemporaryDirectory(dir="/work") as tmp:
            repo = Path(tmp)/"fixture"
            dirs = L.build(repo, 1)
            for f, text in files.items():
                (repo/f).write_text(text)
            data, fallback, warnings = recorder.capture("codex", repo/dirs[cwd], Path(tmp)/"home")
            assert not fallback
            L.dump(dict(name=name, tags="".join(re.findall(r"LABSIG([0-8])END", data)), warnings=warnings))


def run(lab, new):
    cmd = C.command(lab, "codex", 1, new, None)
    assert cmd[-3] == "/study/inside.py"
    cmd[-3:] = ["/study/edges.py", "--inside"]
    sets = []
    for reverse in (False, True):
        order = sorted(range(len(list(cases()))), reverse=reverse)
        p = subprocess.run(cmd, input=json.dumps(order), stdout=subprocess.PIPE, text=True, check=True)
        rows = list(map(json.loads, p.stdout.splitlines()))
        assert [r["name"] for r in rows] == [list(cases())[i][0] for i in order]
        sets.append(rows)
    assert sets[0] == sets[1][::-1]
    print(json.dumps(sets, sort_keys=True, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--inside"]:
        inside(json.load(sys.stdin))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("lab")
        parser.add_argument("new")
        run(**vars(parser.parse_args()))
