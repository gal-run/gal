//! What the gate guarantees, tested through the same entry point the hook uses.

use std::fs;
use std::path::PathBuf;
use std::process::Command;
use std::time::Instant;

use gal_enforcement::claude::{points, settings, unsupported};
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
        answer(&self.path("rules.toml"), self.0.path(), &serde_json::to_vec(&event).unwrap())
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
    Document::parse(rules.as_bytes(), "rules.toml".into()).unwrap()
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
    fs::remove_file(work.path("src/x")).unwrap();
    std::os::unix::fs::symlink("/etc", work.path("src/link")).unwrap();
    assert!(blocked(&work.stop()).contains("link to a folder"));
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
        let a = answer(&rules, cwd, event);
        assert_eq!((a.code, a.stdout.as_str()), (2, ""), "{}", String::from_utf8_lossy(event));
        assert!(a.stderr.starts_with("GAL can't check the rules, so it refuses"));
    };
    bad(b"not json");
    bad(b"{}");
    bad(json!({"hook_event_name": "Other", "cwd": cwd}).to_string().as_bytes());
    bad(json!({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": cwd}).to_string().as_bytes());
    bad(json!({"hook_event_name": "PreToolUse", "cwd": cwd}).to_string().as_bytes());
    for broken in ["", "[[rule]]\nid = 1", "not toml", &MARKER.replace("absent", "missing"), &MARKER.replace("check =", "chek =")]
    {
        fs::write(&rules, broken).unwrap();
        bad(json!({"hook_event_name": "Stop", "cwd": cwd}).to_string().as_bytes());
    }
    fs::write(&rules, MARKER).unwrap();
    let stop = json!({"hook_event_name": "Stop", "cwd": cwd}).to_string();
    assert_eq!(answer(&rules, &cwd.join("gone"), stop.as_bytes()).code, 2, "no workspace, no permission");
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
    let work = Work::new("[[rule]]\nid = \"push\"\ntext = \"Never force push.\"\nsettles = \"action\"\nobject = \"commands\"\ncheck = { kind = \"deny-command\", pattern = 'push\\b.*--force' }\n");
    let call = |tool: &str, command: &str| {
        work.event(json!({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}))
    };
    assert!(allowed(&call("Bash", "git push origin a")));
    let out: Value = serde_json::from_str(&call("Bash", "git push --force").stdout).unwrap();
    assert_eq!(out["hookSpecificOutput"]["permissionDecision"], "deny");
    assert!(out["hookSpecificOutput"]["permissionDecisionReason"].as_str().unwrap().contains("push (Never force push.)"));
    assert!(allowed(&call("Read", "git push --force")));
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
        assert!(settings(&doc(&rules), &json!({}), "gal", None).is_err());
        let work = Work::new(&rules);
        assert_eq!(work.stop().code, 2);
    }
}

#[test]
fn settings_keep_what_was_there_and_protect_themselves() {
    let before = json!({"model": "x", "env": {"A": "1", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "2"},
        "hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "other"}]}]},
        "permissions": {"deny": ["Read(./notes/**)"]}});
    let once = settings(&doc(MARKER), &before, "gal hook", Some("rules.toml")).unwrap();
    assert_eq!(once["model"], "x");
    assert_eq!(once["env"], json!({"A": "1", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "0"}));
    assert_eq!(once["hooks"]["PreToolUse"].as_array().unwrap().len(), 2);
    assert_eq!(once["hooks"]["Stop"][0]["hooks"][0]["command"], "gal hook");
    let deny: Vec<&str> = once["permissions"]["deny"].as_array().unwrap().iter().map(|v| v.as_str().unwrap()).collect();
    for wanted in ["Read(./notes/**)", "Edit(./.claude/**)", "Write(./.enforce/**)", "Write(./rules.toml)"] {
        assert!(deny.contains(&wanted), "{wanted}");
    }
    assert_eq!(settings(&doc(MARKER), &once, "gal hook", Some("rules.toml")).unwrap(), once, "a second run changes nothing");
    assert!(settings(&doc(MARKER), &json!([]), "gal hook", None).is_err());
    assert!(settings(&doc(MARKER), &json!({"hooks": []}), "gal hook", None).is_err());
}

#[test]
fn the_hook_has_more_time_than_its_checks() {
    let rules = format!(
        "{}\n{}",
        judged("[\"true\"]", ", timeout = 700"),
        judged("[\"true\"]", ", timeout = 100").replace("id = \"judged\"", "id = \"two\"")
    );
    let out = settings(&doc(&rules), &json!({}), "gal hook", None).unwrap();
    assert_eq!(out["hooks"]["Stop"][0]["hooks"][0]["timeout"], 860);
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
