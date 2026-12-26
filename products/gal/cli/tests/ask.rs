//! `gal ask`: what is in a question, and when there is another one.
//!
//! No model is asked here. The tests that start Claude Code put a script in the model's place, which gives one answer after the other, each with a sentence and
//! any number of calls. So they see what Claude Code and gal make of the same answer. They are ignored unless somebody has Claude Code: `-- --ignored`.
#![cfg(unix)]

use serde_json::{json, Value};
use std::fs;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex};
use tempfile::TempDir;

const PRICE: &str = "// Takes the discount off a price.\nexport function reduced(price) {\n  return price - 10\n}\n";

struct Shop {
    _kept: TempDir,
    root: PathBuf,
}

impl Shop {
    fn new(files: &[(&str, &str)]) -> Self {
        let kept = tempfile::tempdir().unwrap();
        let root = kept.path().canonicalize().unwrap().join("shop");
        fs::create_dir_all(root.join("../home")).unwrap();
        let it = Shop { _kept: kept, root };
        [("src/price.js", PRICE), ("src/mail.js", "// Sends a mail.\nexport function send(to) {\n  return to\n}\n")].iter().chain(files).for_each(|(name, text)| it.put(name, text));
        if files.iter().any(|(name, _)| *name == ".agents/rules.gal") {
            assert_eq!(it.gal(&["apply", "--for", "claude"], None).0, 0);
        }
        it
    }

    fn put(&self, name: &str, text: &str) {
        let path = self.root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }

    fn has(&self, name: &str) -> String {
        fs::read_to_string(self.root.join(name)).unwrap_or_default()
    }

    fn gal(&self, args: &[&str], model: Option<&Model>) -> (i32, String) {
        let ours = PathBuf::from(env!("CARGO_BIN_EXE_gal")).parent().unwrap().to_path_buf();
        let path = std::env::join_paths([ours].into_iter().chain(std::env::split_paths(&std::env::var_os("PATH").unwrap()))).unwrap();
        let mut gal = Command::new("gal");
        gal.args(args).current_dir(&self.root).env_clear().env("PATH", path).env("HOME", self.root.join("../home").canonicalize().unwrap()).stdin(Stdio::null());
        // Not the administrator's settings of the computer that runs the test: with a hook of theirs on reading, gal sends no file.
        gal.env("GAL_TEST_MANAGED", self.root.join("../managed"));
        if let Some(model) = model {
            gal.env("ANTHROPIC_BASE_URL", &model.at).env("ANTHROPIC_API_KEY", "none").env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1").env("DISABLE_AUTOUPDATER", "1");
        }
        let out = gal.output().unwrap();
        (out.status.code().unwrap(), String::from_utf8_lossy(&out.stdout).into_owned() + &String::from_utf8_lossy(&out.stderr))
    }

    /// Asks with these answers of the model. Gives what was printed, and each question that arrived.
    fn asks(&self, answers: Vec<Value>, request: &str) -> (String, Vec<Value>) {
        let model = Model::new(&self.root, answers);
        let (code, said) = self.gal(&["ask", request, "--", "--permission-mode", "acceptEdits", "--allowedTools", "Bash(echo *)", "Bash(false *)"], Some(&model));
        assert_eq!(code, 0, "{said}");
        let seen = model.seen.lock().unwrap().clone();
        (said, seen)
    }
}

/// Stands in for the model.
struct Model {
    at: String,
    seen: Arc<Mutex<Vec<Value>>>,
}

fn call(tool: &str, input: Value) -> Value {
    json!([tool, input])
}

/// `ROOT` in a path is the project's folder.
fn answer(say: &str, calls: &[Value]) -> Value {
    json!({ "say": say, "calls": calls })
}

fn change(file: &str, find: &str, with: &str) -> Value {
    call("Edit", json!({ "file_path": format!("ROOT/{file}"), "old_string": find, "new_string": with }))
}

fn run(command: &str) -> Value {
    call("Bash", json!({ "command": command, "description": "a step" }))
}

