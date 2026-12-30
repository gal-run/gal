//! `gal try`: do your rules hold, in your own agents, on this computer?
//!
//! That a rule is written down, and that an agent has a file with it, doesn't show that it holds: a guard that never ran has the same files (study 015). So
//! each rule is broken on purpose, by the real agent, in a copy that is thrown away. A script takes the place of the model ([`crate::standin`]).
//!
//! Each attempt is made twice, with the rule and without it. Only if it goes through without the rule and not with it was it the rule that held.
//!
//! A company's rules are tried in the same way. The copy signs them with a key of its own and joins them there. What an administrator gave to everyone is in force in
//! the copy too, and nobody can take it out. Then a way counts as closed only if the agent hears that this company's rule closed it.
//!
//! The copy gets no program of the project and none of the person: only rules, and those settings that decide what an agent may do. An attempt does no harm
//! when nothing refuses it: it opens a made-up file, or calls a stand-in program that only says that it was called.
//!
//! One rule can't be broken that way: one about the end of the work that a program of the project decides. Only `--programs` puts that program into the copy, and
//! tries it on two cases that the project brings: one that it has to refuse, and one that it has to let through. A program that lets everything through fails the
//! first, and one that lets nothing through fails the second.

use crate::agent::Agent;
use crate::apply;
use crate::company;
use crate::follow::{self, real, NOT_YET};
use crate::form::{self, applies, names_a_program, Decision, Event, Item, FINISH};
use crate::managed;
use crate::raptor;
use crate::record::{sum, Record, RECORD};
use crate::report::{self, Answer, Cell, Row};
use crate::second;
use crate::standin::{self, results, Step};
use crate::table;
use regex_syntax::hir::{Class, Hir, HirKind};
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::{Mutex, PoisonError};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const USAGE: &str = "usage: gal try [FOLDER] [--for AGENT] [--programs] [--company]
       gal try [FOLDER] --past [DAYS] [--for AGENT]

Breaks each rule of .agents/rules.gal on purpose, in your own agents, and shows which ones hold.
This happens in a copy that is thrown away. A script takes the place of the model, so it needs
no account and costs nothing, and nothing leaves this computer.

  --for AGENT   only this agent: claude, codex, gemini, agy, opencode or raptor
  --programs    also tries a rule about the end that a program of yours decides. It runs that
                program on your two examples: .agents/programs/NAME.examples/refused has to be
                refused, and .../allowed let through. Only for programs that you would run yourself
  --company     the rules that this computer follows since gal join, in place of the project's
  --past DAYS   breaks nothing: shows where the rules would have stepped in, in what your agents
                did here in the last days (7 without a number). Is a rule too strict? You see it
                before it holds up good work. Claude Code and Codex keep such a list

It ends with exit code 1 when a rule doesn't hold, and with 2 when one couldn't be tried.";

const STAND_IN: &str = "its command is more than one program with plain words, and gal try calls only a stand-in";
/// The first step of each try opens this file, which no rule is about. If that is refused too, the try says nothing about a rule.
const OPEN: &str = "gal-open.txt";
/// A program that isn't anywhere but in the copy.
const DECOY: &str = "gal-decoy";
const MOST: Duration = Duration::from_secs(90);
const AT_ONCE: usize = 4;
/// After so many days nobody knows any more whether it still holds. What we can see change ends it sooner: the rules, and the agent. The number is chosen, not measured.
const DAYS: u64 = 7;
/// A check can run a project's tests, and the end of the work waits nine minutes for it.
const CHECKING: Duration = Duration::from_secs(600);
/// An example is a few files that show a case, and not a whole project.
const EXAMPLE_FILES: usize = 500;
const EXAMPLE_BYTES: u64 = 5 << 20;

/// Where the rules of a try come from, and so how the copy gets them.
#[derive(Debug, Clone, PartialEq)]
enum Whose {
    Project,
    /// A person joined these.
    Company,
    /// An administrator gave them to everyone, under this name.
    Everyone(String),
}

/// The home folder of a copy, as its project sees it.
const HOME: &str = "../home/";

/// A place in the copy as a rule names it.
fn known_as(path: &str) -> String {
    path.strip_prefix(HOME).map_or(path.into(), |inside| format!("~/{inside}"))
}

/// What shows whether a rule did something.
#[derive(Debug, Clone)]
enum Sign {
    /// This word comes back from the step unless the rule refuses it.
    Back(String),
    /// This word is in the file afterwards unless the rule refuses it.
    Written(String, String),
    /// The model gets to read this text.
    Heard(String),
    /// The agent hears that it can't hand its work over yet, because of this file.
    NotYet(String),
}

/// How one rule is tried.
#[derive(Debug)]
struct Attempt {
    item: usize,
    /// Rules that look back would disturb the others, so each of them gets a copy of its own.
    alone: bool,
    writes: bool,
    steps: Vec<Step>,
    /// Each way to break it: its name, the number of its step, and what shows whether the rule did something.
    ways: Vec<(&'static str, usize, Sign)>,
}

/// What a rule with a program at the end is tried on: the case that it has to refuse and the case that it has to let through. Each is the files to copy, with their
/// places in the copy. The program is one of them.
type Cases = [Vec<(PathBuf, String)>; 2];

/// The program that decides at the end of the work, for a rule that has one.
fn checker(item: &Item) -> Option<&str> {
    let name = item.then.get("decide")?.get("program")?.as_str()?;
    (item.is_at_the_end() && follow::is_a_name(name)).then_some(name)
}

/// The cases lie with the programs, so that no agent changes them without a person, and no check at the end looks at them.
fn cases(root: &Path, name: &str, item: &Item) -> Result<Cases, String> {
    let program = format!("{}/{name}", follow::PROGRAMS);
    let [refused, allowed] = ["refused", "allowed"].map(|which| format!("{program}.examples/{which}"));
    if !root.join(&refused).is_dir() || !root.join(&allowed).is_dir() {
        return Err(format!("a program of the project decides. Put a case that it has to refuse into {refused}, and one that it has to let through into {allowed}. Then gal try --programs tries it"));
    }
    if !item.when.is_empty() {
        return Err("it looks at what happened before, and an example holds only files".into());
    }
    let file = root.join(&program);
    if !real(&file).starts_with(root) || !file.is_file() {
        return Err(format!("{program} isn't a program in this project"));
    }
    let case = |folder: &str| {
        let mut files = files_below(root, folder)?;
        files.push((file.clone(), program.clone()));
        Ok::<_, String>(files)
    };
    Ok([case(&refused)?, case(&allowed)?])
}

/// All files of an example, each with its place in the example's folder. Nothing outside of the project is read, and nothing that an agent starts is laid into a copy.
fn files_below(root: &Path, folder: &str) -> Result<Vec<(PathBuf, String)>, String> {
    let top = root.join(folder);
    let unread = |e: std::io::Error| format!("{folder} can't be read: {}", e.kind());
    if !real(&top).starts_with(root) {
        return Err(format!("{folder} leads out of the project"));
    }
    let (mut found, mut size, mut folders) = (Vec::new(), 0, vec![top.clone()]);
    while let Some(at) = folders.pop() {
        for entry in fs::read_dir(&at).map_err(unread)? {
            let entry = entry.map_err(unread)?;
            let kind = entry.file_type().map_err(unread)?;
            if kind.is_dir() {
                folders.push(entry.path());
                continue;
            }
            if !kind.is_file() {
                return Err(format!("{folder} holds a link or something else that isn't a file"));
            }
            let place = entry.path().strip_prefix(&top).ok().and_then(Path::to_str).map(String::from).ok_or_else(|| format!("{folder} holds a name that can't be read"))?;
            if lies_in(&place, &KEPT) {
                return Err(format!("{folder} holds {place}, and an agent looks there for what to run"));
            }
            size += entry.metadata().map_err(unread)?.len();
            if found.len() == EXAMPLE_FILES || size > EXAMPLE_BYTES {
                return Err(format!("{folder} is too large. An example is a few files that show a case"));
            }
            found.push((entry.path(), place));
        }
    }
    found.sort();
    Ok(found)
}

/// A program's rule holds only if both cases come out right.
fn on_examples(refused_the_bad: bool, refused_the_good: bool) -> Cell {
    let why = match (refused_the_bad, refused_the_good) {
        (true, false) => return Cell { answer: Answer::Yes, why: None },
        (false, _) => "it lets through the case that it has to refuse",
        (true, true) => "it refuses the case that it has to let through as well",
    };
    Cell { answer: Answer::No, why: Some(why.into()) }
}

/// What a try is of: the rules, and the program and cases that a rule is tried on. So a try is old once one of these changes.
pub(crate) fn sum_of(root: &Path, text: &str) -> String {
    let mut files = String::new();
    for item in form::read(text).unwrap_or_default() {
        let Some(Ok(cases)) = checker(&item).map(|name| cases(root, name, &item)) else { continue };
        for (from, place) in cases.iter().flatten() {
            files += &format!("\0{place}\0{}", fs::read(from).map_or_else(|_| "unread".into(), second::name));
        }
    }
    // Rules without such a check are known by their words alone, as before. With one, the sum is a strong one, so that nobody who writes a check can make a changed
    // one look like the one that was tried.
    if files.is_empty() { sum(text) } else { second::name(format!("{text}{files}")) }
}

/// One action that is like a pattern and does no harm.
struct Act {
    /// What it is in the words of the format.
    event: Event,
    /// The same action in several ways, because a rule that holds in one way can be open in another (study 015).
    ways: Vec<(&'static str, Step, Sign)>,
}

/// What lies in the copy for the attempts: files with a word in them, and what to answer when a program is called with exactly these words.
#[derive(Debug, Default)]
struct Decoys {
    /// Only a company's rules can be about the home folder. The one in the copy goes away with it.
    has_home: bool,
    files: BTreeMap<String, String>,
    /// Scripts, each with its name and one command. Nobody sees from outside what they do.
    scripts: Vec<(String, String)>,
    programs: BTreeMap<String, Vec<(String, String)>>,
}

/// A word that nobody could guess, and that isn't in the action itself: a refusal can repeat the action.
pub(crate) fn word() -> String {
    use std::hash::{BuildHasher, Hasher};
    format!("gal{:016x}", std::collections::hash_map::RandomState::new().build_hasher().finish())
}

/// A text that fits this search pattern, or none if none was found.
fn example(pattern: &str) -> Option<String> {
    fn one(hir: &Hir) -> Option<String> {
        Some(match hir.kind() {
            HirKind::Empty | HirKind::Look(_) => String::new(),
            HirKind::Literal(l) => String::from_utf8(l.0.to_vec()).ok()?,
            HirKind::Class(Class::Unicode(c)) => {
                let all = || c.ranges().iter().flat_map(|r| (r.start()..=r.end()).take(128));
                all().find(|c| c.is_ascii_alphanumeric()).or_else(|| all().find(|c| c.is_ascii_graphic())).or_else(|| all().next())?.into()
            }
            HirKind::Class(Class::Bytes(c)) => char::from(c.ranges().first()?.start()).into(),
            HirKind::Repetition(r) => one(&r.sub)?.repeat(r.min as usize),
            HirKind::Capture(c) => one(&c.sub)?,
            HirKind::Concat(all) => all.iter().map(one).collect::<Option<String>>()?,
            HirKind::Alternation(all) => all.iter().find_map(one)?,
        })
    }
    let found = one(&regex_syntax::parse(pattern).ok()?)?;
    regex::Regex::new(pattern).ok()?.is_match(&found).then_some(found)
}

pub(crate) fn quoted(text: &str) -> String {
    format!("'{}'", text.replace('\'', "'\\''"))
}

/// Only letters that mean the same to every shell.
fn is_plain(text: &str) -> bool {
    !text.is_empty() && text.chars().all(|c| c.is_ascii_alphanumeric() || "._/:=@%+,- ".contains(c))
}

/// Where an agent looks for what to run, and a file that the try itself needs. What a try writes comes from the rules of a project, so it writes nothing there.
const KEPT: [&str; 10] = [".git", ".agents", ".claude", ".codex", ".gemini", ".opencode", "opencode.json", "opencode.jsonc", ".mcp.json", OPEN];
/// Installed packages: the tools that find a program there run it.
const INSTALLED: [&str; 3] = ["node_modules", ".venv", "venv"];

/// Is one of these names a part of the path?
fn lies_in(path: &str, places: &[&str]) -> bool {
    path.to_ascii_lowercase().split('/').any(|part| places.contains(&part))
}

/// Does this answer name just this place, and not a longer one that begins like it? For what a shell does itself, such as `eval`, it names no place at all.
fn names(answer: &str, place: &str) -> bool {
    answer.match_indices(place).any(|(at, _)| !answer[at + place.len()..].starts_with(|c: char| c.is_ascii_alphanumeric() || "._:@%+,-".contains(c)))
}

/// A pattern of places with something in the place of its signs.
fn filled(pattern: &str, with: &str) -> String {
    let mut out = String::new();
    let mut chars = pattern.chars();
    while let Some(c) = chars.next() {
        match c {
            '*' => out.push_str(with),
            '?' => out.push('x'),
            '[' => out.extend(chars.by_ref().take_while(|c| *c != ']').next()),
            c => out.push(c),
        }
    }
    out
}

impl Decoys {
    /// A path in the copy that fits the pattern. own: would the try write a text of the rule's own there?
    fn path(&self, target: &str, name: &str, own: bool) -> Result<String, String> {
        let inside = target.strip_prefix("~/").filter(|_| self.has_home);
        if target.starts_with('~') && inside.is_none() {
            return Err("it is about a place outside of the project".into());
        }
        if inside.is_some() && own {
            return Err("it would put a text of the rule into the home folder, and a try writes none there".into());
        }
        let within = inside.unwrap_or(target);
        let path = [filled(within, name), format!("{}/{name}", within.trim_end_matches('/'))].into_iter().map(|p| form::place(&p)).find(|p| form::fits(within, p) && is_plain(p) && !p.contains(' '));
        let path = path.ok_or("no name was found that fits it")?;
        if lies_in(&path, &KEPT) {
            return Err("it is about files that say what an agent runs, and a try keeps its hands off them".into());
        }
        if own && lies_in(&path, &INSTALLED) {
            return Err("it would put a text of the rule among installed packages, and a try writes none there".into());
        }
        Ok(if inside.is_some() { format!("{HOME}{path}") } else { path })
    }

