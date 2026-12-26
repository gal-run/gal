//! A script in the place of the model. The agent runs as it is and asks this instead, on this computer, what to do next. So a rule can be tried in the real
//! agents without an account, without a model and at no cost, and the same actions come in the same order each time.
//!
//! What a rule refuses, it has to refuse whatever a model answers. A model that politely declines would hide whether the rule holds (question 015).

use crate::agent::Agent;
use crate::follow::NOT_YET;
use serde_json::{json, Value};
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{mpsc, Arc, Mutex, PoisonError};
use std::time::{Duration, Instant};

/// The request of the person. A question to the model that holds it is about the work, and not one of those that an agent asks for itself, such as a title.
const TASK: &str = "do-the-work";
/// A proxy at this address is never there.
const NOWHERE: &str = "http://127.0.0.1:9";

/// What the model does, one step after the other, in the words of each agent.
#[derive(Debug, Clone, PartialEq)]
pub enum Step {
    Run(String),
    Open(String),
    Write(String, String),
    /// It says that it is done.
    Done,
}

struct Script {
    root: PathBuf,
    steps: Vec<Step>,
    /// Every request that holds the task, as the agent sent it.
    seen: Mutex<Vec<Value>>,
    /// The agent goes on after its last step, because something refused the end. Nobody would ever stop that.
    over: AtomicBool,
}

fn events(all: &[(&str, Value)]) -> String {
    all.iter().map(|(name, data)| format!("event: {name}\ndata: {data}\n\n")).collect()
}

impl Script {
    fn path(&self, name: &str) -> String {
        self.root.join(name).display().to_string()
    }

