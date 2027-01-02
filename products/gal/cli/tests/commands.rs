//! The commands, run as programs on made-up projects. The first tests are the rules of question 015 for what a person meets first.

mod common;

use common::{answers, says, takes};
use serde_json::Value;
use std::fs;
use std::path::Path;
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");

const SKILL: &str = "---\nname: deploy\ndescription: how we deploy\n---\nSteps.\n";

const SMALL: &[(&str, &str)] = &[("AGENTS.md", "Run the tests.\n"), ("README.md", "x\n")];

/// One fault of every kind that the scan looks for.
const FAULTS: &[(&str, &str)] = &[
    ("CLAUDE.md", "Use tabs.\nSee @docs/gone.md\n"),
    ("AGENTS.md", "Run the tests.\n"),
    ("AGENTS.override.md", "Only this.\n"),
    ("api/AGENTS.md", "x\n"),
    ("GEMINI.md", "x\n"),
    (".cursor/rules/style.mdc", "x\n"),
    (".github/copilot-instructions.md", "x\n"),
    (".claude/skills/deploy/SKILL.md", SKILL),
    (".claude/skills/bad/SKILL.md", "Steps without a head.\n"),
    (".claude/commands/ship.md", "x\n"),
    (".claude/settings.json", "{\"permissions\": {\"deny\": [\"Read(./.env)\", \"Bash(git push:*)\"]}, \"hooks\": {\"PreToolUse\": [{\"hooks\": [{\"command\": \"$CLAUDE_PROJECT_DIR/.claude/hooks/gone.sh\"}]}]}}"),
    (".mcp.json", "{\"mcpServers\": {},}\n"),
    (".codex/config.toml", "model = \n"),
    (".env", "KEY=made-up\n"),
    ("server.pem", "made-up\n"),
    (".env.example", "KEY=\n"),
];