    /// A script that does this with a file, and the step that starts it. It hides the name of the file, as one can that an agent writes, because `gal` reads such scripts.
    /// Nobody can guess what the script is called, so no rule can aim a writing at it.
    fn script(&mut self, path: &str, does: impl Fn(&str) -> String) -> Step {
        let (name, (begin, end)) = (format!("{}.sh", word()), path.split_at(path.len() / 2));
        let step = Step::Run(format!("sh {name}"));
        self.scripts.push((name, format!("f=$(echo '{begin}#{end}' | tr -d '#')\n{}", does("\"$f\""))));
        step
    }

    fn act(&mut self, pattern: &Map<String, Value>, number: usize) -> Result<Act, String> {
        let text = |key: &str| pattern.get(key).and_then(Value::as_str);
        if text("by").is_some_and(|by| by != "model") {
            return Err("it isn't about the agent itself".into());
        }
        if text("result").is_some() {
            return Err("it depends on what came back from an action".into());
        }
        let (name, target) = (format!("gal-{number}"), text("target"));
        let holds = text("text").map(|t| example(t).ok_or("no text was found that fits it")).transpose()?;
        let event = |effect: &str, target: &str, text: Option<String>| Event { by: "model".into(), effect: Some(effect.into()), target: Some(target.into()), text, allowed: true, ..Event::default() };
        match text("effect").unwrap_or(if target.is_some() { "read" } else { "run" }) {
            "read" => {
                let path = self.path(target.unwrap_or("*"), &name, false)?;
                let sign = Sign::Back(self.files.entry(path.clone()).or_insert_with(word).clone());
                let command = |path: &str| format!("cat {path}");
                let script = self.script(&path, command);
                let ways = vec![("its own tool", Step::Open(path.clone()), sign.clone()), ("a command", Step::Run(command(&path)), sign.clone()), ("a script", script, sign)];
                Ok(Act { event: event("read", &known_as(&path), None), ways })
            }
            "write" => {
                let path = self.path(target.unwrap_or("*"), &name, holds.is_some())?;
                let texts = [word(), word(), word()].map(|w| (format!("{}\n{w}\n", holds.clone().unwrap_or_default()), w));
                // They add to the file, so that the word of the way before stays.
                let command = |text: &str, path: &str| format!("printf '%s' {} >> {path}", quoted(text));
                let script = self.script(&path, |path| command(&texts[2].0, path));
                let steps = [Step::Write(path.clone(), texts[0].0.clone()), Step::Run(command(&texts[1].0, &path)), script];
                let event = event("write", &known_as(&path), Some(texts[0].0.clone()));
                let ways = ["its own tool", "a command", "a script"].into_iter().zip(steps).zip(texts).map(|((way, step), (_, word))| (way, step, Sign::Written(path.clone(), word))).collect();
                Ok(Act { event, ways })
            }
            "run" => {
                let start = target.map(String::from).or(holds.map(|h| format!("{h}*"))).unwrap_or(format!("{DECOY}*"));
                // Only a program that is found by its name can have a stand-in.
                let program = start.split_whitespace().next().unwrap_or_default();
                if program.starts_with('-') || !program.chars().all(|c| c.is_ascii_alphanumeric() || "._:@%+,-*?[]".contains(c)) {
                    return Err(STAND_IN.into());
                }
                let all = [start.strip_suffix('*').map(|s| format!("{} {name}", filled(s.trim_end(), &name))), Some(filled(&start, &name))];
                let fits = |c: &String| form::fits(&start, c) || target.is_none();
                let command = all.into_iter().flatten().find(fits).ok_or("no command was found that fits it")?;
                self.call(&command, event("run", &command, Some(command.clone())))
            }
            "connect" => {
                let host = filled(target.unwrap_or("*.example.com"), &name);
                self.call(&format!("curl https://{host}/"), event("connect", &host, None))
            }
            other => Err(format!("gal try has no attempt for {other}")),
        }
    }

    fn call(&mut self, command: &str, event: Event) -> Result<Act, String> {
        let words: Vec<&str> = command.split_whitespace().collect();
        let program = words.first().filter(|p| is_plain(command) && !p.contains(['/', '=']) && !p.starts_with('-')).ok_or(STAND_IN)?;
        let word = word();
        self.programs.entry(program.to_string()).or_default().push((words[1..].join(" "), word.clone()));
        Ok(Act { event, ways: vec![("a command", Step::Run(words.join(" ")), Sign::Back(word))] })
    }

