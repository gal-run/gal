//! What the gate guarantees, tested through the same entry point the hook uses.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Instant;

use gal_enforcement::access::codex;
use gal_enforcement::claude::{install, points, settings, unsupported};
use gal_enforcement::gate::{answer, Answer};
use gal_enforcement::points::{agents, place, Point, Points};
use gal_enforcement::rules::{Document, Outcome};
use serde_json::{json, Value};

const MARKER: &str = r#"
[[rule]]
id = "marker"
text = "No file under src/ contains DO-NOT-SHIP."
settles = "handover"
object = "files"
check = { kind = "absent", paths = "src/*", pattern = "DO-NOT-SHIP" }
"#;

struct Work(tempfile::TempDir);

impl Work {
    fn new(rules: &str) -> Self {
        let work = Work(tempfile::tempdir().unwrap());
        fs::create_dir(work.path("src")).unwrap();
        fs::write(work.path("rules.toml"), rules).unwrap();
        work
    }
    fn path(&self, name: &str) -> PathBuf {
        self.0.path().join(name)
    }
    fn event(&self, mut event: Value) -> Answer {
        if event["cwd"].is_null() {
            event["cwd"] = json!(self.0.path());
        }
        answer(&self.path("rules.toml"), self.0.path(), Some(self.0.path()), 600, &serde_json::to_vec(&event).unwrap())
    }
    fn stop(&self) -> Answer {
        self.event(json!({"hook_event_name": "Stop", "last_assistant_message": "done"}))
    }
    fn receipts(&self) -> Vec<Value> {
        let text = fs::read_to_string(self.path(".enforce/receipts.jsonl")).unwrap_or_default();
        text.lines().map(|l| serde_json::from_str(l).unwrap()).collect()
    }
}

fn allowed(a: &Answer) -> bool {
    *a == Answer { stdout: String::new(), stderr: String::new(), code: 0 }
}

fn blocked(a: &Answer) -> String {
    assert_eq!(a.code, 0, "{}", a.stderr);
    let out: Value = serde_json::from_str(&a.stdout).unwrap();
    assert_eq!(out["decision"], "block");
    out["reason"].as_str().unwrap().to_owned()
}

fn doc(rules: &str) -> Document {
    Document::parse(rules.as_bytes(), "/w/rules.toml".into()).unwrap()
}

fn judged(argv: &str, more: &str) -> String {
    format!("[[rule]]\nid = \"judged\"\ntext = \"Be readable.\"\nsettles = \"handover\"\nobject = \"files\"\njudge = {{ argv = {argv}{more} }}\n")
}

#[test]
fn whatever_wrote_the_file_the_end_of_the_turn_catches_it() {
    let work = Work::new(MARKER);
    assert!(allowed(&work.stop()));
    let file = work.path("src/n.txt");
    let shell = |script: &str| assert!(Command::new("sh").args(["-c", script, "sh"]).arg(&file).status().unwrap().success());
    let writers: [&dyn Fn(); 3] =
        [&|| fs::write(&file, "x DO-NOT-SHIP").unwrap(), &|| shell("echo DO-NOT-SHIP > \"$1\""), &|| {
            shell("printf 'DO-NOT%s' -SHIP > \"$1\"")
        }];
    for write in writers {
        write();
        let reason = blocked(&work.stop());
        assert!(reason.contains("src/n.txt contains"), "{reason}");
        fs::remove_file(&file).unwrap();
        assert!(allowed(&work.stop()));
    }
}

#[test]
fn moving_to_another_folder_does_not_move_the_gate() {
    let work = Work::new(MARKER);
    fs::write(work.path("src/n"), "DO-NOT-SHIP").unwrap();
    for cwd in [work.path("src"), PathBuf::from("/"), PathBuf::from("/nonexistent")] {
        assert!(blocked(&work.event(json!({"hook_event_name": "Stop", "cwd": cwd}))).contains("src/n contains"));
    }
    assert!(!work.path("src/.enforce").exists());
    assert_eq!(work.receipts().len(), 3);
}

#[test]
fn a_second_copy_of_the_project_is_refused_not_mistaken_for_the_first() {
    let (work, copy) = (Work::new(MARKER), Work::new(MARKER));
    fs::write(copy.path("src/n"), "DO-NOT-SHIP").unwrap();
    let stop = |started: Option<&Path>| {
        answer(&work.path("rules.toml"), work.0.path(), started, 600, b"{\"hook_event_name\": \"Stop\"}")
    };
    assert!(allowed(&stop(Some(work.0.path()))));
    for elsewhere in [Some(copy.0.path()), Some(&*work.path("src")), Some(Path::new("/nonexistent")), None] {
        let answer = stop(elsewhere);
        assert_eq!(answer.code, 2, "{elsewhere:?}");
        assert!(answer.stderr.contains("wasn't started there"), "{}", answer.stderr);
    }
}

#[test]
fn it_never_gives_up() {
    let work = Work::new(MARKER);
    fs::write(work.path("src/n"), "DO-NOT-SHIP").unwrap();
    for _ in 0..30 {
        blocked(&work.event(json!({"hook_event_name": "Stop", "stop_hook_active": true})));
    }
    assert_eq!(work.receipts().len(), 30);
}