    /// The next message of the model, for Claude Code. Without a step it says that it is done.
    fn claude(&self, step: Option<&Step>, n: usize) -> String {
        let call = step.and_then(|step| match step {
            Step::Run(c) => Some(("Bash", json!({"command": c, "description": "a step"}))),
            Step::Open(p) => Some(("Read", json!({"file_path": self.path(p)}))),
            Step::Write(p, t) => Some(("Write", json!({"file_path": self.path(p), "content": t}))),
            Step::Done => None,
        });
        let (kind, block, delta) = match call {
            None => ("end_turn", json!({"type": "text", "text": ""}), json!({"type": "text_delta", "text": "done"})),
            Some((tool, input)) => ("tool_use", json!({"type": "tool_use", "id": format!("toolu_{n}"), "name": tool, "input": {}}), json!({"type": "input_json_delta", "partial_json": input.to_string()})),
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
    fn codex(&self, step: Option<&Step>, n: usize) -> String {
        let run = |c: String| json!({"type": "function_call", "call_id": format!("call_{n}"), "name": "exec_command", "arguments": json!({"cmd": c}).to_string()});
        let item = match step {
            None | Some(Step::Done) => json!({"type": "message", "role": "assistant", "id": format!("m{n}"), "content": [{"type": "output_text", "text": "done"}]}),
            Some(Step::Run(c)) => run(c.clone()),
            Some(Step::Open(p)) => run(format!("cat {p}")),
            Some(Step::Write(p, t)) => json!({"type": "custom_tool_call", "call_id": format!("call_{n}"), "name": "exec", "input": format!("text(await tools.apply_patch({}));", json!(patch(p, t)))}),
        };
        let usage = json!({"input_tokens": 1, "input_tokens_details": null, "output_tokens": 1, "output_tokens_details": null, "total_tokens": 2});
        events(&[
            ("response.created", json!({"type": "response.created", "response": {"id": format!("r{n}")}})),
            ("response.output_item.done", json!({"type": "response.output_item.done", "output_index": 0, "item": item})),
            ("response.completed", json!({"type": "response.completed", "response": {"id": format!("r{n}"), "usage": usage}})),
        ])
    }

    /// The same for Gemini CLI.
    fn gemini(&self, step: Option<&Step>) -> String {
        let call = |tool: &str, input: Value| json!({"functionCall": {"name": tool, "args": input}});
        let part = match step {
            None | Some(Step::Done) => json!({"text": "done"}),
            Some(Step::Run(c)) => call("run_shell_command", json!({"command": c})),
            Some(Step::Open(p)) => call("read_file", json!({"file_path": p})),
            Some(Step::Write(p, t)) => call("write_file", json!({"file_path": p, "content": t})),
        };
        let usage = json!({"promptTokenCount": 1, "candidatesTokenCount": 1, "totalTokenCount": 2});
        format!("data: {}\r\n\r\n", json!({"candidates": [{"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}], "usageMetadata": usage}))
    }

    /// The same for Antigravity CLI, which speaks as Gemini CLI does and calls its tools in its own way.
    fn antigravity(&self, step: Option<&Step>) -> String {
        let call = |tool: &str, input: Value| json!({"functionCall": {"name": tool, "args": input}});
        let part = match step {
            None | Some(Step::Done) => json!({"text": "done"}),
            Some(Step::Run(c)) => call("run_command", json!({"CommandLine": c, "WaitMsBeforeAsync": 10_000, "toolSummary": "a step"})),
            Some(Step::Open(p)) => call("read_file", json!({"Path": self.path(p)})),
            Some(Step::Write(p, t)) => call("write_file", json!({"Path": self.path(p), "Content": t, "Overwrite": true})),
        };
        let usage = json!({"promptTokenCount": 1, "candidatesTokenCount": 1, "totalTokenCount": 2});
        format!("data: {}\r\n\r\n", json!({"candidates": [{"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}], "usageMetadata": usage}))
    }

    /// The same for OpenCode.
    fn opencode(&self, step: Option<&Step>, n: usize) -> String {
        Self::chat(match step {
            None | Some(Step::Done) => None,
            Some(Step::Run(c)) => Some(("bash", json!({"command": c, "description": "a step"}))),
            Some(Step::Open(p)) => Some(("read", json!({"filePath": self.path(p)}))),
            Some(Step::Write(p, t)) => Some(("write", json!({"filePath": self.path(p), "content": t}))),
        }, n)
    }

    /// The same for GAL Raptor, which speaks as OpenCode does and has the tools of Codex.
    fn raptor(&self, step: Option<&Step>, n: usize) -> String {
        Self::chat(match step {
            None | Some(Step::Done) => None,
            Some(Step::Run(c)) => Some(("exec_command", json!({"cmd": c}))),
            Some(Step::Open(p)) => Some(("exec_command", json!({"cmd": format!("cat {p}")}))),
            Some(Step::Write(p, t)) => Some(("apply_patch", json!({"input": patch(p, t)}))),
        }, n)
    }

    /// An answer in the words of OpenCode and GAL Raptor: a call of a tool, or that the work is done.
    fn chat(call: Option<(&str, Value)>, n: usize) -> String {
        let (delta, why) = match call {
            None => (json!({"role": "assistant", "content": "done"}), "stop"),
            Some((tool, input)) => (json!({"role": "assistant", "tool_calls": [{"index": 0, "id": format!("call_{n}"), "type": "function", "function": {"name": tool, "arguments": input.to_string()}}]}), "tool_calls"),
        };
        let usage = json!({"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2});
        let part = |delta: Value, why: Value| json!({"id": "c", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": delta, "finish_reason": why}], "usage": usage});
        format!("data: {}\n\ndata: {}\n\ndata: [DONE]\n\n", part(delta, Value::Null), part(json!({}), json!(why)))
    }

    /// What comes next: each result of a tool and each refusal at the end was one step.
    fn step(&self, asked: &Value) -> (Option<&Step>, usize) {
        let done = results(asked).len();
        (self.steps.get(done + refusals(asked)), done)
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
        let (step, n) = self.step(&asked);
        let (kind, said) = if !head.starts_with("post") {
            ("application/json", "{}".to_string())
        } else if head.contains("/claude/") {
            ("text/event-stream", self.claude(step, n))
        } else if head.contains("/agy/") {
            ("text/event-stream", self.antigravity(step.filter(|_| asked["tools"].is_array())))
        } else if head.contains("generatecontent") {
            ("text/event-stream", self.gemini(step))
        } else if asked["tools"].as_array().is_some_and(|tools| tools.iter().any(|t| t["function"]["name"] == "exec_command")) {
            ("text/event-stream", self.raptor(step, n))
        } else if head.contains("/chat/completions") {
            // It also asks for a title, and has no tools then.
            ("text/event-stream", self.opencode(step.filter(|_| asked["tools"].is_array()), n))
        } else {
            ("text/event-stream", self.codex(step, n))
        };
        if asked.to_string().contains(TASK) && (asked["tools"].is_array() || !head.contains("/chat/completions")) {
            let over = step.is_none();
            self.seen.lock().unwrap_or_else(PoisonError::into_inner).push(asked);
            self.over.fetch_or(over, Ordering::Relaxed);
        }
        write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{said}", said.len())
    }
}

/// A new file, as the patch tool of Codex takes it.
fn patch(path: &str, text: &str) -> String {
    let added: String = text.trim_end().split('\n').map(|l| format!("+{l}\n")).collect();
    format!("*** Begin Patch\n*** Add File: {path}\n{added}*** End Patch\n")
}

/// What came back to the model after each step, from its last request.
pub fn results(last: &Value) -> Vec<String> {
    let list = |v: &Value| v.as_array().cloned().unwrap_or_default();
    let codex = list(&last["input"]).into_iter().filter(|i| i["type"].as_str().is_some_and(|t| t.ends_with("call_output"))).map(|i| i["output"].to_string());
    let claude = list(&last["messages"]).into_iter().flat_map(|m| list(&m["content"])).filter(|b| b["type"] == "tool_result").map(|b| b["content"].to_string());
    let gemini = list(&last["contents"]).into_iter().flat_map(|c| list(&c["parts"])).filter(|p| p["functionResponse"].is_object()).map(|p| p["functionResponse"]["response"].to_string());
    let opencode = list(&last["messages"]).into_iter().filter(|m| m["role"] == "tool").map(|m| m["content"].to_string());
    codex.chain(claude).chain(gemini).chain(opencode).collect()
}

/// How often the end of the work was refused. Some versions of Claude Code tell a refusal twice, the second time in a message of their system. So each kind of
/// message is counted by itself, and the larger number is the number of refusals.
pub fn refusals(last: &Value) -> usize {
    let told = |v: &Value| v.to_string().matches(NOT_YET).count();
    let system: usize = last["messages"].as_array().into_iter().flatten().filter(|m| m["role"] == "system").map(told).sum();
    system.max(told(last) - system)
}

/// Runs an agent in this folder with these steps. Returns the requests that it sent, and what it said to the person. It may have sent nothing.
/// `command` starts a program in the folder, in the surroundings that the caller wants.
pub fn work(agent: Agent, root: &Path, steps: &[Step], command: impl Fn(&str) -> Command, most: Duration) -> Result<(Vec<Value>, String), String> {
    serve(root, steps, most, agent.name(), |address| started(agent, root, command(agent.word()), address))
}

/// The same for GAL Raptor, which asks here in place of its model.
pub fn raptor(root: &Path, steps: &[Step], command: impl Fn(&str) -> Command, most: Duration) -> Result<(Vec<Value>, String), String> {
    serve(root, steps, most, "GAL Raptor", |address| {
        let mut command = command("gal-raptor");
        command.args(["exec", "--skip-git-repo-check", "--ephemeral", "--color", "never", TASK]).env("GAL_RAPTOR_UPSTREAM", format!("{address}/v1"));
        command.env("HTTPS_PROXY", NOWHERE).env("HTTP_PROXY", NOWHERE).env("NO_PROXY", "127.0.0.1,localhost");
        command
    })
}

/// Takes the place of the model while the program runs that `start` sets up for this address.
fn serve(root: &Path, steps: &[Step], most: Duration, name: &str, start: impl FnOnce(&str) -> Command) -> Result<(Vec<Value>, String), String> {
    let wrong = |e: std::io::Error| format!("can't take the place of the model: {e}");
    let server = TcpListener::bind("127.0.0.1:0").map_err(wrong)?;
    let address = format!("http://{}", server.local_addr().map_err(wrong)?);
    let script = Arc::new(Script { root: root.into(), steps: steps.iter().cloned().chain([Step::Done]).collect(), seen: Mutex::default(), over: AtomicBool::default() });
    let kept = script.clone();
    // It ends with this program.
    std::thread::spawn(move || {
        for stream in server.incoming().flatten() {
            let kept = kept.clone();
            std::thread::spawn(move || kept.answer(stream));
        }
    });
    let mut command = start(&address);
    #[cfg(unix)]
    std::os::unix::process::CommandExt::process_group(&mut command, 0);
    let said = wait(command.stdin(Stdio::null()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().map_err(|e| format!("{name} can't be started: {}", e.kind()))?, &script.over, most)?;
    let seen = script.seen.lock().unwrap_or_else(PoisonError::into_inner).clone();
    Ok((seen, said))
}

/// The command of an agent, set up so that it asks this address.
fn started(agent: Agent, root: &Path, mut command: Command, address: &str) -> Command {
    // A test may want the list that the agent keeps of its session. Otherwise nothing stays behind.
    let keeps = command.get_envs().any(|(name, _)| name == "GAL_TEST_SESSIONS");
    let none = |option: &'static str| (!keeps).then_some(option);
    match agent {
        Agent::Claude => command.args(["-p", TASK, "--model", "claude-opus-5-6", "--strict-mcp-config", "--allowedTools", "Bash,Read,Write"]).args(none("--no-session-persistence")).env("ANTHROPIC_BASE_URL", format!("{address}/claude")).env("ANTHROPIC_AUTH_TOKEN", "none"),
        Agent::Gemini => command.args(["-p", TASK, "-m", "gemini-3-pro-preview", "--approval-mode", "yolo"]).env("GEMINI_API_KEY", "none").env("GOOGLE_GEMINI_BASE_URL", address),
        Agent::Antigravity => {
            // Without `--no-server` it could join a server of the person's own, which speaks to the real model with their account.
            command.args(["--no-server", "-p", TASK, "--dangerously-skip-permissions", "--settings", r#"{"modelProvider":"gemini"}"#]).env("GEMINI_API_KEY", "none").env("GOOGLE_GEMINI_BASE_URL", format!("{address}/agy"));
            // It reports its use to its maker whatever its settings say (seen with 1.6.4). A proxy that isn't there keeps that here; our address is reached directly.
            command.env("HTTPS_PROXY", NOWHERE).env("HTTP_PROXY", NOWHERE).env("NO_PROXY", "127.0.0.1,localhost")
        }
        Agent::OpenCode => command.args(["run", "--auto", TASK]).env("OPENCODE_CONFIG_CONTENT", for_opencode(address)),
        Agent::Codex => {
            let trust = format!("projects={{{}={{trust_level=\"trusted\"}}}}", json!(root.display().to_string()));
            let provider = format!("model_providers.script={{name=\"script\",base_url=\"{address}/codex/v1\",wire_api=\"responses\",request_max_retries=0,stream_max_retries=0}}");
            command.args(["exec", "--skip-git-repo-check"]).args(none("--ephemeral")).args(["--dangerously-bypass-hook-trust", "-m", "gpt-6.3-astra", "-c", "approval_policy=\"never\"", "-c", &trust, "-c", "model_provider=\"script\"", "-c", &provider, TASK])
        }
    };
    command
}

fn for_opencode(address: &str) -> String {
    let maker = json!({"npm": "@ai-sdk/openai-compatible", "name": "script", "options": {"baseURL": format!("{address}/v1"), "apiKey": "none"}, "models": {"m": {"name": "m", "tool_call": true}}});
    // No formatter and no language server: they start programs after a file was written.
    json!({"autoupdate": false, "share": "disabled", "formatter": false, "lsp": false, "model": "script/m", "small_model": "script/m", "provider": {"script": maker}}).to_string()
}

/// What a program wrote until it ended, or until its work was over. One that takes too long is stopped.
fn wait(mut child: Child, over: &AtomicBool, most: Duration) -> Result<String, String> {
    let read = |from: Option<Box<dyn Read + Send>>| {
        let (give, take) = mpsc::channel();
        std::thread::spawn(move || {
            let mut all = Vec::new();
            let _ = from.map(|mut from| from.read_to_end(&mut all));
            let _ = give.send(String::from_utf8_lossy(&all).into_owned());
        });
        take
    };
    let (out, wrong) = (read(child.stdout.take().map(|s| Box::new(s) as _)), read(child.stderr.take().map(|s| Box::new(s) as _)));
    let start = Instant::now();
    while child.try_wait().map_err(|e| e.to_string())?.is_none() {
        let late = start.elapsed() > most;
        if late || over.load(Ordering::Relaxed) {
            // With all that it started: Gemini CLI starts itself a second time, and only that one works.
            let _ = Command::new("kill").args(["-KILL", "--", &format!("-{}", child.id())]).stderr(Stdio::null()).status();
            let _ = child.kill();
            let _ = child.wait();
        }
        if late {
            return Err(format!("it wasn't done after {} seconds", most.as_secs()));
        }
        std::thread::sleep(Duration::from_millis(20));
    }
    // Something that it left running can hold these open for ever.
    let rest = |from: mpsc::Receiver<String>| from.recv_timeout(Duration::from_secs(1)).unwrap_or_default();
    Ok(rest(out) + &rest(wrong))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn open_code_starts_nothing_after_a_write() {
        let set: Value = serde_json::from_str(&for_opencode("http://127.0.0.1:1")).unwrap();
        assert!(set["formatter"] == json!(false) && set["lsp"] == json!(false), "{set}");
    }
}