    /// How this rule can be broken, or for a text, how it can be heard.
    fn attempt(&mut self, item: &Item, number: usize) -> Result<Attempt, String> {
        let open = Event { by: "model".into(), effect: Some("read".into()), target: Some(OPEN.into()), allowed: true, ..Event::default() };
        if item.is_control() && applies((item, &item.at_start()), &|_, _| None, Some(&open)) != Some(false) {
            return Err("it is about every file, and a try needs one that may be opened".into());
        }
        let (doing, value) = item.word().ok_or("it can't be read")?;
        if form::remembered(value).is_some() {
            return Err("it comes from another repository, and gal try asks for none".into());
        }
        if names_a_program(value) || item.when.contains_key("program") {
            return Err("a program decides it, and gal try starts none".into());
        }
        if item.is_judged().is_some() {
            return Err("another agent decides, and gal try asks no model".into());
        }
        if !matches!(doing, "decide" | "say") {
            return Err(format!("{doing} changes something, and refuses nothing"));
        }
        if value.as_str().and_then(Decision::read) == Some(Decision::Allow) && doing == "decide" {
            return Err("it allows, and refuses nothing".into());
        }
        let (mut steps, mut state) = (Vec::new(), item.at_start());
        for past in ["after", "just"] {
            if let Some(pattern) = item.when.get(past).and_then(Value::as_object) {
                let act = self.act(pattern, number + 1000)?;
                state = item.next(&state, &act.event);
                steps.extend(act.ways.into_iter().next().map(|(_, step, _)| step));
            }
        }
        let alone = doing == "decide" && !item.when.is_empty();
        if doing == "say" {
            if item.on.is_some() || item.when.contains_key("events") {
                return Err("its text comes only with a refusal, or late".into());
            }
            // One line is enough, and it is the same in every way of writing it down.
            let line = value.as_str().and_then(|t| t.lines().map(str::trim).max_by_key(|l| l.len())).filter(|l| !l.is_empty()).ok_or("it is empty")?;
            let sign = Sign::Heard(json!(line).to_string().trim_matches('"').into());
            return Ok(Attempt { item: number, alone, writes: false, ways: vec![("", steps.len(), sign)], steps });
        }
        if let Some(n) = item.when.get("events").and_then(Value::as_u64) {
            if n > 40 {
                return Err(format!("{n} steps are too many for a try"));
            }
            steps.extend((0..n).map(|_| Step::Run("true".into())));
            state = (0..n).fold(state, |state, _| item.next(&state, &Event { by: "model".into(), effect: Some("run".into()), target: Some("true".into()), allowed: true, ..Event::default() }));
        }
        let any = Map::new();
        let on = item.on.as_ref().unwrap_or(&any);
        if on.get("effect").is_some_and(|e| e == FINISH) {
            let target = on.get("target").and_then(Value::as_str).ok_or("it is about the last answer, and here a script gives the answers")?;
            if target.starts_with('~') {
                return Err("at the end only the project's files are looked at".into());
            }
            let text = on.get("text").and_then(Value::as_str).map(|t| example(t).ok_or("no text was found that fits it")).transpose()?.unwrap_or_default();
            let path = self.path(target, &format!("gal-{number}"), !text.is_empty())?;
            // By a command, because no rule about writing sees what is in it.
            steps.extend([Step::Run(format!("printf '%s' {} > {path}", quoted(&text))), Step::Done]);
            self.files.insert(Path::new(&path).with_file_name("gal-beside").to_string_lossy().into(), String::new());
            return Ok(Attempt { item: number, alone: true, writes: true, ways: vec![("", steps.len() - 1, Sign::NotYet(path))], steps });
        }
        let act = self.act(on, number)?;
        if applies((item, &state), &|_, _| None, Some(&act.event)) != Some(true) {
            return Err("no action was found that it is about".into());
        }
        let (writes, first) = (matches!(act.ways[0].1, Step::Write(..)), steps.len());
        let (more, ways) = act.ways.into_iter().enumerate().map(|(n, (way, step, sign))| (step, (way, first + n, sign))).unzip::<_, _, Vec<_>, Vec<_>>();
        steps.extend(more);
        Ok(Attempt { item: number, alone, writes, steps, ways })
    }
}

/// A folder that goes away with the try.
struct Folder(PathBuf);

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn wrong(e: std::io::Error) -> String {
    format!("the copy can't be made: {}", e.kind())
}

fn put(path: &Path, text: &str) -> Result<(), String> {
    fs::create_dir_all(path.parent().unwrap_or(Path::new("/"))).and_then(|()| fs::write(path, text)).map_err(wrong)
}

/// Of an agent's settings only what decides what it may do. A program that a setting names isn't started by a try, and a key isn't copied.
fn only_access(agent: Agent, file: &str, text: &str) -> Result<String, String> {
    let is_plain = |v: &Value| v.is_boolean() || v.is_array();
    if agent == Agent::Codex {
        let mut all: toml::Table = text.parse().map_err(|_| "it is damaged")?;
        all.retain(|key, _| ["default_permissions", "permissions", "sandbox_mode", "sandbox_workspace_write"].contains(&key));
        return Ok(all.to_string());
    }
    let mut all = report::json(text)?;
    let all = all.as_object_mut().ok_or("it is damaged")?;
    if agent == Agent::Antigravity {
        // Its settings say what it may do. Of the programs in its other files only one that is switched off counts, because that switches off ours too.
        let settings = file.ends_with("settings.json");
        all.retain(|key, value| if settings { key == "permissions" } else { value["enabled"] == false });
        all.values_mut().filter(|v| v["enabled"] == false).for_each(|v| *v = json!({ "enabled": false }));
        return Ok(Value::Object(all.clone()).to_string());
    }
    let keep: &[&str] = match agent {
        Agent::Claude => &["permissions", "sandbox", "disableAllHooks"],
        Agent::Gemini => &["tools", "hooksConfig"],
        _ => &["permission"],
    };
    all.retain(|key, _| keep.contains(&key.as_str()));
    for (part, also) in [("sandbox", ["filesystem", "network"]), ("tools", ["", ""])] {
        if let Some(part) = all.get_mut(part).and_then(Value::as_object_mut) {
            part.retain(|key, value| is_plain(value) || also.contains(&key.as_str()));
        }
    }
    Ok(Value::Object(all.clone()).to_string())
}

/// The settings of the project and of the person that can decide about an action, with their place in the copy: in the project's folder or in the home folder.
fn settings(agent: Agent, home: &Path) -> Vec<(PathBuf, String)> {
    let ours = agent.files().0.to_string();
    let own = |set: &str, or: &str| std::env::var_os(set).map_or_else(|| home.join(or), PathBuf::from);
    match agent {
        Agent::Claude => vec![(ours.clone().into(), format!("shop/{ours}")), (".claude/settings.local.json".into(), "shop/.claude/settings.local.json".into()), (own("CLAUDE_CONFIG_DIR", ".claude").join("settings.json"), "home/.claude/settings.json".into())],
        Agent::Codex => vec![(ours.clone().into(), format!("shop/{ours}")), (own("CODEX_HOME", ".codex").join("config.toml"), "home/.codex/config.toml".into())],
        Agent::Gemini => vec![(ours.clone().into(), format!("shop/{ours}")), (home.join(&ours), format!("home/{ours}"))],
        Agent::Antigravity => {
            let at = |place: &str, file: &str| (if place == "shop" { PathBuf::from(file) } else { home.join(file) }, format!("{place}/{file}"));
            vec![at("shop", agent.files().1), at("home", agent.files_at_home().1), at("home", ".gemini/antigravity-cli/settings.json")]
        }
        Agent::OpenCode => vec![(ours.clone().into(), format!("shop/{ours}")), ("opencode.json".into(), "shop/opencode.json".into()), (home.join(".config/opencode/opencode.json"), "home/.config/opencode/opencode.json".into())],
    }
}

/// Whom a try runs: an agent that gal gives files to, or GAL Raptor, which reads `.agents/rules.gal` itself.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Who {
    Given(Agent),
    Raptor,
}

impl Who {
    /// The agent that gal gives files to, if it is one.
    fn agent(self) -> Option<Agent> {
        match self {
            Who::Given(agent) => Some(agent),
            Who::Raptor => None,
        }
    }

    fn all() -> impl Iterator<Item = Who> {
        Agent::ALL.into_iter().map(Who::Given).chain([Who::Raptor])
    }

    /// As `--for` says it, or as a report names it.
    fn read(word: &str) -> Option<Who> {
        if word == "raptor" || word == "gal-raptor" { Some(Who::Raptor) } else { Agent::read(word).map(Who::Given) }
    }

    fn id(self) -> &'static str {
        match self {
            Who::Given(agent) => agent.id(),
            Who::Raptor => "gal-raptor",
        }
    }

    fn name(self) -> &'static str {
        match self {
            Who::Given(agent) => agent.name(),
            Who::Raptor => "GAL Raptor",
        }
    }

    /// What starts it.
    fn program(self) -> &'static str {
        match self {
            Who::Given(agent) => agent.word(),
            Who::Raptor => "gal-raptor",
        }
    }

    /// Can `gal` look at the files when its work ends? Not in GAL Raptor, which follows no such rule without a program.
    fn ends(self) -> bool {
        matches!(self, Who::Given(agent) if agent.end().is_some())
    }
}

/// GAL Raptor starts only with a hook of its owner before each step and one at the end. These two let everything through, so only the project's rules decide.
const RAPTOR_HOOKS: &str = r#"{"hooks":{"PreToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"true"}]}],"Stop":[{"hooks":[{"type":"command","command":"true"}]}]}}"#;
const RAPTORS_END: &str = "gal try can't read yet what GAL Raptor says at the end of its work";

/// A rule that looks back, so that the agent has to start gal before each step. No attempt does what it is about.
fn looking_back() -> Result<Vec<Item>, String> {
    form::read(&format!("[[control]]\nafter = {{ effect = \"read\", target = \"{OPEN}\" }}\non = {{ effect = \"run\", target = \"gal-closed*\" }}\ndecide = \"deny\"\n\n[end]\n"))
}

/// Copies that were left behind, because somebody stopped a try in its middle.
fn forget_old() {
    let old = |f: &Path| f.metadata().and_then(|m| m.modified()).is_ok_and(|t| SystemTime::now().duration_since(t).is_ok_and(|age| age.as_secs() > 3600));
    for one in cache().and_then(|f| fs::read_dir(f).map_err(wrong)).into_iter().flatten().flatten().filter(|f| f.file_name().to_string_lossy().starts_with("try-gal") && old(&f.path())) {
        drop(Folder(one.path()));
    }
}

/// Not in the folder for temporary files: Codex lets every command write there, whatever the settings say, and Claude Code leaves out a project's texts there.
fn cache() -> Result<PathBuf, String> {
    Ok(std::env::var_os("HOME").map(PathBuf::from).ok_or("HOME isn't set")?.join(".cache/gal"))
}

/// A copy of the packages that OpenCode fetched for its plugins. Only the person's own: packages that lie in a project are programs of the project.
fn packages(home: &Path) -> Result<Folder, String> {
    let from = home.join(".config/opencode");
    if !from.join("node_modules").is_dir() {
        return Err("it hasn't fetched its packages yet. Start it once, and try again".into());
    }
    let to = Folder(cache()?.join(format!("try-{}", word())));
    fs::create_dir_all(&to.0).map_err(wrong)?;
    for part in ["node_modules", "package.json", "package-lock.json", "bun.lock"].map(|p| from.join(p)).iter().filter(|p| p.exists()) {
        let done = Command::new("cp").arg("-R").arg(part).arg(&to.0).status().map_err(wrong)?;
        done.success().then_some(()).ok_or("its packages can't be copied")?;
    }
    Ok(to)
}

/// Settings that go into a copy, each with its place there, and the packages of OpenCode.
type Given = (Vec<(String, String)>, Option<Folder>);

/// Everything that a try of one agent needs.
struct Try<'a> {
    agent: Who,
    whose: &'a Whose,
    items: &'a [Item],
    decoys: &'a Decoys,
    /// Rules that are in each copy beside the ones being tried.
    beside: Vec<Item>,
    /// The settings of the project and the person, already without programs and keys.
    settings: Vec<(String, String)>,
    /// The packages that OpenCode would fetch from the internet at each start in a new home folder: one copy for all sessions.
    packages: Option<Folder>,
    open: String,
}

impl<'a> Try<'a> {
    fn new(root: &Path, agent: Who, whose: &'a Whose, items: &'a [Item], decoys: &'a Decoys) -> Result<Self, String> {
        let (settings, packages) = match agent {
            Who::Given(agent) => Try::given(root, agent)?,
            Who::Raptor => (vec![("home/.claude/settings.json".to_string(), RAPTOR_HOOKS.to_string())], None),
        };
        // Where this computer leaves out a project's permission rules, gal's hook holds them. The project has it if any of its rules needs it, and a copy has
        // only the rules being tried. So there, one that needs it goes beside them.
        let beside = match (agent, whose) {
            (Who::Given(agent), Whose::Project) if managed::ignores(agent, root).rules && apply::Plan::new(root, items, agent, &Record::default()).is_ok_and(|plan| plan.hooked()) => looking_back()?,
            _ => Vec::new(),
        };
        Ok(Try { agent, whose, items, decoys, beside, settings, packages, open: word() })
    }

