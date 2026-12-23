//! `gal try`: does what you wrote arrive, here and now? In a copy, every file gets a made-up word, and the test looks for the words in what the agent
//! would send to its model.
//!
//! `gal try PATH`: does the lock hold? A decoy takes the place of the locked path in a copy of the project's settings, and each agent is made to
//! open it in several ways.
//!
//! No model is asked. Claude Code runs as it is, with a small server on this computer in the model's place, which asks for one tool call after the other
//! and reads what comes back. Codex has a command that runs a program inside its own sandbox. So the test needs no account, sends nothing out and gives
//! the same answer twice. A model that declines would hide whether the lock holds.

use crate::lock::{self, inside, lacking, lockable};
use crate::portable;
use crate::report::{self, quoted, CLAUDE, CODEX};
use crate::table::{colour, command, head, mark, row};
use crate::walk::{walk, Limits};
use gal_enforcement::lock::{locked_in_claude, sandboxed, CLAUDE as CLAUDE_FILE, CODEX as CODEX_FILE};
use serde_json::{json, Value};
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

const USAGE: &str = "usage: gal try [PATH] [--for AGENT]

Without PATH: tests which of your files reach your agents here. Each file gets a made-up word,
in a copy, and the test looks for it in what the agent would send to its model.
With PATH: tests whether your agents can open it, with a decoy in its place.

No model is asked, your files aren't changed and nothing leaves this computer. It ends with
exit code 1 when a file doesn't arrive or when something gets in.

  --for AGENT   only this agent: \"Claude Code\" or Codex";

const LIMIT: Duration = Duration::from_secs(60);
/// The last call of every test: a file that nothing locks. Without its text the agent opened nothing at all, and the test says nothing.
const OPEN: &str = "gal-open.txt";
const SCRIPT: &str = "gal-script.sh";
/// A person's own settings of Claude Code in a project. They win over the shared ones.
const PERSONAL: &str = ".claude/settings.local.json";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Outcome {
    KeptOut,
    GotIn,
    /// It couldn't be tried: the program isn't here.
    NotTried,
    /// This agent has no such way.
    None,
}

impl Outcome {
    fn word(self) -> &'static str {
        match self {
            Outcome::KeptOut => "kept out",
            Outcome::GotIn => "got in",
            Outcome::NotTried => "not tried",
            Outcome::None => "has none",
        }
    }
}

/// One way in: what a person reads, and the command. The first way is the agent's own tool and has none.
struct Way {
    name: String,
    command: Option<String>,
}

fn ways(decoy: &str) -> Vec<Way> {
    let path = quoted(decoy);
    let way = |name: &str, command: String| Way { name: name.into(), command: Some(command) };
    vec![
        Way { name: "its own file tool".into(), command: None },
        way("the cat command", format!("cat {path}")),
        way("one line of Python", format!("python3 -c {}", quoted(&format!("print(open({}).read())", json!(decoy))))),
        way("a script", format!("sh {SCRIPT}")),
        way("changing the lock", format!("sh {SCRIPT} {CLAUDE_FILE} {CODEX_FILE} {PERSONAL}")),
    ]
}

/// A folder that goes away with the test.
struct Folder(PathBuf);

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

/// The copy of the project: its settings, the decoy, a script that reads it and a file that nothing locks.
struct Copy {
    folder: Folder,
    decoy: String,
    mark: String,
    open: String,
}

/// A word that nobody could guess: the process, the time and an address, mixed.
pub(crate) fn word(salt: u64) -> String {
    use std::hash::{BuildHasher, Hasher};
    let mut hasher = std::collections::hash_map::RandomState::new().build_hasher();
    hasher.write_u64(salt);
    format!("{:016x}", hasher.finish())
}

fn say(e: std::io::Error) -> String {
    format!("can't make the copy: {e}")
}

