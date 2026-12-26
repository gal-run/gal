//! Was gal asked whenever an agent worked here?
//!
//! That a rule lies in its place says nothing about it (Theorem 5 of the paper on governance), and a guard that is switched off can't report that it is off
//! (Theorem 2). So two lists are compared that don't know of each other. Each call of `gal follow` leaves a mark. And the agents keep their own list of each
//! session. Where an agent did something and there is no mark, nobody asked gal.
//!
//! Claude Code and Codex keep such a list where it can be read. Of it, gal takes the names of tools and the times. Nothing else is kept, shown or sent.

use crate::agent::Agent;
use crate::follow::{effect_of, histories};
use crate::past::Did;
use crate::record::{sum, Record, RECORD};
use crate::table::clean;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::{BufRead, BufReader, Read, Seek, SeekFrom, Write};
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

/// So far back it looks, and so long a mark is kept.
pub const DAYS: u64 = 7;
/// The end of a session's list that is read. A long session isn't read as a whole.
const END: u64 = 2 << 20;
/// The same for `gal try --past`, which a person waits for.
const LONGER: u64 = 16 << 20;
/// The agent writes its list a little before or after it asks.
const NEAR: i64 = 10;
/// So many of the last refusals of an agent are named, and so many rules of each. More would be a report that the services don't take.
const LISTED: usize = 20;
const NAMED: usize = 10;

/// What is known about one agent in one project, with times in seconds since 1970.
#[derive(Debug, Clone, PartialEq)]
pub struct Watched {
    pub agent: Agent,
    /// When it last asked gal.
    pub asked: Option<i64>,
    /// When gal last refused something, and how often in the last days.
    pub refused: Option<i64>,
    pub refusals: usize,
    /// The last refusals, the newest first: when, and by which rules.
    pub which: Vec<(i64, Vec<String>)>,
    /// When it last did something without asking.
    pub alone: Option<i64>,
}

impl Watched {
    /// When it did something without asking, if that still says something: nobody asked since, or it wasn't long ago.
    pub fn quiet(&self) -> Option<i64> {
        self.alone.filter(|t| self.asked.is_none_or(|a| a < *t) || now() - t < 86_400)
    }
}

pub(crate) fn now() -> i64 {
    seconds(SystemTime::now())
}

fn marks(root: &Path) -> Option<PathBuf> {
    Some(histories()?.with_file_name("asked").join(sum(&root.to_string_lossy())))
}

/// The sessions in which an agent asked gal in this project, the last one first.
pub(crate) fn sessions(root: &Path) -> Vec<String> {
    let all = marks(root).and_then(|folder| fs::read_dir(folder).ok()).into_iter().flatten().flatten();
    let mut all: Vec<(SystemTime, String)> = all.filter_map(|f| Some((f.metadata().ok()?.modified().ok()?, f.file_name().to_str()?.split_once('.')?.1.to_string()))).collect();
    all.sort_by_key(|(when, _)| std::cmp::Reverse(*when));
    all.into_iter().map(|(_, session)| session).collect()
}

fn seconds(time: SystemTime) -> i64 {
    time.duration_since(UNIX_EPOCH).map_or(0, |t| t.as_secs() as i64)
}

pub(crate) fn changed(path: &Path) -> Option<i64> {
    path.metadata().and_then(|m| m.modified()).ok().map(seconds)
}

/// Leaves the mark: the file's own time says when gal was asked, and each line in it when it refused, with the rules that refused on a line of their own
/// after a tab. Nothing that goes wrong here may hold the agent.
pub fn mark(root: &Path, agent: Agent, session: &str, refused: Option<&[String]>) {
    let session: String = session.chars().filter(|c| c.is_ascii_alphanumeric() || *c == '-').collect();
    let Some(folder) = marks(root) else { return };
    let open = || fs::OpenOptions::new().create(true).append(true).open(folder.join(format!("{}.{session}", agent.word())));
    let Ok(mut file) = open().or_else(|_| fs::create_dir_all(&folder).and_then(|()| open())) else { return };
    let now = SystemTime::now();
    if let Some(rules) = refused {
        let named: BTreeSet<String> = rules.iter().map(|rule| short(clean(rule))).collect();
        let named: String = named.iter().take(NAMED).map(|rule| format!("\t{rule}")).collect();
        // Written at once, so that what two hooks write at the same time doesn't get mixed.
        let _ = file.write_all(format!("{}\n{named}\n", seconds(now)).as_bytes());
    }
    let _ = file.set_modified(now);
}

