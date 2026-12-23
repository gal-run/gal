#!/usr/bin/env python3
"""Breaks the code on purpose, one fault at a time, and requires a test to fail each time. Works in a copy.

  python3 -I scripts/faults.py            # needs cargo; about a minute
"""
import concurrent.futures as cf
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
WORKERS = 4
FAULTS = [  # file, what it says, what the fault says, the guarantee it breaks
    ("gate.rs", "code: 2 }", "code: 0 }", "an error refuses"),
    ("gate.rs", ".unwrap_or_else(|why| vec![why])", ".unwrap_or_default()", "a state it can't read refuses"),
    ("gate.rs", "let root = workspace.canonicalize()", "let root = Path::new(event[\"cwd\"].as_str().unwrap_or(\".\")).canonicalize()", "the agent can't move the gate"),
    ("gate.rs", "Ok(done) if done.ok => vec![],", "Ok(_) => vec![],", "a judge can refuse"),
    ("gate.rs", "if judge.on_error == OnError::Abstain => vec![],", "=> vec![],", "a judge that can't answer refuses"),
    ("gate.rs", "if regex.is_match(command) || regex.is_match(&joined) {", "if joined.is_empty() && false {", "a forbidden command is refused"),
    ("gate.rs", "receipt(&root, doc, \"release\", &decision)?;", "let _ = receipt(&root, doc, \"release\", &decision);", "no receipt, no permission"),
    ("gate.rs", "\"rules\": decision.refused_by,", "\"rules\": [],", "a receipt names the rules"),
    ("gate.rs", "\"document\": doc.sha256,", "\"document\": \"\",", "a receipt names the document"),
    ("gate.rs", "if !problems.is_empty() {", "if false {", "a document with problems refuses"),
    ("gate.rs", "        if !found.is_empty() {", "        if found.len() > 1 {", "one breach is enough"),
    ("claude.rs", "insert(LIMIT.into(), \"0\".into());", "insert(LIMIT.into(), \"8\".into());", "the limit on refusals is lifted"),
    ("claude.rs", "let seconds = seconds(doc);", "let seconds = 60;", "the hook outlives its checks"),
    ("claude.rs", "[workspace.join(\".claude/**\"), ", "[", "the settings are protected"),
    ("claude.rs", "format!(\"{tool}(/{text})\")", "format!(\"{tool}(.{text})\")", "the protected paths are full paths"),
    ("claude.rs", " || exit 2", "", "a missing gate refuses"),
    ("claude.rs", "\"matcher\": \"*\"", "\"matcher\": \"Bash\"", "every tool is asked about"),
    ("claude.rs", "if switched_off(existing) {", "if false {", "hooks that are switched off are noticed"),
    ("claude.rs", "if switched_off(&personal) ||", "if", "personal settings that switch hooks off are noticed"),
    ("claude.rs", "is_some_and(|v| v != \"0\")", "is_some_and(|_| false)", "a personal limit on refusals is noticed"),
    ("gate.rs", "if !RUN.contains(&tool) {", "if tool != \"Bash\" {", "every tool that is known to run commands is checked"),
    ("gate.rs", "return Err(format!(\n                        \"it can't tell what", "return Ok(None);\n                    #[allow(unreachable_code)]\n                    return Err(format!(\n                        \"it can't tell what", "a tool it doesn't know is refused"),
    ("gate.rs", "if NEVER_RUN.contains(&tool) {", "if false {", "a file may say what a command may not"),
    ("gate.rs", "if commands && !listed(", "if !listed(", "without a rule about commands every tool may run"),
    ("gate.rs", "if access && !listed(", "if false && !listed(", "with a rule about access an unknown tool is refused"),
    ("gate.rs", "listed(&doc.tools_without_files, tool)", "listed(&doc.tools_without_commands, tool)", "vouching for commands doesn't cover files"),
    ("gate.rs", "if access && event[", "if false && event[", "no command may ask to run outside the sandbox"),
    ("gate.rs", "    claude::holds_access(doc, &root)?;\n", "", "settings that no longer hold the rule refuse"),
    ("claude.rs", "(\"failIfUnavailable\", true)", "(\"failIfUnavailable\", false)", "without a sandbox Claude Code doesn't start"),
    ("claude.rs", "(\"allowUnsandboxedCommands\", false)", "(\"allowUnsandboxedCommands\", true)", "no command runs outside the sandbox"),
    ("claude.rs", "        deny(permissions, tools, &workspace.join(path).join(\"**\"))?;\n", "", "what is in the folder is protected"),
    ("claude.rs", "\"filesystem.denyRead\"", "\"filesystem.allowRead\"", "a setting that opens the path again is noticed"),
    ("claude.rs", "!HARMLESS.contains(&key.as_str()) &&", "false &&", "a setting that could open the sandbox is noticed"),
    ("claude.rs", "    access::holdable(doc, workspace)\n", "    Ok(())\n", "a path that changes after the setup is noticed"),
    ("access.rs", "!staged.is_empty() || ", "", "a copy that is staged in git stops the setup"),
    ("access.rs", " || !committed.is_empty()", "", "a copy in git's history stops the setup"),
    ("access.rs", " || known.lines().any(|line| !line.ends_with(\" missing\"))", "", "a copy in git under another name stops the setup"),
    ("access.rs", "full.ancestors().skip(1)", "root.ancestors()", "a repository between the project and the file is asked"),
    ("access.rs", "repository && meta.is_file() || shares", "shares", "a repository that is kept outside the folder stops the setup"),
    ("access.rs", "repository && meta.is_file() || shares", "repository && meta.is_file()", "a repository that shares its history stops the setup"),
    ("access.rs", "[\"commondir\", ", "[", "a repository with a common folder elsewhere stops the setup"),
    ("access.rs", ", \"objects/info/alternates\"]", "]", "a repository with other folders for its texts stops the setup"),
    ("access.rs", "\"-c\", \"core.fsmonitor=false\", ", "", "git doesn't start the program that watches files"),
    ("access.rs", "b\"\")?.ok {", "b\"\")?.ok && false {", "git doesn't fetch with a program from the settings"),
    ("access.rs", "extensions\\.partialclone|", "", "a repository with the partial clone setting stops the setup"),
    ("access.rs", "(promisor|", "(", "a repository with a remote that promises the rest stops the setup"),
    ("access.rs", "!name.starts_with('\"') && ", "", "a name with a quote at the start isn't read as another"),
    ("access.rs", " && !name.contains(char::is_control)", "", "a name with a line end isn't read as another"),
    ("access.rs", "if plain.len() < text.len() {", "if false {", "a copy with other line ends stops the setup"),
    ("access.rs", "meta.is_file() && meta.len() > 0", "meta.is_file()", "an empty file isn't a copy"),
    ("run.rs", "code, out, said })", "code, out: tail(&out), said })", "all of git's answer is read"),
    ("claude.rs", "        keeps_sandbox(&personal)?;\n", "", "personal sandbox settings stop the setup"),
    ("access.rs", "format!(\"{} = {word:?}\", serde_json::json!(path))", "format!(\"{path:?} = {word:?}\")", "Codex can read a path with any letters"),
    ("claude.rs", "    access::ready(doc, &workspace)?;\n", "", "a path the sandbox can't hold stops the setup"),
    ("access.rs", "(meta.is_file() && names(&meta) > 1)", "false", "a hard link is noticed"),
    ("access.rs", "Ok(real) if real != full =>", "Ok(real) if real != full && false =>", "a path through a link is noticed"),
    ("access.rs", "if seen.iter().any(", "if false && seen.iter().any(", "a rule inside another doesn't open it again"),
    ("access.rs", "if effect == Effect::Read { \"deny\" } else { \"read\" }", "if effect == Effect::Read { \"read\" } else { \"read\" }", "Codex is told that nobody reads it"),
    ("access.rs", "problems.extend(others", "let _: Vec<String> = Vec::from_iter(others", "a rule Codex can't hold isn't called held"),
    ("rules.rs", "Check::DenyAccess { .. } => self.object == Object::Access,", "Check::DenyAccess { .. } => true,", "a check decides its own kind of object"),
    ("rules.rs", "and_then(|rest| rest.strip_prefix(\"__\"))", "map(|rest| rest.trim_start_matches(\"__\"))", "vouching for one server doesn't cover another"),
    ("gate.rs", "if claude::seconds(&doc) > seconds {", "if false {", "rules that outgrow the settings refuse"),
    ("gate.rs", "seconds.saturating_sub(SPARE)", "seconds", "the gate answers before the agent stops waiting"),
    ("gate.rs", "receive.recv_timeout(limit)", "receive.recv().map_err(|_| mpsc::RecvTimeoutError::Disconnected)", "the gate stops itself in time"),
    ("state.rs", "if bytes.len() as u64 > LARGEST {", "if false {", "a file too large to read is refused"),
    ("claude.rs", "!implemented(r) || (r.settles == Settles::Order)", "!implemented(r)", "an order rule isn't called enforced"),
    ("claude.rs", "if !list.contains(&item) {", "if true {", "a second run changes nothing"),
    ("points.rs", "first(&[Point::End, Point::Host])", "first(&[Point::Call, Point::End, Point::Host])", "files are decided at the release"),
    ("points.rs", "=> first(&[Point::End]),", "=> first(&[Point::End, Point::Host]),", "the host doesn't see the reply"),
    ("points.rs", "=> first(&[Point::Process]),", "=> first(&[Point::Call, Point::Process]),", "access needs the process"),
    ("rules.rs", "if outcome == Outcome::ExactOnceStated {", "if false {", "an unfinished rule is refused"),
    ("rules.rs", "!seen.insert(&rule.id)", "{ seen.insert(&rule.id); false }", "ids are unique"),
    ("state.rs", "is_match(reply) == wanted", "is_match(reply) != wanted", "the reply is read the right way round"),
    ("state.rs", "return Err(format!(\"{path} is a link to a folder, so what it hands over can't be read\"));", "continue;", "a linked folder refuses"),
    ("state.rs", "if !meta.is_file() {", "if false {", "only regular files are read"),
    ("state.rs", "String::from_utf8(bytes).map_err(|_| format!(\"{name} isn't UTF-8 text\"))?", "String::from_utf8_lossy(&bytes).into_owned()", "a file it can't read refuses"),
    ("state.rs", "'*' => out.push_str(\".*\"),", "'*' => out.push_str(\"[^/]*\"),", "* covers folders below"),
    ("state.rs", "path == \".claude\" ||", "name == \".claude\" ||", "nothing hides in a folder named like the settings"),
    ("state.rs", "|| path == \".enforce\"", "", "the receipts aren't part of the state"),
    ("run.rs", "if start.elapsed() >= limit {", "if start.elapsed() >= limit * 40 {", "a check has a time limit"),
    ("run.rs", "        stop(&mut child);\n        return Err(\"could not run: left", "        return Err(\"could not run: left", "nothing a check started keeps running"),
    ("gate.rs", "if !started.is_some_and(same) {", "if !started.is_some_and(same) && false {", "a second copy of the project isn't mistaken for the first"),
    ("gate.rs", " || regex.is_match(&joined)", " || joined.is_empty() && false", "a command over more than one line is read as one"),
    ("gate.rs", "const NEVER_RUN: [&str; 15] = [\n", "const NEVER_RUN: [&str; 16] = [\n    \"ReadMcpResourceTool\",\n", "an MCP server's resource may run a command"),
    ("rules.rs", "is_some_and(|name| !name.contains(\"__\") && !name.starts_with('_'))", "is_some()", "vouching for a server doesn't cover one with a longer name"),
    ("rules.rs", "#[serde(deny_unknown_fields)]\nstruct Raw {", "struct Raw {", "a misspelled heading doesn't drop a rule"),
    ("rules.rs", "matches!(part, \"\" | \".\" | \"..\")", "part == \"-\"", "paths that match nothing are refused"),
    ("rules.rs", "|| paths.contains(\"**/\")", "", "a pattern that misses the files at the top is refused"),
    ("rules.rs", "paths.contains(['{', '}', '\\\\', ','])", "paths.is_empty()", "a pattern the gate would read as plain text is refused"),
    ("rules.rs", "|| paths.contains(char::is_whitespace)", "", "two patterns with a space between them are refused"),
    ("rules.rs", "&& !name.starts_with('_')", "", "vouching for a server doesn't cover one whose name ends in a line"),
    ("state.rs", "if text.contains('\\0') {", "if false {", "a file in another encoding refuses"),
    ("state.rs", "&& reaches(paths, &path)", "", "a link the rule can't reach doesn't matter"),
    ("state.rs", "inside.starts_with(start) || start.starts_with(&inside)", "start.starts_with(&inside)", "a link the rule can reach refuses"),
]