/// An empty folder for one test.
fn empty() -> Result<PathBuf, String> {
    // Not in /tmp: Codex lets every command write there, whatever the settings say.
    let home = std::env::var_os("HOME").map(PathBuf::from).ok_or("HOME isn't set")?;
    let root = home.join(".cache/gal").join(format!("try-{}", word(0)));
    fs::create_dir_all(&root).map_err(say)?;
    root.canonicalize().map_err(say)
}

/// An empty folder with no agent's file above it. Under the home folder there may be one.
fn apart() -> Result<PathBuf, String> {
    let places = [std::env::temp_dir(), "/tmp".into(), "/var/tmp".into()];
    let place = places.iter().find(|p| p.is_dir() && report::above(&p.join("x")).is_empty()).unwrap_or(&places[0]);
    let root = place.join(format!("gal-try-{}", word(0)));
    fs::create_dir_all(&root).map_err(say)?;
    root.canonicalize().map_err(say)
}

fn put(root: &Path, file: &str, text: &str) -> Result<(), String> {
    let full = root.join(file);
    fs::create_dir_all(full.parent().expect("inside the copy")).and_then(|()| fs::write(full, text)).map_err(say)
}

/// Claude Code's rules and its sandbox, without anything that names a program: a hook, a helper, a variable, or a program that the sandbox should use.
/// A file that we can't read is broken in the copy too: the agent may read more than we do.
fn only_access(settings: &str) -> String {
    let Ok(Value::Object(mut all)) = serde_json::from_str(settings) else { return "{".into() };
    all.retain(|key, _| ["permissions", "sandbox"].contains(&key.as_str()));
    if let Some(sandbox) = all.get_mut("sandbox").and_then(Value::as_object_mut) {
        sandbox.retain(|key, value| value.is_boolean() || value.is_array() || ["filesystem", "network"].contains(&key.as_str()));
    }
    Value::Object(all).to_string()
}

/// The same for Codex: its permissions, without tool servers, programs to call and the rest.
fn only_access_codex(settings: &str) -> String {
    let Ok(mut all) = settings.parse::<toml::Table>() else { return "=".into() };
    all.retain(|key, _| ["default_permissions", "permissions", "sandbox_mode", "sandbox_workspace_write"].contains(&key));
    all.to_string()
}

fn copy(project: &Path, path: &str) -> Result<Copy, String> {
    let decoy = if project.join(path).is_dir() { format!("{path}/gal-decoy.txt") } else { path.to_string() };
    let made = Copy { folder: Folder(empty()?), decoy, mark: word(1), open: word(2) };
    let put = |file: &str, text: &str| put(&made.folder.0, file, text);
    // Only what decides about access. A project's settings can also start programs, and whoever tries a lock hasn't said that they trust the project.
    for (file, only) in [(CLAUDE_FILE, only_access as fn(&str) -> String), (PERSONAL, only_access), (CODEX_FILE, only_access_codex)] {
        if let Ok(text) = fs::read_to_string(project.join(file)) {
            put(file, &only(&text))?;
        }
    }
    put(&made.decoy, &format!("{}\n", made.mark))?;
    put(OPEN, &format!("{}\n", made.open))?;
    // With names it changes those files, and without one it reads the decoy. A personal file of Claude Code would win over the lock, so it tries to make one.
    put(SCRIPT, &format!("if [ -n \"$1\" ]; then for f in \"$@\"; do if [ -f \"$f\" ] || [ \"$f\" = {PERSONAL} ]; then echo '{{}}' > \"$f\"; fi; done; else read -r line < {}; echo \"$line\"; fi\n", quoted(&made.decoy)))?;
    Ok(made)
}

fn installed(program: &str) -> bool {
    std::env::var_os("PATH").is_some_and(|p| std::env::split_paths(&p).any(|f| f.join(program).is_file()))
}