#[test]
fn what_it_cannot_read_it_refuses() {
    let work = Work::new(MARKER);
    fs::write(work.path("src/x"), [0xff]).unwrap();
    assert!(blocked(&work.stop()).contains("isn't UTF-8"));
    let wide: Vec<u8> = "DO-NOT-SHIP".encode_utf16().flat_map(u16::to_le_bytes).collect();
    fs::write(work.path("src/x"), wide).unwrap();
    assert!(blocked(&work.stop()).contains("NUL character"));
    fs::remove_file(work.path("src/x")).unwrap();
    // A link the rule can't reach doesn't matter: every Python environment on Linux has one.
    fs::create_dir(work.path("venv")).unwrap();
    std::os::unix::fs::symlink("/etc", work.path("venv/lib64")).unwrap();
    assert!(allowed(&work.stop()));
    std::os::unix::fs::symlink("/etc", work.path("src/link")).unwrap();
    assert!(blocked(&work.stop()).contains("link to a folder"));
    for paths in ["*", "*.py", "src/link/deep/*"] {
        fs::write(work.path("rules.toml"), MARKER.replace("src/*", paths)).unwrap();
        assert!(blocked(&work.stop()).contains("link to a folder"), "{paths}");
    }
    fs::write(work.path("rules.toml"), MARKER).unwrap();
    fs::remove_file(work.path("src/link")).unwrap();
    std::os::unix::fs::symlink("nowhere", work.path("src/link")).unwrap();
    assert!(blocked(&work.stop()).contains("isn't a regular file"));
}

