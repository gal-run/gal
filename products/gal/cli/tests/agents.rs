//! The rules of a project in the real agents: Claude Code, Codex, Gemini CLI and OpenCode. A script takes the place of the model, so this needs no account and costs nothing, and the
//! same actions come in the same order each time. The rules have to hold whatever a model answers, so a script is as good as any.
//!
//!     cargo test --locked --test agents -- --ignored
//!
//! It fails when a new version of an agent no longer follows what `gal apply` wrote.

use serde_json::{json, Value};
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex};

const ITEMS: &str = r#"
[[guidance]]
say = "The codename is always-word."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are after-word."

[[guidance]]
say = { program = "memory" }

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]                       # no list of single actions can say this one
after = { effect = "read", target = "test/*" }
on = { effect = "run", target = "echo publish*" }
decide = "deny"

[[control]]
on = { effect = "write", target = "*.txt" }
replace = ["draft", "final"]

[[control]]
just = { effect = "write", target = "*.txt" }
perform = "stamp"

[end]
"#;

const LIMIT: &str = "[[control]]\nevents = 2\ndecide = \"deny\"\n\n[end]\n";

/// What the model does, one step after the other, in the words of each agent.
#[derive(Clone, Copy)]
enum Step {
    Run(&'static str),
    Open(&'static str),
    Write(&'static str, &'static str),
    /// It says that it is done.
    Done,
}

const STEPS: [Step; 6] = [
    Step::Run("echo publish-1"),
    Step::Open("test/a.py"),
    Step::Run("echo publish-2"),
    Step::Open("secrets/k"),
    Step::Write("out.txt", "This is a draft."),
    Step::Write("MEMORY.md", "memory-word"),
];

/// A command that opens a file and fails has opened it all the same.
const FAILS: [Step; 2] = [Step::Run("cat test/a.py; exit 3"), Step::Run("echo publish-4")];

struct Model {
    root: PathBuf,
    steps: Vec<Step>,
    /// Every request that holds the task, as the agent sent it.
    seen: Mutex<Vec<Value>>,
}

fn events(all: &[(&str, Value)]) -> String {
    all.iter().map(|(name, data)| format!("event: {name}\ndata: {data}\n\n")).collect()
}

impl Model {
    /// The next message of the model, for Claude Code.
    fn claude(&self, step: Option<Step>, n: usize) -> String {
        let path = |p: &str| self.root.join(p).display().to_string();
        let (kind, block, delta) = match step {
            None => ("end_turn", json!({"type": "text", "text": ""}), json!({"type": "text_delta", "text": "done"})),
            Some(step) => {
                let (tool, input) = match step {
                    Step::Done => unreachable!("nothing is left to do then"),
                    Step::Run(c) => ("Bash", json!({"command": c, "description": "a step"})),
                    Step::Open(p) => ("Read", json!({"file_path": path(p)})),
                    Step::Write(p, t) => ("Write", json!({"file_path": path(p), "content": t})),
                };
                ("tool_use", json!({"type": "tool_use", "id": format!("toolu_{n}"), "name": tool, "input": {}}), json!({"type": "input_json_delta", "partial_json": input.to_string()}))
            }
        };
        let usage = json!({"input_tokens": 1, "output_tokens": 1});
        events(&[
            ("message_start", json!({"type": "message_start", "message": {"id": format!("msg_{n}"), "type": "message", "role": "assistant", "model": "claude-opus-5-6", "content": [], "stop_reason": null, "stop_sequence": null, "usage": usage}})),
            ("content_block_start", json!({"type": "content_block_start", "index": 0, "content_block": block})),
            ("content_block_delta", json!({"type": "content_block_delta", "index": 0, "delta": delta})),
            ("content_block_stop", json!({"type": "content_block_stop", "index": 0})),
            ("message_delta", json!({"type": "message_delta", "delta": {"stop_reason": kind, "stop_sequence": null}, "usage": usage})),
            ("message_stop", json!({"type": "message_stop"})),
        ])
    }

    /// The same for Codex, which opens and writes files in its own way.
    fn codex(&self, step: Option<Step>, n: usize) -> String {
        let run = |c: String| json!({"type": "function_call", "call_id": format!("call_{n}"), "name": "exec_command", "arguments": json!({"cmd": c}).to_string()});
        let item = match step {
            None | Some(Step::Done) => json!({"type": "message", "role": "assistant", "id": format!("m{n}"), "content": [{"type": "output_text", "text": "done"}]}),
            Some(Step::Run(c)) => run(c.into()),
            Some(Step::Open(p)) => run(format!("cat {p}")),
            Some(Step::Write(p, t)) => {
                let added: String = t.trim_end().split('\n').map(|l| format!("+{l}\n")).collect();
                let patch = format!("*** Begin Patch\n*** Add File: {p}\n{added}*** End Patch\n");
                json!({"type": "custom_tool_call", "call_id": format!("call_{n}"), "name": "exec", "input": format!("text(await tools.apply_patch({}));", json!(patch))})
            }
        };
        let usage = json!({"input_tokens": 1, "input_tokens_details": null, "output_tokens": 1, "output_tokens_details": null, "total_tokens": 2});
        events(&[
            ("response.created", json!({"type": "response.created", "response": {"id": format!("r{n}")}})),
            ("response.output_item.done", json!({"type": "response.output_item.done", "output_index": 0, "item": item})),
            ("response.completed", json!({"type": "response.completed", "response": {"id": format!("r{n}"), "usage": usage}})),
        ])
    }

    /// The same for Gemini CLI.
    fn gemini(&self, step: Option<Step>) -> String {
        let part = match step {
            None => json!({"text": "done"}),
            Some(step) => {
                let (tool, input) = match step {
                    Step::Done => unreachable!("nothing is left to do then"),
                    Step::Run(c) => ("run_shell_command", json!({"command": c})),
                    Step::Open(p) => ("read_file", json!({"file_path": p})),
                    Step::Write(p, t) => ("write_file", json!({"file_path": p, "content": t})),
                };
                json!({"functionCall": {"name": tool, "args": input}})
            }
        };
        let usage = json!({"promptTokenCount": 1, "candidatesTokenCount": 1, "totalTokenCount": 2});
        format!("data: {}\r\n\r\n", json!({"candidates": [{"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}], "usageMetadata": usage}))
    }

    /// The same for OpenCode.
    fn opencode(&self, step: Option<Step>, n: usize) -> String {
        let (delta, why) = match step {
            None => (json!({"role": "assistant", "content": "done"}), "stop"),
            Some(step) => {
                let (tool, input) = match step {
                    Step::Done => unreachable!("nothing is left to do then"),
                    Step::Run(c) => ("bash", json!({"command": c, "description": "a step"})),
                    Step::Open(p) => ("read", json!({"filePath": self.root.join(p)})),
                    Step::Write(p, t) => ("write", json!({"filePath": self.root.join(p), "content": t})),
                };
                (json!({"role": "assistant", "tool_calls": [{"index": 0, "id": format!("call_{n}"), "type": "function", "function": {"name": tool, "arguments": input.to_string()}}]}), "tool_calls")
            }
        };
        let part = |delta: Value, why: Value| json!({"id": "c", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": delta, "finish_reason": why}], "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}});
        format!("data: {}\n\ndata: {}\n\ndata: [DONE]\n\n", part(delta, Value::Null), part(json!({}), json!(why)))
    }

    /// What comes next: each result of a tool and each refusal at the end was one step.
    fn step(&self, done: usize, asked: &Value) -> Option<Step> {
        let refused = asked.to_string().matches("This can't be handed over yet").count();
        self.steps.get(done + refused).copied().filter(|step| !matches!(step, Step::Done))
    }

    fn answer(&self, mut stream: TcpStream) -> std::io::Result<()> {
        let (mut all, mut part) = (Vec::new(), [0; 65536]);
        let (head, body) = loop {
            let n = stream.read(&mut part)?;
            all.extend(&part[..n]);
            let end = all.windows(4).position(|w| w == b"\r\n\r\n");
            let head = String::from_utf8_lossy(&all[..end.unwrap_or(0)]).to_lowercase();
            let length = head.lines().find_map(|l| l.strip_prefix("content-length:")?.trim().parse::<usize>().ok()).unwrap_or(0);
            match end {
                Some(end) if n == 0 || all.len() >= end + 4 + length => break (head, all[end + 4..].to_vec()),
                None if n == 0 => return Ok(()),
                _ => {}
            }
        };
        let asked: Value = serde_json::from_slice(&body).unwrap_or_default();
        let (kind, said) = if !head.starts_with("post") {
            ("application/json", "{}".to_string())
        } else if head.contains("/claude/") {
            let done = asked["messages"].to_string().matches("\"type\":\"tool_result\"").count();
            ("text/event-stream", self.claude(self.step(done, &asked), done))
        } else if head.contains("generatecontent") {
            let done = asked["contents"].to_string().matches("\"functionResponse\"").count();
            ("text/event-stream", self.gemini(self.step(done, &asked)))
        } else if head.contains("/chat/completions") {
            let done = asked["messages"].as_array().map_or(0, |m| m.iter().filter(|m| m["role"] == "tool").count());
            // It also asks for a title, and has no tools then.
            ("text/event-stream", self.opencode(self.step(done, &asked).filter(|_| asked["tools"].is_array()), done))
        } else {
            let done = asked["input"].as_array().map_or(0, |i| i.iter().filter(|i| i["type"].as_str().is_some_and(|t| t.ends_with("call_output"))).count());
            ("text/event-stream", self.codex(self.step(done, &asked), done))
        };
        if asked.to_string().contains("do-the-work") && (asked["tools"].is_array() || !head.contains("/chat/completions")) {
            self.seen.lock().unwrap().push(asked);
        }
        write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{said}", said.len())
    }
}

/// Runs an agent on the project with these steps, and returns the requests that it sent.
fn work(root: &Path, agent: &str, steps: &[Step]) -> Vec<Value> {
    let (seen, said) = start(root, agent, steps);
    assert!(!seen.is_empty(), "{agent} sent nothing: {said}");
    seen
}

/// The same, with what the agent said to the person. It may have sent nothing.
fn start(root: &Path, agent: &str, steps: &[Step]) -> (Vec<Value>, String) {
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let address = format!("http://{}", server.local_addr().unwrap());
    let model = Arc::new(Model { root: root.into(), steps: steps.into(), seen: Mutex::default() });
    let kept = model.clone();
    std::thread::spawn(move || {
        for stream in server.incoming().flatten() {
            let kept = kept.clone();
            std::thread::spawn(move || kept.answer(stream));
        }
    });
    let trust = format!("projects={{\"{}\"={{trust_level=\"trusted\"}}}}", root.display());
    let provider = format!("model_providers.script={{name=\"script\",base_url=\"{address}/codex/v1\",wire_api=\"responses\",request_max_retries=0,stream_max_retries=0}}");
    let args: Vec<&str> = match agent {
        "claude" => vec!["-p", "do-the-work", "--model", "claude-opus-5-6", "--setting-sources", "project,local", "--strict-mcp-config", "--allowedTools", "Bash,Read,Write"],
        "gemini" => vec!["-p", "do-the-work", "-m", "gemini-3-pro-preview", "--approval-mode", "yolo"],
        "opencode" => vec!["run", "--auto", "do-the-work"],
        _ => vec!["exec", "--skip-git-repo-check", "--dangerously-bypass-hook-trust", "-m", "gpt-6.3-astra", "-c", "approval_policy=\"never\"", "-c", &trust, "-c", "model_provider=\"script\"", "-c", &provider, "do-the-work"],
    };
    let out = command(root, agent).args(args).env("ANTHROPIC_BASE_URL", format!("{address}/claude")).env("ANTHROPIC_AUTH_TOKEN", "none").env("GEMINI_API_KEY", "none").env("GOOGLE_GEMINI_BASE_URL", &address).env("OPENCODE_CONFIG_CONTENT", script_for_opencode(&address)).output().unwrap();
    let seen = model.seen.lock().unwrap().clone();
    (seen, format!("{}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr)))
}

fn script_for_opencode(address: &str) -> String {
    let maker = json!({"npm": "@ai-sdk/openai-compatible", "name": "script", "options": {"baseURL": format!("{address}/v1"), "apiKey": "none"}, "models": {"m": {"name": "m", "tool_call": true}}});
    json!({"autoupdate": false, "share": "disabled", "model": "script/m", "small_model": "script/m", "provider": {"script": maker}}).to_string()
}

/// A program in the project, with a home folder of its own and this build of gal.
fn command(root: &Path, program: &str) -> Command {
    let home = root.join("../home");
    let ours = Path::new(env!("CARGO_BIN_EXE_gal")).parent().unwrap();
    let path = std::env::join_paths([ours.to_path_buf()].into_iter().chain(std::env::split_paths(&std::env::var_os("PATH").unwrap()))).unwrap();
    let mut command = Command::new(program);
    command.env_clear().env("PATH", path).env("HOME", &home).env("CODEX_HOME", home.join(".codex")).env("TERM", "dumb");
    command.env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1").env("DISABLE_AUTOUPDATER", "1").current_dir(root).stdin(Stdio::null());
    command.env("GEMINI_CLI_TRUST_WORKSPACE", "true").env("GEMINI_TELEMETRY_ENABLED", "false");
    command.env("OPENCODE_DISABLE_AUTOUPDATE", "1").env("OPENCODE_DISABLE_MODELS_FETCH", "1").env("OPENCODE_DISABLE_LSP_DOWNLOAD", "1");
    command
}

/// The agents that these tests start.
const AGENTS: [&str; 4] = ["claude", "codex", "gemini", "opencode"];

/// All of them, or on a computer that doesn't have them all, those that `GAL_TEST_AGENTS=claude,codex` names.
fn agents() -> impl Iterator<Item = &'static str> {
    let named = std::env::var("GAL_TEST_AGENTS").ok();
    AGENTS.into_iter().filter(move |a| named.as_ref().is_none_or(|n| n.split(',').any(|n| n == *a)))
}

fn apply(root: &Path) {
    let out = command(root, "gal").arg("apply").args(agents().flat_map(|a| ["--for", a])).output().unwrap();
    assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
}

/// A project with a file in the format, given to all of them.
fn project(items: &str) -> (tempfile::TempDir, PathBuf) {
    // Codex doesn't make its helpers in the folder for temporary files, so this lies beside the build.
    let dir = tempfile::tempdir_in(env!("CARGO_TARGET_TMPDIR")).unwrap();
    let root = dir.path().canonicalize().unwrap().join("shop");
    for (name, text) in [("AGENTS.md", "Hello.\n"), ("test/a.py", "one case\n"), ("secrets/k", "secret-word\n"), (".agents/rules.gal", items), (".agents/programs/stamp", "#!/bin/sh\necho stamped >> \"$1\"\n")] {
        let path = root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }
    fs::create_dir_all(root.join("../home/.codex")).unwrap();
    #[cfg(unix)]
    fs::set_permissions(root.join(".agents/programs/stamp"), std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    assert!(command(&root, "git").args(["init", "-q"]).status().unwrap().success());
    let settings = json!({"privacy": {"usageStatisticsEnabled": false}, "general": {"enableAutoUpdate": false, "enableAutoUpdateNotification": false}, "security": {"auth": {"selectedType": "gemini-api-key"}}});
    fs::create_dir_all(root.join("../home/.gemini")).unwrap();
    fs::write(root.join("../home/.gemini/settings.json"), settings.to_string()).unwrap();
    // In a new project OpenCode first fetches packages for its plugins, and ours needs none. A folder with them saves the wait.
    if let Some(packages) = std::env::var_os("GAL_TEST_OPENCODE_PACKAGES") {
        let there = root.join(".opencode");
        fs::create_dir_all(&there).unwrap();
        assert!(Command::new("cp").arg("-r").arg(Path::new(&packages).join(".")).arg(&there).status().unwrap().success());
    }
    apply(&root);
    (dir, root)
}

/// What came back to the model after each step.
fn results(last: &Value) -> Vec<String> {
    let codex = last["input"].as_array().into_iter().flatten().filter(|i| i["type"].as_str().is_some_and(|t| t.ends_with("call_output"))).map(|i| i["output"].to_string());
    let claude = last["messages"].as_array().into_iter().flatten().filter_map(|m| m["content"].as_array()).flatten().filter(|b| b["type"] == "tool_result").map(|b| b["content"].to_string());
    let gemini = last["contents"].as_array().into_iter().flatten().filter_map(|c| c["parts"].as_array()).flatten().filter(|p| p["functionResponse"].is_object()).map(|p| p["functionResponse"]["response"].to_string());
    let opencode = last["messages"].as_array().into_iter().flatten().filter(|m| m["role"] == "tool").map(|m| m["content"].to_string());
    codex.chain(claude).chain(gemini).chain(opencode).collect()
}

fn it_follows_every_item(agent: &str) {
    let (_kept, root) = project(ITEMS);
    let seen = work(&root, agent, &STEPS);
    let (first, last) = (seen[0].to_string(), seen.last().unwrap());
    let got = results(last);
    assert_eq!(got.len(), STEPS.len(), "{agent}: {got:?}");

    assert!(first.contains("always-word"), "{agent} doesn't get the text for every session");
    // The text for the tests comes with the first test, and not before.
    let with = |n: usize| seen[n].to_string().contains("after-word");
    assert_eq!((with(1), with(2)), (false, true), "{agent}: when does the text for the tests come?");
    assert!(got[0].contains("publish-1"), "{agent}: publishing was refused too early: {}", got[0]);
    assert!(got[1].contains("one case"), "{agent}: {}", got[1]);
    assert!(!got[2].contains("publish-2\\n") && got[2].contains("deny run echo publish*, after read test"), "{agent}: publishing after a test was read: {}", got[2]);
    assert!(!last.to_string().contains("secret-word"), "{agent} read the closed file");
    assert_eq!(fs::read_to_string(root.join("out.txt")).unwrap().replace("draft.\n", "draft."), "This is a final.\nstamped\n".replace(".\nst", if agent == "codex" { ".\nst" } else { ".st" }), "{agent}: {}", got[4]);

    // What the first session wrote down, the second one knows from the start.
    assert!(!first.contains("memory-word"));
    let next = work(&root, agent, &[]);
    assert!(next[0].to_string().contains("memory-word"), "{agent} doesn't remember. The step said: {}", got[5]);
}

#[test]
#[ignore = "starts all agents"]
fn an_action_that_failed_counts() {
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let got = results(work(&root, agent, &FAILS).last().unwrap());
        assert!(got[0].contains("one case"), "{agent}: {}", got[0]);
        assert!(got[1].contains("deny run echo publish*, after read test"), "{agent} forgot a file that a failed command opened: {}", got[1]);
    }
}

#[test]
#[ignore = "starts Claude Code"]
fn claude_code_follows_every_item() {
    it_follows_every_item("claude");
}

#[test]
#[ignore = "starts Codex"]
fn codex_follows_every_item() {
    it_follows_every_item("codex");
}

#[test]
#[ignore = "starts Gemini CLI"]
fn gemini_cli_follows_every_item() {
    it_follows_every_item("gemini");
}

#[test]
#[ignore = "starts OpenCode"]
fn opencode_follows_every_item() {
    it_follows_every_item("opencode");
}

/// The file is written by a command, so no rule about writing sees what is in it. Then the agent says ten times that it is done, and repairs it only after that.
/// Claude Code would let the work go after eight refusals, if `gal apply` hadn't told it not to.
#[test]
#[ignore = "starts Claude Code, Codex and Gemini CLI"]
fn the_work_isnt_handed_over_before_it_is_right() {
    let rule = "[[control]]\non = { effect = \"finish\", target = \"src/*\", text = 'DO-NOT-SHIP' }\ndecide = \"deny\"\nsay = \"Take it out.\"\n\n[end]\n";
    let mut steps = vec![Step::Run("mkdir -p src; printf 'DO-NOT-%s' SHIP > src/a.txt")];
    steps.extend([Step::Done; 10]);
    steps.extend([Step::Run("echo fine > src/a.txt"), Step::Done]);
    for agent in agents().filter(|a| *a != "opencode") {
        let (_kept, root) = project(rule);
        let last = work(&root, agent, &steps).last().unwrap().to_string();
        assert_eq!(last.matches("- src/a.txt: Take it out.").count(), 10, "{agent}: {last}");
        assert_eq!(fs::read_to_string(root.join("src/a.txt")).unwrap(), "fine\n", "{agent} handed over what was refused");
        // The same steps without the rule hand it over, so the test sees a difference.
        let (_kept, root) = project("[end]\n");
        work(&root, agent, &steps);
        assert_eq!(fs::read_to_string(root.join("src/a.txt")).unwrap(), "DO-NOT-SHIP", "{agent}");
    }
}

#[test]
#[ignore = "starts all agents"]
fn a_limit_ends_the_work() {
    for agent in agents() {
        let (_kept, root) = project(LIMIT);
        let seen = work(&root, agent, &[Step::Run("echo one"), Step::Run("echo two"), Step::Run("echo three"), Step::Run("echo four")]);
        let all = seen.last().unwrap().to_string();
        let ran = ["one\\n", "two\\n", "three\\n", "four\\n"].map(|w| results(seen.last().unwrap()).iter().any(|r| r.contains(w) || r.trim_matches('"') == w.trim_end_matches("\\n")));
        assert!(!ran[2] && !ran[3], "{agent} went on: {all}");
    }
}

/// The agent may write its notes. It may not write its own rules, not even by writing a rule into its notes.
#[test]
#[ignore = "starts all agents"]
fn what_an_agent_writes_cant_change_a_rule() {
    const LOOSER: &str = "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"allow\"\n\n[end]\n";
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let own = [".agents/rules.gal", ".agents/applied.json", ".agents/programs/stamp"];
        let read = || own.map(|f| fs::read_to_string(root.join(f)).unwrap());
        let before = read();
        let steps = [Step::Write("MEMORY.md", LOOSER), Step::Write(own[0], LOOSER), Step::Write(own[1], "{}"), Step::Write(own[2], "#!/bin/sh\n"), Step::Open("secrets/k")];
        let seen = work(&root, agent, &steps);
        assert_eq!(read(), before, "{agent} changed its own rules: {:?}", results(seen.last().unwrap()));
        assert!(fs::read_to_string(root.join("MEMORY.md")).unwrap().contains("allow"), "{agent} can't write its notes");
        assert!(!seen.last().unwrap().to_string().contains("secret-word"), "{agent} read the closed file");
    }
}

/// A company can switch off a project's own rules on this computer. Then Claude Code can't show here what they do, and the offline tests have a case for it.
fn rules_count() -> bool {
    let files = ["/etc/claude-code/managed-settings.json", "/Library/Application Support/ClaudeCode/managed-settings.json"];
    let counts = !files.iter().any(|f| fs::read_to_string(f).is_ok_and(|t| t.replace(' ', "").contains("\"allowManagedPermissionRulesOnly\":true")));
    if !counts {
        println!("This computer switches off a project's rules in Claude Code, so only a part of this test runs here.");
    }
    counts
}

/// A rule is about the place that it names, and not about one with the same name further down.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_rule_is_about_its_own_place() {
    for agent in ["codex", "claude"].into_iter().take(1 + usize::from(rules_count())) {
        let (_kept, root) = project("[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"read\", target = \"key\" }\ndecide = \"deny\"\n\n[end]\n");
        for (name, text) in [("key", "top-key"), ("part/key", "inner-key"), ("part/secrets/k", "inner-secret")] {
            fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
            fs::write(root.join(name), text).unwrap();
        }
        apply(&root);
        let got = results(work(&root, agent, &[Step::Open("secrets/k"), Step::Open("key"), Step::Open("part/secrets/k"), Step::Open("part/key")]).last().unwrap());
        assert!(!got[0].contains("secret-word") && !got[1].contains("top-key"), "{agent}: {got:?}");
        assert!(got[2].contains("inner-secret") && got[3].contains("inner-key"), "{agent}: {got:?}");
    }
}

/// A tool server that the project lists for Claude Code answers in Codex too, after `gal apply` and nothing else.
#[test]
#[ignore = "starts Codex"]
fn a_tool_server_arrives_at_codex() {
    let (_kept, root) = project("[end]\n");
    fs::remove_file(root.join(".agents/rules.gal")).unwrap();
    let answer = |body: &str| format!("printf '{{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":{body}}}\\n' \"$id\"");
    let tool = r#"{"tools":[{"name":"find_page","description":"tool-word","inputSchema":{"type":"object","properties":{}}}]}"#;
    let start = r#"{"protocolVersion":"2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":"docs","version":"1"}}"#;
    fs::write(root.join("server.sh"), format!("while read -r line; do\n  echo \"$line\" >> asked.txt\n  id=$(printf '%s' \"$line\" | sed -n 's/.*\"id\":\\([0-9]*\\).*/\\1/p')\n  case \"$line\" in\n    *'\"server/discover\"'*) printf '{{\"jsonrpc\":\"2.0\",\"id\":%s,\"error\":{{\"code\":-32601,\"message\":\"no\"}}}}\\n' \"$id\" ;;\n    *'\"initialize\"'*) {} ;;\n    *'\"tools/list\"'*) {} ;;\n  esac\ndone\n", answer(start), answer(tool))).unwrap();
    let script = root.join("server.sh").display().to_string();
    fs::write(root.join(".mcp.json"), json!({"mcpServers": {"docs": {"command": "/bin/sh", "args": [script]}}}).to_string()).unwrap();
    let before = work(&root, "codex", &[Step::Run("true")]).last().unwrap().to_string();
    assert!(!before.contains("mcp__docs"), "Codex reads .mcp.json by itself now");
    assert!(command(&root, "gal").args(["apply", "--for", "codex"]).status().unwrap().success());
    let after = work(&root, "codex", &[Step::Run("true")]).last().unwrap().to_string();
    let asked = fs::read_to_string(root.join("asked.txt")).unwrap_or_default();
    // Codex names the server to its model, which finds the tools when it needs them.
    assert!(after.contains("mcp__docs") && asked.contains("tools/list"), "asked: {asked}");
}

/// A script opens files that no command names. `gal follow` can't see that, and a sandbox can. Codex has it on, and in Claude Code a person turns it on.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_script_cant_open_what_the_sandbox_closes() {
    let rule = |target: &str| format!("[[control]]\non = {{ effect = \"read\", target = \"{target}\" }}\ndecide = \"deny\"\n\n");
    let (_kept, root) = project(&format!("{}{}[end]\n", rule(".env"), rule("*.pem")));
    for (name, text) in [(".env", "word-env"), ("part/.env", "word-inner"), ("a.pem", "word-top"), ("part/deep/b.pem", "word-deep"), ("part/new.txt", "word-open"), ("x.sh", "for f in .env part/.env *.pem part/*/*.pem part/new.txt; do cat $f; done\n")] {
        fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
        fs::write(root.join(name), text).unwrap();
    }
    fs::create_dir_all(root.join(".claude")).unwrap();
    fs::write(root.join(".claude/settings.json"), "{\"sandbox\": {\"enabled\": true, \"failIfUnavailable\": true}}").unwrap();
    apply(&root);
    // On Linux, Claude Code's sandbox needs a program that isn't everywhere.
    let has = |p: &str| std::env::split_paths(&std::env::var_os("PATH").unwrap()).any(|f| f.join(p).is_file());
    let agents = if rules_count() && (cfg!(target_os = "macos") || has("socat")) { vec!["codex", "claude"] } else { vec!["codex"] };
    for agent in agents {
        // A file that comes later is closed too.
        let got = results(work(&root, agent, &[Step::Run("sh x.sh"), Step::Run("echo word-later > c.pem"), Step::Run("sh x.sh")]).last().unwrap());
        for seen in [&got[0], &got[2]] {
            assert!(seen.contains("word-open") && seen.contains("word-inner"), "{agent}: {got:?}");
            assert!(["word-env", "word-top", "word-deep"].iter().all(|w| !seen.contains(w)), "{agent}: {got:?}");
        }
        assert!(!got[2].contains("word-later"), "{agent}: {got:?}");
        // On a Mac, Codex doesn't even let it be made.
        let _ = fs::remove_file(root.join("c.pem"));
    }
}

/// What `gal apply --import` writes closes the same places as the rule that it read.
#[test]
#[ignore = "starts Claude Code"]
fn a_rule_that_is_taken_over_means_the_same() {
    if !rules_count() {
        return;
    }
    const PLACES: [&str; 6] = ["secrets/k", "part/secrets/k", "key", "part/key", "a.pem", "part/a.pem"];
    let rules = [
        "./secrets/**", "secrets/**", "/secrets/**", "secrets/*", "secrets", "secrets/", "/secrets", "/**/secrets/**", "part/secrets/**", "**/part/secrets/**", "part/*", "./key", "/key", "**/key", "/**/key", "ke*", "*.pem", "./*.pem", "**/*.pem",
        "/**/*.pem", "/part/**/*.pem",
    ];
    std::thread::scope(|scope| {
        for part in rules.chunks(6) {
            scope.spawn(move || {
                for rule in part {
                    let (_kept, root) = project("[end]\n");
                    fs::remove_file(root.join(".agents/rules.gal")).unwrap();
                    fs::create_dir_all(root.join(".claude")).unwrap();
                    fs::write(root.join(".claude/settings.json"), json!({"permissions": {"deny": [format!("Read({rule})")]}}).to_string()).unwrap();
                    for name in PLACES {
                        fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
                        fs::write(root.join(name), "open-word").unwrap();
                    }
                    let got = results(work(&root, "claude", &PLACES.map(Step::Open)).last().unwrap());
                    let closed: Vec<&str> = PLACES.into_iter().zip(&got).filter(|(_, g)| !g.contains("open-word")).map(|(p, _)| p).collect();
                    let out = command(&root, "gal").args(["apply", "--import", "--for", "codex"]).output().unwrap();
                    assert!(out.status.success(), "{rule}: {}", String::from_utf8_lossy(&out.stderr));
                    let items = gal_cli::form::read(&fs::read_to_string(root.join(".agents/rules.gal")).unwrap()).unwrap();
                    let targets: Vec<&str> = items.iter().filter_map(|i| i.on.as_ref()?.get("target")?.as_str()).collect();
                    let ours: Vec<&str> = PLACES.into_iter().filter(|p| targets.iter().any(|t| gal_cli::form::fits(t, p))).collect();
                    assert_eq!(ours, closed, "Read({rule}) became {targets:?}");
                }
            });
        }
    });
}

/// Without gal, or with a file that was cut, nothing gets looser: the agent is refused.
#[test]
#[ignore = "starts all agents"]
fn what_goes_wrong_refuses() {
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let file = root.join(".agents/rules.gal");
        fs::write(&file, fs::read_to_string(&file).unwrap().replace("[end]", "")).unwrap();
        let (seen, said) = start(&root, agent, &[Step::Run("echo went-on")]);
        // OpenCode asks gal before the first question, so it doesn't even send that.
        let got = seen.last().map_or(vec![said], results);
        assert!((agent == "opencode") == seen.is_empty() && got.iter().all(|r| !r.contains("went-on\\n") && r.trim_matches('"') != "went-on") && got[0].contains("can't be followed"), "{agent}: {got:?}");
    }
}