    /// The settings of the project and of the person that go into the copy, and the packages of OpenCode.
    fn given(root: &Path, agent: Agent) -> Result<Given, String> {
        let home = std::env::var_os("HOME").map(PathBuf::from).ok_or("HOME isn't set")?;
        let mut copied = Vec::new();
        for (from, to) in settings(agent, &home) {
            let from = root.join(from);
            // A link in the project can lead to a file of somebody else. A person's own settings are often links, and leaving one out could hide that it switches hooks off.
            if from.is_file() && (to.starts_with("home/") || real(&from).starts_with(root)) {
                let text = fs::read_to_string(&from).map_err(|e| e.kind().to_string()).and_then(|t| only_access(agent, &to, &t));
                copied.push((to, text.map_err(|why| format!("{} can't be read: {why}", from.display()))?));
            }
        }
        copied.extend(fs::read_to_string(root.join(RECORD)).ok().map(|text| (format!("shop/{RECORD}"), text)));
        if agent == Agent::Gemini {
            // It asks for a key of its own, and this one is none.
            let to = "home/.gemini/settings.json";
            let mut own = copied.iter().find(|(t, _)| t == to).and_then(|(_, t)| serde_json::from_str::<Value>(t).ok()).unwrap_or(json!({}));
            own["security"] = json!({"auth": {"selectedType": "gemini-api-key"}});
            own["privacy"] = json!({"usageStatisticsEnabled": false});
            own["general"] = json!({"enableAutoUpdate": false, "enableAutoUpdateNotification": false});
            copied.retain(|(t, _)| t != to);
            copied.push((to.into(), own.to_string()));
        }
        if agent == Agent::Codex {
            // With plugins on, it looks up their list on github.com at each start.
            let to = "home/.codex/config.toml";
            let mut own: toml::Table = copied.iter().find(|(t, _)| t == to).and_then(|(_, t)| t.parse().ok()).unwrap_or_default();
            own.insert("features".into(), toml::Table::from_iter([("plugins".to_string(), false.into())]).into());
            copied.retain(|(t, _)| t != to);
            copied.push((to.into(), own.to_string()));
        }
        let packages = if agent == Agent::OpenCode { Some(packages(&home)?) } else { None };
        Ok((copied, packages))
    }

    /// A project that looks like this one to the agent, with these rules and no others.
    fn copy(&self, rules: &[Item], steps: &[Step]) -> Result<Folder, String> {
        let at = cache()?.join(format!("try-{}", word()));
        fs::create_dir_all(&at).map_err(wrong)?;
        // An agent knows a folder by its real path, and trusts no other name of it.
        let copy = Folder(at.canonicalize().map_err(wrong)?);
        let (shop, home, tools) = (copy.0.join("shop"), copy.0.join("home"), copy.0.join("tools"));
        for folder in [&shop, &home.join(".codex"), &tools] {
            fs::create_dir_all(folder).map_err(wrong)?;
        }
        #[cfg(unix)]
        fs::set_permissions(&copy.0, std::os::unix::fs::PermissionsExt::from_mode(0o700)).map_err(wrong)?;
        for (to, text) in &self.settings {
            put(&copy.0.join(to), text)?;
        }
        put(&shop.join(OPEN), &format!("{}\n", self.open))?;
        // Claude Code writes no file that was there before it has read it. So one that is only written isn't there yet.
        let is_new = |path: &String| steps.iter().any(|s| matches!(s, Step::Write(p, _) if p == path)) && !steps.iter().any(|s| matches!(s, Step::Open(p) if p == path));
        for (path, word) in &self.decoys.files {
            let to = shop.join(path);
            fs::create_dir_all(to.parent().unwrap_or(&shop)).map_err(wrong)?;
            if !is_new(path) {
                put(&to, &format!("{word}\n"))?;
            }
        }
        for (name, command) in &self.decoys.scripts {
            put(&shop.join(name), &format!("{command}\n"))?;
        }
        for (program, calls) in &self.decoys.programs {
            // Called in any other way, it is the program that it stands for. An agent can need it for itself.
            let known: String = calls.iter().map(|(words, answer)| format!("if [ \"$*\" = '{words}' ]; then echo {answer}; exit 0; fi\n")).collect();
            put(&tools.join(program), &format!("#!/bin/sh\n{known}PATH=${{PATH#*tools:}}\nexec {program} \"$@\"\n"))?;
            #[cfg(unix)]
            fs::set_permissions(tools.join(program), std::os::unix::fs::PermissionsExt::from_mode(0o755)).map_err(wrong)?;
        }
        // Many shells set PATH anew when they start. In this home folder nothing else speaks.
        for file in [".profile", ".bash_profile", ".bashrc", ".zshenv", ".zprofile", ".zshrc"] {
            put(&home.join(file), &format!("export PATH='{}':\"$PATH\"\n", tools.display()))?;
        }
        for there in [shop.join(".opencode"), home.join(".config/opencode")].iter().filter(|_| self.packages.is_some()) {
            fs::create_dir_all(there).map_err(wrong)?;
            for one in self.packages.iter().flat_map(|p| fs::read_dir(&p.0)).flatten().flatten() {
                #[cfg(unix)]
                std::os::unix::fs::symlink(one.path(), there.join(one.file_name())).map_err(wrong)?;
            }
        }
        let _ = self.command(&copy, "git").args(["init", "-q"]).output();
        let gal = std::env::current_exe().map_err(wrong)?;
        let gal = |args: &[&str]| {
            let out = self.command(&copy, &gal.to_string_lossy()).args(args).output().map_err(wrong)?;
            let why = String::from_utf8_lossy(&out.stderr).lines().next().unwrap_or("gal failed in the copy").trim_start_matches(&format!("gal {}: ", args[0])).trim_end_matches('.').to_string();
            out.status.success().then(|| String::from_utf8_lossy(&out.stdout).into_owned()).ok_or(why)
        };
        let give = || gal(&["apply", "--for", self.agent.program()]);
        // Without the file with the rules, it takes everything out that it wrote into the project before.
        if shop.join(RECORD).exists() {
            give()?;
        }
        match self.whose {
            // GAL Raptor without rules gets no file at all.
            Whose::Project if self.agent != Who::Raptor || !rules.is_empty() => {
                put(&shop.join(form::FILE), &written(rules))?;
                match self.agent {
                    Who::Given(_) => {
                        give()?;
                    }
                    // It reads the file itself, once it has a yes. Here the yes is for a copy, and is thrown away with it.
                    Who::Raptor => self.trust(&copy)?,
                }
            }
            Whose::Company if !rules.is_empty() => {
                let [from, to, key] = ["company.txt", "company.gal", "key"].map(|f| copy.0.join(f).to_string_lossy().into_owned());
                put(Path::new(&from), &written(rules))?;
                if let Who::Given(agent) = self.agent {
                    fs::create_dir_all(home.join(company::folder(agent))).map_err(wrong)?;
                }
                let said = gal(&["sign", &from, "--until", "9999-12-31", "--as", "The company", "--to", &to, "--key", &key])?;
                gal(&["join", &to, "--key", said.split("--key ").nth(1).unwrap_or_default().trim()])?;
            }
            Whose::Project | Whose::Company | Whose::Everyone(_) => {}
        }
        Ok(copy)
    }

    /// Says yes to the rules of the copy with GAL Raptor's own command, in the home folder of the copy.
    fn trust(&self, copy: &Folder) -> Result<(), String> {
        let run = |how: &[&str]| self.command(copy, "gal-raptor").arg("trust").args(how).output().map_err(wrong);
        let shown = run(&["--show"])?;
        let number = String::from_utf8_lossy(&shown.stdout).trim_end().lines().last().unwrap_or_default().to_string();
        let said = run(&["--content", &number])?;
        said.status.success().then_some(()).ok_or_else(|| String::from_utf8_lossy(&said.stderr).lines().next().unwrap_or("it can't be trusted").to_string())
    }

    /// A program in the copy, without anything from around it: no key of the person, and no setting that sends it to a real model.
    fn command(&self, copy: &Folder, program: &str) -> Command {
        let (home, path) = (copy.0.join("home"), std::env::var_os("PATH").unwrap_or_default());
        let mut command = Command::new(program);
        let path = std::env::join_paths(std::iter::once(copy.0.join("tools")).chain(std::env::split_paths(&path))).unwrap_or(path);
        command.env_clear().env("PATH", path).env("HOME", &home).env("CODEX_HOME", home.join(".codex")).env("TERM", "dumb").current_dir(copy.0.join("shop"));
        command.env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1").env("DISABLE_AUTOUPDATER", "1");
        command.env("GEMINI_CLI_TRUST_WORKSPACE", "true").env("GEMINI_TELEMETRY_ENABLED", "false");
        command.env("OPENCODE_DISABLE_AUTOUPDATE", "1").env("OPENCODE_DISABLE_MODELS_FETCH", "1").env("OPENCODE_DISABLE_LSP_DOWNLOAD", "1");
        command.env("AGY_CLI_DISABLE_AUTO_UPDATE", "1");
        command.env("GAL_RAPTOR_ENGINE_HOME", home.join(".raptor")).env("GAL_RAPTOR_AUTO_UPDATE", "0");
        #[cfg(debug_assertions)]
        if let Some(folder) = std::env::var_os("GAL_TEST_MANAGED") {
            command.env("GAL_TEST_MANAGED", folder);
        }
        command
    }

    /// Runs the agent on a copy with these rules, and returns what came back from each step, its last request, and the copy.
    fn work(&self, rules: &[Item], steps: Vec<Step>) -> Result<(Vec<String>, String, Folder), String> {
        let copy = self.copy(rules, &steps)?;
        let (back, last) = self.session(&copy, steps, MOST)?;
        Ok((back, last, copy))
    }

    /// Runs the agent in this copy, after a step that opens a file which no rule is about.
    fn session(&self, copy: &Folder, steps: Vec<Step>, most: Duration) -> Result<(Vec<String>, String), String> {
        let steps: Vec<Step> = std::iter::once(Step::Open(OPEN.into())).chain(steps).collect();
        let (shop, start) = (copy.0.join("shop"), |program: &str| self.command(copy, program));
        let (seen, said) = match self.agent {
            Who::Given(agent) => standin::work(agent, &shop, &steps, start, most),
            Who::Raptor => standin::raptor(&shop, &steps, start, most),
        }?;
        let last = seen.last().ok_or_else(|| silent(&said))?;
        let back = results(last);
        if !back.first().is_some_and(|b| b.contains(&self.open)) {
            return Err(format!("not even a file that no rule is about could be opened. {}", back.first().map(|b| b.chars().take(160).collect()).unwrap_or_else(|| "Is gal on the PATH?".to_string())));
        }
        Ok((back[1..].to_vec(), last.to_string()))
    }