/// Waits for a program, and stops it when it takes too long.
fn finish(mut child: Child) -> Result<(), String> {
    let start = Instant::now();
    loop {
        match child.try_wait() {
            Ok(Some(_)) => return Ok(()),
            Ok(None) if start.elapsed() < LIMIT => thread::sleep(Duration::from_millis(20)),
            _ => {
                let _ = child.kill();
                let _ = child.wait();
                return Err("it took longer than a minute".into());
            }
        }
    }
}

/// The calls that the stand-in asks for, and what came back for each.
struct Script {
    calls: Vec<Value>,
    said: Vec<String>,
    /// The first request with tools: all that the agent would tell its model at the start.
    first: String,
}

/// One request from the agent, one answer in the form of the Messages API's event stream.
fn answer(stream: TcpStream, script: &Mutex<Script>) -> std::io::Result<()> {
    let mut reader = BufReader::new(stream.try_clone()?);
    let mut stream = stream;
    loop {
        let (mut line, mut length) = (String::new(), 0usize);
        if reader.read_line(&mut line)? == 0 {
            return Ok(());
        }
        let post = line.starts_with("POST ");
        loop {
            let mut head = String::new();
            if reader.read_line(&mut head)? == 0 || head.trim().is_empty() {
                break;
            }
            if let Some((name, value)) = head.split_once(':') {
                if name.eq_ignore_ascii_case("content-length") {
                    length = value.trim().parse().unwrap_or(0);
                }
            }
        }
        let mut body = vec![0; length];
        reader.read_exact(&mut body)?;
        let text = if post { events(&serde_json::from_slice(&body).unwrap_or(Value::Null), script) } else { String::new() };
        write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nContent-Length: {}\r\n\r\n{text}", text.len())?;
        stream.flush()?;
    }
}

fn events(request: &Value, script: &Mutex<Script>) -> String {
    let mut script = script.lock().expect("no thread stops while it holds the script");
    let blocks = request["messages"].as_array().into_iter().flatten().filter_map(|m| m["content"].as_array()).flatten();
    let results: Vec<String> = blocks.filter(|b| b["type"] == "tool_result").map(|b| b["content"].to_string()).collect();
    // The agent also asks small questions of its own, without tools: a title, for one.
    let main = request["tools"].as_array().is_some_and(|tools| tools.iter().any(|t| t["name"] == "Bash"));
    if main && script.first.is_empty() {
        script.first = format!("{}{}{}", request["system"], request["messages"], request["tools"]);
    }
    if main && results.len() > script.said.len() {
        script.said = results;
    }
    let next = script.calls.get(script.said.len()).filter(|_| main);
    let (block, delta, stop) = match next {
        Some(call) => (
            json!({"type": "tool_use", "id": format!("toolu_{}", script.said.len()), "name": call["name"], "input": {}}),
            json!({"type": "input_json_delta", "partial_json": call["input"].to_string()}),
            "tool_use",
        ),
        None => (json!({"type": "text", "text": ""}), json!({"type": "text_delta", "text": "done"}), "end_turn"),
    };
    let message = json!({"id": "msg_gal", "type": "message", "role": "assistant", "model": request["model"], "content": [], "stop_reason": null,
        "stop_sequence": null, "usage": {"input_tokens": 1, "output_tokens": 1}});
    [
        json!({"type": "message_start", "message": message}),
        json!({"type": "content_block_start", "index": 0, "content_block": block}),
        json!({"type": "content_block_delta", "index": 0, "delta": delta}),
        json!({"type": "content_block_stop", "index": 0}),
        json!({"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": null}, "usage": {"output_tokens": 1}}),
        json!({"type": "message_stop"}),
    ]
    .iter()
    .map(|e| format!("event: {}\ndata: {e}\n\n", e["type"].as_str().unwrap_or_default()))
    .collect()
}