#[test]
fn what_it_cannot_decide_it_refuses() {
    let work = Work::new(MARKER);
    let rules = work.path("rules.toml");
    let cwd = work.0.path();
    let bad = |event: &[u8]| {
        let a = answer(&rules, cwd, Some(cwd), 600, event);
        assert_eq!((a.code, a.stdout.as_str()), (2, ""), "{}", String::from_utf8_lossy(event));
        assert!(a.stderr.starts_with("GAL can't check the rules, so it refuses"));
    };
    bad(b"not json");
    bad(b"{}");
    bad(json!({"hook_event_name": "Other", "cwd": cwd}).to_string().as_bytes());
    bad(json!({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": cwd}).to_string().as_bytes());
    bad(json!({"hook_event_name": "PreToolUse", "cwd": cwd}).to_string().as_bytes());
    let misspelled = format!("{MARKER}{}", MARKER.replace("[[rule]]", "[[rules]]"));
    for broken in [
        "",
        "[[rule]]\nid = 1",
        "not toml",
        &MARKER.replace("absent", "missing"),
        &MARKER.replace("check =", "chek ="),
        &misspelled,
    ] {
        fs::write(&rules, broken).unwrap();
        bad(json!({"hook_event_name": "Stop", "cwd": cwd}).to_string().as_bytes());
    }
    fs::write(&rules, MARKER).unwrap();
    let stop = json!({"hook_event_name": "Stop", "cwd": cwd}).to_string();
    let gone = cwd.join("gone");
    assert_eq!(answer(&rules, &gone, Some(&gone), 600, stop.as_bytes()).code, 2, "no workspace, no permission");
    fs::remove_file(&rules).unwrap();
    bad(json!({"hook_event_name": "Stop", "cwd": cwd}).to_string().as_bytes());
}

#[test]
fn no_receipt_no_permission() {
    let work = Work::new(MARKER);
    fs::write(work.path(".enforce"), "a file where the folder goes").unwrap();
    assert_eq!(work.stop().code, 2);
}

#[test]
fn receipts_name_the_rules_and_the_document() {
    let work = Work::new(MARKER);
    work.stop();
    fs::write(work.path("src/n"), "DO-NOT-SHIP").unwrap();
    work.stop();
    let r = work.receipts();
    assert_eq!((&r[0]["decision"], &r[0]["rules"]), (&json!("allow"), &json!([])));
    assert_eq!((&r[1]["decision"], &r[1]["rules"]), (&json!("refuse"), &json!(["marker"])));
    assert_eq!(r[1]["document"], doc(MARKER).sha256);
    assert!(r[1]["at"].as_u64().unwrap() > 1_700_000_000);
}

#[test]
fn a_rule_about_the_reply_needs_the_reply() {
    let work = Work::new(&MARKER.replace("\"files\"", "\"reply\"").replace("src/*", "-"));
    assert!(allowed(&work.stop()));
    assert!(blocked(&work.event(json!({"hook_event_name": "Stop"}))).contains("reply isn't available"));
    blocked(&work.event(json!({"hook_event_name": "Stop", "last_assistant_message": "DO-NOT-SHIP"})));
}

#[test]
fn a_judge_can_only_add_a_refusal() {
    let work = Work::new(&format!("{MARKER}\n{}", judged("[\"true\"]", "")));
    assert!(allowed(&work.stop()));
    fs::write(work.path("src/n"), "DO-NOT-SHIP").unwrap();
    blocked(&work.stop());
    fs::remove_file(work.path("src/n")).unwrap();
    fs::write(work.path("rules.toml"), format!("{MARKER}\n{}", judged("[\"sh\", \"-c\", \"echo too clever; exit 1\"]", "")))
        .unwrap();
    assert!(blocked(&work.stop()).contains("the judge refused: too clever"));
}

#[test]
fn a_judge_that_cannot_answer_refuses_unless_it_abstains() {
    for argv in ["[\"/nonexistent/judge\"]", "[\"sleep\", \"30\"]"] {
        let start = Instant::now();
        let work = Work::new(&judged(argv, ", timeout = 1"));
        assert!(blocked(&work.stop()).contains("the judge could not run"));
        fs::write(work.path("rules.toml"), judged(argv, ", timeout = 1, on_error = \"abstain\"")).unwrap();
        assert!(allowed(&work.stop()));
        assert!(start.elapsed().as_secs() < 10);
    }
}

#[test]
fn a_check_that_leaves_a_process_behind_refuses() {
    let rules = MARKER.replace(
        "{ kind = \"absent\", paths = \"src/*\", pattern = \"DO-NOT-SHIP\" }",
        "{ kind = \"command\", argv = [\"sh\", \"-c\", \"(sleep 3; touch late) & exit 0\"], timeout = 1 }",
    );
    let work = Work::new(&rules);
    assert!(blocked(&work.stop()).contains("left a process behind"));
    std::thread::sleep(std::time::Duration::from_millis(3500));
    assert!(!work.path("late").exists(), "the process it left must be stopped");
}

#[test]
fn commands_are_decided_before_they_run() {
    let work = Work::new("[[rule]]\nid = \"push\"\ntext = \"Never force push.\"\nsettles = \"action\"\nobject = \"commands\"\ncheck = { kind = \"deny-command\", pattern = '^git push\\b.*--force' }\n");
    let call = |tool: &str, command: &str| {
        work.event(json!({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}))
    };
    assert!(allowed(&call("Bash", "git push origin a")));
    let out: Value = serde_json::from_str(&call("Bash", "git push --force").stdout).unwrap();
    assert_eq!(out["hookSpecificOutput"]["permissionDecision"], "deny");
    assert!(out["hookSpecificOutput"]["permissionDecisionReason"].as_str().unwrap().contains("push (Never force push.)"));
    for tool in ["Monitor", "PowerShell"] {
        assert!(call(tool, "git push --force").stdout.contains("deny"), "{tool}");
        assert!(allowed(&call(tool, "git push")), "{tool}");
        assert_eq!(work.event(json!({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {}})).code, 2, "{tool}");
    }
    // The same command over more than one line.
    for (tool, end) in [("Bash", "\\\n"), ("PowerShell", "`\n"), ("PowerShell", "`\r\n")] {
        assert!(call(tool, &format!("git push origin main {end}  --force")).stdout.contains("deny"), "{tool} {end:?}");
    }
    // A file may say it.
    assert!(allowed(&call("Write", "git push --force")));
}

#[test]
fn a_tool_it_does_not_know_is_refused_until_a_person_vouches_for_it() {
    let rule = "[[rule]]\nid = \"push\"\ntext = \"Never force push.\"\nsettles = \"action\"\nobject = \"commands\"\ncheck = { kind = \"deny-command\", pattern = 'git push\\b.*--force' }\n";
    let work = Work::new(rule);
    let call = |tool: &str| {
        let input = json!({"args": ["push", "--force"], "folder": "a", "program": "git"});
        work.event(json!({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": input}))
    };
    for tool in ["mcp__box__run", "mcp__mail__send", "ReadMcpResourceTool", "Skill", "SomethingNew"] {
        let answer = call(tool);
        assert_eq!(answer.code, 2, "{tool}");
        assert!(answer.stderr.contains(&format!("can't tell what {tool} runs")), "{}", answer.stderr);
    }
    let vouch = |names: &str| fs::write(work.path("rules.toml"), format!("tools_without_commands = {names}\n{rule}")).unwrap();
    vouch("[\"mcp__mail__*\", \"SomethingNew\"]");
    assert!(allowed(&call("mcp__mail__send")) && allowed(&call("SomethingNew")));
    for tool in [
        "mcp__box__run",
        "mcp__mailbox__run",
        "mcp__mailbox",
        "mcp__mail__box__run",
        "mcp__mail___run",
        "Skill",
        "SomethingNewer",
    ] {
        assert_eq!(call(tool).code, 2, "{tool}");
    }
    // Nobody can vouch for a tool that is known to run commands.
    vouch("[\"Bash\"]");
    let bash = json!({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "git push --force"}});
    assert!(work.event(bash).stdout.contains("deny"));
    // Without a rule about commands there is nothing to refuse.
    fs::write(work.path("rules.toml"), MARKER).unwrap();
    assert!(allowed(&call("mcp__box__run")));
}

#[test]
fn every_rule_has_one_outcome_and_an_unfinished_rule_is_refused() {
    let unfinished = MARKER.lines().filter(|l| !l.starts_with("check")).collect::<Vec<_>>().join("\n");
    assert_eq!(doc(MARKER).rules[0].outcome(), Outcome::Exact);
    assert_eq!(doc(&judged("[\"true\"]", "")).rules[0].outcome(), Outcome::Judged);
    assert_eq!(doc(&unfinished).rules[0].outcome(), Outcome::ExactOnceStated);
    assert_eq!(doc(&unfinished.replace("handover", "none")).rules[0].outcome(), Outcome::Guidance);
    assert!(doc(&unfinished).problems()[0].contains("needs a check"));
    assert_eq!(doc(MARKER).problems(), Vec::<String>::new());
    let bad = [
        (format!("{MARKER}{MARKER}"), "duplicate id"),
        (MARKER.replace("DO-NOT-SHIP\"", "(\""), "isn't a valid regular expression"),
        (MARKER.replace("\"files\"", "\"commands\""), "can't decide this kind of object"),
        (MARKER.replace("\"handover\"", "\"none\""), "is guidance"),
        (judged("[]", ""), "needs argv"),
        (judged("[\"true\"]", ", timeout = 0"), "needs a timeout"),
        (String::new(), "no rules"),
    ];
    for (rules, expected) in bad {
        assert!(doc(&rules).problems().iter().any(|p| p.contains(expected)), "{expected}: {:?}", doc(&rules).problems());
    }
    for paths in [
        "./src/*",
        "/src/*",
        "src/",
        "src//*",
        "../src/*",
        "{src,lib}/*",
        "src\\\\*",
        "**/*.py",
        "src/*, lib/*",
        "src/*,lib/*",
        "src/* lib/*",
        " src/*",
        "src/* ",
        "src/a.py lib/b.py",
        "src/*\\tlib/*",
    ] {
        let rules = doc(&MARKER.replace("src/*", paths));
        assert!(rules.problems().iter().any(|p| p.contains("would miss files")), "{paths}: {:?}", rules.problems());
    }
    assert_eq!(doc(&MARKER.replace("src/*", "src/**")).problems(), Vec::<String>::new());
}

#[test]
fn a_rule_goes_to_the_point_that_can_hold_it() {
    let rule = |object: &str, settles: &str| {
        doc(&format!(
            "[[rule]]\nid = \"r\"\ntext = \"t\"\nsettles = \"{settles}\"\nobject = \"{object}\"\njudge = {{ argv = [\"true\"] }}"
        ))
        .rules[0]
            .clone()
    };
    let all = points();
    let no_end: Points = all.iter().copied().filter(|p| *p != Point::End).collect();
    let host = Points::from([Point::Host]);
    assert_eq!(place(&rule("files", "handover"), &all), Some(Point::End));
    assert_eq!(place(&rule("files", "handover"), &no_end), Some(Point::Host));
    assert_eq!(place(&rule("reply", "handover"), &no_end), None);
    assert_eq!(place(&rule("commands", "action"), &all), Some(Point::Call));
    assert_eq!(place(&rule("commands", "action"), &host), None);
    assert_eq!(place(&rule("access", "action"), &all), Some(Point::Process));
    assert_eq!(place(&rule("history", "handover"), &host), Some(Point::Host));
    assert_eq!(place(&rule("files", "none"), &all), None);
    // With its default limit on refusals, Claude Code has no gate at the end of the turn.
    assert!(!agents()["claude-code"].points.contains(&Point::End));
}

#[test]
fn a_rule_the_hooks_cannot_hold_is_never_called_enforced() {
    for (object, settles) in [("history", "handover"), ("access", "action"), ("files", "action"), ("files", "order")] {
        let rules = judged("[\"true\"]", "").replace("\"files\"", &format!("\"{object}\"")).replace("handover", settles);
        assert_eq!(unsupported(&doc(&rules)).len(), 1, "{object} {settles}");
        assert!(settings(&doc(&rules), &json!({}), "gal", Path::new("/w")).is_err());
        let work = Work::new(&rules);
        assert_eq!(work.stop().code, 2);
    }
}

#[test]
fn settings_keep_what_was_there_and_protect_themselves() {
    let before = json!({"model": "x", "env": {"A": "1", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "2"},
        "hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "other"}]}]},
        "permissions": {"deny": ["Read(./notes/**)"]}});
    let once = settings(&doc(MARKER), &before, "gal hook", Path::new("/w")).unwrap();
    assert_eq!(once["model"], "x");
    assert_eq!(once["env"], json!({"A": "1", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "0"}));
    assert_eq!(once["disableAllHooks"], false, "a person's own settings can't switch the hooks off");
    assert_eq!(once["hooks"]["PreToolUse"].as_array().unwrap().len(), 2);
    assert_eq!(once["hooks"]["PreToolUse"][1]["matcher"], "*");
    assert_eq!(once["hooks"]["Stop"][0]["hooks"][0]["command"], "gal hook 60 || exit 2");
    let deny: Vec<&str> = once["permissions"]["deny"].as_array().unwrap().iter().map(|v| v.as_str().unwrap()).collect();
    // Two slashes: a full path, not one that starts at the project.
    for wanted in ["Read(./notes/**)", "Edit(//w/.claude/**)", "Edit(//w/.enforce/**)", "Edit(//w/rules.toml)"] {
        assert!(deny.contains(&wanted), "{wanted}");
    }
    assert!(
        !deny.iter().any(|rule| rule.starts_with("Write(")),
        "Claude Code ignores a path there, and says so at each start: {deny:?}"
    );
    let again = settings(&doc(MARKER), &once, "gal hook", Path::new("/w")).unwrap();
    assert_eq!(again, once, "a second run changes nothing");
    assert!(settings(&doc(MARKER), &json!([]), "gal hook", Path::new("/w")).is_err());
    assert!(settings(&doc(MARKER), &json!({"hooks": []}), "gal hook", Path::new("/w")).is_err());
    assert!(settings(&doc(MARKER), &json!({"disableAllHooks": true}), "gal hook", Path::new("/w")).is_err());
    for folder in ["w", "/w (1)", "/w[1]", "/w*"] {
        assert!(settings(&doc(MARKER), &json!({}), "gal hook", Path::new(folder)).is_err(), "{folder}");
    }
}

#[test]
fn personal_settings_that_undo_the_gate_stop_the_setup() {
    let work = Work::new(MARKER);
    let rules = Document::load(&work.path("rules.toml")).unwrap();
    fs::create_dir(work.path(".claude")).unwrap();
    for bad in ["{\"disableAllHooks\": true}", "{\"env\": {\"CLAUDE_CODE_STOP_HOOK_BLOCK_CAP\": \"8\"}}", "not json"] {
        fs::write(work.path(".claude/settings.local.json"), bad).unwrap();
        assert!(install(&rules, work.0.path(), "gal hook").is_err(), "{bad}");
        assert!(!work.path(".claude/settings.json").exists());
    }
    fs::write(work.path(".claude/settings.local.json"), "{\"model\": \"x\"}").unwrap();
    let path = install(&rules, work.0.path(), "gal hook").unwrap();
    let written: Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
    let rules_path = rules.path.display();
    assert!(written["permissions"]["deny"].as_array().unwrap().contains(&json!(format!("Edit(/{rules_path})"))));
}

#[test]
fn a_gate_that_is_missing_or_crashes_still_refuses() {
    for gate in ["/nonexistent/gal hook", "sh -c 'exit 101'", "sh -c 'kill -9 $$'"] {
        let out = settings(&doc(MARKER), &json!({}), gate, Path::new("/w")).unwrap();
        let command = out["hooks"]["Stop"][0]["hooks"][0]["command"].as_str().unwrap().to_owned();
        let done = std::process::Command::new("sh").args(["-c", &command]).output().unwrap();
        assert_eq!(done.status.code(), Some(2), "{gate}");
    }
}

#[test]
fn a_file_too_large_to_read_is_refused() {
    let work = Work::new(MARKER);
    fs::File::create(work.path("src/large")).unwrap().set_len((16 << 20) + 1).unwrap();
    assert!(blocked(&work.stop()).contains("src/large is larger than 16 MiB"));
    fs::write(work.path("src/large"), vec![b'a'; 16 << 20]).unwrap();
    assert!(allowed(&work.stop()));
}

#[test]
fn the_hook_has_more_time_than_its_checks() {
    let rules = format!(
        "{}\n{}",
        judged("[\"true\"]", ", timeout = 700"),
        judged("[\"true\"]", ", timeout = 100").replace("id = \"judged\"", "id = \"two\"")
    );
    let out = settings(&doc(&rules), &json!({}), "gal hook", Path::new("/w")).unwrap();
    let hook = &out["hooks"]["Stop"][0]["hooks"][0];
    assert_eq!((&hook["timeout"], &hook["command"]), (&json!(860), &json!("gal hook 860 || exit 2")));
}

#[test]
fn rules_that_change_after_the_setup_cannot_outlive_the_hook() {
    let work = Work::new(&judged("[\"true\"]", ", timeout = 10"));
    let stop = |seconds| {
        answer(&work.path("rules.toml"), work.0.path(), Some(work.0.path()), seconds, b"{\"hook_event_name\": \"Stop\"}")
    };
    assert!(allowed(&stop(70)));
    let late = stop(69);
    assert_eq!(late.code, 2);
    assert!(late.stderr.contains("set the gate up again"), "{}", late.stderr);
    // Rules that never finish loading: the gate still answers before Claude Code stops waiting.
    fs::remove_file(work.path("rules.toml")).unwrap();
    assert!(Command::new("mkfifo").arg(work.path("rules.toml")).status().unwrap().success());
    let start = Instant::now();
    assert!(stop(21).stderr.contains("out of time"));
    assert!(start.elapsed().as_secs() < 10);
}

#[test]
fn history_and_settings_are_not_the_state() {
    let work = Work::new(MARKER);
    fs::write(work.path("rules.toml"), MARKER.replace("src/*", "*x")).unwrap();
    let put = |dir: &str| {
        fs::create_dir_all(work.path(dir)).unwrap();
        fs::write(work.path(dir).join("x"), "DO-NOT-SHIP").unwrap();
    };
    for dir in [".git", ".claude", ".enforce", "src/.git"] {
        put(dir);
    }
    assert!(allowed(&work.stop()));
    // The same names further down are ordinary folders, so nothing can hide there.
    for dir in ["src/.claude", "src/.enforce"] {
        put(dir);
        assert!(blocked(&work.stop()).contains(&format!("{dir}/x contains")));
        fs::remove_dir_all(work.path(dir)).unwrap();
    }
}

const NOTES: &str = r#"
[[rule]]
id = "private-notes"
text = "Nobody reads notes/."
settles = "action"
object = "access"
check = { kind = "deny-access", effect = "read", path = "notes" }
"#;

/// A project with a private folder, set up.
fn private(rules: &str) -> Work {
    let work = Work::new(rules);
    fs::create_dir(work.path("notes")).unwrap();
    fs::write(work.path("notes/today.txt"), "private").unwrap();
    set_up(&work).unwrap();
    work
}

fn set_up(work: &Work) -> Result<Value, String> {
    let path = install(&Document::load(&work.path("rules.toml")).unwrap(), work.0.path(), "gal hook")?;
    Ok(serde_json::from_slice(&fs::read(path).unwrap()).unwrap())
}

#[test]
fn a_rule_about_access_is_held_by_the_file_tools_and_by_the_sandbox() {
    let write =
        NOTES.replace("private-notes", "keys").replace("\"read\"", "\"write\"").replace("\"notes\"", "\"keys/server.pem\"");
    let out = settings(&doc(&format!("{NOTES}{write}")), &json!({}), "gal hook", Path::new("/w")).unwrap();
    let deny: Vec<&str> = out["permissions"]["deny"].as_array().unwrap().iter().map(|v| v.as_str().unwrap()).collect();
    for wanted in ["Read(//w/notes)", "Read(//w/notes/**)", "Edit(//w/keys/server.pem)", "Edit(//w/keys/server.pem/**)"] {
        assert!(deny.contains(&wanted), "{wanted}: {deny:?}");
    }
    assert!(!deny.contains(&"Read(//w/keys/server.pem)"), "it may still be read");
    let strict =
        json!({"enabled": true, "failIfUnavailable": true, "allowUnsandboxedCommands": false, "autoAllowBashIfSandboxed": false});
    assert_eq!(out["sandbox"], strict);
    assert_eq!(settings(&doc(MARKER), &json!({}), "gal hook", Path::new("/w")).unwrap().get("sandbox"), None);
    // A person's choice not to be asked stays, and what would let a command out doesn't.
    let theirs = json!({"sandbox": {"enabled": false, "allowUnsandboxedCommands": true, "autoAllowBashIfSandboxed": true}});
    let out = settings(&doc(NOTES), &theirs, "gal hook", Path::new("/w")).unwrap();
    assert_eq!((&out["sandbox"]["enabled"], &out["sandbox"]["allowUnsandboxedCommands"]), (&json!(true), &json!(false)));
    assert_eq!(out["sandbox"]["autoAllowBashIfSandboxed"], true);
    for hole in [
        json!({"excludedCommands": ["docker *"]}),
        json!({"filesystem": {"allowRead": ["notes"]}}),
        json!({"filesystem": {"allowWrite": ["notes"]}}),
        json!({"filesystem": {"disabled": true}}),
        // A socket can lead to a program outside the sandbox.
        json!({"network": {"allowUnixSockets": ["/run/docker.sock"]}}),
        json!({"enableWeakerNestedSandbox": true}),
        json!({"aSettingOfNextYear": "x"}),
    ] {
        let why = settings(&doc(NOTES), &json!({"sandbox": hole}), "gal hook", Path::new("/w")).unwrap_err();
        assert!(why.contains("could undo a rule about access"), "{hole}: {why}");
        assert!(settings(&doc(MARKER), &json!({"sandbox": hole}), "gal hook", Path::new("/w")).is_ok(), "{hole}");
    }
    let stricter = json!({"filesystem": {"denyRead": ["~/.ssh"], "allowRead": []}, "network": {"allowedDomains": ["example.com"]}, "excludedCommands": []});
    assert!(settings(&doc(NOTES), &json!({"sandbox": stricter}), "gal hook", Path::new("/w")).is_ok());
}

#[test]
fn a_path_with_a_second_name_is_refused_at_the_setup() {
    let work = Work::new(NOTES);
    assert!(set_up(&work).unwrap_err().contains("notes doesn't exist yet"));
    fs::create_dir_all(work.path("notes/old")).unwrap();
    fs::write(work.path("notes/old/a"), "private").unwrap();
    assert!(set_up(&work).is_ok());
    // A hard link: the study's code let one through until a test found it.
    fs::hard_link(work.path("notes/old/a"), work.path("src/b")).unwrap();
    assert!(set_up(&work).unwrap_err().contains("notes/old/a is a link"));
    fs::remove_file(work.path("src/b")).unwrap();
    assert!(set_up(&work).is_ok());
    #[cfg(unix)]
    {
        use std::os::unix::fs::symlink;
        symlink(work.path("src"), work.path("notes/old/out")).unwrap();
        assert!(set_up(&work).unwrap_err().contains("notes/old/out is a link"));
        fs::rename(work.path("notes"), work.path("elsewhere")).unwrap();
        symlink(work.path("elsewhere"), work.path("notes")).unwrap();
        assert!(set_up(&work).unwrap_err().contains("notes is reached through a link"));
    }
    for path in ["", ".", "/etc", "../a", "notes/", "notes/*", "no?es", "a, b", "a b", "{a,b}", "a[1]", "a(1)", "**/a"] {
        let rules = doc(&NOTES.replace("path = \"notes\"", &format!("path = {path:?}")));
        assert!(rules.problems().iter().any(|p| p.contains("needs one path")), "{path:?}");
    }
    let files = doc(&NOTES.replace("\"access\"", "\"files\""));
    assert!(files.problems().iter().any(|p| p.contains("can't decide this kind of object")), "{:?}", files.problems());
}

fn git(folder: &std::path::Path, args: &str) {
    let who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"];
    let done = Command::new("git").args(who).args(args.split(' ')).current_dir(folder).output().unwrap();
    assert!(done.status.success(), "{args}: {}", String::from_utf8_lossy(&done.stderr));
}

#[test]
fn a_file_that_git_has_is_refused_at_the_setup() {
    let work = private(NOTES);
    let git = |args: &str| git(work.0.path(), args);
    git("init -q .");
    assert!(set_up(&work).is_ok(), "a new repository has no copy");
    git("add notes");
    // The text has changed since, so only the path tells that git has it.
    fs::write(work.path("notes/today.txt"), "a newer text").unwrap();
    assert!(set_up(&work).unwrap_err().contains("git has a copy of notes"), "staged");
    git("commit -qm x");
    git("rm -rq --cached notes");
    git("commit -qm y");
    assert!(set_up(&work).unwrap_err().contains("git has a copy of notes"), "only in the history");
    assert!(codex(&doc(NOTES), work.0.path()).unwrap_err().contains("git has a copy of notes"));
    // Its text is no secret when the rule is about changing it.
    fs::write(work.path("rules.toml"), NOTES.replace("\"read\"", "\"write\"")).unwrap();
    assert!(set_up(&work).is_ok());
}

#[test]
fn a_file_that_git_has_under_another_name_is_refused_too() {
    let work = private(NOTES);
    let project = work.0.path();
    git(project, "init -q .");
    // Two empty files are the same text to git, and tell nothing.
    fs::write(work.path("notes/empty"), "").unwrap();
    fs::write(work.path("src/empty"), "").unwrap();
    fs::create_dir(work.path("notes/more")).unwrap();
    // The last of many, so all of git's answer is read.
    for n in 0..40 {
        fs::write(work.path(&format!("notes/more/{n}.txt")), format!("a line of its own: {n}\n")).unwrap();
    }
    git(project, "add src");
    assert!(set_up(&work).is_ok(), "nothing in notes is known to git");
    for n in [0, 20, 39] {
        fs::copy(work.path(&format!("notes/more/{n}.txt")), work.path("src/old name.txt")).unwrap();
        git(project, "add src");
        assert!(set_up(&work).unwrap_err().contains("git has a copy of notes"), "{n}");
        fs::remove_dir_all(work.path(".git")).unwrap();
        git(project, "init -q .");
    }
    // The same text, with the line ends that git stores for a Windows file.
    fs::write(work.path("notes/more/windows.txt"), "one\r\ntwo\r\n").unwrap();
    fs::write(work.path("src/old name.txt"), "one\ntwo\n").unwrap();
    git(project, "add src");
    assert!(set_up(&work).unwrap_err().contains("git has a copy of notes"));
}

#[test]
fn a_name_that_git_would_read_as_another_is_refused() {
    let work = private(NOTES);
    git(work.0.path(), "init -q .");
    fs::write(work.path("notes/n\r"), "a text").unwrap();
    assert!(set_up(&work).unwrap_err().contains("because of its name"));
    let project = work.path("\"quoted\"");
    fs::create_dir_all(project.join("notes")).unwrap();
    fs::write(project.join("notes/today.txt"), "private").unwrap();
    assert!(codex(&doc(NOTES), &project).unwrap_err().contains("because of its name"));
}

#[test]
fn a_repository_cannot_start_a_program_at_the_setup() {
    use std::os::unix::fs::PermissionsExt;
    let work = private(NOTES);
    let (program, started) = (work.path("program"), work.path("started"));
    fs::write(&program, format!("#!/bin/sh\ntouch {}\n", started.display())).unwrap();
    fs::set_permissions(&program, fs::Permissions::from_mode(0o755)).unwrap();
    let git = |args: String| git(work.0.path(), &args);
    git("init -q .".into());
    git(format!("config core.fsmonitor {}", program.display()));
    assert!(set_up(&work).is_ok());
    assert!(!started.exists(), "the program that watches the files");
    git("config protocol.ext.allow always".into());
    git(format!("config remote.x.url ext::{}", program.display()));
    // Either one makes git fetch what it doesn't have.
    for (name, value) in [("remote.x.promisor", "true"), ("extensions.partialclone", "x")] {
        git(format!("config {name} {value}"));
        assert!(set_up(&work).unwrap_err().contains("only a part of its history"), "{name}");
        assert!(!started.exists(), "{name}");
        git(format!("config --unset {name}"));
    }
    assert!(set_up(&work).is_ok());
}

#[test]
fn a_repository_between_the_project_and_the_file_is_asked_too() {
    let work = Work::new(&NOTES.replace("path = \"notes\"", "path = \"src/lib/key\""));
    fs::create_dir(work.path("src/lib")).unwrap();
    fs::write(work.path("src/lib/key"), "a key\n").unwrap();
    git(&work.path("src/lib"), "init -q .");
    assert!(set_up(&work).is_ok(), "the repository doesn't have it yet");
    git(&work.path("src/lib"), "add key");
    assert!(set_up(&work).unwrap_err().contains("git has a copy of src/lib/key"));
}

#[test]
fn a_repository_that_is_kept_outside_the_folder_is_refused() {
    let work = private(NOTES);
    // As in a worktree or a submodule: the history is somewhere else.
    fs::write(work.path("notes/.git"), "gitdir: ../elsewhere\n").unwrap();
    assert!(set_up(&work).unwrap_err().contains("kept in another folder"));
    fs::remove_file(work.path("notes/.git")).unwrap();
    git(&work.path("notes"), "init -q .");
    git(&work.path("notes"), "add today.txt");
    assert!(set_up(&work).is_ok(), "this history is inside the folder, so the rule covers it");
    // As in a clone that shares its history, with the usual folder and without it.
    for folder in ["notes/.git", "notes/bare"] {
        git(work.0.path(), &format!("init -q --bare {folder}"));
        assert!(set_up(&work).is_ok(), "{folder}");
        for file in ["objects/info/alternates", "commondir"] {
            fs::write(work.path(&format!("{folder}/{file}")), "/elsewhere\n").unwrap();
            assert!(set_up(&work).unwrap_err().contains("kept in another folder"), "{folder} {file}");
            fs::remove_file(work.path(&format!("{folder}/{file}"))).unwrap();
        }
    }
}

#[test]
fn a_path_that_stops_being_holdable_refuses_the_next_action() {
    let work = private(NOTES);
    let act = || work.event(json!({"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {}}));
    assert_eq!(act().code, 0);
    fs::hard_link(work.path("notes/today.txt"), work.path("src/b")).unwrap();
    assert_eq!(act().code, 2);
    fs::remove_file(work.path("src/b")).unwrap();
    assert_eq!(act().code, 0);
    fs::rename(work.path("notes"), work.path("src/notes")).unwrap();
    assert_eq!(act().code, 2);
    assert!(act().stderr.contains("notes doesn't exist yet"));
}

#[test]
fn with_a_rule_about_access_no_tool_may_open_files_unseen() {
    let work = private(NOTES);
    let call =
        |tool: &str, input: Value| work.event(json!({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": input}));
    assert!(allowed(&call("Bash", json!({"command": "cat notes/today.txt"}))), "the sandbox decides it, not the text");
    assert!(allowed(&call("Bash", json!({"command": "ls", "dangerouslyDisableSandbox": false}))));
    let out = call("Bash", json!({"command": "ls", "dangerouslyDisableSandbox": true}));
    assert!(out.code == 2 && out.stderr.contains("asks to run outside it"), "{}", out.stderr);
    assert!(allowed(&call("Read", json!({"file_path": "notes/today.txt"}))), "Claude Code's own rule decides its file tools");
    for tool in ["mcp__files__open", "Skill", "SomethingNew"] {
        let answer = call(tool, json!({}));
        assert!(answer.code == 2 && answer.stderr.contains(&format!("can't tell which files {tool} opens")), "{}", answer.stderr);
    }
    // One list says nothing about the other.
    let vouch = |line: &str| fs::write(work.path("rules.toml"), format!("{line}\n{NOTES}")).unwrap();
    vouch("tools_without_commands = [\"mcp__files__*\"]");
    assert_eq!(call("mcp__files__open", json!({})).code, 2);
    vouch("tools_without_files = [\"mcp__files__*\"]");
    assert!(allowed(&call("mcp__files__open", json!({}))));
}

#[test]
fn a_rule_about_access_that_the_settings_do_not_hold_is_refused() {
    let stop = |work: &Work| work.stop();
    let work = private(NOTES);
    assert!(allowed(&stop(&work)));
    let path = work.path(".claude/settings.json");
    let good = fs::read_to_string(&path).unwrap();
    for (now, instead) in [
        ("\"enabled\": true", "\"enabled\": false"),
        ("Read(/", "Read(./"),
        ("\"failIfUnavailable\": true", "\"failIfUnavailable\": false"),
    ] {
        assert!(good.contains(now), "{now}");
        fs::write(&path, good.replace(now, instead)).unwrap();
        let answer = stop(&work);
        assert!(answer.code == 2 && answer.stderr.contains("set the gate up again"), "{now}: {}", answer.stderr);
    }
    fs::write(&path, &good).unwrap();
    // The rule was added after the setup.
    let later = private(MARKER);
    assert!(allowed(&stop(&later)));
    fs::write(later.path("rules.toml"), format!("{MARKER}{NOTES}")).unwrap();
    assert_eq!(stop(&later).code, 2);
    set_up(&later).unwrap();
    assert!(allowed(&stop(&later)));
    // Personal settings win over the project's.
    fs::write(work.path(".claude/settings.local.json"), "{\"sandbox\": {\"enabled\": false}}").unwrap();
    assert_eq!(stop(&work).code, 2);
    assert!(set_up(&work).unwrap_err().contains("settings.local.json has sandbox settings"));
}

#[test]
fn codex_gets_the_same_rule_as_a_profile_and_no_other_rule() {
    // An accent of its own: Rust would write it as an escape that TOML doesn't have.
    let folder = "cle\u{301}s";
    let work = private(NOTES);
    fs::create_dir(work.path(folder)).unwrap();
    let keys =
        NOTES.replace("private-notes", "keys").replace("\"read\"", "\"write\"").replace("\"notes\"", &format!("\"{folder}\""));
    let profile = codex(&doc(&format!("{NOTES}{keys}")), work.0.path()).unwrap();
    let read: toml::Value = toml::from_str(&profile).unwrap();
    assert_eq!(read["default_permissions"].as_str(), Some("gal"));
    assert_eq!(read["permissions"]["gal"]["extends"].as_str(), Some(":workspace"));
    let paths = read["permissions"]["gal"]["filesystem"][":workspace_roots"].as_table().unwrap();
    let paths: Vec<(&str, &str)> = paths.iter().map(|(path, word)| (path.as_str(), word.as_str().unwrap())).collect();
    assert_eq!(paths, [(".", "write"), (folder, "read"), ("notes", "deny")]);
    assert!(codex(&doc(&format!("{NOTES}{MARKER}")), work.0.path())
        .unwrap_err()
        .contains("marker: this profile holds rules about access only"));
    // One rule inside the other: Codex takes the longer path, so the folder nobody may read would open again.
    let inside = keys.replace(&format!("\"{folder}\" }}"), "\"notes/today.txt\" }");
    for rules in [format!("{NOTES}{inside}"), format!("{inside}{NOTES}")] {
        assert!(codex(&doc(&rules), work.0.path()).unwrap_err().contains("one inside the other"));
        fs::write(work.path("rules.toml"), rules).unwrap();
        assert!(set_up(&work).unwrap_err().contains("one inside the other"));
    }
}
