//! `gal time`: where the time of your agents went.
//!
//! Claude Code, Codex and GAL Raptor keep a list of each session on this computer, with the time of each line. From one line to the next, one of four things went
//! on: a question to a person was open, a program was running, the agent had stopped and the next message had not come yet, or the model was at work. gal adds these
//! up, for each folder in which a session was started.
//!
//! It also adds up the tokens that each model read and wrote, the ones of helpers too: every answer of a model says how many.
//!
//! It takes the times, the names of tools and models, the counts of tokens and the folders, never a text. It starts nothing, asks no model, keeps nothing and sends
//! nothing.

use crate::apply::count;
use crate::form::days;
use crate::guide;
use crate::table::{clean, colour, paint};
use crate::watch;
use regex::bytes::Regex;
use serde_json::Value;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fmt::Write as _;
use std::fs;
use std::io::{BufRead, BufReader, Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};

const USAGE: &str = "usage: gal time [FOLDER or SESSION.jsonl] [--days N] [--json]

Shows where the time of your agents went: waiting for your answer, programs running, the model at work,
and after the agent had stopped, for each folder in which a session was started. Below it, the tokens that each
model read and wrote. It reads the lists that Claude Code, Codex and GAL Raptor keep of each session on this computer.

  FOLDER          only the sessions that were started in it, or below it
  SESSION.jsonl   one session
  --days N        the last N days. 7 if you don't say
  --json          local Agent time summary, including folder names but no parent paths
  --stdin         one session on standard input, with --json only (64 MiB maximum)

Of the lists it takes the times, the names of tools and models, the counts of tokens and the folders, never a text.
Nothing leaves this computer.";

const STATES: [&str; 4] = ["waiting for your answer", "programs running", "the model at work", "the agent had stopped"];
const ANSWER: usize = 0;
const PROGRAMS: usize = 1;
const MODEL: usize = 2;
const STOPPED: usize = 3;
/// So many folders are shown one by one, and so wide is a folder's name at most.
const SHOWN: usize = 10;
const WIDE: usize = 44;

/// One line of a list that says when something happened. Times are in thousandths of a second since 1970.
struct Step {
    at: i64,
    /// The tools that it starts, each with whether it asks a person.
    calls: Vec<(String, bool)>,
    /// The calls that it answers.
    back: Vec<String>,
    /// If no call was open before it, the agent had stopped.
    idle: bool,
    /// A new turn begins, so the agent had stopped before it. Whatever was still open was lost.
    new_turn: bool,
    /// The turn is over.
    over: bool,
    /// The line's own name, where it has one.
    id: String,
    /// An earlier list holds this line too, so its time is counted there.
    copy: bool,
}

impl Step {
    fn at(line: &Value) -> Option<Step> {
        let at = millis(line["timestamp"].as_str()?)?;
        Some(Step { at, calls: Vec::new(), back: Vec::new(), idle: false, new_turn: false, over: false, id: word(&line["uuid"]), copy: false })
    }
}

struct Session {
    agent: &'static str,
    folder: String,
    steps: Vec<Step>,
    used: Vec<Used>,
}

/// What one answer of a model read and wrote, in tokens.
struct Used {
    at: i64,
    model: String,
    /// All that it read, and of that what came from the cache.
    read: u64,
    cached: u64,
    wrote: u64,
    /// The answer's own name, so that it is counted once.
    id: String,
}

/// An answer in a list of Claude Code. Its lines are one or more, each with the same numbers.
fn claude_used(line: &Value) -> Option<Used> {
    let message = &line["message"];
    let (model, used) = (message["model"].as_str()?, message["usage"].as_object()?);
    let n = |key: &str| used.get(key).and_then(Value::as_u64).unwrap_or(0);
    let read = n("input_tokens") + n("cache_creation_input_tokens") + n("cache_read_input_tokens");
    let id = message["id"].as_str().or_else(|| line["uuid"].as_str())?.to_string();
    let at = millis(line["timestamp"].as_str()?)?;
    // Claude Code writes answers of its own, with no model behind them.
    (line["type"] == "assistant" && model != "<synthetic>").then(|| Used { at, model: model.to_string(), read, cached: n("cache_read_input_tokens"), wrote: n("output_tokens"), id })
}