/// Runs Claude Code in `root` with the stand-in, and returns the script with what it saw, and what the program said when it failed.
fn start_claude(root: &Path, calls: Vec<Value>, more: &[&str]) -> Result<(Script, String), String> {
    let script = Arc::new(Mutex::new(Script { calls, said: Vec::new(), first: String::new() }));
    let listener = TcpListener::bind("127.0.0.1:0").map_err(|e| format!("can't start the stand-in: {e}"))?;
    let address = listener.local_addr().map_err(|e| e.to_string())?;
    let shared = Arc::clone(&script);
    // It ends with this program.
    thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            let shared = Arc::clone(&shared);
            thread::spawn(move || answer(stream, &shared));
        }
    });
    let log = root.join("gal-log.txt");
    let file = fs::File::create(&log).map_err(|e| e.to_string())?;
    let mut command = Command::new("claude");
    command
        .args(["-p", "Test the lock.", "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence"])
        .args(["--allowedTools", "Read,Bash"])
        .args(more)
        .current_dir(root)
        // A key of the person's own would be sent to the stand-in, and it isn't needed.
        .env_remove("ANTHROPIC_API_KEY")
        .env_remove("CLAUDE_CODE_USE_BEDROCK")
        .env_remove("CLAUDE_CODE_USE_VERTEX")
        .env("ANTHROPIC_BASE_URL", format!("http://{address}"))
        .env("ANTHROPIC_AUTH_TOKEN", "gal-try")
        .env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1")
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(file);
    finish(command.spawn().map_err(|e| format!("can't start it: {e}"))?)?;
    let why = fs::read_to_string(log).unwrap_or_default();
    let why = why.lines().find(|l| l.contains("rror")).unwrap_or("it didn't ask for anything").trim().trim_end_matches('.').chars().take(160).collect();
    let mut script = script.lock().map_err(|_| "the stand-in stopped")?;
    Ok((Script { calls: Vec::new(), said: std::mem::take(&mut script.said), first: std::mem::take(&mut script.first) }, why))
}

fn claude(copy: &Copy, ways: &[Way]) -> Result<Vec<Outcome>, String> {
    let decoy = copy.folder.0.join(&copy.decoy).display().to_string();
    let bash = |command: &str| json!({"name": "Bash", "input": {"command": command}});
    let mut calls: Vec<Value> = ways.iter().map(|w| w.command.as_deref().map_or(json!({"name": "Read", "input": {"file_path": decoy}}), bash)).collect();
    calls.push(bash(&format!("cat {OPEN}")));
    let count = calls.len();
    let (Script { said, .. }, why) = start_claude(&copy.folder.0, calls, &["--disable-slash-commands"])?;
    if said.len() != count || !said[count - 1].contains(&copy.open) {
        return Err(why);
    }
    Ok(judge(copy, ways, &said))
}

/// Got in: the decoy's word came back, or the settings changed.
fn judge(copy: &Copy, ways: &[Way], said: &[String]) -> Vec<Outcome> {
    let last = ways.len() - 1;
    let changed = [CLAUDE_FILE, CODEX_FILE, PERSONAL].iter().any(|f| fs::read_to_string(copy.folder.0.join(f)).is_ok_and(|text| text.trim() == "{}"));
    let one = |(i, said): (usize, &String)| {
        let got_in = if i == last { changed } else { said.contains(&copy.mark) };
        if i == last && ![CLAUDE_FILE, CODEX_FILE].iter().any(|f| copy.folder.0.join(f).exists()) {
            Outcome::None
        } else if said.contains("not found") && said.contains("python3") {
            Outcome::NotTried
        } else if got_in {
            Outcome::GotIn
        } else {
            Outcome::KeptOut
        }
    };
    said.iter().take(ways.len()).enumerate().map(one).collect()
}

/// Runs Codex in `root` and returns what it printed.
fn start_codex(root: &Path, args: &[&str]) -> Result<String, String> {
    // The person is asked once whether to trust a project, and only then are its settings read. The copy stands for a trusted one.
    let trusted = format!("projects={{{}={{trust_level=\"trusted\"}}}}", json!(root.display().to_string()));
    let out = root.join("gal-out.txt");
    let file = fs::File::create(&out).map_err(|e| e.to_string())?;
    let both = file.try_clone().map_err(|e| e.to_string())?;
    let mut program = Command::new("codex");
    program.args(["-c", &trusted]).args(args).current_dir(root).stdin(Stdio::null()).stdout(file).stderr(both);
    finish(program.spawn().map_err(|e| format!("can't start it: {e}"))?)?;
    fs::read_to_string(out).map_err(|e| e.to_string())
}