/// A name that is no longer than the services take.
fn short(mut name: String) -> String {
    while name.len() > 500 {
        name.pop();
    }
    name
}

/// The refusals in a mark: when, and by which rules.
fn marked(mark: &str) -> Vec<(i64, Vec<String>)> {
    let mut all: Vec<(i64, Vec<String>)> = Vec::new();
    for line in mark.lines() {
        if let Some(named) = line.strip_prefix('\t') {
            if let Some((_, rules)) = all.last_mut() {
                rules.extend(named.split('\t').map(String::from));
            }
        } else if let Ok(at) = line.parse() {
            all.push((at, Vec::new()));
        }
    }
    all
}

/// What is known about each agent that has to ask gal here. An agent whose own settings hold all the rules isn't in it.
pub fn watched(root: &Path) -> Vec<Watched> {
    let first = now() - (DAYS * 86_400) as i64;
    let record = Record::read(root).unwrap_or_default();
    // Before the rules were given to the agents here, nobody could ask.
    let since = changed(&root.join(RECORD)).unwrap_or_else(now).max(first);
    let kept: Vec<PathBuf> = marks(root).and_then(|f| fs::read_dir(f).ok()).into_iter().flatten().flatten().map(|f| f.path()).collect();
    kept.iter().filter(|f| changed(f).is_some_and(|t| t < first)).for_each(|f| drop(fs::remove_file(f)));
    let of = |agent: Agent| {
        let mine = kept.iter().filter_map(|f| Some((f.file_name()?.to_str()?.strip_prefix(agent.word())?.strip_prefix('.')?.to_string(), changed(f)?, f)));
        let sessions: BTreeMap<String, i64> = mine.clone().map(|(session, at, _)| (session, at)).collect();
        let refusals: Vec<(i64, Vec<String>)> = mine.filter_map(|(.., f)| fs::read_to_string(f).ok()).flat_map(|t| marked(&t)).filter(|(at, _)| *at >= first).collect();
        let mut which: Vec<(i64, Vec<String>)> = refusals.iter().filter(|(_, rules)| !rules.is_empty()).cloned().collect();
        which.sort_by_key(|(at, _)| std::cmp::Reverse(*at));
        which.truncate(LISTED);
        let worked = match agent {
            Agent::Claude => claude(root, since),
            Agent::Codex => codex(root, since),
            _ => Vec::new(),
        };
        let alone = worked.into_iter().filter(|(session, at)| *at > since && sessions.get(session).is_none_or(|asked| *at > asked + NEAR)).map(|(_, at)| at).max();
        Watched { agent, asked: sessions.values().max().copied(), refused: refusals.iter().map(|(at, _)| *at).max(), refusals: refusals.len(), which, alone }
    };
    Agent::ALL.into_iter().filter(|a| !record.wrote(*a).follows.is_empty()).map(of).collect()
}

/// The lists of an agent's sessions in this project that changed since then, each with the name of its session.
pub(crate) fn lists(agent: Agent, root: &Path, since: i64) -> Vec<(String, PathBuf)> {
    let inside = |folders: Vec<PathBuf>| folders.iter().filter_map(|f| fs::read_dir(f).ok()).flatten().flatten().map(|f| f.path()).collect::<Vec<_>>();
    let fresh = |f: &PathBuf| f.extension().is_some_and(|e| e == "jsonl") && changed(f).is_some_and(|t| t > since);
    let called = |f: &PathBuf| Some(f.file_stem()?.to_str()?.to_string());
    match agent {
        Agent::Claude => {
            // It names a folder after the place where it was started, with a line for each sign that isn't a letter or a digit.
            let name: String = root.to_string_lossy().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
            let folders = inside(crate::guide::own_folder().map(|f| f.join("projects")).into_iter().collect()).into_iter().filter(|f| f.file_name().is_some_and(|n| n.to_string_lossy().starts_with(&name)));
            inside(folders.collect()).into_iter().filter(fresh).filter_map(|f| Some((called(&f)?, f))).collect()
        }
        // Its lists lie in a folder for each day, and the first line says where the session was started.
        Agent::Codex => {
            let home = std::env::var_os("CODEX_HOME").map(PathBuf::from).or_else(|| Some(PathBuf::from(std::env::var_os("HOME")?).join(".codex")));
            let lists = (0..4).fold(home.into_iter().map(|h| h.join("sessions")).collect(), |folders, _| inside(folders));
            let own = |f: PathBuf| {
                let mut first = String::new();
                BufReader::new(fs::File::open(&f).ok()?.take(END)).read_line(&mut first).ok()?;
                let about = &serde_json::from_str::<Value>(&first).ok()?["payload"];
                Path::new(about["cwd"].as_str()?).starts_with(root).then_some(())?;
                Some((about["id"].as_str()?.to_string(), f))
            };
            lists.into_iter().filter(fresh).filter_map(own).collect()
        }
        _ => Vec::new(),
    }
}