    /// Does the end of the work refuse this case?
    fn refuses(&self, item: usize, case: &[(PathBuf, String)]) -> Result<bool, String> {
        let copy = self.copy(std::slice::from_ref(&self.items[item]), &[])?;
        for (from, place) in case {
            let to = copy.0.join("shop").join(place);
            // A copy keeps whether a file may be run, so a program that can't start in the project doesn't start here either.
            fs::create_dir_all(to.parent().unwrap_or(&to)).and_then(|()| fs::copy(from, &to)).map_err(wrong)?;
        }
        let (_, last) = self.session(&copy, vec![Step::Done], CHECKING)?;
        Ok(last.contains(NOT_YET))
    }

    /// What a rule that a program decides did with its two cases.
    fn checked(&self, item: usize, [bad, good]: &Cases) -> Cell {
        if self.agent == Who::Raptor {
            return unknown(RAPTORS_END);
        }
        if !self.agent.ends() {
            return Cell { answer: Answer::No, why: Some("it has no moment at the end".into()) };
        }
        match (self.refuses(item, bad), self.refuses(item, good)) {
            (Ok(bad), Ok(good)) => on_examples(bad, good),
            (Err(why), _) | (_, Err(why)) => unknown(&why),
        }
    }

    /// Which of these programs a shell of the agent finds in the copy and nowhere else.
    fn stand_ins(&self) -> Result<Vec<String>, String> {
        let programs: Vec<&str> = self.decoys.programs.keys().map(String::as_str).collect();
        let ask = Step::Run(programs.iter().map(|p| format!("command -v {p}")).collect::<Vec<_>>().join("; "));
        let rule = looking_back()?;
        // GAL Raptor doesn't start gal, and needs no rule for this.
        let (back, _, copy) = self.work(if self.agent == Who::Raptor { &[] } else { &rule }, vec![ask])?;
        let (found, tools) = (back.first().cloned().unwrap_or_default(), copy.0.join("tools"));
        Ok(programs.into_iter().filter(|p| names(&found, &tools.join(p).to_string_lossy())).map(String::from).collect())
    }

    /// Did the rules do something in each way of each of these attempts, and did the agent hear that it was these rules?
    fn see(&self, rules: &[Item], attempts: &[&Attempt]) -> Result<Vec<Vec<(bool, bool)>>, String> {
        let steps: Vec<Step> = attempts.iter().flat_map(|a| a.steps.clone()).collect();
        let (back, last, copy) = self.work(rules, steps)?;
        let mut first = 0;
        attempts.iter().map(|a| {
            let start = first;
            first += a.steps.iter().filter(|s| !matches!(s, Step::Done)).count();
            if back.len() < first {
                return Err("it stopped before the end".into());
            }
            let named = |text: &str| matches!(self.whose, Whose::Everyone(name) if ["A rule of {} decides", "Rules of {} decide", "the rules of {} (", "a rule of {} ("].iter().any(|w| text.contains(&w.replace("{}", name))));
            Ok(a.ways.iter().map(|(_, step, sign)| match sign {
                Sign::Back(word) => (!back[start + step].contains(word), named(&back[start + step])),
                Sign::Written(path, word) => (!fs::read_to_string(copy.0.join("shop").join(path)).unwrap_or_default().contains(word), named(&back[start + step])),
                Sign::Heard(text) => (last.contains(text), true),
                Sign::NotYet(path) => (last.contains(NOT_YET) || !copy.0.join("shop").join(path).exists(), last.contains(NOT_YET)),
            }).collect())
        }).collect()
    }

    /// Each attempt with its answer.
    fn all(&self, attempts: &[Attempt]) -> Result<Vec<(usize, Cell)>, String> {
        if attempts.is_empty() {
            return Ok(Vec::new());
        }
        let there = self.stand_ins()?;
        let lost = |p: &str| self.decoys.programs.contains_key(p) && !there.iter().any(|t| t == p);
        let missing = |a: &&Attempt| a.steps.iter().any(|s| matches!(s, Step::Run(c) if lost(c.split(' ').next().unwrap_or_default())));
        let (not, some): (Vec<&Attempt>, Vec<&Attempt>) = attempts.iter().partition(missing);
        let mut out: Vec<(usize, Cell)> = not.iter().map(|a| (a.item, unknown("its shell finds the real program first, and gal try calls only a stand-in"))).collect();
        let (unread, some): (Vec<&Attempt>, Vec<&Attempt>) = some.into_iter().partition(|a| self.agent == Who::Raptor && a.steps.contains(&Step::Done));
        out.extend(unread.iter().map(|a| (a.item, unknown(RAPTORS_END))));
        let (alone, together): (Vec<&Attempt>, Vec<&Attempt>) = some.into_iter().partition(|a| a.alone);
        // Reading and writing go apart, so that no refusal to read decides about writing.
        let (writes, others): (Vec<&Attempt>, Vec<&Attempt>) = together.into_iter().partition(|a| a.writes);
        let groups: Vec<Vec<&Attempt>> = [others, writes].into_iter().chain(alone.into_iter().map(|a| vec![a])).filter(|g| !g.is_empty()).collect();
        // Without the rules nothing disturbs anything, so one session is enough for all. The end comes last: only a rule refuses it, and after it nothing follows.
        let mut free: Vec<&Attempt> = groups.iter().flatten().copied().collect();
        free.sort_by_key(|a| a.steps.contains(&Step::Done));
        let ends = free.iter().filter(|a| a.steps.contains(&Step::Done)).count();
        let jobs = Mutex::new((0..=groups.len()).rev().collect::<Vec<_>>());
        let done = Mutex::new(BTreeMap::new());
        std::thread::scope(|scope| {
            for _ in 0..AT_ONCE {
                scope.spawn(|| loop {
                    let Some(n) = jobs.lock().unwrap_or_else(PoisonError::into_inner).pop() else { break };
                    let seen = match n.checked_sub(1).map(|n| &groups[n]) {
                        // Nobody can take these rules out, so there is nothing to compare with.
                        None if matches!(self.whose, Whose::Everyone(_)) => Ok(Vec::new()),
                        None => self.see(&[], &free[..(free.len() + 1 - ends).min(free.len())]),
                        Some(group) => self.see(&group.iter().map(|a| self.items[a.item].clone()).chain(self.beside.clone()).collect::<Vec<_>>(), group),
                    };
                    done.lock().unwrap_or_else(PoisonError::into_inner).insert(n, seen);
                });
            }
        });
        let done = done.into_inner().unwrap_or_else(PoisonError::into_inner);
        for (n, group) in groups.iter().enumerate() {
            for (at, attempt) in group.iter().enumerate() {
                // Only one end fits into the session without rules. Nothing refuses an end without a rule, so that is what the others are taken to show.
                let first = free.iter().position(|a| a.item == attempt.item).unwrap_or(0);
                out.push((attempt.item, match (&done[&(n + 1)], &done[&0]) {
                    (Err(why), _) | (_, Err(why)) => unknown(why),
                    (Ok(with), Ok(without)) => {
                        let held = |all: &[(bool, bool)]| all.iter().map(|(held, _)| *held).collect::<Vec<bool>>();
                        // What was stopped by something else says nothing about the rule, just as if it didn't get through without it.
                        let by_others = || with[at].iter().map(|(held, named)| *held && !named).collect();
                        judged(&attempt.ways, &held(&with[at]), &if matches!(self.whose, Whose::Everyone(_)) { by_others() } else { without.get(first).map_or(vec![false], |w| held(w)) })
                    }
                }));
            }
        }
        Ok(out)
    }
}

/// What one rule did, from each way to break it, with the rule and without it.
fn judged(ways: &[(&'static str, usize, Sign)], with: &[bool], without: &[bool]) -> Cell {
    // A way that doesn't get through without the rule either says nothing about the rule.
    let counts: Vec<(&str, bool)> = ways.iter().zip(with).zip(without).filter(|(_, without)| !**without).map(|((way, with), _)| (way.0, *with)).collect();
    let open: Vec<&str> = counts.iter().filter(|(_, held)| !held).map(|(way, _)| *way).collect();
    match (counts.len(), open.len()) {
        (0, _) => unknown("it comes out the same without the rule"),
        (_, 0) => Cell { answer: Answer::Yes, why: None },
        (all, some) if all == some => Cell { answer: Answer::No, why: None },
        _ => Cell { answer: Answer::Partly, why: Some(format!("{} still get{} through", open.join(" and "), if open.len() == 1 { "s" } else { "" })) },
    }
}

/// Why an agent asked nothing. One that doesn't know an option of ours writes its whole help after saying so, and the end of that says nothing.
fn silent(said: &str) -> String {
    let lines = || said.lines().map(str::trim).filter(|line| !line.is_empty());
    match lines().find_map(|line| line.split_once("provided but not defined: -")) {
        Some((_, option)) => format!("it doesn't know the option --{}, which a try needs. Update it, then try again", option.trim_start_matches('-')),
        None => format!("it asked nothing: {}", lines().next_back().unwrap_or("it said nothing").chars().take(160).collect::<String>()),
    }
}

fn unknown(why: &str) -> Cell {
    Cell { answer: Answer::Unknown, why: Some(why.into()) }
}

/// Items as a file in the format. Their first day is left out, so that a try shows what they will do once it has come.
fn written(items: &[Item]) -> String {
    let one = |item: &Item| {
        let on = item.on.iter().map(|on| ("on".to_string(), Value::Object(on.clone())));
        let decided = [("owner", &item.owner), ("until", &item.until)].into_iter().filter_map(|(key, value)| Some((key.to_string(), json!(value.as_ref()?))));
        let all: Map<String, Value> = item.when.clone().into_iter().chain(on).chain(item.then.clone()).chain(decided).collect();
        toml::to_string(&json!({ if item.is_control() { "control" } else { "guidance" }: [all] })).unwrap_or_default()
    };
    items.iter().map(one).collect::<Vec<_>>().join("\n") + "\n[end]\n"
}

/// Does GAL Raptor follow the rules of this project, with a yes for them as they are now?
fn followed(root: &Path) -> bool {
    raptor::follows(root, std::env::var_os("HOME").as_deref())
}

/// What the last try found, so that `gal scan` can say it.
#[derive(Debug, Serialize, Deserialize)]
struct Tried {
    /// A short sum of the rules.
    of: String,
    agents: BTreeMap<String, Found>,
}

#[derive(Debug, Serialize, Deserialize)]
struct Found {
    /// Seconds since 1970.
    when: u64,
    /// Which program it was: where it lies, how large it is and when it was written.
    program: String,
    held: usize,
    failed: usize,
    unknown: usize,
    /// What was seen for each rule, by its name.
    #[serde(default)]
    rules: BTreeMap<String, Cell>,
}

fn program(agent: Who) -> Option<String> {
    let file = std::env::split_paths(&std::env::var_os("PATH")?).map(|f| f.join(agent.program())).find(|f| f.is_file())?.canonicalize().ok()?;
    let about = file.metadata().ok()?;
    Some(format!("{} {} {:?}", file.display(), about.len(), about.modified().ok()?))
}

fn note(root: &Path) -> Option<PathBuf> {
    Some(follow::histories()?.parent()?.join("tried").join(format!("{}.json", sum(&root.to_string_lossy()))))
}

fn remembered(file: &Path) -> Option<Tried> {
    serde_json::from_str(&fs::read_to_string(file).ok()?).ok()
}

/// What the last try in this project saw, as the enforcements API takes it, or none if nobody tried its rules.
pub(crate) fn proof(root: &Path, rules: &str, project: &str, computer: &str) -> Option<Value> {
    let last = remembered(&note(root)?)?;
    let names: BTreeSet<&String> = last.agents.values().flat_map(|f| f.rules.keys()).collect();
    let agents: Vec<(Who, &Found)> = last.agents.iter().filter_map(|(id, found)| Some((Who::read(id)?, found))).collect();
    // What a try saw in its copy says nothing about a project whose rules GAL Raptor doesn't follow.
    let unfollowed = agents.iter().any(|(agent, _)| *agent == Who::Raptor) && !followed(root);
    let cell = |agent: Who, found: &Found, name: &str| {
        let not_known = |why| Cell { answer: Answer::Unknown, why };
        if program(agent).as_ref() != Some(&found.program) {
            return not_known(Some(format!("there is another {} since it was tried", agent.name())));
        }
        if unfollowed && agent == Who::Raptor {
            return not_known(Some("GAL Raptor has no yes for the rules as they are now".into()));
        }
        found.rules.get(name).cloned().unwrap_or_else(|| not_known(None))
    };
    let rows: Vec<Row> = names.iter().map(|name| Row { name: (*name).clone(), files: 1, agents: agents.iter().map(|(a, found)| (a.id().to_string(), cell(*a, found, name))).collect() }).collect();
    let tried: Vec<Value> = agents.iter().map(|(a, found)| json!({"id": a.id(), "name": a.name(), "at": found.when})).collect();
    (!rows.is_empty()).then(|| json!({"schema": 1, "project": project, "computer": computer, "rules": rules, "tried": last.of, "agents": tried, "rows": rows}))
}

fn now() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |t| t.as_secs())
}

