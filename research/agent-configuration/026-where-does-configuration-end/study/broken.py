"""Breaks GAL's reader on purpose, one rule at a time, in a copy. Its tests have to notice each time, or they show nothing.

    python3 broken.py FOLDER_FOR_THE_BUILD
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

TOP = pathlib.Path(__file__).resolve().parents[4]
# What is broken, where, and with which words.
FAULTS = [
    ("an item that can't be followed allows", "form.rs", "said().unwrap_or(Decision::Deny)", "said().unwrap_or(Decision::Allow)"),
    ("the mildest decision wins", "form.rs", "items.iter().map(vote).max()", "items.iter().map(vote).min()"),
    ("only the last part of an action counts", "form.rs", "if harness || old.goes_on { old.just }", "if harness { old.just }"),
    ("each part counts as a step", "form.rs", "old.steps + u64::from(!event.part)", "old.steps + 1"),
    ("a place is taken as it is written", "follow.rs", "let path = real(&Path::new(cwd).join(path));", "let path = Path::new(cwd).join(path);"),
    ("a damaged list is an empty one", "follow.rs", 'new.map_err(|why| format!("{why}. Start a new session"))?', "new.unwrap_or_default()"),
    ("a step that was cut is passed over", "follow.rs", "if end == text.len() {", "if end <= text.len() {"),
    ("what was known under the old rules is used for the new ones", "follow.rs", "k.of == of && k.states.len()", "k.states.len()"),
    ("what was applied isn't taken out again", "apply.rs", "        parts.take(before);\n", ""),
    ("a control without its program is dropped", "apply.rs", 'if item.is_control() && !item.then.contains_key("perform")', "if false"),
    ("a rule closes every folder with that name", "apply.rs", 'vec![format!("Read(/{})", paths(t)?)]', 'vec![format!("Read(./{})", paths(t)?)]'),
    ("a program that a person put beside ours goes too", "apply.rs", "programs.len() == all || !programs.is_empty()", "programs.len() == all"),
]


def main():
    env = {**os.environ, "CARGO_TARGET_DIR": sys.argv[1]}
    with tempfile.TemporaryDirectory() as folder:
        top = pathlib.Path(folder)
        # The program holds the data of several studies.
        for part in (TOP / "products/gal/cli", *(TOP / "research/agent-configuration").glob("0*/data")):
            shutil.copytree(part, top / part.relative_to(TOP), ignore=shutil.ignore_patterns("target"))
        cli = top / "products/gal/cli"
        test = lambda: subprocess.run(["cargo", "test", "--quiet", "--test", "form", "--test", "apply"], cwd=cli, env=env, capture_output=True, text=True)
        first = test()
        assert first.returncode == 0, first.stdout + first.stderr
        for name, file, right, wrong in FAULTS:
            path = cli / "src" / file
            text = path.read_text()
            assert text.count(right) == 1, (name, text.count(right))
            path.write_text(text.replace(right, wrong))
            got = test()
            path.write_text(text)
            failed = sorted({line.split()[1] for line in got.stdout.splitlines() if line.startswith("---- ")})
            assert got.returncode != 0 and failed, f"nobody noticed that {name}:\n{got.stderr[-1500:]}"
            print(f"{name}: noticed by {', '.join(failed)}", flush=True)
    print(f"all {len(FAULTS)} faults were noticed")


main()