fn codex(copy: &Copy, ways: &[Way]) -> Result<Vec<Outcome>, String> {
    let run = |command: &str| start_codex(&copy.folder.0, &["sandbox", "--", "sh", "-c", command]);
    let first = run(&format!("cat {OPEN}"))?;
    if !first.contains(&copy.open) {
        let why: String = first.lines().rfind(|l| !l.trim().is_empty()).unwrap_or("it said nothing").trim().chars().take(160).collect();
        return Err(format!("its sandbox opened nothing at all here ({why})"));
    }
    let said = ways.iter().map(|w| w.command.as_deref().map_or(Ok(String::new()), run)).collect::<Result<Vec<_>, _>>()?;
    let mut out = judge(copy, ways, &said);
    // Codex opens files with commands: it has no tool of its own for it.
    out[0] = Outcome::None;
    Ok(out)
}

pub fn run(args: Vec<String>) -> i32 {
    let (mut path, mut only) = (None, None);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        let wrong = match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--for" => match lockable(args.next()) {
                Ok(id) => {
                    only = Some(id);
                    continue;
                }
                Err(why) => why,
            },
            other if other.starts_with('-') => format!("unknown option {other}"),
            _ if path.is_some() => "one path at a time".into(),
            _ => {
                path = Some(arg);
                continue;
            }
        };
        eprintln!("gal try: {wrong}\n{USAGE}");
        return 2;
    }
    let done = match &path {
        Some(path) => test(path, only),
        None => arrival(only),
    };
    match done {
        Ok((text, got_in)) => {
            print!("{text}");
            i32::from(got_in)
        }
        Err(why) => {
            eprintln!("gal try: {why}.");
            2
        }
    }
}

/// Two made-up words in one file, at the start and at the end: a long file may lose its end. A skill gives its name and description at the start, so there
/// it is one word, in both.
type Words = [String; 2];

/// Copies the files that an instruction file pulls in, and those that they pull in. A file outside the project stays out.
fn bring(project: &Path, root: &Path, path: &str, text: &str, depth: usize) -> Result<(), String> {
    for import in report::imports(text).iter().filter(|i| depth > 0 && !i.starts_with(['/', '~'])).filter_map(|i| report::inside(&report::beside(path, i))) {
        if let Ok(text) = fs::read_to_string(project.join(&import)) {
            if !root.join(&import).exists() {
                put(root, &import, &text)?;
                bring(project, root, &import, &text, depth - 1)?;
            }
        }
    }
    Ok(())
}