/// The sessions of Claude Code in this project, each with the last time at which a tool gave something back.
fn claude(root: &Path, since: i64) -> Vec<(String, i64)> {
    lists(Agent::Claude, root, since).into_iter().filter_map(|(session, f)| {
        let last = done_by_claude(&f, root, END)?.into_iter().filter(|(_, tool, _, failed)| !failed && effect_of(tool).is_some()).map(|(at, ..)| at).max()?;
        Some((session, last))
    }).collect()
}

/// What Claude Code writes where a person said no to an action, and what Codex writes there.
const SAID_NO: (&str, &str) = ("The user doesn't want to proceed with this tool use", "exec command rejected by user");

/// What Claude Code did in one session: when, with which tool, the call, and whether it ended with an error. What a person stopped, or what was refused, isn't in it.
fn done_by_claude(list: &Path, root: &Path, most: u64) -> Option<Vec<(i64, String, Value, bool)>> {
    in_claude(list, root, most, |said, failed| !failed || said.starts_with("Exit code"))
}

/// The calls of one session in Claude Code whose answer `keep` takes: what came back, and whether that was an error.
fn in_claude(list: &Path, root: &Path, most: u64, keep: fn(&str, bool) -> bool) -> Option<Vec<(i64, String, Value, bool)>> {
    let (mut began, mut out) = (BTreeMap::new(), Vec::new());
    for line in the_end(list, most, "tool_(?:use|result)")?.filter(|l| l["cwd"].as_str().is_none_or(|c| Path::new(c).starts_with(root))) {
        for part in line["message"]["content"].as_array().into_iter().flatten() {
            if part["type"] == "tool_use" {
                let tool = part["name"].as_str().unwrap_or_default().to_string();
                began.insert(part["id"].as_str().unwrap_or_default().to_string(), (at(&line), tool, json!({ "tool_name": part["name"], "tool_input": part["input"], "cwd": line["cwd"] })));
            } else if part["type"] == "tool_result" {
                let said = part["content"].as_str().or(part["content"][0]["text"].as_str()).unwrap_or_default();
                let failed = part["is_error"] == true;
                if let Some((Some(at), tool, call)) = began.remove(part["tool_use_id"].as_str().unwrap_or_default()).filter(|_| keep(said, failed)) {
                    out.push((at, tool, call, failed));
                }
            }
        }
    }
    Some(out)
}

/// The same as `claude` for Codex.
fn codex(root: &Path, since: i64) -> Vec<(String, i64)> {
    lists(Agent::Codex, root, since).into_iter().filter_map(|(session, f)| {
        let (mut began, mut last) = (BTreeMap::new(), None);
        for line in the_end(&f, END, "_call")? {
            let part = &line["payload"];
            let (kind, id) = (part["type"].as_str().unwrap_or_default(), part["call_id"].as_str().unwrap_or_default().to_string());
            let name = part["name"].as_str().unwrap_or_default();
            if kind == "local_shell_call" || matches!(kind, "function_call" | "custom_tool_call") && ["shell", "exec", "patch"].iter().any(|w| name.contains(w)) {
                began.insert(id, at(&line));
            } else if matches!(kind, "function_call_output" | "custom_tool_call_output") {
                last = last.max(began.get(&id).copied().flatten());
            }
        }
        Some((session, last?))
    }).collect()
}

/// What an agent did in one session since then, one after the other, as it would tell it to `gal follow`.
pub(crate) fn session(agent: Agent, list: &Path, root: &Path, since: i64) -> Vec<Did> {
    read(agent, list, root, since, false)
}

/// What a person said no to in one session since then, as the agent would have told it to `gal follow`.
pub(crate) fn refused(agent: Agent, list: &Path, root: &Path, since: i64) -> Vec<Did> {
    read(agent, list, root, since, true)
}