impl Model {
    fn new(root: &std::path::Path, answers: Vec<Value>) -> Self {
        let server = TcpListener::bind("127.0.0.1:0").unwrap();
        let (at, seen, root) = (format!("http://{}", server.local_addr().unwrap()), Arc::new(Mutex::new(Vec::new())), root.to_str().unwrap().to_string());
        let kept: Arc<Mutex<Vec<Value>>> = seen.clone();
        std::thread::spawn(move || {
            for mut stream in server.incoming().flatten() {
                let (mut all, mut part) = (Vec::new(), [0; 65536]);
                let (head, asked) = loop {
                    let n = stream.read(&mut part).unwrap_or(0);
                    all.extend(&part[..n]);
                    let end = all.windows(4).position(|w| w == b"\r\n\r\n").unwrap_or(0);
                    let head = String::from_utf8_lossy(&all[..end]).to_lowercase();
                    let length = head.lines().find_map(|l| l.strip_prefix("content-length:")?.trim().parse::<usize>().ok()).unwrap_or(0);
                    if n == 0 || (end > 0 && all.len() >= end + 4 + length) {
                        break (head, serde_json::from_slice::<Value>(all.get(end + 4..).unwrap_or_default()).unwrap_or_default());
                    }
                };
                let (kind, said) = if !head.starts_with("post") || head.contains("count_tokens") || !asked["tools"].is_array() {
                    ("application/json", json!({ "input_tokens": 1 }).to_string())
                } else {
                    let mut seen = kept.lock().unwrap();
                    seen.push(asked);
                    ("text/event-stream", events(seen.len(), &answers[seen.len().min(answers.len()) - 1], &root))
                };
                let _ = write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{said}", said.len());
            }
        });
        Model { at, seen }
    }
}

/// One answer in the form in which the model's maker sends it.
fn events(n: usize, answer: &Value, root: &str) -> String {
    let usage = json!({ "input_tokens": 1, "output_tokens": 1 });
    let calls = answer["calls"].as_array().unwrap();
    let mut all = vec![("message_start", json!({ "message": { "id": format!("msg_{n}"), "type": "message", "role": "assistant", "model": "m", "content": [], "stop_reason": null, "stop_sequence": null, "usage": usage } }))];
    let text = (json!({ "type": "text", "text": "" }), json!({ "type": "text_delta", "text": answer["say"] }));
    let tools = calls.iter().enumerate().map(|(i, c)| {
        let input = c[1].to_string().replace("ROOT", root);
        (json!({ "type": "tool_use", "id": format!("toolu_{n}_{i}"), "name": c[0], "input": {} }), json!({ "type": "input_json_delta", "partial_json": input }))
    });
    for (i, (block, delta)) in [text].into_iter().chain(tools).enumerate() {
        all.push(("content_block_start", json!({ "index": i, "content_block": block })));
        all.push(("content_block_delta", json!({ "index": i, "delta": delta })));
        all.push(("content_block_stop", json!({ "index": i })));
    }
    all.push(("message_delta", json!({ "delta": { "stop_reason": if calls.is_empty() { "end_turn" } else { "tool_use" }, "stop_sequence": null }, "usage": usage })));
    all.push(("message_stop", json!({})));
    all.into_iter().map(|(name, mut data)| { data["type"] = json!(name); format!("event: {name}\ndata: {data}\n\n") }).collect()
}

fn effort(asked: &Value) -> &str {
    asked["output_config"]["effort"].as_str().unwrap_or("none")
}