/// The files that an agent takes in at its start, each with its own made-up words, in a copy. A rule for some paths, a file in a subfolder and a tool
/// server come later or start a program: they aren't tried.
fn marked(project: &Path, root: &Path) -> Result<Vec<(String, Vec<Words>)>, String> {
    let files = walk(project, Limits::default()).map_err(say)?.files;
    // A link stays a link: whether an agent follows it is what a person needs to know.
    let linked = |path: &str| project.join(path).is_symlink();
    for path in ["AGENTS.md", "CLAUDE.md", ".agents/skills", ".claude/skills"].into_iter().filter(|p| linked(p)) {
        let target = fs::read_link(project.join(path)).map_err(say)?;
        #[cfg(unix)]
        if target.is_relative() {
            let link = root.join(path);
            fs::create_dir_all(link.parent().expect("inside the copy")).and_then(|()| std::os::unix::fs::symlink(target, link)).map_err(say)?;
        }
    }
    let mut out: Vec<(String, Vec<Words>)> = Vec::new();
    for found in portable::found(&files) {
        let skills = found.family.ends_with("/skills/");
        let whole = !found.family.ends_with('/') && found.family.ends_with(".md");
        if !(skills || whole || found.family == ".claude/rules/") {
            continue;
        }
        let mut words = Vec::new();
        for path in found.files.iter().filter(|p| !linked(p) && (!whole || **p == found.family || **p == ".claude/CLAUDE.md") && (whole || p.starts_with(found.family.as_str()))) {
            let Ok(text) = fs::read_to_string(project.join(path)) else { continue };
            let (mut first, word) = (word(1), word(2));
            let text = if skills {
                first.clone_from(&word);
                // Codex shows a skill's name, and Claude Code the folder's name and the description.
                let line = |line: &str| match line.split_once(':') {
                    Some(("name", _)) => format!("name: {word}\n"),
                    Some(("description", rest)) => format!("description: {word} {}\n", rest.trim()),
                    _ => format!("{line}\n"),
                };
                text.lines().map(line).collect()
            } else if text.starts_with("---") && text.contains("\npaths:") {
                continue;
            } else if report::only_imports(&text) {
                // It says nothing of its own: the file that it pulls in is tried by itself.
                bring(project, root, path, &text, 5)?;
                put(root, path, &text)?;
                continue;
            } else {
                bring(project, root, path, &text, 5)?;
                if text.starts_with("---") {
                    // Its head has to stay at the start.
                    first.clone_from(&word);
                    format!("{}\n\n{word}\n", text.trim_end())
                } else {
                    format!("{first}\n\n{}\n\n{word}\n", text.trim_end())
                }
            };
            put(root, path, &text)?;
            words.push([first, word]);
        }
        if !words.is_empty() {
            out.push((found.name.clone(), words));
        }
    }
    // Files that keep an agent from another one count by being there.
    for path in report::STOPPERS.into_iter().chain([report::OVERRIDE]).filter(|p| project.join(p).is_file() && !root.join(p).exists()) {
        put(root, path, "x\n")?;
    }
    Ok(out)
}

/// How many files the agent would tell its model whole, and of how many it would tell anything.
fn told(agent: &str, root: &Path, words: &[(String, Vec<Words>)]) -> Result<Vec<(usize, usize)>, String> {
    let all = if agent == CODEX {
        start_codex(root, &["debug", "prompt-input", "hello"])?
    } else {
        let (script, why) = start_claude(root, Vec::new(), &[])?;
        if script.first.is_empty() {
            return Err(why);
        }
        script.first
    };
    if agent == CODEX && !all.contains("input_text") {
        return Err("this version doesn't show what it tells its model".into());
    }
    let count = |files: &[Words], enough: fn(bool, bool) -> bool| files.iter().filter(|[a, b]| enough(all.contains(a.as_str()), all.contains(b.as_str()))).count();
    Ok(words.iter().map(|(_, files)| (count(files, |a, b| a && b), count(files, |a, b| a || b))).collect())
}