def attempt(crate, fault):
    name, old, new, guarantee = fault
    path = crate / "src" / name
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        return guarantee, f"the fault doesn't fit the code ({source.count(old)} places)"
    path.write_text(source.replace(old, new), encoding="utf-8")
    try:
        run = subprocess.run(["cargo", "test", "--quiet", "--offline"], cwd=crate, capture_output=True, text=True, timeout=600,
                             env={**os.environ, "CARGO_PROFILE_DEV_DEBUG": "0", "CARGO_INCREMENTAL": "0"})
    finally:
        path.write_text(source, encoding="utf-8")
    if run.returncode == 0:
        return guarantee, "NOT CAUGHT"
    return guarantee, "caught" if "panicked at" in run.stdout + run.stderr else "didn't compile"


def share(faults):
    """One copy of the crate for each worker, so its dependencies are built once."""
    with tempfile.TemporaryDirectory(dir=REPO.parent) as temp:
        crate = Path(temp) / "products/gal/enforcement"
        shutil.copytree(HERE, crate, ignore=shutil.ignore_patterns("target"))
        (Path(temp) / "research").symlink_to(REPO / "research")
        return [attempt(crate, fault) for fault in faults]


def main():
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        results = [r for part in pool.map(share, [FAULTS[i::WORKERS] for i in range(WORKERS)]) for r in part]
    for guarantee, result in results:
        print(f"{result:12} {guarantee}")
    bad = [r for r in results if r[1] != "caught"]
    print(f"{len(results) - len(bad)} of {len(results)} faults caught")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