/// A count of Codex or of GAL Raptor. It says the sum so far and what the last answer added, and it can come twice.
fn codex_used(line: &Value, model: &str, sum: &mut u64) -> Option<Used> {
    let info = &line["payload"]["info"];
    let total = info["total_token_usage"]["total_tokens"].as_u64()?;
    if total <= std::mem::replace(sum, total) {
        return None;
    }
    let n = |key: &str| info["last_token_usage"][key].as_u64().unwrap_or(0);
    let time = line["timestamp"].as_str()?;
    Some(Used { at: millis(time)?, model: model.to_string(), read: n("input_tokens"), cached: n("cached_input_tokens"), wrote: n("output_tokens"), id: format!("{time}:{total}") })
}

/// When a line was written, from a time such as 2026-12-24T09:18:05.123Z.
fn millis(text: &str) -> Option<i64> {
    let day = days(text.get(..10)?)?;
    let part = |from: usize| text.get(from..from + 2)?.parse::<i64>().ok();
    let thousandths = match text.get(19..)?.strip_suffix('Z')?.strip_prefix('.') {
        Some(digits) => format!("{digits:0<3}").get(..3)?.parse::<i64>().ok()?,
        None => 0,
    };
    Some((day * 86_400 + part(11)? * 3600 + part(14)? * 60 + part(17)?) * 1000 + thousandths)
}

fn word(value: &Value) -> String {
    value.as_str().unwrap_or_default().to_string()
}

/// A line of Claude Code. Its helpers have lines of their own, which aren't the session's time.
fn claude(line: &Value) -> Option<Step> {
    let who = line["type"].as_str().filter(|t| matches!(*t, "user" | "assistant"))?;
    if line["isSidechain"] == true {
        return None;
    }
    let mut step = Step::at(line)?;
    for part in line["message"]["content"].as_array().into_iter().flatten() {
        match part["type"].as_str() {
            Some("tool_use") => step.calls.push((word(&part["id"]), part["name"] == "AskUserQuestion")),
            Some("tool_result") => step.back.push(word(&part["tool_use_id"])),
            _ => {}
        }
    }
    step.idle = who == "user" && step.back.is_empty();
    Some(step)
}

/// A line of Codex or of GAL Raptor. They say where a turn begins and ends.
fn codex(line: &Value, in_turn: &mut bool) -> Option<Step> {
    let part = &line["payload"];
    let mut step = Step::at(line)?;
    step.idle = !*in_turn;
    match part["type"].as_str()? {
        "function_call" | "custom_tool_call" | "local_shell_call" => {
            step.calls.push((word(&part["call_id"]), part["name"].as_str().is_some_and(|name| name.starts_with("request_user_input"))));
        }
        "function_call_output" | "custom_tool_call_output" => step.back.push(word(&part["call_id"])),
        "task_started" => (step.new_turn, *in_turn) = (true, true),
        "task_complete" | "turn_aborted" => (step.over, *in_turn) = (true, false),
        _ => return None,
    }
    Some(step)
}

/// Reads one list. `None` if it can't be read. Of a helper's list only the tokens count, not the time.
fn read(list: &Path, agent: Option<&'static str>) -> Option<Session> {
    decode(fs::File::open(list).ok()?, agent, true)
}