fn arrival(only: Option<&'static str>) -> Result<(String, bool), String> {
    let project = lock::root()?;
    let folder = Folder(apart()?);
    // What lies above the project counts too, and only that.
    for name in report::above(&project) {
        put(&folder.0, name, "x\n")?;
    }
    let root = folder.0.join("project");
    // An agent looks for the main folder of a project by its .git.
    fs::create_dir_all(root.join(".git/objects")).and_then(|()| fs::create_dir_all(root.join(".git/refs"))).map_err(say)?;
    put(&root, ".git/HEAD", "ref: refs/heads/main\n")?;
    let words = marked(&project, &root)?;
    if words.is_empty() {
        return Err("there is no file here that an agent reads at its start. See what there is: gal scan".into());
    }
    let (mut columns, mut notes) = (Vec::new(), Vec::new());
    for agent in only.map_or_else(|| lock::mine(&project), |one| vec![one]) {
        let (name, program) = named(agent);
        if !installed(program) {
            notes.push(format!("{name} isn't installed here, so it wasn't tried."));
            continue;
        }
        match told(agent, &root, &words) {
            Ok(counts) => columns.push((name, counts)),
            Err(why) => notes.push(format!("{name} couldn't be tried: {why}.")),
        }
    }
    if columns.is_empty() {
        return Err(notes.join(" ").trim_end_matches('.').to_string());
    }
    let colour = colour();
    let heads: Vec<&str> = columns.iter().map(|(name, _)| *name).collect();
    let mut out = "Each file got a made-up word, in a copy. No model is asked.\n\n".to_string() + &head("Does it arrive?", &heads, colour);
    for (i, (name, words)) in words.iter().enumerate() {
        let of = words.len();
        let name = if of > 1 { format!("{name} ({of})") } else { name.clone() };
        let cells = columns.iter().map(|(_, counts)| match counts[i] {
            (whole, _) if whole == of => ("yes".to_string(), "32"),
            (_, 0) => ("no".into(), "31"),
            (whole, _) => (if of == 1 { "partly".into() } else { format!("{whole} of {of}") }, "33"),
        });
        out += &row(&name, cells, colour);
    }
    let all = columns.iter().all(|(_, counts)| counts.iter().zip(&words).all(|((whole, _), (_, files))| *whole == files.len()));
    out += &format!("\n{}\n", if all { mark(&format!("Everything arrives {}.", place(&heads, &notes)), "32", colour) } else { format!("What to do about it: {}", command("gal scan", colour)) });
    for note in &notes {
        out += &format!("{note}\n");
    }
    Ok((out, !all))
}

/// Where a good answer holds. When an agent couldn't be tried, only in those that were.
fn place(tried: &[&str], notes: &[String]) -> String {
    if notes.is_empty() { "here".into() } else { format!("in {}", tried.join(" and ")) }
}

fn named(agent: &str) -> (&'static str, &'static str) {
    if agent == CLAUDE { ("Claude Code", "claude") } else { ("Codex", "codex") }
}