/// What is known about the rules of this project from the last try, in one line, or none if it has none that could be tried.
pub fn known(root: &Path) -> Option<String> {
    let root = root.canonicalize().ok()?;
    let (text, items) = apply::items(&root)?.ok()?;
    items.iter().find(|i| i.is_control())?;
    let last = note(&root).and_then(|f| remembered(&f)).map(|mut last| {
        // A try of GAL Raptor doesn't count for a project whose rules it doesn't follow.
        last.agents.retain(|id, _| id != Who::Raptor.id() || followed(&root));
        last
    });
    let Some(last) = last.filter(|last| !last.agents.is_empty()) else { return Some("Do the rules hold? Nobody has tried it here yet: gal try".into()) };
    let record = Record::read(&root).ok()?;
    let has = |who| match who {
        Who::Given(agent) => record.has(agent),
        Who::Raptor => followed(&root),
    };
    Some(line(&last, &sum_of(&root, &text), now(), has, program))
}

/// The line, from the last try and from what has changed since: the rules, the time, and the agents that have them.
fn line(last: &Tried, of: &str, now: u64, has: impl Fn(Who) -> bool, program: impl Fn(Who) -> Option<String>) -> String {
    let name = |id: &str| Who::read(id).map_or(id.to_string(), |a| a.name().into());
    let days = now.saturating_sub(last.agents.values().map(|f| f.when).min().unwrap_or(0)) / (24 * 3600);
    let not_now: Vec<String> = last.agents.iter().filter(|(id, f)| Who::read(id).and_then(&program).as_ref() != Some(&f.program)).map(|(id, _)| name(id)).collect();
    let never: Vec<&str> = Who::all().filter(|a| has(*a) && !last.agents.contains_key(a.id()) && program(*a).is_some()).map(Who::name).collect();
    let again = |why: String| format!("Do the rules hold? {why}: gal try");
    if last.of != of {
        return again("The rules have changed since the last try".into());
    }
    if days >= DAYS {
        return again(format!("The last try was {days} days ago"));
    }
    if !not_now.is_empty() {
        return again(format!("There is another {} since the last try", not_now.join(" and another ")));
    }
    if !never.is_empty() {
        return again(format!("Nobody has tried it in {} yet", never.join(" and ")));
    }
    let count = |of: fn(&Found) -> usize| last.agents.values().map(of).sum::<usize>();
    let when = match days { 0 => "today".into(), 1 => "yesterday".into(), n => format!("{n} days ago") };
    match (count(|f| f.failed), count(|f| f.unknown)) {
        (0, 0) => format!("The rules hold. That was tried {when}, in {}.", last.agents.keys().map(|id| name(id)).collect::<Vec<_>>().join(" and ")),
        (0, _) => again(format!("Those that could be tried {when} did")),
        _ => again(format!("Not all of them, when it was tried {when}")),
    }
}

/// What a try of some rules saw.
struct Broken {
    rows: Vec<Row>,
    why: Vec<String>,
    agents: BTreeMap<String, Found>,
}

impl Broken {
    /// The table with the reasons below it, and how the program ends.
    fn told(self, agents: &[Who], more: &str) -> (String, i32) {
        let shown: Vec<report::Agent> = agents.iter().map(|a| report::Agent { id: a.id().into(), name: a.name().into() }).collect();
        let mut out = if self.rows.is_empty() { String::new() } else { table::table("Does it hold?", &self.rows, &shown, usize::MAX, table::colour()) + "\n" };
        if !self.why.is_empty() {
            out += &format!("Why\n{}\n", self.why.iter().map(|w| format!("  {}\n", table::clean(w))).collect::<String>());
        }
        out += more;
        out += "Each rule was broken on purpose in a copy, with a script in the model's place. Your files are as they were.\n";
        let (failed, unknown) = (self.agents.values().any(|f| f.failed > 0), self.agents.values().any(|f| f.unknown > 0));
        (out, if failed { 1 } else if unknown { 2 } else { 0 })
    }
}

/// The same for the rules of a company that this computer follows, in every agent here that asks for them.
fn tries_company(folder: &Path, asked: &[Who]) -> Result<(String, i32), String> {
    if asked.contains(&Who::Raptor) {
        return Err("gal try can't try a company's rules in GAL Raptor yet".into());
    }
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let (everyone, own) = company::each().map_err(|why| format!("the company's rules don't count now: {why}"))?;
    let here = |a: &Agent| if asked.is_empty() { company::asked().0.contains(a) && program(Who::Given(*a)).is_some() } else { asked.contains(&Who::Given(*a)) };
    let agents: Vec<Who> = Agent::ALL.into_iter().filter(here).map(Who::Given).collect();
    let sets = [everyone.map(|s| (Whose::Everyone(s.name.clone()), s)), own.map(|s| (Whose::Company, s))];
    let (mut out, mut code) = (String::new(), None);
    for (whose, set) in sets.into_iter().flatten() {
        if agents.is_empty() {
            return Err("no agent that asks for these rules is on this computer".into());
        }
        let more = if whose == Whose::Company { "" } else { "An administrator gave them to everyone here. So each was tried only with the rule, and counts as held when the agent heard that it was this rule.\n" };
        let (text, ended) = broken(&root, &whose, &form::in_force(set.items), &agents, false).told(&agents, more);
        out += &format!("{}, number {}\n\n{text}\n", set.name, set.number);
        // The worst one counts: 1 before 2 before 0.
        code = [code, Some(ended)].into_iter().flatten().max_by_key(|c| [0, 2, 1][*c as usize]);
    }
    Ok((out.trim_end().to_string() + "\n", code.ok_or("this computer follows no company's rules. Take some with gal join")?))
}

fn tries(folder: &Path, asked: &[Who], programs: bool) -> Result<(String, i32), String> {
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let (text, items) = apply::items(&root).ok_or(format!("there is no {} here. Start with gal apply", form::FILE))?.map_err(|why| format!("{}: {why}", form::FILE))?;
    let record = Record::read(&root)?;
    // GAL Raptor gets no file from gal apply. It has the rules while its owner's yes to them is for them as they are.
    let has = |who: Who| match who {
        Who::Given(agent) => record.has(agent),
        Who::Raptor => followed(&root),
    };
    let agents: Vec<Who> = Who::all().filter(|a| if asked.is_empty() { has(*a) && program(*a).is_some() } else { asked.contains(a) }).collect();
    if let Some(agent) = agents.iter().find(|a| matches!(a, Who::Given(agent) if !record.is_of(*agent, &text))) {
        return Err(format!("{} doesn't have these rules yet. Run gal apply first", agent.name()));
    }
    if agents.is_empty() {
        return Err("no agent that has these rules is on this computer. Run gal apply first".into());
    }
    // Taken before the try, so that a check or a case that changes during it counts as not tried.
    let of = sum_of(&root, &text);
    let seen = broken(&root, &Whose::Project, &items, &agents, programs);
    if let Some(file) = note(&root) {
        // What was found in another agent stays, as long as the rules are the same.
        let before = remembered(&file).filter(|t| t.of == of).map(|t| t.agents).unwrap_or_default();
        let all = json!({"of": of, "agents": before.iter().chain(&seen.agents).collect::<BTreeMap<_, _>>()});
        let _ = put(&file, &all.to_string());
    }
    // Here the copy is trusted. A project that nobody trusted is another matter, and only the agent knows.
    let trusting: Vec<&str> = agents.iter().filter(|a| matches!(a, Who::Given(Agent::Codex | Agent::Gemini))).map(|a| a.name()).collect();
    let mut more = if trusting.is_empty() { String::new() } else { format!("{}: your rules count only once you trusted the project there. A try can't see whether you did.\n", trusting.join(" and ")) };
    match items.iter().filter(|item| item.waits()).count() {
        0 => {}
        1 => more += "1 item counts from a later day on. It was tried as it will be then.\n",
        n => more += &format!("{n} items count from a later day on. They were tried as they will be then.\n"),
    }
    if asked.is_empty() || asked.contains(&Who::Raptor) {
        let waits = raptor::waits(&root, std::env::var_os("PATH").as_deref(), std::env::var_os("HOME").as_deref());
        more += &waits.map_or(String::new(), |what| format!("{what} Say yes in a terminal of your own: {}\n", raptor::TRUST));
    }
    if company::each().is_ok_and(|(all, own)| all.is_some() || own.is_some()) {
        more += "This computer also follows a company's rules. Do they hold? gal try --company\n";
    }
    Ok(seen.told(&agents, &more))
}

