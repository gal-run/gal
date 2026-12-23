"""Breaks GAL's reader on purpose, one rule at a time, in a copy. Its tests have to notice each time, or they show nothing.

    python3 broken.py FOLDER_FOR_THE_BUILD
"""
import concurrent.futures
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
    ("a place is taken as it is written", "follow.rs", "let path = real(&self.at(path));", "let path = self.at(path);"),
    ("a damaged list is an empty one", "follow.rs", 'new.map_err(|why| format!("{why}. Start a new session"))?', "new.unwrap_or_default()"),
    ("a step that was cut is passed over", "follow.rs", "if end == text.len() {", "if end <= text.len() {"),
    ("what was known under the old rules is used for the new ones", "follow.rs", "k.of == of && k.states.len()", "k.states.len()"),
    ("what was applied isn't taken out again", "apply.rs", "        parts.take(before);\n", ""),
    ("a control without its program is dropped", "apply.rs", 'if item.is_control() && !item.then.contains_key("perform")', "if false"),
    ("a rule closes every folder with that name", "apply.rs", 'vec![format!("Read(/{})", paths(t)?)]', 'vec![format!("Read(./{})", paths(t)?)]'),
    ("a list that got shorter is read from its start", "follow.rs", "k.upto > size", "k.upto > size && size > 0"),
    ("only the whole line counts as a command", "follow.rs", "!t.is_empty() && t != line.trim()", "false"),
    ("a command opens no address", "follow.rs", '.map(|a| ("connect", host(a)))', '.map(|a| ("load", host(a)))'),
    ("a search reads nothing", "follow.rs", '"Grep" => self.searched', '"-" => self.searched'),
    ("a command changes no file", "follow.rs", '.map(|f| ("write", Some(f)))', '.map(|f| ("read", Some(f)))'),
    ("a command is shortened like a path", "follow.rs", 'text("command").map(|c| c.trim().into())', 'text("command").map(place)'),
    ("the pattern of a command is shortened like a path", "form.rs", ".map(|is| is || matches(&COMMANDS, glob, target, command) == Some(true))", ""),
    ("what a company switched off arrives", "apply.rs", "if ignores.rules && !carried", "if false"),
    ("gal doesn't carry the rules that a company switched off", "follow.rs", " || ignored && item.is_control()", ""),
    ("where a company switched off the rules, nobody guards gal's own files", "follow.rs", "items.extend(apply::guards().filter(|_| ignored));", ""),
    ("a person's own tool server is replaced", "apply.rs", ".filter(|_| !theirs.has(&key))", ""),
    ("a tool server that Codex can't have goes there half", "servers.rs", 'if value.to_string().contains("${")', "if false"),
    ("Codex closes any number of files", "apply.rs", "if found > MANY {", "if false {"),
    ("who doesn't have a folder changes it for all", "apply.rs", "theirs.closed.contains(&path) || ", ""),
    ("a line with several commands starts a program for each", "follow.rs", "if !last && in_line && ", "if false && "),
    ("a link beside a file is followed", "apply.rs", "let _ = fs::remove_file(&beside);\n    let done = fs::File::create_new(&beside)", "let done = fs::File::create(&beside)"),
    ("a changed record isn't noticed", "apply.rs", "self.changes.is_empty() && self.recorded", "self.changes.is_empty()"),
    ("a program that gal starts isn't guarded", "apply.rs", "items.iter().any(Item::is_control) || !wrote.follows.is_empty()", "items.iter().any(Item::is_control)"),
    ("a rule without an effect is only about files", "apply.rs", "Some(Way::Rules(decision, rules, effect.is_none_or(|e| e == \"connect\")))", "Some(Way::Rules(decision, rules, false))"),
    ("a program that a person put beside ours goes too", "apply.rs", "programs.len() == all || !programs.is_empty()", "programs.len() == all"),
]


PARTS = 5


def some(faults, build):
    """Plants these faults one after the other, in a copy and a build folder of its own."""
    env = {**os.environ, "CARGO_TARGET_DIR": str(build), "CARGO_BUILD_JOBS": "3"}
    with tempfile.TemporaryDirectory() as folder:
        top = pathlib.Path(folder)
        # The program holds the data of several studies.
        for part in (TOP / "products/gal/cli", *(TOP / "research/agent-configuration").glob("0*/data")):
            # With the dates of today. With the old ones cargo takes a program that an earlier run broke for the right one.
            shutil.copytree(part, top / part.relative_to(TOP), ignore=shutil.ignore_patterns("target"), copy_function=shutil.copy)
        cli = top / "products/gal/cli"
        test = lambda: subprocess.run(["cargo", "test", "--quiet", "--lib", "--test", "form", "--test", "apply"], cwd=cli, env=env, capture_output=True, text=True)
        first = test()
        assert first.returncode == 0, first.stdout + first.stderr
        for name, file, right, wrong in faults:
            path = cli / "src" / file
            text = path.read_text()
            assert text.count(right) == 1, (name, text.count(right))
            path.write_text(text.replace(right, wrong))
            got = test()
            path.write_text(text)
            failed = sorted({line.split()[1] for line in got.stdout.splitlines() if line.startswith("---- ")})
            assert got.returncode != 0 and failed, f"nobody noticed that {name}:\n{got.stderr[-1500:]}"
            print(f"{name}: noticed by {', '.join(failed)}", flush=True)


def main():
    with concurrent.futures.ThreadPoolExecutor(PARTS) as pool:
        parts = [pool.submit(some, FAULTS[n::PARTS], pathlib.Path(sys.argv[1]) / f"part-{n}") for n in range(PARTS)]
        for part in parts:
            part.result()
    print(f"all {len(FAULTS)} faults were noticed")


main()