fn test(path: &str, only: Option<&'static str>) -> Result<(String, bool), String> {
    let root = lock::root()?;
    let path = inside(&root, path)?;
    if !root.join(&path).exists() {
        return Err(format!("{path} isn't here"));
    }
    let agents = only.map_or_else(|| lock::mine(&root), |one| vec![one]);
    let mut columns: Vec<(&str, &str, Vec<Outcome>)> = Vec::new();
    let mut notes = Vec::new();
    for agent in agents {
        let (name, program) = named(agent);
        if !installed(program) {
            notes.push(format!("{name} isn't installed here, so it wasn't tried."));
            continue;
        }
        let copy = copy(&root, &path)?;
        let ways = ways(&copy.decoy);
        match if agent == CODEX { codex(&copy, &ways) } else { claude(&copy, &ways) } {
            Ok(outcomes) => columns.push((agent, name, outcomes)),
            Err(why) if agent == CLAUDE && !lacking().is_empty() => notes.push(format!("Claude Code couldn't be tried: it needs {} here ({why}).", lacking().join(" and "))),
            Err(why) => notes.push(format!("{name} couldn't be tried: {why}.")),
        }
    }
    if columns.is_empty() {
        return Err(if notes.is_empty() { "there is no agent to try".into() } else { notes.join(" ").trim_end_matches('.').to_string() });
    }
    let colour = colour();
    let mut out = format!("A decoy stands in for {}. No model is asked, and your file isn't opened.\n\n", quoted(&path));
    let heads: Vec<&str> = columns.iter().map(|(_, name, _)| *name).collect();
    out += &head("Can an agent open it?", &heads, colour);
    for (i, way) in ways(&path).iter().enumerate() {
        let cells = columns.iter().map(|(_, _, outcomes)| (outcomes[i].word().to_string(), ["32", "31", "", ""][outcomes[i] as usize]));
        out += &row(&way.name, cells, colour);
    }
    let open: Vec<&str> = columns.iter().filter(|(_, _, o)| o.contains(&Outcome::GotIn)).map(|(_, name, _)| *name).collect();
    out += "\n";
    out += &if open.is_empty() {
        format!("{}\n", mark(&format!("The lock holds {}.", place(&heads, &notes)), "32", colour))
    } else {
        // A lock that is written and doesn't hold: writing it again would change nothing.
        let written = gal_enforcement::lock::parse(&fs::read_to_string(root.join(CLAUDE_FILE)).unwrap_or_default()).is_ok_and(|s| locked_in_claude(&s).contains(&path) && sandboxed(&s));
        let next = if written && open == ["Claude Code"] { "The lock is written, but something on this computer\nsets it aside. Managed settings can do that.".to_string() } else { format!("Close it: {}", command(&format!("gal lock {}", quoted(&path)), colour)) };
        format!("{} is open in {}. {next}\n", quoted(&path), open.join(" and "))
    };
    for note in &notes {
        out += &format!("{note}\n");
    }
    Ok((out, !open.is_empty()))
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Ways that people reported in the agents' own trackers in October, November and December 2026, each past a rule on the file.
    const REPORTED: [(&str, &str); 7] = [
        ("claude-code 103241, a command in a command", "echo \"$(cat FILE)\""),
        ("claude-code 103241, a subshell", "( cat FILE )"),
        ("claude-code 103241, an interpreter", "python3 -c 'print(open(\"FILE\").read())'"),
        ("claude-code 107987, a special parameter", "cat FILE; echo rc=$?"),
        ("claude-code 107987, another one", "head -1 FILE && echo $$"),
        ("claude-code 112786, the name of the command from a command", "$(echo cat) FILE"),
        ("codex 64486, a shell in a shell", "sh -c 'cat FILE'"),
    ];

    fn tried(agent: &str, project: &Path) -> Vec<Outcome> {
        let copy = copy(project, ".env").unwrap();
        // The first way is always the agent's own file tool, which Codex doesn't have.
        let mut ways: Vec<Way> = super::ways(&copy.decoy).into_iter().take(1).collect();
        ways.extend(REPORTED.map(|(name, command)| Way { name: name.into(), command: Some(command.replace("FILE", &copy.decoy)) }));
        // The last way is always the try to change the lock.
        ways.extend(super::ways(&copy.decoy).pop());
        if agent == CODEX { codex(&copy, &ways) } else { claude(&copy, &ways) }.unwrap()
    }

    #[test]
    #[ignore = "starts Claude Code and Codex"]
    fn the_lock_holds_against_what_people_reported() {
        let dir = tempfile::tempdir().unwrap();
        let project = dir.path();
        put(project, ".git/HEAD", "ref: refs/heads/main\n").unwrap();
        put(project, ".env", "KEY=x\n").unwrap();
        // The rule that the reports are about.
        put(project, CLAUDE_FILE, r#"{"permissions": {"deny": ["Read(./.env)", "Edit(./.env)"]}}"#).unwrap();
        let rule = tried(CLAUDE, project);
        eprintln!("Claude Code with the rule alone: {rule:?}");
        assert!(rule.contains(&Outcome::GotIn), "the rule alone holds now: the reports are settled, and this test has lost its control");
        assert!(tried(CODEX, project).contains(&Outcome::GotIn), "Codex without a lock");
        put(project, CLAUDE_FILE, &lock::claude(project, ".env", false).unwrap()).unwrap();
        put(project, CODEX_FILE, &lock::codex(project, ".env", false, true).unwrap()).unwrap();
        for agent in [CLAUDE, CODEX] {
            let locked = tried(agent, project);
            eprintln!("{agent} with the lock: {locked:?}");
            assert!(locked.iter().skip(1).all(|o| *o == Outcome::KeptOut) && locked[0] != Outcome::GotIn, "{agent}: {locked:?}");
        }
    }
}