fn decode(input: impl Read, agent: Option<&'static str>, tokens: bool) -> Option<Session> {
    let mut lines = BufReader::new(input).split(b'\n').map_while(Result::ok).peekable();
    // A list of Codex begins with where the session was started.
    let first: Value = lines.peek().and_then(|line| serde_json::from_slice(line).ok()).unwrap_or_default();
    let (as_codex, about) = (first["type"] == "session_meta", &first["payload"]);
    let helper = is_helper(&first);
    let wanted = Regex::new(if as_codex { "_call|task_|turn_aborted|token_count|turn_context" } else { r#""(user|assistant)""# }).ok()?;
    let mut session = Session { agent: agent.unwrap_or(if as_codex { "Codex" } else { "Claude Code" }), folder: word(&about["cwd"]), steps: Vec::new(), used: Vec::new() };
    let (mut in_turn, mut model, mut sum) = (false, String::new(), 0);
    for line in lines.filter(|line| wanted.is_match(line)).filter_map(|line| serde_json::from_slice::<Value>(&line).ok()) {
        if session.folder.is_empty() {
            session.folder = word(&line["cwd"]);
        }
        if line["type"] == "turn_context" {
            model = word(&line["payload"]["model"]);
        }
        let used = if !tokens { None } else if !as_codex { claude_used(&line) } else if line["payload"]["type"] == "token_count" { codex_used(&line, &model, &mut sum) } else { None };
        if let Some(used) = used {
            // The lines of one answer follow each other, and the last has all of it.
            if session.used.last().is_some_and(|last| last.id == used.id) {
                session.used.pop();
            }
            session.used.push(used);
        }
        if !helper {
            session.steps.extend(if as_codex { codex(&line, &mut in_turn) } else { claude(&line) });
        }
    }
    Some(session)
}

/// What went on from each step since then to the next, added up, and how long each question waited for its answer.
fn measure(steps: &mut [Step], since: i64) -> ([i64; 4], Vec<i64>) {
    steps.sort_by_key(|step| step.at);
    let (mut spent, mut waits, mut last) = ([0; 4], Vec::new(), None);
    let mut open: HashMap<&str, (i64, bool)> = HashMap::new();
    for step in steps.iter().filter(|step| step.at >= since) {
        if let Some(last) = last {
            let state = if step.new_turn {
                STOPPED
            } else if open.values().any(|(_, asks)| *asks) {
                ANSWER
            } else if !open.is_empty() {
                PROGRAMS
            } else if step.idle {
                STOPPED
            } else {
                MODEL
            };
            if !step.copy {
                spent[state] += step.at - last;
            }
        }
        if step.new_turn || step.over {
            open.clear();
        }
        open.extend(step.calls.iter().map(|(id, asks)| (id.as_str(), (step.at, *asks))));
        for id in &step.back {
            if let (Some((began, true)), false) = (open.remove(id.as_str()), step.copy) {
                waits.push(step.at - began);
            }
        }
        last = Some(step.at);
    }
    (spent, waits)
}

/// What is in these folders, those that can be read.
fn inside(folders: Vec<PathBuf>) -> Vec<PathBuf> {
    folders.iter().filter_map(|f| fs::read_dir(f).ok()).flatten().flatten().map(|f| f.path()).collect()
}

/// The lists of the helpers of these sessions of Claude Code, which it keeps in a folder beside each.
fn helpers(lists: &[PathBuf]) -> Vec<PathBuf> {
    inside(lists.iter().map(|list| list.with_extension("").join("subagents")).collect()).into_iter().filter(|f| f.extension().is_some_and(|e| e == "jsonl")).collect()
}

/// The lists that changed since then, each with the name of its agent.
fn lists(since: i64) -> Vec<(&'static str, PathBuf)> {
    let home = std::env::var_os("HOME").map(PathBuf::from).unwrap_or_default();
    // Claude Code has a folder for each place where it was started.
    let claude = guide::own_folder().map(|f| f.join("projects")).into_iter().collect();
    let mine = inside(inside(claude));
    let helpers = helpers(&mine);
    let mut out: Vec<(&str, PathBuf)> = mine.into_iter().chain(helpers).map(|f| ("Claude Code", f)).collect();
    // Codex and GAL Raptor have a folder for each day. GAL Raptor comes first: inside it, CODEX_HOME is its own.
    let raptor = std::env::var_os("GAL_RAPTOR_ENGINE_HOME").map(PathBuf::from).into_iter();
    let raptor = raptor.chain(["engine-home", "codex-home"].map(|name| home.join(".local/share/gal-raptor").join(name))).map(|f| ("GAL Raptor", f));
    let codex = std::env::var_os("CODEX_HOME").map_or_else(|| home.join(".codex"), PathBuf::from);
    let mut taken = Vec::new();
    for (agent, folder) in raptor.chain([("Codex", codex)]) {
        let sessions = folder.join("sessions");
        let Ok(real) = sessions.canonicalize() else { continue };
        if !taken.contains(&real) {
            taken.push(real);
            out.extend((0..4).fold(vec![sessions], |folders, _| inside(folders)).into_iter().map(|f| (agent, f)));
        }
    }
    out.retain(|(_, f)| f.extension().is_some_and(|e| e == "jsonl") && watch::changed(f).is_some_and(|t| t * 1000 >= since));
    out
}

/// So many of the newest sessions of an agent say which model it runs, so that a short run with another one doesn't.
const NEWEST: usize = 9;
/// So much of the end of a list is read to find the model.
const END: u64 = 1024 * 1024;

/// The model that each agent runs, as its newest sessions of the last week say it: the one that most of them ended with.
pub(crate) fn running() -> BTreeMap<&'static str, String> {
    let mut lists = lists(watch::now() * 1000 - 7 * 86_400_000);
    lists.retain(|(_, list)| !list.components().any(|c| c.as_os_str() == "subagents"));
    lists.sort_by_cached_key(|(_, list)| std::cmp::Reverse(watch::changed(list)));
    let mut newest: BTreeMap<&'static str, Vec<String>> = BTreeMap::new();
    for (agent, list) in lists {
        let found = newest.entry(agent).or_default();
        if found.len() < NEWEST {
            found.extend(last_model(&list));
        }
    }
    // Of those that come equally often, the newest one: the last one that is looked at wins.
    newest.into_iter().filter_map(|(agent, found)| Some((agent, found.iter().rev().max_by_key(|one| found.iter().filter(|other| other == one).count())?.clone()))).collect()
}

/// The model that a list says last: of an answer of Claude Code, or of a turn of Codex. None for a list of a helper of Codex, such as the one that reviews.
fn last_model(list: &Path) -> Option<String> {
    let mut file = fs::File::open(list).ok()?;
    let mut first = Vec::new();
    BufReader::new(&file).read_until(b'\n', &mut first).ok()?;
    if is_helper(&serde_json::from_slice(&first).unwrap_or_default()) {
        return None;
    }
    let long = file.metadata().ok()?.len();
    file.seek(SeekFrom::Start(long.saturating_sub(END))).ok()?;
    let mut end = Vec::new();
    file.read_to_end(&mut end).ok()?;
    end.split(|b| *b == b'\n').rev().filter_map(|line| serde_json::from_slice::<Value>(line).ok()).find_map(|line| {
        let model = match line["type"].as_str()? {
            "assistant" if line["isSidechain"] != true => &line["message"]["model"],
            "turn_context" => &line["payload"]["model"],
            _ => return None,
        };
        model.as_str().filter(|model| !model.starts_with('<')).map(clean)
    })
}

/// Whether the first line of a list of Codex says that a helper of it wrote it.
fn is_helper(first: &Value) -> bool {
    first["payload"]["thread_source"].as_str().is_some_and(|source| source != "user")
}

/// Reads the lists, several at a time: those of one week can be some gigabytes.
fn read_all(lists: &[(Option<&'static str>, PathBuf)]) -> Vec<Session> {
    let next = AtomicUsize::new(0);
    let work = || {
        let mut out = Vec::new();
        while let Some((agent, list)) = lists.get(next.fetch_add(1, Ordering::Relaxed)) {
            out.extend(read(list, *agent));
        }
        out
    };
    let threads = std::thread::available_parallelism().map_or(1, usize::from);
    std::thread::scope(|scope| {
        let threads: Vec<_> = (0..threads).map(|_| scope.spawn(work)).collect();
        threads.into_iter().flat_map(|t| t.join().unwrap_or_else(|why| std::panic::resume_unwind(why))).collect()
    })
}

/// A session that was resumed or forked can begin with the lines of the one it came from. They are marked, the older list first.
fn mark_copies(sessions: &mut [Session]) {
    sessions.sort_by_cached_key(|session| (session.steps.iter().map(|step| step.at).min(), session.steps.iter().map(|step| step.at).max()));
    let mut seen = HashSet::new();
    for session in sessions {
        session.steps.iter_mut().for_each(|step| step.copy = seen.contains(&step.id));
        seen.extend(session.steps.iter_mut().filter(|step| !step.id.is_empty()).map(|step| std::mem::take(&mut step.id)));
    }
}

/// Hours and minutes, to the nearest minute.
fn hours(millis: i64) -> String {
    let minutes = (millis + 30_000) / 60_000;
    format!("{}:{:02}", minutes / 60, minutes % 60)
}

/// The middle one of the waits, which are in order.
fn middle(waits: &[i64]) -> i64 {
    (waits[(waits.len() - 1) / 2] + waits[waits.len() / 2]) / 2
}

/// A folder as a person writes it, and if it is long, its end.
fn folder_name(folder: &str) -> String {
    let home = std::env::var("HOME").unwrap_or_default();
    let name = match Path::new(folder).strip_prefix(&home) {
        Ok(inside) if !home.is_empty() => format!("~/{}", inside.display()).trim_end_matches('/').to_string(),
        _ if folder.is_empty() => "not said".to_string(),
        _ => folder.to_string(),
    };
    let name = clean(&name);
    match name.chars().count() {
        n if n > WIDE => std::iter::once('…').chain(name.chars().skip(n + 1 - WIDE)).collect(),
        _ => name,
    }
}

/// A count of tokens, short: 950, 12 k, 4.2 M.
fn short(n: u64) -> String {
    match [(1_000_000_000, "B"), (1_000_000, "M"), (1_000, "k")].into_iter().find(|(size, _)| n >= *size) {
        Some((size, unit)) if n < 10 * size => format!("{:.1} {unit}", n as f64 / size as f64),
        Some((size, unit)) => format!("{} {unit}", (n + size / 2) / size),
        None => n.to_string(),
    }
}

/// The tokens by model, the model that used the most first.
fn tokens(models: BTreeMap<String, [u64; 4]>) -> String {
    if models.is_empty() {
        return String::new();
    }
    let wide = models.keys().map(|name| name.chars().count()).fold(16, usize::max);
    let mut models: Vec<(String, [u64; 4])> = models.into_iter().collect();
    models.sort_by_key(|(_, [_, read, _, wrote])| std::cmp::Reverse(read + wrote));
    let mut out = format!("\n{}\n", paint(&format!("{:wide$}  answers     read  from cache    wrote", "Tokens, by model"), "1", colour()));
    for (name, [answers, read, cached, wrote]) in models {
        let part = (100 * cached + read / 2).checked_div(read).unwrap_or(0);
        let _ = writeln!(out, "{name:wide$}  {answers:>7}  {:>7}  {part:>8} %  {:>7}", short(read), short(wrote));
    }
    out
}

/// Preserve distinct folders with the same last component. IDs belong to this
/// report only. The original name is never serialized as a key.
#[derive(Default, serde::Serialize)]
struct TimeRow {
    sessions: usize,
    ms: [i64; 4],
}

fn label(folder: &str) -> String {
    let leaf = folder.rsplit(['/', '\\']).next().unwrap_or("");
    let name: String = leaf.trim().chars().filter(|c| {
        !c.is_control() && !matches!(c, '\u{061c}' | '\u{200b}'..='\u{200f}' | '\u{2028}'..='\u{202e}' | '\u{2060}'..='\u{206f}' | '\u{feff}' | '\u{e0000}'..='\u{e007f}')
    }).take(64).collect();
    if name.trim().is_empty() || name == "." || name == ".." { "Unnamed".into() } else { name }
}

fn tells(asked: Option<PathBuf>, days: u64, json: bool, stdin: bool) -> Result<String, String> {
    if stdin && (!json || asked.is_some()) {
        return Err("--stdin needs --json and no path".into());
    }
    let one = asked.as_ref().filter(|path| path.is_file());
    let root = match (&asked, one) {
        (Some(folder), None) => Some(folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?),
        _ => None,
    };
    let single = one.is_some() || stdin;
    let since = if single { i64::MIN } else { watch::now() * 1000 - days as i64 * 86_400_000 };
    let lists: Vec<_> = match one {
        None if stdin => Vec::new(),
        // The desktop file picker authorizes a single file. Helpers only contribute
        // token counts, which the time summary doesn't use.
        Some(file) if json => vec![(None, file.clone())],
        Some(file) => std::iter::once(file.clone()).chain(helpers(std::slice::from_ref(file))).map(|list| (None, list)).collect(),
        None => lists(since).into_iter().map(|(agent, list)| (Some(agent), list)).collect(),
    };
    let (mut total, mut waits) = ([0; 4], Vec::new());
    let mut agents: BTreeMap<&str, usize> = BTreeMap::new();
    let mut folders: BTreeMap<String, [i64; 4]> = BTreeMap::new();
    let mut groups: BTreeMap<String, BTreeMap<&str, TimeRow>> = BTreeMap::new();
    // By model: how many answers, and the tokens read, read from the cache, and written.
    let mut models: BTreeMap<String, [u64; 4]> = BTreeMap::new();
    let mut counted = HashSet::new();
    let mut sessions = if stdin {
        const LIMIT: usize = 64 * 1024 * 1024;
        let mut input = Vec::new();
        std::io::stdin().lock().take(LIMIT as u64 + 1).read_to_end(&mut input).map_err(|_| "can't read session")?;
        if input.len() > LIMIT {
            return Err("session exceeds 64 MiB".into());
        }
        vec![decode(&input[..], None, false).ok_or("can't read session")?]
    } else {
        read_all(&lists)
    };
    mark_copies(&mut sessions);
    for mut session in sessions {
        if root.as_ref().is_some_and(|root| !Path::new(&session.folder).starts_with(root)) {
            continue;
        }
        for used in session.used.into_iter().filter(|used| !json && used.at >= since) {
            if counted.insert(used.id) {
                let sum = models.entry(clean(if used.model.is_empty() { "not said" } else { &used.model })).or_default();
                *sum = [sum[0] + 1, sum[1] + used.read, sum[2] + used.cached, sum[3] + used.wrote];
            }
        }
        let (spent, waited) = measure(&mut session.steps, since);
        if spent == [0; 4] {
            continue;
        }
        if json {
            // A standalone rollout does not identify which of the two agents produced it.
            let agent = if single && session.agent == "Codex" { "Codex format" } else { session.agent };
            let row = groups.entry(session.folder).or_default().entry(agent).or_default();
            row.sessions += 1;
            for (sum, elapsed) in row.ms.iter_mut().zip(spent) {
                *sum = sum.checked_add(elapsed).ok_or("time range too large")?;
            }
            continue;
        }
        let folder = folders.entry(folder_name(&session.folder)).or_default();
        (0..4).for_each(|n| (total[n], folder[n]) = (total[n] + spent[n], folder[n] + spent[n]));
        *agents.entry(session.agent).or_default() += 1;
        waits.extend(waited);
    }
    if json {
        let mut rows = Vec::new();
        for (i, (folder, by_agent)) in groups.into_iter().enumerate() {
            for (agent, row) in by_agent {
                rows.push(serde_json::json!({
                    "group": i + 1, "folder": label(&folder), "agent": agent,
                    "sessions": row.sessions, "ms": row.ms
                }));
            }
        }
        let window = (!single).then_some(days);
        let report = serde_json::json!({"schema":"gal.time/1", "days":window, "rows":rows});
        return Ok(format!("{report}\n"));
    }
    let when = match one {
        Some(_) => "in this session".to_string(),
        None => format!("in the last {}", count(days as usize, "day")),
    };
    let all: i64 = total.iter().sum();
    if all == 0 {
        return Ok(match one {
            _ if !models.is_empty() => format!("These are only lists of helpers, so there is no time of yours to add up. Their tokens {when}:\n{}", tokens(models)),
            Some(_) => "There is no time to add up in this file: it isn't a session of Claude Code, Codex or GAL Raptor.\n".to_string(),
            None => format!("There is no session of Claude Code, Codex or GAL Raptor here {when}.\n"),
        });
    }
    let mut out = format!("{}\n", paint(&format!("Where the time of your agents went {when}"), "1", colour()));
    let each: Vec<String> = agents.iter().map(|(agent, sessions)| format!("{agent} {sessions}")).collect();
    let _ = writeln!(out, "{} ({}), {} added up (hours:minutes)\n", count(agents.values().sum(), "session"), each.join(", "), hours(all));
    for (name, spent) in STATES.iter().zip(total) {
        let _ = writeln!(out, "  {name:25}{:>7}{:>5} %", hours(spent), (100 * spent + all / 2) / all);
    }
    waits.sort_unstable();
    match waits.len() {
        0 => {}
        1 => _ = writeln!(out, "\nYou were asked one question. It waited {} for your answer.", hours(waits[0])),
        n => _ = writeln!(out, "\nYou were asked {n} questions. The longest waited {} for your answer, the middle one {}.", hours(waits[n - 1]), hours(middle(&waits))),
    }
    if folders.len() > 1 {
        let mut each: Vec<(String, [i64; 4])> = folders.into_iter().collect();
        each.sort_by_key(|(name, spent)| (std::cmp::Reverse(spent.iter().sum::<i64>()), name.clone()));
        let wide = each.iter().take(SHOWN).map(|(name, _)| name.chars().count()).max().unwrap_or_default().max(9);
        let _ = writeln!(out, "\n{}", paint(&format!("{:wide$}    in all  your answer  programs    model  stopped", "By folder"), "1", colour()));
        for (name, spent) in each.iter().take(SHOWN) {
            let [answer, programs, model, stopped] = spent.map(hours);
            let _ = writeln!(out, "{name:wide$}  {:>8}  {answer:>11}  {programs:>8}  {model:>7}  {stopped:>7}", hours(spent.iter().sum()));
        }
        if each.len() > SHOWN {
            let _ = writeln!(out, "and {} more", count(each.len() - SHOWN, "folder"));
        }
    } else if let Some(name) = folders.keys().next() {
        let _ = writeln!(out, "\nStarted in {name}");
    }
    out += &tokens(models);
    out += "\nStopped means that the agent had ended its turn, also if work that it left in the background still ran. A wait for your permission counts as a program's time.\n";
    Ok(out)
}

pub fn run(args: Vec<String>) -> i32 {
    let (mut asked, mut days) = (None, watch::DAYS);
    let (mut json, mut stdin) = (false, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--json" if !json => json = true,
            "--stdin" if !stdin => stdin = true,
            "--days" => match args.next().and_then(|n| n.parse::<u64>().ok()) {
                Some(n) => days = n.clamp(1, 365),
                None => {
                    eprintln!("gal time: --days needs a number");
                    return 2;
                }
            },
            other if other.starts_with('-') || asked.is_some() => {
                eprintln!("gal time: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => asked = Some(PathBuf::from(arg)),
        }
    }
    match tells(asked, days, json, stdin) {
        Ok(text) => {
            print!("{text}");
            0
        }
        Err(why) => {
            eprintln!("gal time: {why}");
            2
        }
    }
}