/// A project of its own: the folder for temporary files may be inside another repository.
fn tree(files: &[(&str, &str)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    fs::create_dir(dir.path().join(".git")).unwrap();
    for (rel, content) in files {
        put(dir.path(), rel, content);
    }
    dir
}

fn put(root: &Path, rel: &str, content: &str) {
    let abs = root.join(rel);
    fs::create_dir_all(abs.parent().unwrap()).unwrap();
    fs::write(abs, content).unwrap();
}

/// Runs `gal` in a folder, with only these programs on the computer. The system ends it after 20 seconds of its own work, so a test notices work without end.
fn gal(root: &Path, programs: &Path, args: &[&str]) -> Output {
    Command::new("/bin/sh").args(["-c", "ulimit -t 20 && exec \"$0\" \"$@\"", BIN]).args(args).env_clear().env("PATH", programs).env("HOME", programs).current_dir(root).stdin(Stdio::null()).output().unwrap()
}

fn out(o: &Output) -> String {
    String::from_utf8_lossy(&o.stdout).into_owned()
}

fn err(o: &Output) -> String {
    String::from_utf8_lossy(&o.stderr).into_owned()
}

/// A folder of programs, each a small shell script.
fn programs(list: &[(&str, &str)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    for (name, script) in list {
        let path = dir.path().join(name);
        fs::write(&path, format!("#!/bin/sh\nPATH=/usr/bin:/bin\n{script}\n")).unwrap();
        #[cfg(unix)]
        fs::set_permissions(&path, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    }
    dir
}

#[test]
fn an_agent_is_known_by_its_folder_and_has_the_name_that_its_people_use() {
    let nobody = tree(&[]);
    let names = |files: &[(&str, &str)], more: &[&str]| {
        let project = tree(files);
        let report: Value = serde_json::from_slice(&gal(project.path(), nobody.path(), &[&["scan", "--json"], more].concat()).stdout).unwrap();
        let names: Vec<String> = report["agents"].as_array().unwrap().iter().map(|a| a["name"].as_str().unwrap().to_string()).collect();
        (report["agents_found"].as_bool().unwrap(), names.join(", "))
    };
    for (file, name) in [
        (".cursor/rules/style.mdc", "Cursor"),
        (".cursor/mcp.json", "Cursor"),
        (".cursorrules", "Cursor"),
        (".grok/rules/style.md", "Grok Build"),
        (".windsurf/rules/style.md", "Windsurf"),
        (".windsurfrules", "Windsurf"),
        (".devin/rules/style.md", "Devin Desktop"),
        (".opencode/agent/ship.md", "OpenCode"),
        (".factory/droids/ship.md", "Factory"),
        (".qwen/settings.json", "Qwen Code"),
    ] {
        assert_eq!(names(&[(file, "{}\n"), ("AGENTS.md", "x\n")], &[]), (true, name.to_string()), "{file}");
    }
    // A name that only looks like one, and a file that many agents read.
    assert_eq!(names(&[("cursor/rules/style.mdc", "x\n"), ("AGENTS.md", "x\n")], &[]), (false, "Claude Code, Codex".to_string()));
    // Who asks for one agent may use the old name too.
    assert_eq!(names(SMALL, &["--for", "cursor"]).1, "Grok Build");
    assert_eq!(names(SMALL, &["--for", "Windsurf"]).1, "Devin Desktop");
}

#[test]
fn the_first_answer_fits_a_window_of_80_by_24_and_speaks_plainly() {
    let none = programs(&[]);
    for files in [SMALL, FAULTS, &[("README.md", "x\n")]] {
        let dir = tree(files);
        for args in [&["scan"][..], &["scan", "--for", "gemini-cli", "--for", "kiro", "--for", "zed"], &["--help"], &[]] {
            let text = out(&gal(dir.path(), none.path(), args));
            assert!(!text.is_empty() && text.lines().count() <= 23, "{args:?}: {} lines\n{text}", text.lines().count());
            // A command to type may be longer: it can't be cut.
            let wide: Vec<&str> = text.lines().filter(|l| l.chars().count() > 80).collect();
            assert!(wide.is_empty(), "{wide:?}");
            for word in ["question", "harness", "effect", "trigger", "precedence", "scope", "guidance", "001", "schema"] {
                assert!(!text.to_lowercase().contains(word), "{word}: {text}");
            }
        }
    }
}

/// Who reads projects of other people with gal must not tell them what else is on the computer.
#[test]
fn nothing_outside_the_project_is_looked_for() {
    let above = tree(&[("there.md", "x"), ("shop/.claude/settings.json", "")]);
    let project = above.path().join("shop");
    fs::create_dir(project.join(".git")).unwrap();
    let said = |name: &str| {
        let hook = |command: String| format!(r#"{{"hooks":[{{"type":"command","command":"{command}"}}]}}"#);
        let hooks = ["./", "$CLAUDE_PROJECT_DIR/", ".claude/../"].map(|start| hook(format!("{start}../{name}"))).join(",");
        fs::write(project.join(".claude/settings.json"), format!(r#"{{"hooks":{{"Stop":[{hooks}]}}}}"#)).unwrap();
        fs::write(project.join("CLAUDE.md"), format!("Use pnpm.\n@../{name}\n@docs/../../{name}\n@{}/{name}\n", above.path().display())).unwrap();
        out(&gal(&project, programs(&[]).path(), &["scan", "--all"]))
    };
    let there = said("there.md");
    assert!(there.contains("pulls in ../there.md, which lies outside the project.") && there.contains("A hook starts ../there.md, which lies outside the project.\n    Put the program into the project,"), "{there}");
    assert_eq!(there.replace("there.md", "gone.md"), said("gone.md"));
    // A link says no more than a path does.
    let link = |to: &str| {
        let _ = fs::remove_file(project.join("link.md"));
        std::os::unix::fs::symlink(to, project.join("link.md")).unwrap();
        fs::write(project.join("CLAUDE.md"), "@link.md\n@link.md/x.md\n").unwrap();
        out(&gal(&project, programs(&[]).path(), &["scan", "--all"]))
    };
    let above_it = above.path().display();
    let out_of_it = link("../there.md");
    assert!(out_of_it.contains("pulls in link.md, which lies outside the project.") && out_of_it.contains("pulls in link.md/x.md, which lies outside"), "{out_of_it}");
    for to in ["../gone.md".into(), format!("{above_it}/there.md"), format!("{above_it}/gone.md"), "docs/../../there.md".into(), "link.md".into()] {
        assert_eq!(link(&to), out_of_it, "{to}");
    }
    assert!(!link("CLAUDE.md").contains("pulls in link.md,"));
    assert!(link("gone.md").contains("pulls in link.md, which isn't there."));
    // A part of a repository may use what stands above it, up to the top.
    fs::create_dir(project.join("part")).unwrap();
    fs::write(project.join("part/CLAUDE.md"), "@../there.md\n@../CLAUDE.md\n@../../there.md\n").unwrap();
    let part = out(&gal(&project.join("part"), programs(&[]).path(), &["scan", "--all"]));
    assert!(part.contains("pulls in ../there.md, which isn't there.") && !part.contains("../CLAUDE.md") && part.contains("../../there.md, which lies outside"), "{part}");
}

#[test]
fn every_fault_is_found_and_says_what_to_do() {
    let dir = tree(FAULTS);
    let text = out(&gal(dir.path(), programs(&[]).path(), &["scan", "--all", "--for", "codex"]));
    for wanted in [
        ".codex/config.toml can't be read",
        ".mcp.json can't be read",
        "A hook starts .claude/hooks/gone.sh, which isn't there.",
        ".claude/skills/bad/SKILL.md has no name and no description.",
        "CLAUDE.md pulls in docs/gone.md, which isn't there.",
        "Claude Code doesn't read AGENTS.md.\n    echo '@AGENTS.md' >> CLAUDE.md\n",
        "read .claude/skills.\n    mkdir -p .agents && ln -s ../.claude/skills .agents/skills\n",
        "AGENTS.override.md hides AGENTS.md from Codex.",
    ] {
        assert!(text.contains(wanted), "{wanted}\n{text}");
    }
    // A file for one agent is no fault for another that has its own.
    assert!(!text.contains("read GEMINI.md") && !text.contains("read .cursor/rules"), "{text}");
    // Whether a rule holds isn't this product's question, and a file with keys isn't configuration.
    assert!(!text.contains(".env") && !text.contains("server.pem") && !text.contains("lock"), "{text}");
    let json: Value = serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap();
    for fix in json["fixes"].as_array().unwrap() {
        assert!(fix["do"].as_str().is_some_and(|d| d.len() > 5), "{fix}");
    }
}

/// What 782 public projects taught us: a false alarm costs more than a fault that isn't told.
#[test]
fn what_is_no_fault_is_not_told() {
    let none = programs(&[]);
    let scan = |files: &[(&str, &str)]| out(&gal(tree(files).path(), none.path(), &["scan", "--all", "--for", "claude"]));
    let text = "Run the tests.\n";
    for (name, claude) in [
        ("CLAUDE.md", "@./AGENTS.md\n"), ("CLAUDE.md", "\u{feff}@AGENTS.md\n"), ("CLAUDE.md", "@docs/rules.md\n"), ("CLAUDE.md", "Run  the tests."),
        (".claude/CLAUDE.md", "@../AGENTS.md\n"), (".claude/CLAUDE.md", "@../AGENTS.md\n\nMore.\n"), (".claude/CLAUDE.md", text),
    ] {
        let seen = scan(&[("AGENTS.md", text), ("docs/rules.md", "@../AGENTS.md\n"), (name, claude)]);
        assert!(seen.contains("AGENTS.md                       yes\n") && seen.contains("Nothing to fix."), "{name} {claude:?}: {seen}");
    }
    for name in ["CLAUDE.md", ".claude/CLAUDE.md"] {
        let seen = scan(&[("AGENTS.md", text), (name, "Read AGENTS.md before any task.\n")]);
        assert!(seen.contains("AGENTS.md                       partly\n") && seen.contains("the model decides whether to open it") && seen.contains("Nothing to fix."), "{name}: {seen}");
    }
    // Everything that AGENTS.md says is in CLAUDE.md too, which says more. And the other way round, for Codex.
    let more = "Run the tests.\n\nUse tabs.\n";
    for files in [[("AGENTS.md", text), ("CLAUDE.md", more)], [("AGENTS.md", more), ("CLAUDE.md", "@AGENTS.md\nUse tabs.\n")], [("AGENTS.md", text), (".claude/CLAUDE.md", text)]] {
        let seen = out(&gal(tree(&files).path(), none.path(), &["scan", "--all", "--for", "claude", "--for", "codex"]));
        assert!(!seen.contains("read AGENTS.md") && !seen.contains("AGENTS.md                       no"), "{files:?}: {seen}");
    }
    // The same skill in both folders reaches both agents. Another text under the same name doesn't.
    let skill = |last: &str| format!("---\nname: deploy\ndescription: how we deploy\n---\n{last}\n");
    for (second, wanted) in [("Steps.", true), ("Other steps.", false)] {
        let files = tree(&[("AGENTS.md", text), ("CLAUDE.md", "@AGENTS.md\n"), (".claude/skills/deploy/SKILL.md", &skill("Steps.")), (".agents/skills/deploy/SKILL.md", &skill(second)), (".codex/config.toml", "features.omit_skill_descriptions = false\n")]);
        let seen = out(&gal(files.path(), none.path(), &["scan", "--all", "--for", "claude", "--for", "codex"]));
        assert_eq!(seen.contains("Nothing to fix."), wanted, "{seen}");
    }
    // The real faults beside them are still told.
    for (name, claude, wanted) in [("CLAUDE.md", "Mine.\n", "Claude Code doesn't read AGENTS.md."), (".claude/CLAUDE.md", "@AGENTS.md\n", ".claude/CLAUDE.md pulls in AGENTS.md, which isn't there.\n    Write @../AGENTS.md instead: that file is there."), ("CLAUDE.md", "@../../AGENTS.md\n", "pulls in ../../AGENTS.md, which lies outside the project.\n    Write @AGENTS.md instead: that file is there."), ("CLAUDE.md", "@AGENTS.md\n@docs/a.md\n", "pulls in docs/a.md, which isn't there.\n    Put the file back, or take @docs/a.md out.")] {
        let seen = scan(&[("AGENTS.md", text), (name, claude)]);
        assert!(seen.contains(wanted), "{wanted}: {seen}");
    }
}

#[test]
fn check_is_for_a_pipeline() {
    let none = programs(&[]);
    let (good, bad) = (tree(SMALL), tree(FAULTS));
    assert_eq!(gal(good.path(), none.path(), &["scan", "--check"]).status.code(), Some(0));
    assert_eq!(gal(bad.path(), none.path(), &["scan", "--check"]).status.code(), Some(1));
    assert_eq!(gal(bad.path(), none.path(), &["scan"]).status.code(), Some(0));
}

#[test]
fn a_file_that_ends_after_an_agents_limit_is_told() {
    let long = "x".repeat(40_000);
    let dir = tree(&[("AGENTS.md", &long)]);
    let text = out(&gal(dir.path(), programs(&[]).path(), &["scan"]));
    assert!(text.contains("AGENTS.md is too long for Codex: the end never arrives.\n    mkdir -p .codex && echo 'project_doc_max_bytes = 65536' >> .codex/config.toml\n"), "{text}");
    assert!(text.contains("AGENTS.md                       yes            partly\n"), "{text}");

    let scan = |settings: &str| {
        put(dir.path(), ".codex/config.toml", settings);
        out(&gal(dir.path(), programs(&[]).path(), &["scan", "--for", "claude"]))
    };
    assert!(scan("project_doc_max_bytes = 65536\n").contains("Nothing to fix."));
    // A line below a table would belong to the table, and a second line with the same name breaks the file.
    for (settings, todo) in [("[features]\nhooks = true\n", "Put project_doc_max_bytes = 65536 at the top of"), ("project_doc_max_bytes = 35000\n", "Set project_doc_max_bytes to 65536 in")] {
        let text = scan(settings);
        assert!(text.contains(&format!("the end never arrives.\n    {todo} .codex/config.toml.\n")), "{settings}: {text}");
    }
    // Settings that can't be read as text are still somebody's: no command that writes over them.
    fs::write(dir.path().join(".codex/config.toml"), [0xff, 0xfe]).unwrap();
    assert!(!out(&gal(dir.path(), programs(&[]).path(), &["scan"])).contains("> .codex/config.toml"));
    put(dir.path(), "AGENTS.md", &"x".repeat(140_000));
    assert!(scan("").contains("the end never arrives.\n    Shorten it, or move parts"));
}

#[test]
fn codex_gets_the_names_of_skills_only() {
    let skill = (".agents/skills/ship/SKILL.md", "---\nname: ship\ndescription: How to release\n---\nTag it.\n");
    let told = "Codex gets the names of your skills, and not what they are for.\n    ";
    let scan = |files: &[(&str, &str)], home: &[(&str, &str)]| {
        let (none, dir, home) = (programs(&[]), tree(files), tree(home));
        let run = |home: &Path| out(&Command::new(BIN).env_clear().env("PATH", none.path()).env("HOME", home).current_dir(dir.path()).args(["scan", "--for", "codex"]).output().unwrap());
        run(home.path())
    };
    let seen = scan(&[skill], &[]);
    assert!(seen.contains(&format!("{told}mkdir -p .codex && echo 'features.omit_skill_descriptions = false' >> .codex/config.toml\n")), "{seen}");
    assert!(seen.contains(".agents/skills                  partly"), "{seen}");
    for (settings, todo) in [
        ("[features]\nhooks = true\n", "Add omit_skill_descriptions = false to [features] in .codex/config.toml."),
        ("model = \"x\"\n", "Start .codex/config.toml with features.omit_skill_descriptions = false."),
        ("features.omit_skill_descriptions = true\n", "Set omit_skill_descriptions to false in .codex/config.toml."),
    ] {
        let seen = scan(&[skill, (".codex/config.toml", settings)], &[]);
        assert!(seen.contains(&format!("{told}{todo}\n")), "{settings}: {seen}");
    }
    // Asked for in the project, in either way of writing it, or by the person. The project's word counts first.
    let (yes, no) = ("features.omit_skill_descriptions = false\n", "[features]\nomit_skill_descriptions = true\n");
    assert!(!scan(&[skill, (".codex/config.toml", yes)], &[]).contains(told));
    assert!(!scan(&[skill], &[(".codex/config.toml", yes)]).contains(told));
    assert!(scan(&[skill, (".codex/config.toml", no)], &[(".codex/config.toml", yes)]).contains(told));
    // Without skills there is nothing to say, nor while Codex doesn't read them at all.
    assert!(!scan(&[("AGENTS.md", "Run the tests.\n")], &[]).contains(told));
    assert!(!scan(&[(".claude/skills/ship/SKILL.md", skill.1)], &[]).contains(told));
    // Both commands of a project that needs both can be run one after the other.
    let long = "x".repeat(40_000);
    let both = scan(&[skill, ("AGENTS.md", &long)], &[]);
    assert_eq!(both.matches(">> .codex/config.toml").count(), 2, "{both}");
}

#[test]
fn a_file_above_the_project_that_stops_agents_md_is_told() {
    let none = programs(&[]);
    let home = tree(&[("work/shop/AGENTS.md", "Run the tests.\n"), (".claude/CLAUDE.md", "Mine.\n")]);
    let shop = home.path().join("work/shop");
    let scan = || out(&Command::new(BIN).env_clear().env("PATH", none.path()).env("HOME", home.path().canonicalize().unwrap()).current_dir(&shop).arg("scan").output().unwrap());
    // The person's own file stops nothing.
    assert!(scan().contains("AGENTS.md                       yes            yes\n"), "{}", scan());
    for name in ["CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"] {
        put(&home.path().join("work"), name, "x\n");
        let text = scan();
        assert!(text.contains("AGENTS.md                       no             yes\n"), "{name}: {text}");
        assert!(text.contains(&format!("A {name} in a folder above keeps Claude Code from AGENTS.md.\n    echo '@AGENTS.md' > CLAUDE.md\n")), "{name}: {text}");
        fs::remove_file(home.path().join("work").join(name)).unwrap();
    }
    put(&home.path().join("work"), "CLAUDE.md", "x\n");
    put(&shop, "CLAUDE.md", "@AGENTS.md\n");
    assert!(scan().contains("AGENTS.md                       yes\n") && scan().contains("Nothing to fix."), "{}", scan());
}

#[test]
fn an_installed_python_hides_nothing() {
    let none = programs(&[]);
    let dir = tree(&[("AGENTS.md", "Run the tests.\n"), (".venv/pyvenv.cfg", ""), (".venv/lib/AGENTS.md", "Not ours.\n"), (".venv/lib/CLAUDE.md", "Not ours.\n")]);
    let text = out(&gal(dir.path(), none.path(), &["scan", "--for", "claude"]));
    assert!(text.contains("  AGENTS.md                       yes\n") && text.ends_with("Nothing to fix.\n"), "{text}");
}

#[test]
fn an_agents_md_in_a_subfolder_is_answered_as_the_agents_do() {
    let none = programs(&[]);
    let scan = |files: &[(&str, &str)], agent: &str| {
        let dir = tree(files);
        out(&gal(dir.path(), none.path(), &["scan", "--all", "--for", agent]))
    };
    let claude = |files: &[(&str, &str)]| scan(files, "claude");
    let (top, sub) = (("AGENTS.md", "Run the tests.\n"), ("web/AGENTS.md", "Use yarn.\n"));
    let add = "Claude Code doesn't read web/AGENTS.md by itself.\n    echo '@AGENTS.md' >> web/CLAUDE.md\n";
    // Claude Code reads it when it opens a file there, as long as no file of its own lies at the top.
    for files in [vec![top, sub], vec![sub], vec![top, sub, ("web/CLAUDE.md", "@AGENTS.md\n")], vec![("web/CLAUDE.md", "Mine.\n"), ("web/api/AGENTS.md", "x\n")]] {
        assert!(claude(&files).ends_with("Nothing to fix.\n"), "{files:?}: {}", claude(&files));
    }
    for (name, line) in [("CLAUDE.md", "@AGENTS.md\n"), ("CLAUDE.local.md", "@AGENTS.md\n"), (".claude/CLAUDE.md", "@../AGENTS.md\n")] {
        let (alone, both) = (claude(&[(name, "Mine.\n"), sub]), claude(&[(name, line), top, sub]));
        assert!(alone.contains("web/AGENTS.md                   no\n") && alone.contains(&format!("1 to fix\n  {add}")), "{name}: {alone}");
        assert!(both.contains("AGENTS.md (2)                   partly\n") && both.contains(add), "{name}: {both}");
    }
    // A file at the top can pull it in, or only name it.
    assert!(claude(&[("CLAUDE.md", "@AGENTS.md\n@web/AGENTS.md\n"), top, sub]).ends_with("Nothing to fix.\n"));
    let named = claude(&[("CLAUDE.md", "In web, follow web/AGENTS.md.\n"), sub]);
    assert!(named.contains("Claude Code, web/AGENTS.md: CLAUDE.md names it, so the model decides whether to open it. The line @web/AGENTS.md always brings it\n"), "{named}");
    let list = claude(&[("CLAUDE.md", "@AGENTS.md\n"), ("AGENTS.md", "- [the site](web/AGENTS.md)\n"), sub]);
    assert!(list.contains("Claude Code, AGENTS.md: AGENTS.md names it, so the model decides") && list.ends_with("Nothing to fix.\n"), "{list}");
    let other = claude(&[("CLAUDE.md", "In apps/web, follow apps/web/AGENTS.md.\n"), sub]);
    assert!(other.contains(add), "another file has the same end: {other}");
    // What is written for another project, or is a part of a skill, isn't missed here.
    let others = [("templates/AGENTS.md", "x\n"), (".claude/skills/deploy/AGENTS.md", "x\n"), (".claude/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: x\n---\n")];
    assert!(claude(&[&[("CLAUDE.md", "Mine.\n")][..], &others].concat()).ends_with("Nothing to fix.\n"));
    // Nor one with a CLAUDE.md beside it: somebody has said there what Claude Code should know.
    let own = claude(&[("CLAUDE.md", "Mine.\n"), sub, ("web/CLAUDE.md", "Use npm.\n")]);
    assert!(own.contains("  web/AGENTS.md                   no\n") && own.ends_with("Nothing to fix.\n"), "{own}");
    // One command for all of them, also beside a personal file, and with a name that a shell would read as something else.
    let many = claude(&[("CLAUDE.md", "Mine.\n"), sub, ("web/CLAUDE.local.md", "Mine.\n"), ("api/AGENTS.md", "x\n"), ("my app/AGENTS.md", "x\n"), ("$(x)/AGENTS.md", "x\n")]);
    assert!(many.contains("Claude Code doesn't read AGENTS.md in 4 folders by itself.\n    for d in '$(x)' api 'my app' web; do echo '@AGENTS.md' >> \"$d/CLAUDE.md\"; done\n"), "{many}");
    // Codex reads what lies between the project's top and the folder where it starts.
    let codex = scan(&[top, sub], "codex");
    assert!(codex.contains("Codex, AGENTS.md: one in a subfolder arrives only when you start it there\n") && codex.ends_with("Nothing to fix.\n"), "{codex}");
}

/// What the scan tells a person to type has to work, whatever the file looks like.
#[test]
fn a_command_that_adds_a_line_works_at_the_end_of_every_file() {
    let none = programs(&[]);
    for (claude, sub) in [("Use tabs.\n", "Mine.\n"), ("Use tabs.", "Mine.\n"), ("Use tabs.", "Mine."), ("Use tabs.\n", "Mine."), ("", "")] {
        let dir = tree(&[("CLAUDE.md", claude), ("AGENTS.md", "Run the tests.\n"), ("web/AGENTS.md", "Use yarn.\n"), ("web/CLAUDE.md", sub), ("my app/AGENTS.md", "x\n")]);
        let scan = || -> Value { serde_json::from_slice(&gal(dir.path(), none.path(), &["scan", "--json", "--for", "claude"]).stdout).unwrap() };
        let told = scan();
        let commands: Vec<&str> = told["fixes"].as_array().unwrap().iter().map(|f| f["do"].as_str().unwrap()).collect();
        assert_eq!(commands.len(), 2, "{commands:?}");
        for command in commands {
            assert!(Command::new("sh").args(["-c", command]).current_dir(dir.path()).status().unwrap().success(), "{command}");
        }
        assert!(scan()["fixes"].as_array().unwrap().is_empty(), "{:#}", scan());
        let after = fs::read_to_string(dir.path().join("CLAUDE.md")).unwrap();
        assert!(after.starts_with(claude) && after.lines().any(|l| l == "@AGENTS.md"), "{after}");
    }
    // Whoever typed the old command has it at the end of another word, where it does nothing.
    let glued = tree(&[("CLAUDE.md", "Use tabs.@AGENTS.md\n"), ("AGENTS.md", "Run the tests.\n")]);
    let text = out(&gal(glued.path(), none.path(), &["scan", "--for", "claude"]));
    assert!(text.contains("1 to fix\n  CLAUDE.md has @AGENTS.md at the end of another word, so it does nothing.\n    Put it on a line of its own.\n"), "{text}");
}

#[test]
fn a_limit_is_only_something_to_fix_when_you_can() {
    let dir = tree(&[("AGENTS.md", "x\n")]);
    let copilot = out(&gal(dir.path(), programs(&[("codex", ""), ("copilot", "")]).path(), &["scan"]));
    assert!(copilot.contains("yes            partly\n") && copilot.contains("Nothing to fix.\nWhy partly\n  GitHub Copilot, AGENTS.md: repository-wide; not all Copilot features\n"), "{copilot}");
    let two = tree(&[("AGENTS.md", "x\n"), ("CLAUDE.md", "@AGENTS.md\nMore.\n")]);
    let copilot = out(&gal(two.path(), programs(&[("codex", ""), ("copilot", "")]).path(), &["scan"]));
    assert!(copilot.ends_with("Why partly: gal scan --all\n"), "{copilot}");
    let gemini = || out(&gal(dir.path(), programs(&[("codex", ""), ("gemini", "")]).path(), &["scan"]));
    assert!(gemini().contains("1 to fix\n  Gemini CLI reads AGENTS.md only when its settings name it.\n    Name it under context.fileName in .gemini/settings.json.\n"), "{}", gemini());
    for named in ["\"AGENTS.md\"", "[\"GEMINI.md\", \"AGENTS.md\"]"] {
        put(dir.path(), ".gemini/settings.json", &format!("{{\"context\": {{\"fileName\": {named}}}}}"));
        assert!(gemini().contains("yes            yes\n") && gemini().contains("Nothing to fix."), "{}", gemini());
    }
}

#[test]
fn a_personal_file_that_stops_agents_md_is_told() {
    for name in ["CLAUDE.local.md", ".claude/CLAUDE.md"] {
        let dir = tree(&[("AGENTS.md", "x\n"), (name, "Mine.\n")]);
        let text = out(&gal(dir.path(), programs(&[]).path(), &["scan"]));
        assert!(text.contains(&format!("{name} keeps Claude Code from AGENTS.md.\n    echo '@AGENTS.md' > CLAUDE.md\n")), "{text}");
    }
}

#[test]
fn a_less_common_file_is_shown_by_its_own_path() {
    let none = programs(&[]);
    let dir = tree(&[(".claude/CLAUDE.md", "x\n")]);
    let text = out(&gal(dir.path(), none.path(), &["scan", "--for", "codex"]));
    assert!(text.contains(".claude/CLAUDE.md               yes            no\n"), "{text}");
    assert!(text.contains("mv .claude/CLAUDE.md AGENTS.md && echo '@AGENTS.md' > CLAUDE.md"), "{text}");
    let dir = tree(&[("CLAUDE.local.md", "x\n"), ("AGENTS.override.md", "x\n")]);
    let text = out(&gal(dir.path(), none.path(), &["scan"]));
    assert!(text.contains("AGENTS.override.md              no             yes\n  CLAUDE.local.md                 yes            no\n"), "{text}");
}

#[test]
fn what_codex_reads_beside_its_documentation_is_told() {
    let dir = tree(&[(".codex/skills/deploy/SKILL.md", SKILL), ("GEMINI.md", "x\n")]);
    let report: Value = serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap();
    let answer = |file: &str| report["arrives"].as_array().unwrap().iter().find(|r| r["name"] == file).unwrap()["agents"]["openai-codex"]["answer"].clone();
    assert_eq!((answer(".codex/skills"), answer("GEMINI.md")), ("partly".into(), "no".into()));
}

#[test]
fn your_agents_are_those_set_up_here_installed_or_asked_for() {
    let names = |files: &[(&str, &str)], there: &[(&str, &str)], args: &[&str]| -> Vec<String> {
        let dir = tree(files);
        let o = gal(dir.path(), programs(there).path(), &[&["scan", "--json"], args].concat());
        let v: Value = serde_json::from_str(&out(&o)).unwrap();
        v["agents"].as_array().unwrap().iter().map(|a| a["name"].as_str().unwrap().to_string()).collect()
    };
    assert_eq!(names(&[("CLAUDE.md", "x")], &[], &[]), ["Claude Code"]);
    assert_eq!(names(&[("CLAUDE.md", "x")], &[("codex", "")], &[]), ["Claude Code", "Codex"]);
    assert_eq!(names(&[("CLAUDE.md", "x"), ("GEMINI.md", "x")], &[], &["--for", "Kiro"]), ["Claude Code", "Gemini CLI", "Kiro"]);
    assert_eq!(names(SMALL, &[], &[]), ["Claude Code", "Codex"], "nobody is named by AGENTS.md, so the two stand in");
}

/// What the scan makes of the study's words, for all 27 agents. A change here is read line by line against the study's table.
#[test]
fn what_arrives_at_each_of_the_27_agents() {
    let files = ["AGENTS.md", ".claude/rules/a.md", ".claude/skills/x/SKILL.md", ".claude/commands/a.md", ".claude/agents/a.md", ".cursor/rules/a.mdc", ".github/copilot-instructions.md", "GEMINI.md", ".mcp.json", ".kiro/steering/a.md"];
    let files: Vec<(&str, &str)> = files.iter().map(|f| (*f, if f.ends_with("json") { "{}" } else { SKILL })).collect();
    let (with, claude, shared) = (tree(&files), tree(&[("CLAUDE.md", "x\n")]), tree(&[(".agents/skills/x/SKILL.md", SKILL)]));
    let json = |dir: &TempDir| -> Value { serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap() };
    let reports = [json(&claude), json(&with), json(&shared)];
    let rows: Vec<&Value> = reports.iter().flat_map(|r| r["arrives"].as_array().unwrap()).collect();
    let mut text = String::new();
    for row in rows {
        text += &format!("{}\n", row["name"].as_str().unwrap());
        for answer in ["yes", "partly", "no", "not known"] {
            let agents = row["agents"].as_object().unwrap().iter().filter(|(_, c)| c["answer"] == answer).map(|(id, _)| id.as_str());
            text += &format!("  {answer:<10}{}\n", agents.collect::<Vec<_>>().join(" ")).replace("          \n", "\n");
        }
    }
    assert_eq!(text, include_str!("golden/arrives.txt"), "\n{text}");
}

/// Forty files that all pull each other in: each is opened once, and not forty to the power of five times.
#[test]
fn files_that_pull_each_other_in_are_read_once() {
    let names: Vec<String> = (0..40).map(|i| format!("docs/{i}.md")).collect();
    let web: String = (0..40).map(|i| format!("@{i}.md\n")).collect();
    let mut files: Vec<(&str, &str)> = names.iter().map(|n| (n.as_str(), web.as_str())).collect();
    files.extend([("AGENTS.md", "Run the tests.\n"), ("CLAUDE.md", "Use tabs.\n@docs/0.md\n")]);
    let dir = tree(&files);
    let none = programs(&[]);
    let scan = || out(&gal(dir.path(), none.path(), &["scan", "--for", "claude"]));
    assert!(scan().contains("Claude Code doesn't read AGENTS.md."), "{}", scan());
    // One line in one of them brings the text after all.
    put(dir.path(), "docs/39.md", "@../AGENTS.md\n");
    assert!(scan().contains("Nothing to fix."), "{}", scan());
}

#[test]
fn only_names_and_answers_are_sent() {
    let dir = tree(FAULTS);
    let (to, got) = takes(1);
    let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", &to]);
    assert!(o.status.success(), "{}", err(&o));
    let request = got.join().unwrap().remove(0);
    assert!(request.starts_with("PUT /v1/projects/"), "{request}");
    for (path, text) in FAULTS.iter().filter(|(_, text)| text.trim().len() > 4) {
        assert!(!request.contains(text.trim()), "the text of {path} was sent");
    }
    assert!(!request.contains(dir.path().to_str().unwrap()), "the folder's place on the computer was sent");
}

/// A service that has only the names and sizes of a repository's files, and then the text of those that the scan asks for, says the same as a computer that has all.
#[test]
fn names_and_what_is_needed_give_the_same_report() {
    let rules = "[[guidance]]\nsay = \"Use pnpm.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\nowner = \"Dana\"\n\n[end]\n";
    let pulls: &[(&str, &str)] = &[
        ("CLAUDE.md", "@docs/a.md\n"),
        ("docs/a.md", "@deep/b.md\n@gone.md\n"),
        ("docs/deep/b.md", "@../../AGENTS.md\n"),
        ("AGENTS.md", "Run the tests.\n"),
        ("docs/other.md", "secret plans\n"),
        ("src/main.rs", "fn main() {}\n"),
        (".claude/skills/a/SKILL.md", SKILL),
        (".claude/skills/a/run.py", "x = 1\n"),
    ];
    let ruled: &[(&str, &str)] = &[
        ("AGENTS.md", "x\n"),
        (".agents/rules.gal", rules),
        (".mcp.json", "{\"mcpServers\": {\"a\": {\"command\": \"x\"}}}"),
        (".codex/config.toml", "[features]\nomit_skill_descriptions = false\n"),
    ];
    let home = programs(&[]);
    for (n, files) in [FAULTS, SMALL, pulls, ruled, ruled].into_iter().enumerate() {
        let (all, bare) = (tree(&[]), tree(&[]));
        let (all, bare) = (all.path().join("shop"), bare.path().join("shop"));
        files.iter().for_each(|(name, text)| put(&all, name, text));
        if n == 4 {
            assert!(gal(&all, home.path(), &["apply"]).status.success());
        }
        let mut names: Vec<String> = Vec::new();
        for file in gal_cli::walk::walk(&all, Default::default()).unwrap().files {
            put(&bare, &file.path, &"\0".repeat(file.bytes as usize));
            names.push(file.path);
        }
        let mut had: Vec<String> = Vec::new();
        loop {
            let needs: Vec<String> = serde_json::from_str(&out(&gal(&bare, home.path(), &["scan", "--needs"]))).unwrap();
            let new: Vec<String> = needs.into_iter().filter(|p| !had.contains(p)).collect();
            if new.is_empty() {
                break;
            }
            new.iter().for_each(|p| put(&bare, p, &fs::read_to_string(all.join(p)).unwrap()));
            had.extend(new);
        }
        for args in [&["scan", "--json"][..], &["send", "--show"]] {
            let (one, other) = (gal(&all, home.path(), args), gal(&bare, home.path(), args));
            assert!(out(&one).starts_with('{') && out(&one) == out(&other), "{n} {args:?}: {}\n{}", out(&one), out(&other));
        }
        // What isn't asked for is no agent's.
        assert!(["docs/other.md", "src/main.rs", ".claude/skills/a/run.py", ".env", "server.pem", "README.md"].iter().all(|p| !had.contains(&p.to_string())), "{had:?}");
        assert!(n != 2 || had.contains(&"docs/deep/b.md".to_string()), "{had:?}");
    }
    // Not one more than those: of a skill only its first page, and no file that is too large to be opened.
    let shop = tree(pulls);
    put(shop.path(), ".agents/skills/b/SKILL.md", SKILL);
    put(shop.path(), ".agents/skills/b/run.py", "x = 1\n");
    put(shop.path(), "docs/deep/b.md", &"x".repeat((1 << 20) + 1));
    let needs: Vec<String> = serde_json::from_str(&out(&gal(shop.path(), home.path(), &["scan", "--needs"]))).unwrap();
    assert_eq!(needs, [".agents/skills/b/SKILL.md", ".claude/skills/a/SKILL.md", "AGENTS.md", "CLAUDE.md", "docs/a.md"]);
}

/// A pipeline's runner is new each time: its reports replace each other under one label, unless it is given a name.
#[test]
fn a_pipeline_sends_under_one_label() {
    let dir = tree(&[("AGENTS.md", "x\n")]);
    let home = programs(&[("hostname", "echo runner-4711")]);
    for (set, label) in [(&[("CI", "true")][..], "pipeline"), (&[("CI", "true"), ("GAL_COMPUTER", "builder")][..], "builder"), (&[("CI", "false")][..], "runner-4711")] {
        let mut command = Command::new(BIN);
        command.env_clear().env("PATH", home.path()).env("HOME", home.path()).envs(set.iter().copied()).current_dir(dir.path());
        let shown = command.args(["send", "--show", "--to", "http://127.0.0.1:9"]).output().unwrap();
        let first: Value = serde_json::from_str(out(&shown).lines().next().unwrap()).unwrap();
        assert_eq!(first["body"]["computer"], label, "{set:?}");
    }
}

/// With --show a person sees what would go out, and nothing does.
#[test]
fn what_would_be_sent_can_be_seen_first() {
    let rules = "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\nowner = \"Dana\"\n\n[end]\n";
    let dir = tree(&[("AGENTS.md", "x\n"), (".agents/rules.gal", rules)]);
    let home = programs(&[]);
    // Nothing listens there, so sending would fail.
    let shown = gal(dir.path(), home.path(), &["send", "--show", "--to", "http://127.0.0.1:9"]);
    assert!(shown.status.success() && err(&shown).is_empty(), "{}", err(&shown));
    let lines: Vec<Value> = out(&shown).lines().map(|l| serde_json::from_str(l).unwrap()).collect();
    let (to, got) = takes(2);
    assert!(gal(dir.path(), home.path(), &["send", "--to", &to]).status.success());
    assert_eq!(lines.len(), 2);
    for (line, sent) in lines.iter().zip(got.join().unwrap()) {
        assert!(sent.starts_with(&format!("PUT {} ", line["path"].as_str().unwrap())), "{sent}");
        assert_eq!(line["body"], serde_json::from_str::<Value>(sent.split_once("\r\n\r\n").unwrap().1).unwrap());
    }
    // `.github` is a project too, but no service keeps something under a name with a dot in front.
    put(dir.path(), ".github/AGENTS.md", "x\n");
    let shown = out(&gal(&dir.path().join(".github"), home.path(), &["send", "--show"]));
    assert!(shown.contains("\"path\":\"/v1/projects/_github\""), "{shown}");
}

/// Who decided goes to the governance API: each rule by what it is about, with its owner and its date as they are written.
#[test]
fn who_decided_is_sent_with_the_rules() {
    let rules = "[[guidance]]\nsay = \"Use pnpm.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\nsay = \"Ask Dana for them.\"\nowner = \"Dana\"\nuntil = \"2000-01-31\"\n\n[[control]]\non = { effect = \"run\" }\ndecide = \"ask\"\n\n[[control]]\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[[control]]\nevents = 9\ndecide = \"ask\"\n\n[end]\n";
    let dir = tree(&[("AGENTS.md", "x\n"), (".agents/rules.gal", rules)]);
    let (home, (to, got)) = (programs(&[]), takes(2));
    let o = gal(dir.path(), home.path(), &["send", "--to", &to]);
    assert!(o.status.success(), "{}", err(&o));
    assert!(out(&o).contains("Nobody has tried these rules here yet"), "{}", out(&o));
    let sent = got.join().unwrap().remove(1);
    assert!(sent.starts_with("PUT /v1/decisions/"), "{sent}");
    let body: Value = serde_json::from_str(sent.split_once("\r\n\r\n").unwrap().1).unwrap();
    let none = Value::Null;
    let expected: Vec<Value> = [("read secrets/*", "deny", "Dana", "2000-01-31"), ("run", "ask", "", ""), ("run (2)", "deny", "", ""), ("after 9 steps", "ask", "", "")].iter().map(|(rule, verdict, owner, until)| {
        let or_none = |t: &str| if t.is_empty() { none.clone() } else { t.into() };
        serde_json::json!({"rule": rule, "verdict": verdict, "owner": or_none(owner), "until": or_none(until)})
    }).collect();
    assert_eq!(body["decisions"], Value::Array(expected));
    assert!(!sent.contains("Use pnpm") && !sent.contains("Ask Dana for them"), "a text of the rules was sent: {sent}");
    // Its name is made up, because here no program tells it, and it stays the same.
    let computer = body["computer"].as_str().unwrap().to_string();
    assert_eq!(fs::read_to_string(home.path().join(".local/state/gal/computer")).unwrap(), computer);
}

/// What was tried with another version of an agent says nothing about this one.
#[test]
fn a_try_with_another_agent_is_sent_as_not_known() {
    let rules = "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[end]\n";
    let dir = tree(&[("AGENTS.md", "x\n"), (".agents/rules.gal", rules)]);
    let (home, (to, got)) = (programs(&[("claude", "exit 0")]), takes(3));
    let of = gal_cli::record::sum(&dir.path().canonicalize().unwrap().to_string_lossy());
    let tried = serde_json::json!({"of": "older", "agents": {"claude-code": {"when": 1_000_000, "program": "another", "held": 1, "failed": 0, "unknown": 0, "rules": {"deny read secrets/*": {"answer": "yes"}}}}});
    put(home.path(), &format!(".local/state/gal/tried/{of}.json"), &tried.to_string());
    let o = gal(dir.path(), home.path(), &["send", "--to", &to]);
    assert!(o.status.success(), "{}", err(&o));
    let sent = got.join().unwrap().remove(2);
    let proof: Value = serde_json::from_str(sent.split_once("\r\n\r\n").unwrap().1).unwrap();
    assert_eq!(proof["agents"], serde_json::json!([{"id": "claude-code", "name": "Claude Code", "at": 1_000_000}]));
    assert_eq!(proof["rows"][0]["agents"]["claude-code"], serde_json::json!({"answer": "not known", "why": "there is another Claude Code since it was tried"}));
    // The service sees by these two that the rules have changed since.
    assert!(proof["tried"] == "older" && proof["rules"] == gal_cli::record::sum(rules).as_str(), "{proof}");
}

#[test]
fn sending_fails_plainly_and_keeps_a_token_off_open_lines() {
    let dir = tree(SMALL);
    let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", "http://127.0.0.1:9"]);
    assert!(o.status.code() == Some(1) && err(&o).contains("no service answers at http://127.0.0.1:9"), "{}", err(&o));
    for open in ["http://example.invalid", "http://localhost.example.invalid", "http://127.0.0.1.example.invalid", "http://localhost:x@example.invalid"] {
        let o = Command::new(BIN).env_clear().env("GAL_TOKEN", "made-up").current_dir(dir.path()).args(["send", "--to", open]).output().unwrap();
        assert!(err(&o).contains("the token would travel in the open"), "{open}: {}", err(&o));
    }
    // This computer itself is fine: here nothing listens there.
    for local in ["http://127.0.0.1:9", "http://localhost:9", "http://[::1]:9"] {
        let o = Command::new(BIN).env_clear().env("GAL_TOKEN", "made-up").current_dir(dir.path()).args(["send", "--to", local]).output().unwrap();
        assert!(err(&o).contains("no service answers at"), "{local}: {}", err(&o));
    }
}

#[test]
fn an_older_service_takes_the_report_without_the_computer() {
    let dir = tree(SMALL);
    // What a service of 0.9.3 answers to a field that it doesn't know.
    let body = r#"{"error":"this isn't a report of gal scan: json: unknown field \"computer\""}"#;
    let refusal = format!("HTTP/1.1 400 Bad Request\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}", body.len());
    let (to, got) = answers(vec![refusal, "HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n".into()]);
    let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", &to]);
    assert!(o.status.success(), "{}", err(&o));
    let sent: Vec<Value> = got.join().unwrap().iter().map(|r| serde_json::from_str(r.split_once("\r\n\r\n").unwrap().1).unwrap()).collect();
    assert!(sent[0]["computer"].is_string() && sent[1].get("computer").is_none(), "{sent:?}");
}

#[test]
fn unrelated_rejections_are_not_retried_without_the_label() {
    for (status, field) in [(400, "schema"), (503, "computer")] {
        let dir = tree(SMALL);
        let body = format!(r#"{{"error":"json: unknown field \"{field}\""}}"#);
        let refusal = format!("HTTP/1.1 {status} Error\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}", body.len());
        let (to, got) = answers(vec![refusal]);
        let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", &to]);
        assert!(!o.status.success());
        assert!(err(&o).contains(&format!("answered {status}")), "{}", err(&o));
        assert_eq!(got.join().unwrap().len(), 1);
    }
}

#[test]
fn a_refusal_comes_with_the_words_of_the_service() {
    let dir = tree(SMALL);
    let answer = |kind: &str, body: &str| format!("HTTP/1.1 403 Forbidden\r\nContent-Type: {kind}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}", body.len());
    let long = "a".repeat(3000);
    for (kind, body, shown) in [
        ("application/json", "{\"error\":\"this team is closed\"}", " answered 403: this team is closed."),
        ("text/plain; charset=utf-8", "not \u{1b}[31mhere\n", " answered 403: not \\u{1b}[31mhere."),
        // A page of somebody on the way, and an answer that isn't JSON.
        ("text/html", "<html>blocked</html>", " answered 403."),
        ("application/json", "{\"error\"", " answered 403."),
        ("text/plain", &long, &format!(" answered 403: {}.", "a".repeat(300))),
    ] {
        let (to, _) = says(1, answer(kind, body));
        let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", &to]);
        assert!(o.status.code() == Some(1) && err(&o).contains(&format!("{to}{shown}")), "{shown}: {}", err(&o));
    }
}

#[test]
fn an_unknown_command_or_option_shows_the_help() {
    let dir = tree(SMALL);
    let none = programs(&[]);
    for unknown in ["install", "lock"] {
        assert!(err(&gal(dir.path(), none.path(), &[unknown])).contains("gal scan          see what arrives"));
    }
    for command in ["scan", "send"] {
        let o = gal(dir.path(), none.path(), &[command, "--nope"]);
        assert!(o.status.code() == Some(2) && err(&o).contains(&format!("usage: gal {command}")), "{command}: {}", err(&o));
        assert!(out(&gal(dir.path(), none.path(), &[command, "--help"])).starts_with(&format!("usage: gal {command}")));
    }
}

/// Git knows what the project had once. The scan asks whether a line that names it is still right, and counts it as no fault.
#[test]
fn a_line_that_names_something_which_is_gone_is_shown() {
    let same = "- `src/limit.js`: how many can come\n- Read `docs/setup.md#first` before you start\n- `src/never.js` was never here\n- `lib/old.js` was removed, don't bring it back\n- `dist/app.js` runs it, and `api/main.go` serves it\n- The tests are in `tests/unit/`\n";
    let dir = tree(&[("AGENTS.md", same), ("CLAUDE.md", same), ("web/AGENTS.md", "Look at `page.js` and `../src/limit.js`.\n"), (".gitignore", "dist/\n"), ("services/api/main.go", "x\n")]);
    let root = dir.path();
    fs::remove_dir(root.join(".git")).unwrap();
    let git = |day: &str, args: &[&str]| {
        let mut git = Command::new("git");
        git.args(["-c", "user.name=x", "-c", "user.email=x@x", "-c", "init.defaultBranch=main"]).args(args).current_dir(root).env("GIT_COMMITTER_DATE", format!("{day}T12:00:00Z")).env("GIT_CONFIG_GLOBAL", "/dev/null");
        assert!(git.output().unwrap().status.success(), "git {args:?}");
    };
    let scan = |at: &str, args: &[&str]| {
        let programs = std::env::var("PATH").unwrap();
        let said = Command::new(BIN).env_clear().env("PATH", programs).env("HOME", root.join("home")).current_dir(root.join(at)).stdin(Stdio::null()).arg("scan").args(args).output().unwrap();
        (out(&said), said.status.code())
    };
    assert!(!scan("", &[]).0.contains("still right"), "without git nobody knows");

    for path in ["src/limit.js", "docs/setup.md", "lib/old.js", "dist/app.js", "web/page.js", "tests/unit/a.js", "tests/unit/b/c.js"] {
        put(root, path, &format!("{path}\nand some more\n"));
    }
    git("2026-01-01", &["init", "-q"]);
    git("2026-01-01", &["add", "-A", "-f"]);
    git("2026-01-01", &["commit", "-qm", "all"]);
    let before = scan("", &["--check"]);
    assert!(!before.0.contains("still right"), "{}", before.0);
    git("2026-02-02", &["rm", "-q", "-r", "src/limit.js", "lib/old.js", "dist/app.js", "tests/unit/a.js"]);
    git("2026-02-02", &["commit", "-qm", "less"]);
    git("2026-03-03", &["mv", "docs/setup.md", "docs/install.md"]);
    git("2026-03-03", &["mv", "tests/unit", "tests/small"]);
    git("2026-03-03", &["mv", "web/page.js", "web/index.js"]);
    git("2026-03-03", &["commit", "-qm", "other names"]);

    let (said, code) = scan("", &["--check", "--all"]);
    let shown = said.split("Is this still right?\n").nth(1).unwrap_or_else(|| panic!("{said}"));
    let lines: Vec<&str> = shown.lines().take_while(|l| l.starts_with("  ")).map(|l| l.split(" (").next().unwrap()).collect();
    assert_eq!(lines, [
        "  AGENTS.md and CLAUDE.md, line 1, names src/limit.js", "    deleted on 2026-02-02",
        "  AGENTS.md and CLAUDE.md, line 2, names docs/setup.md", "    docs/install.md since 2026-03-03",
        "  AGENTS.md and CLAUDE.md, line 6, names tests/unit/", "    tests/small since 2026-03-03",
        "  web/AGENTS.md, line 1, names page.js", "    web/index.js since 2026-03-03",
        "  web/AGENTS.md, line 1, names ../src/limit.js", "    deleted on 2026-02-02",
    ], "{said}");
    assert_eq!(code, before.1, "it is a question and no fault");
    let all: Value = serde_json::from_str(&scan("", &["--json"]).0).unwrap();
    assert_eq!((all["gone"].as_array().unwrap().len(), &all["gone"][1]["now"]), (5, &Value::from("docs/install.md")));
    let sent = Command::new(BIN).env_clear().env("PATH", std::env::var("PATH").unwrap()).env("HOME", root.join("home")).current_dir(root).args(["send", "--show"]).output().unwrap();
    assert!(out(&sent).contains("\"arrives\"") && !out(&sent).contains("gone") && !out(&sent).contains("limit.js"), "only this computer hears of them: {}", out(&sent));

    // Also where the project is a part of a larger one.
    let part = scan("web", &[]).0;
    assert!(part.contains("AGENTS.md, line 1, names page.js\n    index.js since 2026-03-03") && !part.contains("limit.js"), "{part}");
}