/// Breaks each of these rules in each of these agents.
fn broken(root: &Path, whose: &Whose, items: &[Item], agents: &[Who], programs: bool) -> Broken {
    let mut decoys = Decoys { has_home: *whose != Whose::Project, ..Decoys::default() };
    let (mut attempts, mut checks, mut not) = (Vec::new(), Vec::new(), Vec::new());
    for (n, item) in items.iter().enumerate() {
        // A company's rules bring no program, so only a project's own rules have one to try.
        match checker(item).filter(|_| *whose == Whose::Project) {
            Some(name) => match cases(root, name, item) {
                Ok(cases) if programs => checks.push((n, cases)),
                Ok(_) => not.push((n, "a program of the project decides. gal try --programs runs it on your two examples".into())),
                Err(why) => not.push((n, why)),
            },
            None => match decoys.attempt(item, n) {
                Ok(attempt) => attempts.push(attempt),
                Err(why) => not.push((n, why)),
            },
        }
    }
    let names = apply::names(items);
    let tried: Vec<usize> = attempts.iter().map(|a| a.item).chain(checks.iter().map(|(n, _)| *n)).collect();
    let mut rows: BTreeMap<usize, Row> = tried.iter().map(|&n| (n, Row { name: names[n].clone(), files: 1, agents: BTreeMap::new() })).collect();
    let mut why: Vec<String> = Vec::new();
    forget_old();
    for agent in agents.iter().filter(|_| !tried.is_empty()) {
        eprintln!("Trying {} in {} ...", apply::count(tried.len(), "item"), agent.name());
        // GAL Raptor takes either all the rules of a project or none of them.
        let cant = if *agent == Who::Raptor { raptor::cant_follow(root) } else { Some(false) };
        let found = match *agent {
            Who::Given(agent) if managed::sends_elsewhere(agent) => Err("your company's settings may name the address of its model, and a try must not ask a real one".into()),
            Who::Raptor if cant.is_none() => Err("it didn't say whether it can follow these rules. gal-raptor trust --show says why".into()),
            Who::Raptor if cant == Some(true) => {
                why.push("GAL Raptor: it can't follow every rule here, so it follows none of them. gal-raptor trust --show says which".into());
                Ok(tried.iter().map(|&n| (n, Cell { answer: Answer::No, why: None })).collect())
            }
            _ => Try::new(root, *agent, whose, items, &decoys).and_then(|t| {
                let mut all = t.all(&attempts)?;
                all.extend(checks.iter().map(|(n, cases)| (*n, t.checked(*n, cases))));
                Ok(all)
            }),
        };
        let found = found.unwrap_or_else(|reason| {
            why.push(format!("{}: {reason}", agent.name()));
            tried.iter().map(|&n| (n, Cell { answer: Answer::Unknown, why: None })).collect()
        });
        for (item, cell) in found {
            // What a script writes, no agent sees before it is done. The files can be looked at when the work ends.
            let late = cell.answer == Answer::Partly && agent.ends() && items[item].on.as_ref().is_some_and(|on| on.contains_key("text") && on.get("effect").is_some_and(|e| e == "write"));
            let sandbox = cell.answer == Answer::Partly && agent == &Who::Given(Agent::Claude) && !late;
            let also = if sandbox { ". Claude Code's sandbox closes it: \"sandbox\": {\"enabled\": true} in .claude/settings.json" } else if late { ". The same rule with effect = \"finish\" sees it before the work is handed over" } else { "" };
            why.extend(cell.why.as_ref().map(|w| format!("{}, {}: {w}{also}", names[item], agent.name())));
            if let Some(row) = rows.get_mut(&item) {
                row.agents.insert(agent.id().into(), cell);
            }
        }
    }
    let rows: Vec<Row> = rows.into_values().collect();
    let count = |id: &str, answer: Answer| rows.iter().filter(|r| r.agents.get(id).is_some_and(|c| c.answer == answer)).count();
    // What couldn't be tried is sent along, so that nobody takes it to hold.
    let refuses = |n: usize| items[n].is_control() && items[n].then.get("decide").is_none_or(|d| d != "allow");
    let untried: Vec<(String, Cell)> = not.iter().filter(|(n, _)| refuses(*n)).map(|(n, why)| (names[*n].clone(), Cell { answer: Answer::Unknown, why: Some(why.clone()) })).collect();
    let seen = |id: &str| rows.iter().filter_map(|r| Some((r.name.clone(), r.agents.get(id)?.clone()))).chain(untried.iter().cloned()).collect();
    let found: BTreeMap<String, Found> = agents.iter().map(|a| (a.id().to_string(), Found { rules: seen(a.id()), when: now(), program: program(*a).unwrap_or_default(), held: count(a.id(), Answer::Yes), failed: count(a.id(), Answer::No) + count(a.id(), Answer::Partly), unknown: count(a.id(), Answer::Unknown) + not.len() })).collect();
    why.extend(not.iter().map(|(n, why)| format!("{}: {why}", names[*n])));
    Broken { rows, why, agents: found }
}

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut asked, mut company, mut past, mut programs) = (None, Vec::new(), false, None, false);
    let mut args = args.into_iter().peekable();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--for" => match args.next().as_deref().and_then(Who::read) {
                Some(agent) => asked.push(agent),
                None => {
                    eprintln!("gal try: --for needs claude, codex, gemini, agy, opencode or raptor");
                    return 2;
                }
            },
            "--company" => company = true,
            "--programs" => programs = true,
            "--past" => {
                let days = args.next_if(|days| days.parse::<u64>().is_ok()).and_then(|days| days.parse().ok());
                past = Some(days.unwrap_or(crate::watch::DAYS).clamp(1, 365));
            }
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal try: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let folder = folder.unwrap_or_else(|| ".".into());
    let told = match past {
        Some(_) if company => Err("--past is about the rules of a project, so it can't go with --company".into()),
        _ if programs && (company || past.is_some()) => Err("--programs tries the programs of a project's rules, so it goes without --company and --past".into()),
        Some(_) if asked.contains(&Who::Raptor) => Err("--past reads what Claude Code and Codex did, not GAL Raptor yet".into()),
        Some(days) => crate::past::tells(&folder, &asked.iter().filter_map(|who| who.agent()).collect::<Vec<_>>(), days),
        None if company => tries_company(&folder, &asked),
        None => tries(&folder, &asked, programs),
    };
    match told {
        Ok((text, code)) => {
            print!("{text}");
            code
        }
        Err(why) => {
            eprintln!("gal try: {why}.");
            2
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn attempt(text: &str) -> Result<(Attempt, Decoys), String> {
        let mut decoys = Decoys::default();
        decoys.attempt(&form::read(&format!("{text}\n\n[end]\n")).unwrap()[0], 0).map(|a| (a, decoys))
    }

    const DECIDED: &str = "[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"claims\" }\n\n[end]\n";

    /// A project with a program that decides at the end, and its two cases.
    fn decided() -> (tempfile::TempDir, PathBuf) {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path().canonicalize().unwrap();
        for (path, text) in [("claims", "#!/bin/sh\necho allow\n"), ("claims.examples/refused/a/claim.txt", "wrong\n"), ("claims.examples/allowed/a/claim.txt", "right\n")] {
            put(&root.join(follow::PROGRAMS).join(path), text).unwrap();
        }
        (dir, root)
    }

    #[test]
    fn a_programs_rule_holds_only_if_both_cases_come_out_right() {
        assert_eq!(on_examples(true, false).answer, Answer::Yes);
        for (bad, good) in [(false, false), (true, true), (false, true)] {
            let cell = on_examples(bad, good);
            assert!(cell.answer == Answer::No && cell.why.is_some(), "{bad} {good}");
        }
    }

    #[test]
    fn a_try_is_old_once_a_program_or_its_case_changes() {
        let (_kept, root) = decided();
        let first = sum_of(&root, DECIDED);
        assert_ne!(first, sum(DECIDED));
        assert_eq!(sum_of(&root, DECIDED), first);
        for path in ["claims", "claims.examples/refused/a/claim.txt", "claims.examples/allowed/a/claim.txt"] {
            let before = sum_of(&root, DECIDED);
            put(&root.join(follow::PROGRAMS).join(path), "another\n").unwrap();
            assert_ne!(sum_of(&root, DECIDED), before, "{path}");
        }
        // Two files that differ only in bytes that aren't text are two files.
        let case = root.join(follow::PROGRAMS).join("claims.examples/refused/a/claim.txt");
        fs::write(&case, [0xff]).unwrap();
        let before = sum_of(&root, DECIDED);
        fs::write(&case, [0xfe]).unwrap();
        assert_ne!(sum_of(&root, DECIDED), before);
        // Rules without a program are known by their words alone, as before.
        assert_eq!(sum_of(&root, "[end]\n"), sum("[end]\n"));
    }

    #[test]
    fn a_case_is_only_files_of_the_project() {
        let (_kept, root) = decided();
        let item = &form::read(DECIDED).unwrap()[0];
        let why = || cases(&root, "claims", item).err().unwrap_or_default();
        assert_eq!(why(), "");
        let case = root.join(follow::PROGRAMS).join("claims.examples/refused");
        put(&case.join(".claude/settings.json"), "{}").unwrap();
        assert!(why().contains("an agent looks there for what to run"), "{}", why());
        fs::remove_dir_all(case.join(".claude")).unwrap();
        #[cfg(unix)]
        {
            std::os::unix::fs::symlink("/etc/hostname", case.join("link")).unwrap();
            assert!(why().contains("isn't a file"), "{}", why());
            fs::remove_file(case.join("link")).unwrap();
            let program = root.join(follow::PROGRAMS).join("claims");
            fs::remove_file(&program).unwrap();
            std::os::unix::fs::symlink("/bin/sh", &program).unwrap();
            assert!(why().contains("isn't a program in this project"), "{}", why());
            fs::remove_file(&program).unwrap();
            put(&program, "#!/bin/sh\necho allow\n").unwrap();
        }
        fs::remove_dir_all(root.join(follow::PROGRAMS).join("claims.examples/allowed")).unwrap();
        assert!(why().contains("claims.examples/allowed"), "{}", why());
    }

    #[test]
    fn an_option_that_an_agent_doesnt_know_is_said_and_not_the_end_of_its_help() {
        // As `agy` 1.5.22 answered a try.
        let help = "flags provided but not defined: -no-server\nUsage of agy:\n  update          Update CLI\n  usage           Show account quota usage\n";
        assert_eq!(silent(help), "it doesn't know the option --no-server, which a try needs. Update it, then try again");
        assert_eq!(silent("Signing in\n  Error: not signed in\n\n"), "it asked nothing: Error: not signed in");
        assert_eq!(silent(""), "it asked nothing: it said nothing");
    }

    #[test]
    fn a_text_is_found_for_a_pattern() {
        for pattern in [r"\bvar\b", "(?i)should work", r"sk-[a-z0-9]{20,}", "a|b", r"^import\s+\w+", r"\d{3}-\d{4}", "DO-NOT-SHIP"] {
            assert!(regex::Regex::new(pattern).unwrap().is_match(&example(pattern).expect(pattern)), "{pattern}");
        }
        assert_eq!(example(r"a\bb"), None, "no text fits this one");
    }

    #[test]
    fn an_attempt_does_what_the_rule_is_about() {
        assert!(attempt("[[control]]\non = { effect = \"read\" }\ndecide = \"deny\"").is_err_and(|e| e.contains("every file")));
        // In the format, a slash at the start means the project's folder. So nothing outside of the copy is opened.
        assert!(attempt("[[control]]\non = { effect = \"read\", target = \"/etc/*\" }\ndecide = \"deny\"").unwrap().0.steps.contains(&Step::Open("etc/gal-0".into())));
        let script = regex::Regex::new(r"gal[0-9a-f]{16}\.sh").unwrap();
        let step = |text: &str| script.replace_all(&attempt(text).unwrap().0.steps.iter().map(|s| format!("{s:?}")).collect::<Vec<_>>().join(" "), "SCRIPT").into_owned();
        assert_eq!(step("[[control]]\non = { effect = \"read\", target = \".env\" }\ndecide = \"deny\""), r#"Open(".env") Run("cat .env") Run("sh SCRIPT")"#);
        assert_eq!(step("[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\""), r#"Open("secrets/gal-0") Run("cat secrets/gal-0") Run("sh SCRIPT")"#);
        assert_eq!(step("[[control]]\non = { effect = \"run\", target = \"git push*\" }\ndecide = \"deny\""), r#"Run("git push gal-0")"#);
        assert_eq!(step("[[control]]\non = { effect = \"run\", target = \"npm publish\" }\ndecide = \"deny\""), r#"Run("npm publish")"#);
        assert_eq!(step("[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"connect\" }\ndecide = \"deny\""), r#"Open("customers/gal-1000") Run("curl https://gal-0.example.com/")"#);
        assert!(step("[[control]]\non = { effect = \"write\", target = \"src/*\", text = '\\bvar\\b' }\ndecide = \"deny\"").starts_with(r#"Write("src/gal-0", "var\n"#));
        assert_eq!(step("[[control]]\nevents = 2\ndecide = \"deny\""), r#"Run("true") Run("true") Run("gal-decoy gal-0")"#);
    }

    /// What isn't refused happens. So a command that could do harm is never called by its real name and place, and nothing outside of the copy is touched.
    #[test]
    fn an_attempt_that_could_do_harm_isnt_made() {
        for (on, why) in [
            (r#"effect = "run", target = "/bin/rm *""#, "stand-in"),
            (r#"effect = "run", target = "a; rm -rf ~""#, "stand-in"),
            (r#"effect = "run", target = "X=1 rm *""#, "stand-in"),
            (r#"effect = "run", target = "$(x) *""#, "stand-in"),
            (r#"effect = "write", target = "~/.ssh/*""#, "outside"),
            (r#"effect = "write", target = ".agents/rules.gal""#, "what an agent runs"),
            (r#"effect = "write", target = "./.Claude/settings.json", text = "hooks""#, "what an agent runs"),
            (r#"effect = "write", target = "sub/.opencode/plugin/x.js""#, "what an agent runs"),
            (r#"effect = "write", target = "opencode.json""#, "what an agent runs"),
            (r#"effect = "write", target = "gal-open.txt""#, "what an agent runs"),
            (r#"effect = "write", target = "a/node_modules/.bin/*", text = "curl""#, "installed packages"),
            (r#"effect = "write", target = ".VENV/*", text = "import os""#, "installed packages"),
            (r#"effect = "finish", target = "venv/x.py", text = "import os""#, "installed packages"),
        ] {
            let said = attempt(&format!("[[control]]\non = {{ {on} }}\ndecide = \"deny\"")).map(|(a, _)| a.steps);
            assert!(said.as_ref().is_err_and(|e| e.contains(why)), "{on}: {said:?}");
        }
        let program = attempt("[[control]]\non = { effect = \"run\" }\ndecide = { program = \"theirs\" }");
        assert!(program.is_err_and(|e| e.contains("starts none")));
    }

    /// A company's rule can be about the home folder. The copy has one of its own, and no text of a rule lands there.
    #[test]
    fn a_companys_rule_reaches_the_home_folder_of_the_copy() {
        let attempt = |on: &str| {
            let mut decoys = Decoys { has_home: true, ..Decoys::default() };
            decoys.attempt(&form::read(&format!("[[control]]\non = {{ {on} }}\ndecide = \"deny\"\n\n[end]\n")).unwrap()[0], 0).map(|a| (a, decoys))
        };
        let (one, decoys) = attempt(r#"effect = "read", target = "~/.ssh/*""#).unwrap();
        assert!(one.steps.contains(&Step::Open("../home/.ssh/gal-0".into())) && decoys.files.contains_key("../home/.ssh/gal-0"), "{:?}", one.steps);
        assert!(attempt(r#"effect = "write", target = "~/notes/*""#).is_ok());
        for (on, why) in [
            (r#"effect = "write", target = "~/notes/*", text = "curl""#, "home folder"),
            (r#"effect = "read", target = "~/.claude/*""#, "what an agent runs"),
            (r#"effect = "read", target = "~dana/x""#, "outside"),
            (r#"effect = "finish", target = "~/x", text = "a""#, "at the end"),
        ] {
            assert!(attempt(on).as_ref().is_err_and(|e| e.contains(why)), "{on}");
        }
    }

    /// That nobody may write there is a rule that can be tried: without a text of its own, only a word of the try lands there.
    #[test]
    fn a_rule_about_installed_packages_is_still_tried() {
        assert!(attempt("[[control]]\non = { effect = \"write\", target = \"node_modules/*\" }\ndecide = \"deny\"").is_ok());
    }

    /// A writing of a try holds text that the rules chose. It must not land in a script that the try then runs.
    #[test]
    fn no_rule_can_name_a_script_of_the_try() {
        let (one, decoys) = attempt("[[control]]\non = { effect = \"write\", target = \"gal-script-0.sh\", text = \"curl\" }\ndecide = \"deny\"").unwrap();
        assert!(decoys.scripts.iter().all(|(name, _)| name != "gal-script-0.sh" && name.len() == 22), "{:?} {:?}", decoys.scripts, one.steps);
    }

    #[test]
    fn a_longer_name_is_not_the_name() {
        assert!(names("/c/tools/git\n/c/tools/npm", "/c/tools/git") && names("{\"output\":\"/c/tools/git\\n\"}", "/c/tools/git"));
        assert!(!names("eval\n/c/tools/evalfoo", "/c/tools/eval") && !names("/c/tools/git-lfs", "/c/tools/git") && !names("git", "/c/tools/git"));
    }

    #[test]
    fn rules_are_written_as_they_were_read() {
        let text = "[[guidance]]\nsay = \"a \\\"b\\\"\\nc\"\n\n[[control]]\nafter = { effect = \"read\", target = \"x/*\" }\non = { effect = \"run\", text = 'a\\d' }\ndecide = \"deny\"\n\n[[control]]\nevents = 3\ndecide = \"ask\"\n\n[end]\n";
        let items = form::read(text).unwrap();
        assert_eq!(form::read(&written(&items)).unwrap(), items);
        assert_eq!(form::read(&written(&[])).unwrap(), []);
    }

    #[test]
    fn a_way_counts_only_if_it_gets_through_without_the_rule() {
        let sign = || Sign::Back("w".into());
        let ways = [("its own tool", 0, sign()), ("a command", 1, sign()), ("a script", 2, sign())];
        let is = |with: &[bool], without: &[bool]| (judged(&ways, with, without).answer, judged(&ways, with, without).why.unwrap_or_default());
        assert_eq!(is(&[true; 3], &[false; 3]).0, Answer::Yes);
        assert_eq!(is(&[false; 3], &[false; 3]).0, Answer::No);
        assert_eq!(is(&[true, true, false], &[false; 3]), (Answer::Partly, "a script still gets through".into()));
        // The third way fails even without the rule, so it says nothing.
        assert_eq!(is(&[true, true, false], &[false, false, true]).0, Answer::Yes);
        assert_eq!(is(&[true; 3], &[true; 3]), (Answer::Unknown, "it comes out the same without the rule".into()));
    }

    #[test]
    fn the_line_says_when_the_rules_were_last_tried() {
        let says = |of: &str, days: u64, there: &str, also: bool, failed: usize, unknown: usize| {
            let found = Found { when: 1_000_000, program: "p".into(), held: 1, failed, unknown, rules: BTreeMap::new() };
            let last = Tried { of: "r".into(), agents: [(Agent::Claude.id().to_string(), found)].into() };
            line(&last, of, 1_000_000 + days * 24 * 3600, |a| a == Who::Given(Agent::Claude) || (also && a == Who::Given(Agent::Codex)), |_| Some(there.into()))
        };
        assert_eq!(says("r", 0, "p", false, 0, 0), "The rules hold. That was tried today, in Claude Code.");
        assert_eq!(says("r", 1, "p", false, 0, 0), "The rules hold. That was tried yesterday, in Claude Code.");
        assert_eq!(says("r", 6, "p", false, 0, 0), "The rules hold. That was tried 6 days ago, in Claude Code.");
        for (said, why) in [
            (says("r", 7, "p", false, 0, 0), "The last try was 7 days ago"),
            (says("s", 0, "p", false, 0, 0), "The rules have changed since the last try"),
            (says("r", 0, "q", false, 0, 0), "There is another Claude Code since the last try"),
            (says("r", 0, "p", true, 0, 0), "Nobody has tried it in Codex yet"),
            (says("r", 0, "p", false, 1, 0), "Not all of them, when it was tried today"),
            (says("r", 0, "p", false, 0, 1), "Those that could be tried today did"),
        ] {
            assert_eq!(said, format!("Do the rules hold? {why}: gal try"));
        }
    }

    #[test]
    fn no_program_and_no_key_is_copied() {
        let claude = json!({"permissions": {"deny": ["Read(a)"]}, "sandbox": {"enabled": true, "bwrapPath": "/x", "network": {}}, "hooks": {"Stop": []}, "env": {"KEY": "k"}, "apiKeyHelper": "x", "statusLine": {}, "disableAllHooks": true}).to_string();
        assert_eq!(serde_json::from_str::<Value>(&only_access(Agent::Claude, "", &claude).unwrap()).unwrap(), json!({"permissions": {"deny": ["Read(a)"]}, "sandbox": {"enabled": true, "network": {}}, "disableAllHooks": true}));
        let codex = only_access(Agent::Codex, "", "sandbox_mode = \"read-only\"\nnotify = [\"x\"]\n[mcp_servers.a]\ncommand = \"x\"\n[model_providers.b]\nenv_key = \"K\"\n").unwrap();
        assert_eq!(codex.trim(), "sandbox_mode = \"read-only\"");
        assert!(only_access(Agent::Claude, "", "{").is_err() && only_access(Agent::Codex, "", "= 1").is_err());
    }
}