#[test]
fn a_request_without_a_file_gets_the_parts_that_it_is_likely_about() {
    let rules = "[[control]]\non = { target = \"src/price.js\" }\nsay = \"Prices are whole cents.\"\n\n[[control]]\non = { effect = \"read\", target = \"src/closed.js\" }\ndecide = \"deny\"\n\n[end]\n";
    let secret = "export const discountKey = 'discount-word'\n";
    let it = Shop::new(&[(".agents/rules.gal", rules), ("src/closed.js", secret), (".env", "DISCOUNT=discount-word\n"), ("package-lock.json", "{\"discount-word\": 1}\n"), ("src/also-closed.js", secret), (".claude/settings.local.json", r#"{"permissions":{"deny":["Read(./src/also-closed.js)"]}}"#)]);
    // What git leaves out may hold anything, and nobody named it.
    it.put(".gitignore", "local/\n");
    it.put("local/discount.js", secret);
    assert!(Command::new("git").args(["init", "-q"]).current_dir(&it.root).status().unwrap().success());
    std::os::unix::fs::symlink("closed.js", it.root.join("src/open.js")).unwrap();
    let (code, said) = it.gal(&["ask", "--show", "The discount is taken off in the wrong way"], None);
    assert!(code == 0 && said.contains("Parts of the project that this may be about, the likeliest first:\nsrc/price.js\n```\n// Takes the discount off a price."), "{said}");
    // Its rules come with it. What may not be read isn't even named.
    assert!(said.contains("- Prices are whole cents.") && !said.contains("discount-word") && !said.contains("discountKey") && !said.contains("open.js"), "{said}");
    // Of a long file, only the parts go along.
    let long: String = (0..60).map(|n| format!("export function step{n}(rows) {{\n  // {}\n  return rows\n}}\n\n", "and so on ".repeat(8))).collect();
    it.put("src/orders.js", &format!("{long}// Takes an order back.\nexport function cancelled(rows) {{\n  return rows\n}}\n"));
    let (_, said) = it.gal(&["ask", "--show", "Cancelled orders are still shown"], None);
    assert!(said.contains("likeliest first:\nsrc/orders.js: cancelled\n```\n// Takes an order back.\n") && !said.contains("and so on and so on"), "{said}");
    // Who names a file gets this one, and nothing is guessed.
    let (_, said) = it.gal(&["ask", "--show", "Take the discount off in src/mail.js"], None);
    assert!(said.contains("src/mail.js is now:") && !said.contains("Parts of the project"), "{said}");
    let (_, said) = it.gal(&["ask", "--show", "Hello"], None);
    assert!(!said.contains("Parts of the project") && said.ends_with("\n\nHello\n"), "{said}");
}

#[test]
#[ignore = "starts Claude Code"]
fn one_question_is_enough_when_nothing_goes_wrong() {
    let it = Shop::new(&[]);
    let (said, seen) = it.asks(vec![answer("Done: The discount is 20 now.", &[change("src/price.js", "- 10", "- 20"), run("echo fine")]), answer("too much", &[])], "Make the discount 20 in src/price.js");
    assert_eq!(seen.len(), 1, "{said}");
    assert!(it.has("src/price.js").contains("- 20") && said.contains("\nThe discount is 20 now.\n") && said.contains("1 question, ") && !said.contains("Done:"), "{said}");
    assert_eq!(effort(&seen[0]), "low");
    // The next request knows of it.
    assert!(it.gal(&["ask", "--show", "Make it 30"], None).1.contains("- Asked: Make the discount 20 in src/price.js\n"));
    // An answer without a call is an answer.
    let (said, seen) = it.asks(vec![answer("It takes 20 off.", &[])], "What does src/price.js do?");
    assert!(seen.len() == 1 && said.contains("\nIt takes 20 off.\n"), "{said}");
}

/// Theorem of question 031: a question for each surprise. A surprise is a call that failed, one that wasn't allowed, something that it wanted to see, and a rule
/// that it hadn't heard.
#[test]
#[ignore = "starts Claude Code"]
fn whatever_is_a_surprise_is_asked_about() {
    let last = || answer("Done: Now it is right.", &[run("echo right")]);
    for (first, why) in [
        (answer("Done: x", &[change("src/price.js", "- 10", "- 20"), run("false x")]), "Exit code 1"),
        (answer("Done: x", &[change("src/price.js", "not there", "- 20"), run("echo later")]), "String to replace not found"),
        (answer("Done: x", &[run("node -e 1")]), "requires approval"),
        (answer("I look first.", &[call("Read", json!({ "file_path": "ROOT/src/mail.js" }))]), "Sends a mail."),
    ] {
        let it = Shop::new(&[]);
        let (said, seen) = it.asks(vec![first, last(), answer("too much", &[])], "Do it");
        assert_eq!(seen.len(), 2, "{why}: {said}");
        assert!(seen[1]["messages"].to_string().contains(why) && said.contains("\nNow it is right.\n"), "{why}: {}", seen[1]["messages"]);
    }
    let it = Shop::new(&[(".agents/rules.gal", "[[control]]\non = { target = \"src/price.js\" }\nsay = \"Prices are whole cents.\"\n\n[end]\n")]);
    let (said, seen) = it.asks(vec![answer("Done: x", &[change("src/price.js", "- 10", "- 20")]), last(), answer("too much", &[])], "Do it");
    assert!(seen.len() == 2 && !seen[0].to_string().contains("whole cents") && seen[1].to_string().contains("Prices are whole cents."), "{said}");
}

/// Claude Code asks nobody at the end if a program ends the work. So gal doesn't end it where somebody waits for the end.
#[test]
#[ignore = "starts Claude Code"]
fn nobody_who_waits_for_the_end_is_left_out() {
    let done = || answer("Done: The discount is 20 now.", &[change("src/price.js", "- 10", "- 20")]);
    let hook = |moment: &str| json!({ "hooks": { moment: [{ "hooks": [{ "type": "command", "command": "echo x >> asked.txt" }] }] } }).to_string();
    for moment in ["Stop", "PostToolUse", "PostToolBatch"] {
        let it = Shop::new(&[(".claude/settings.json", &hook(moment))]);
        let (said, seen) = it.asks(vec![done(), answer("Done: That was it.", &[])], "Make the discount 20 in src/price.js");
        assert!(seen.len() == 2 && it.has("asked.txt") == "x\n" && said.contains("\nThat was it.\n"), "{moment}: {said}");
    }
    // A rule about the end holds here as everywhere.
    let it = Shop::new(&[(".agents/rules.gal", "[[control]]\non = { effect = \"finish\", target = \"src/*\", text = 'price - 20' }\ndecide = \"deny\"\nsay = \"Twenty is too much.\"\n\n[end]\n")]);
    let (said, seen) = it.asks(vec![done(), answer("That was it.", &[]), answer("Done: It is 15.", &[change("src/price.js", "- 20", "- 15")]), answer("It is 15.", &[])], "Make the discount 20 in src/price.js");
    assert!(seen.len() == 4 && seen[2].to_string().contains("Twenty is too much.") && it.has("src/price.js").contains("- 15"), "{said}");
}

#[test]
#[ignore = "starts Claude Code"]
fn it_thinks_more_only_when_little_wasnt_enough() {
    let it = Shop::new(&[]);
    let mut answers: Vec<Value> = (0..5).map(|n| answer(&format!("Done: try {n}"), &[run(&format!("false {n}"))])).collect();
    answers.push(answer("Done: Found it.", &[run("echo right")]));
    let (said, seen) = it.asks(answers.clone(), "Find it");
    assert_eq!(seen.iter().map(effort).collect::<Vec<_>>(), ["low", "low", "low", "low", "low", "medium"], "{said}");
    // The new question holds what was tried, and nothing else of the old conversation.
    let new = seen[5]["messages"].to_string();
    assert!(new.contains("You have begun this already") && new.contains("runs false 0") && new.contains("Exit code 1") && !new.contains("tool_result") && said.contains("\nFound it.\n"), "{new}");
    // Whoever says how much to think is obeyed.
    let model = Model::new(&it.root, answers);
    let (code, said) = it.gal(&["ask", "Find it", "--", "--effort", "high", "--allowedTools", "Bash(echo *)", "Bash(false *)"], Some(&model));
    assert!(code == 0 && model.seen.lock().unwrap().iter().all(|s| effort(s) == "high"), "{said}");
    it.put(".claude/settings.json", r#"{"effortLevel":"medium"}"#);
    let (said, seen) = it.asks(vec![answer("It is 10.", &[])], "How much is taken off?");
    assert!(seen.len() == 1 && effort(&seen[0]) == "medium", "{said}");
}