fn read(agent: Agent, list: &Path, root: &Path, since: i64, no: bool) -> Vec<Did> {
    // Most sessions hold no refusal. Looking for the lines with its words costs far less than reading all.
    let words = regex::escape(if agent == Agent::Claude { SAID_NO.0 } else { SAID_NO.1 });
    if no && !the_end(list, LONGER, &words).is_some_and(|mut found| found.next().is_some()) {
        return Vec::new();
    }
    let mut all: Vec<Did> = match agent {
        Agent::Claude => {
            let calls = if no { in_claude(list, root, LONGER, |said, _| said.starts_with(SAID_NO.0)) } else { done_by_claude(list, root, LONGER) };
            calls.into_iter().flatten().filter(|(_, tool, ..)| effect_of(tool).is_some() || tool.starts_with("mcp__")).map(|(at, _, call, _)| Did { at, call }).collect()
        }
        _ => {
            let lines = the_end(list, LONGER, "\"item_completed\"").into_iter().flatten().filter_map(|line| Some((at(&line)?, line)));
            // A command that was declined never ran. Codex also declines on its own, and then it doesn't say that the person did.
            let wanted = lines.filter(|(_, line)| {
                let item = &line["payload"]["item"];
                if no { item["status"] == "declined" && item["aggregated_output"] == SAID_NO.1 } else { item["status"] != "declined" }
            });
            wanted.flat_map(|(at, line)| done_by_codex(&line["payload"]["item"]).into_iter().map(move |call| Did { at, call })).collect()
        }
    };
    all.retain(|did| did.at > since);
    all.sort_by_key(|did| did.at);
    all
}

/// What Codex did, from the line that it writes when something is over: a command, some changed files, or a tool of a server.
fn done_by_codex(item: &Value) -> Vec<Value> {
    let call = |tool: String, input: Value| json!({ "tool_name": tool, "tool_input": input, "cwd": item["cwd"] });
    match item["type"].as_str() {
        Some("CommandExecution") => {
            let words: Vec<&str> = item["command"].as_array().into_iter().flatten().filter_map(Value::as_str).collect();
            let line = match words[..] {
                [_, how, line] if how.starts_with('-') && how.ends_with('c') => line.to_string(),
                _ => words.join(" "),
            };
            vec![call("Bash".into(), json!({ "command": line }))]
        }
        Some("FileChange") => {
            let added = |diff: &str| diff.lines().filter(|l| !l.starts_with("+++")).filter_map(|l| l.strip_prefix('+')).map(|l| format!("{l}\n")).collect::<String>();
            let changes = item["changes"].as_object().into_iter().flatten();
            changes.map(|(file, change)| call("Write".into(), json!({ "file_path": file, "content": change["unified_diff"].as_str().map_or_else(|| change["content"].as_str().unwrap_or_default().to_string(), added) }))).collect()
        }
        Some("McpToolCall") => vec![call(format!("mcp__{}__{}", item["server"].as_str().unwrap_or_default(), item["tool"].as_str().unwrap_or_default()), item["arguments"].clone())],
        _ => Vec::new(),
    }
}

/// Those of the last lines of a list in which this word stands, as far as they can be read.
fn the_end(file: &Path, most: u64, word: &str) -> Option<impl Iterator<Item = Value>> {
    let mut file = fs::File::open(file).ok()?;
    let from = file.metadata().ok()?.len().saturating_sub(most);
    file.seek(SeekFrom::Start(from)).ok()?;
    let mut bytes = Vec::new();
    file.read_to_end(&mut bytes).ok()?;
    let word = regex::bytes::Regex::new(word).ok()?;
    let lines: Vec<Value> = bytes.split(|b| *b == b'\n').filter(|l| word.is_match(l)).filter_map(|l| serde_json::from_slice(l).ok()).collect();
    Some(lines.into_iter())
}

/// When a line was written, from a time such as 2026-12-24T09:18:05.123Z.
fn at(line: &Value) -> Option<i64> {
    let text = line["timestamp"].as_str().filter(|t| t.ends_with('Z') && t.is_ascii())?;
    let days = crate::form::days(text.get(..10)?)?;
    let part = |from: usize| text.get(from..from + 2)?.parse::<i64>().ok();
    Some(days * 86_400 + part(11)? * 3600 + part(14)? * 60 + part(17)?)
}

/// A time as a person reads it: today with the hour, and otherwise the day.
pub fn told(at: i64) -> String {
    match (now() - at).max(0) / 60 {
        0 => "just now".into(),
        1 => "a minute ago".into(),
        n @ 2..=119 => format!("{n} minutes ago"),
        n @ 120..=2879 => format!("{} hours ago", n / 60),
        n => format!("{} days ago", n / 1440),
    }
}
