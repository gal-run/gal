//! The one report behind `gal scan`, the service and the web app (question 015): what you wrote on one side, your agents on the other.
//!
//! *Does it arrive?* is answered from question 004's table, what each agent's documentation says it reads, and corrected by what two agents did when we
//! started them (questions 014 and 015). Nothing is started here. Whether a rule holds is another question, and not this product's.
//!
//! This is the one part of the scan that opens files: the agents' own, to see that they can be read at all. No text of a file is put into the report.

use crate::raptor;
use crate::agent;
use crate::apply;
use crate::cursor;
use crate::form;
use crate::gone::Gone;
use crate::loading::loading_view;
use crate::portable;
use crate::record::Record;
use crate::registry;
use crate::risk;
use crate::send;
use crate::servers;
use crate::spelling;
use crate::trial;
use crate::walk::Walked;
use crate::watch;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::cell::OnceCell;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};

/// The two agents that stand in when a folder names none.
const CLAUDE: &str = "claude-code";
const CODEX: &str = "openai-codex";
const GEMINI: &str = "gemini-cli";

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Answer {
    #[serde(rename = "no")]
    No,
    #[serde(rename = "partly")]
    Partly,
    #[serde(rename = "not known")]
    Unknown,
    #[serde(rename = "yes")]
    Yes,
}

impl Answer {
    pub fn word(self) -> &'static str {
        match self {
            Answer::No => "no",
            Answer::Partly => "partly",
            Answer::Unknown => "not known",
            Answer::Yes => "yes",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Cell {
    pub answer: Answer,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub why: Option<String>,
}

fn cell(answer: Answer, why: impl Into<Option<String>>) -> Cell {
    Cell { answer, why: why.into() }
}

/// One thing you wrote, and the answer for each of the 27 agents.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Row {
    pub name: String,
    pub files: usize,
    pub agents: BTreeMap<String, Cell>,
}

/// Something to fix, and what to do: a command to type, or a sentence.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Fix {
    pub what: String,
    #[serde(rename = "do")]
    pub todo: String,
    pub is_command: bool,
}

fn say(what: String, todo: String) -> Fix {
    Fix { what, todo, is_command: false }
}

fn run(what: String, todo: String) -> Fix {
    Fix { what, todo, is_command: true }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Agent {
    pub id: String,
    pub name: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Report {
    pub schema: u32,
    pub project: String,
    /// Your agents: set up in the folder, installed on this computer, or asked for.
    pub agents: Vec<Agent>,
    /// False when no agent was found, and Claude Code and Codex stand in.
    pub agents_found: bool,
    pub arrives: Vec<Row>,
    pub fixes: Vec<Fix>,
    /// Lines that name what git says is gone. Only this computer hears of them.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub gone: Vec<Gone>,
    /// The day the agents' documentation was read.
    pub documentation_read: String,
}

/// The programs that start an agent, for the agents whose name on a computer is certain.
const PROGRAMS: [(&str, &str); 9] = [
    ("agy", "antigravity-cli"),
    ("claude", CLAUDE),
    ("codex", CODEX),
    ("copilot", "github-copilot"),
    ("gemini", "gemini-cli"),
    ("opencode", "opencode"),
    ("goose", "goose"),
    ("amp", "amp"),
    ("qwen", "qwen-code"),
];

/// The folders and files that belong to one agent, whatever lies in them (question 002).
pub(crate) const FOLDERS: [(&str, &str); 19] = [
    (".claude", CLAUDE),
    (".codex", CODEX),
    (".gemini", GEMINI),
    (".opencode", "opencode"),
    (".cursor", "grok-build"),
    (".cursorrules", "grok-build"),
    (".grok", "grok-build"),
    (".windsurf", "devin-desktop"),
    (".windsurfrules", "devin-desktop"),
    (".devin", "devin-desktop"),
    (".cline", "cline"),
    (".factory", "factory"),
    (".kilo", "kilo-code"),
    (".kimi", "kimi-code-cli"),
    (".kiro", "kiro"),
    (".omp", "oh-my-pi"),
    (".pi", "pi"),
    (".qwen", "qwen-code"),
    (".zcode", "zcode"),
];

/// The name of an agent, as the files here call it: whoever has a `.cursor` says Cursor, not Grok Build.
fn name(id: &str, name: &str, files: &[Walked]) -> String {
    let has = |folder: &str| files.iter().any(|file| file.path.split('/').any(|part| part.starts_with(folder)));
    let old = portable::ONCE.iter().find(|(old, _, now)| id == *now && has(&format!(".{old}")));
    old.map_or(name, |(_, old, _)| old).to_string()
}

/// Your agents: those with files of their own here, those installed, and those asked for.
pub(crate) fn yours(files: &[Walked], path: Option<&std::ffi::OsStr>, asked: &[&str]) -> BTreeSet<String> {
    let mut out: BTreeSet<String> = asked.iter().map(|a| a.to_string()).collect();
    for file in files {
        // Many agents read AGENTS.md, so it names none of them.
        out.extend(registry::owner(&file.path).filter(|_| !file.path.ends_with("AGENTS.md")).map(String::from));
        out.extend(FOLDERS.iter().filter(|(folder, _)| file.path.split('/').any(|part| part == *folder)).map(|(_, id)| id.to_string()));
    }
    let folders: Vec<_> = path.map(|p| std::env::split_paths(p).collect()).unwrap_or_default();
    out.extend(PROGRAMS.iter().filter(|(program, _)| folders.iter().any(|f| f.join(program).is_file())).map(|(_, id)| id.to_string()));
    out
}

/// A larger file is no configuration.
const MOST: u64 = 1 << 20;
/// Links that lead on to links.
const MOST_LINKS: usize = 40;

/// The files that `build` may open, without what it doesn't: whoever has only these, and the names and sizes of all others, gets the same report. A file can pull
/// in another one, so who fetches them asks again until nothing is new.
pub fn needs(root: &Path, files: &[Walked]) -> BTreeSet<String> {
    let folder = Folder::new(root, files);
    let settings = agent::Agent::ALL.into_iter().flat_map(|a| [a.files().0, a.files().1]).chain([".claude/settings.local.json", servers::FILE]);
    let known = folder.found().iter().flat_map(|f| f.files.clone()).chain(settings.map(String::from)).chain(files.iter().map(|f| f.path.clone()).filter(|p| p.starts_with(".agents/")));
    // Of a skill only its first page is read.
    let mut out: BTreeSet<String> = known.filter(|p| !p.contains("skills/") || p.ends_with("/SKILL.md")).collect();
    let mut step: Vec<String> = out.iter().cloned().collect();
    while !step.is_empty() {
        let pulled = step.iter().flat_map(|file| imports(&folder.text(file).unwrap_or_default()).into_iter().filter_map(|p| inside(&beside(file, &p))).collect::<Vec<_>>());
        step = pulled.filter(|p| folder.has(p)).collect::<BTreeSet<_>>().into_iter().filter(|p| out.insert(p.clone())).collect();
    }
    out.retain(|p| folder.sizes.get(p.as_str()).is_some_and(|bytes| *bytes <= MOST));
    out
}

/// The files of a scanned folder, opened when a check needs one.
struct Folder<'a> {
    root: &'a Path,
    files: &'a [Walked],
    /// The size of each, by its path.
    sizes: HashMap<&'a str, u64>,
    found: OnceCell<Vec<portable::Found>>,
}

impl<'a> Folder<'a> {
    fn new(root: &'a Path, files: &'a [Walked]) -> Self {
        Self { root, files, sizes: files.iter().map(|f| (f.path.as_str(), f.bytes)).collect(), found: OnceCell::new() }
    }

    fn found(&self) -> &[portable::Found] {
        self.found.get_or_init(|| portable::found(self.files))
    }

    fn has(&self, path: &str) -> bool {
        self.sizes.contains_key(path)
    }

    /// A file's text. A very large one is no configuration, and isn't opened.
    fn text(&self, path: &str) -> Option<String> {
        self.sizes.get(path).filter(|bytes| **bytes <= MOST)?;
        fs::read_to_string(self.root.join(path)).ok()
    }

    /// What is wrong with a file that the project names, if anything, and where to put it. Nobody else gets what lies above the repository. So we say that it lies there, and not
    /// whether this computer has it: the project may be somebody else's.
    fn wrong(&self, path: &str) -> Option<(&'static str, &'static str)> {
        let root = self.root.canonicalize().ok()?;
        let top = root.ancestors().find(|f| f.join(".git").exists()).unwrap_or(&root);
        match leads(top, &format!("{}/{path}", root.strip_prefix(top).ok()?.display())) {
            None => Some(("lies outside the project", "into the project")),
            Some(p) => (!top.join(p).exists()).then_some(("isn't there", "back")),
        }
    }

    /// The file that a wrong path means, as it is right from here: `../AGENTS.md` for `AGENTS.md` in `.claude/CLAUDE.md`.
    fn meant(&self, path: &str, import: &str) -> Option<String> {
        let all = (0..=path.matches('/').count()).map(|n| "../".repeat(n) + import.trim_start_matches("../"));
        all.map(|p| (beside(path, &p), p)).find(|(place, _)| self.wrong(place).is_none() && self.root.join(place).is_file()).map(|(_, p)| p)
    }

    /// The project's settings for Codex, also when gal wrote all of them. Then they aren't in the list.
    fn settings(&self) -> Option<String> {
        fs::read_to_string(self.root.join(SETTINGS)).ok()
    }

    /// Are the two one file or folder, one of them a link to the other?
    fn same(&self, a: &str, b: &str) -> bool {
        let real = |p: &str| self.root.join(p).canonicalize().ok();
        real(a).is_some_and(|a| Some(a) == real(b))
    }
}

pub(crate) fn beside(path: &str, name: &str) -> String {
    path.rsplit_once('/').map_or(name.to_string(), |(folder, _)| format!("{folder}/{name}"))
}

/// The files that an instruction file pulls in, as `@path` at the start of a line or after a space. Text in code blocks doesn't count.
pub(crate) fn imports(text: &str) -> Vec<String> {
    let mut code = false;
    let mut out = Vec::new();
    for line in text.trim_start_matches('\u{feff}').lines() {
        code ^= line.trim_start().starts_with("```");
        if code || line.contains('`') {
            continue;
        }
        for word in line.split_whitespace() {
            // `@name` alone is a person or a package: a file has a dot or a folder.
            if let Some(path) = word.strip_prefix('@').map(|w| w.trim_end_matches([',', ';', ':', '.'])) {
                if path.ends_with(".md") {
                    out.push(path.to_string());
                }
            }
        }
    }
    out
}

/// Does the file hold nothing but one line that pulls another one in?
fn only_imports(text: &str) -> bool {
    text.split_whitespace().count() == 1 && !imports(text).is_empty()
}

/// A path without its `.` and `..`, as a file in the project. None when it leaves the project.
fn inside(path: &str) -> Option<String> {
    let mut parts = Vec::new();
    for part in path.split('/') {
        match part {
            "" | "." => {}
            ".." => drop(parts.pop()?),
            part => parts.push(part),
        }
    }
    Some(parts.join("/"))
}

/// Where a path in this folder leads, link by link. None if it leads out, whether or not something is there. A link that begins at the top of the computer leads
/// out too: on another one it leads somewhere else.
fn leads(top: &Path, path: &str) -> Option<String> {
    let parts = |path: &str| path.split('/').rev().map(String::from).collect::<Vec<_>>();
    let (mut todo, mut at, mut links) = (parts(path), Vec::new(), 0);
    while let Some(part) = todo.pop() {
        match part.as_str() {
            "" | "." => {}
            ".." => drop(at.pop()?),
            _ => {
                at.push(part);
                if let Ok(to) = fs::read_link(top.join(at.join("/"))) {
                    links += 1;
                    let to = to.to_str().filter(|to| !to.starts_with('/') && links <= MOST_LINKS)?;
                    at.pop();
                    todo.extend(parts(to));
                }
            }
        }
    }
    Some(at.join("/"))
}

/// `from`, and every file that comes with it because a line pulls it in, over at most five files as Claude Code does. Goes from step to step, so that each file
/// is opened once however many others pull it in.
fn with_all(folder: &Folder, from: &str) -> Vec<String> {
    let mut seen = HashSet::from([from.to_string()]);
    let (mut all, mut step) = (Vec::new(), vec![from.to_string()]);
    for _ in 0..5 {
        let mut next = Vec::new();
        for file in &step {
            let pulled = imports(&folder.text(file).unwrap_or_default());
            next.extend(pulled.iter().filter(|p| !p.starts_with(['~', '/'])).filter_map(|p| inside(&beside(file, p))).filter(|p| seen.insert(p.clone())));
        }
        all.append(&mut step);
        step = next;
    }
    all.append(&mut step);
    all
}

/// Does `from` bring the text of `to` with it, as a link or with a line that pulls it in?
fn brings(folder: &Folder, from: &str, to: &str) -> bool {
    with_all(folder, from).iter().any(|path| path == to || folder.same(path, to))
}

/// Does the first file say everything that the second says, apart from their own names and the spaces? Then nobody misses the second.
fn holds(folder: &Folder, whole: &str, part: &str) -> bool {
    if folder.same(whole, part) {
        return true;
    }
    let (Some(whole), Some(part)) = (folder.text(whole), folder.text(part)) else { return false };
    let lines = |text: &str| -> HashSet<String> {
        text.lines().map(|l| l.split_whitespace().collect::<Vec<_>>().join(" ").replace("CLAUDE.md", "AGENTS.md")).filter(|l| !l.is_empty()).collect()
    };
    let same_words = || whole.split_whitespace().eq(part.split_whitespace());
    !part.trim().is_empty() && (lines(&part).is_subset(&lines(&whole)) || same_words())
}

/// A pair of AGENTS.md and CLAUDE.md in one folder.
#[derive(PartialEq)]
enum Pair {
    /// CLAUDE.md is a link to the other one, holds nothing but the line that pulls it in, or says the same.
    One,
    /// CLAUDE.md pulls the other one in, or repeats it, and says more.
    Joined,
    /// CLAUDE.md speaks of the other one. The model can open it, or not.
    Named,
    Apart,
}

/// Why an AGENTS.md that is only spoken of arrives partly.
fn named(by: &str, path: &str) -> Cell {
    cell(Answer::Partly, format!("{by} names it, so the model decides whether to open it. The line @{path} always brings it"))
}

fn pair(folder: &Folder, agents: &str) -> Option<Pair> {
    let claude = beside(agents, "CLAUDE.md");
    if !folder.has(&claude) || !folder.has(agents) {
        return None;
    }
    if holds(folder, &claude, agents) {
        return Some(if holds(folder, agents, &claude) { Pair::One } else { Pair::Joined });
    }
    let text = folder.text(&claude).unwrap_or_default();
    Some(match brings(folder, &claude, agents) {
        true if only_imports(&text) => Pair::One,
        true => Pair::Joined,
        false if text.contains("AGENTS.md") => Pair::Named,
        false => Pair::Apart,
    })
}

/// Files of Claude Code that keep it from an AGENTS.md: beside it, in the folder where Claude Code starts, or in any folder above that one. In a folder between
/// the two they don't. Its documentation says so, and we saw it when we started it (question 015, and `tests/live.rs`).
const STOPPERS: [&str; 3] = ["CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"];
/// Codex reads this one instead of the AGENTS.md beside it.
const OVERRIDE: &str = "AGENTS.override.md";

/// The stoppers in the folders above, nearest first. The person's own file, in the .claude folder at home, stops nothing.
fn above(root: &Path) -> Vec<&'static str> {
    let home = std::env::var_os("HOME").map(std::path::PathBuf::from);
    let root = root.canonicalize().unwrap_or_else(|_| root.to_path_buf());
    let own = |folder: &Path, name: &str| name.starts_with(".claude/") && Some(folder) == home.as_deref();
    root.ancestors().skip(1).flat_map(|folder| STOPPERS.into_iter().filter(move |name| !own(folder, name) && folder.join(name).is_file())).collect()
}

/// Does the text name this file, and not one in another folder whose path ends the same way?
fn names(text: &str, path: &str) -> bool {
    text.match_indices(path).any(|(at, _)| !text[..at].trim_end_matches(['.', '/']).ends_with(|c: char| c.is_alphanumeric() || "_-".contains(c)))
}

/// What Claude Code does with an AGENTS.md that has none of the stoppers beside it.
fn from_the_top(folder: &Folder, path: &str) -> Cell {
    let top: Vec<&str> = STOPPERS.into_iter().filter(|name| folder.has(name)).collect();
    if top.iter().any(|name| brings(folder, name, path) || holds(folder, name, path)) {
        return cell(Answer::Yes, None);
    }
    if let Some(name) = top.iter().flat_map(|name| with_all(folder, name)).find(|name| folder.text(name).is_some_and(|text| names(&text, path))) {
        return named(&name, path);
    }
    match (top.first(), above(folder.root).first()) {
        (Some(name), _) => cell(Answer::No, format!("the {name} at the top stops it")),
        (None, Some(name)) => cell(Answer::No, format!("a {name} in a folder above stops it")),
        (None, None) => cell(Answer::Yes, None),
    }
}

/// What the two agents do with files that their documentation doesn't name, as we saw when we started them (question 015).
const TRIED: [(&str, &str, Answer); 4] =
    [(CODEX, ".codex/skills/", Answer::Yes), (CODEX, "GEMINI.md", Answer::No), (CODEX, "CLAUDE.local.md", Answer::No), (CLAUDE, OVERRIDE, Answer::No)];

/// Antigravity CLI gives its model a file of .agents/rules at the start only as its first lines say, as we saw when we started 1.6.4.
fn antigravity_rule(folder: &Folder, path: &str, inside: &str) -> Cell {
    let text = folder.text(path).unwrap_or_default();
    let head = text.trim_start_matches('\u{feff}').strip_prefix("---").and_then(|t| t.split_once("\n---")).map_or("", |(head, _)| head);
    let trigger = head.lines().find_map(|l| l.strip_prefix("trigger:")).map(|v| v.trim().trim_matches(['"', '\'']));
    match trigger {
        Some("always_on") if !inside.contains('/') => cell(Answer::Yes, None),
        Some("model_decision") if !inside.contains('/') => cell(Answer::Partly, "its model gets only the description, and decides whether to open the file".to_string()),
        _ => cell(Answer::No, "it takes only a file right there with trigger: always_on in its first lines".to_string()),
    }
}

/// These read CLAUDE.md only in a folder without an AGENTS.md.
const FALLBACK: [&str; 5] = ["amp", "zed", "opencode", "muse-code", "pi"];

/// What the documentation says about one agent and one of your files, with the two files that can stand in for each other settled from the folder.
fn arrives(folder: &Folder, agent: &str, found: &portable::Found, path: &str) -> Cell {
    let name = path.rsplit('/').next().unwrap_or(path);
    if agent == CLAUDE && name == "AGENTS.md" {
        return match pair(folder, path) {
            Some(Pair::Apart) => cell(Answer::No, "it reads the CLAUDE.md beside it instead".to_string()),
            Some(Pair::Named) => named("CLAUDE.md", name),
            None => match STOPPERS.into_iter().map(|name| (name, beside(path, name))).find(|(_, stopper)| folder.has(stopper)) {
                Some((_, stopper)) if brings(folder, &stopper, path) || holds(folder, &stopper, path) => cell(Answer::Yes, None),
                Some((name, stopper)) if folder.text(&stopper).is_some_and(|t| t.contains("AGENTS.md")) => named(name, "AGENTS.md"),
                Some((name, _)) => cell(Answer::No, format!("{name} stops it")),
                None => from_the_top(folder, path),
            },
            _ => cell(Answer::Yes, None),
        };
    }
    // Its documentation: it reads from the project's top down to the folder where it starts, and no further.
    if agent == CODEX && name == "AGENTS.md" && path.contains('/') {
        return cell(Answer::Partly, "one in a subfolder arrives only when you start it there".to_string());
    }
    if let Some((.., answer)) = TRIED.iter().find(|(who, family, _)| agent == *who && found.family == *family) {
        return cell(*answer, None);
    }
    if let Some(inside) = path.strip_prefix(".agents/rules/").filter(|_| agent == "antigravity-cli") {
        return antigravity_rule(folder, path, inside);
    }
    if agent == GEMINI && name == "AGENTS.md" && gemini_names(folder, name) {
        return cell(Answer::Yes, None);
    }
    if name == "CLAUDE.md" && FALLBACK.contains(&agent) {
        let beside = folder.has(&beside(path, "AGENTS.md"));
        return if beside { cell(Answer::No, "it reads the AGENTS.md beside it instead".to_string()) } else { cell(Answer::Yes, None) };
    }
    // One folder is a link to the other, or the same skill is in both: what the agent reads there, it has.
    for (here, there) in [(".claude/skills", ".agents/skills"), (".agents/skills", ".claude/skills")] {
        let twin = path.replacen(here, there, 1);
        if twin != path && found.answer(agent, &format!("{there}/")).0 == Answer::Yes && (folder.same(here, there) || holds(folder, &twin, path)) {
            return cell(Answer::Yes, None);
        }
    }
    let (answer, why) = found.answer(agent, path);
    // What the agent reads in AGENTS.md, it doesn't miss in a CLAUDE.md that says no more.
    let agents = beside(path.trim_start_matches(".claude/"), "AGENTS.md");
    let same = || folder.found().iter().find(|f| f.files.contains(&agents) && holds(folder, &agents, path));
    match (name, answer) {
        ("CLAUDE.md", Answer::No) => same().map_or(cell(answer, why), |found| arrives(folder, agent, found, &agents)),
        _ => cell(answer, why),
    }
}

/// Gemini CLI reads the files that `context.fileName` names, one or a list. Without it, GEMINI.md only.
fn gemini_names(folder: &Folder, file: &str) -> bool {
    let settings: Value = folder.text(".gemini/settings.json").and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default();
    let named = &settings["context"]["fileName"];
    named == file || named.as_array().is_some_and(|list| list.iter().any(|n| n == file))
}

/// Settings in JSON. An empty file says nothing, and is no fault.
pub fn json(text: &str) -> Result<Value, String> {
    if text.trim().is_empty() {
        return Ok(Value::default());
    }
    let value: Value = serde_json::from_str(text).map_err(|e| format!("line {} isn't valid JSON", e.line()))?;
    value.is_object().then_some(value).ok_or("it isn't a JSON object".into())
}

/// Codex 0.179 stops before it asks anything when its permission profiles leave the choice open.
pub(crate) fn codex(text: &str) -> Result<Value, String> {
    let all: toml::Table = text.parse().map_err(|e: toml::de::Error| format!("it isn't TOML: {}", e.message().lines().next().unwrap_or_default()))?;
    let open = all.contains_key("permissions") && !all.contains_key("default_permissions");
    if open { Err("it has permission profiles and default_permissions chooses none, so Codex doesn't start here".into()) } else { serde_json::to_value(all).map_err(|e| e.to_string()) }
}

/// The project's own programs that a hook starts, as paths from its folder.
fn programs(settings: &Value) -> Vec<String> {
    let groups = settings["hooks"].as_object().into_iter().flat_map(|h| h.values()).filter_map(Value::as_array).flatten();
    let commands = groups.filter_map(|g| g["hooks"].as_array()).flatten().filter_map(|h| h["command"].as_str());
    let own = |word: &str| {
        let word = word.trim_matches(['"', '\'']);
        let path = ["$CLAUDE_PROJECT_DIR/", "${CLAUDE_PROJECT_DIR}/", "./"].iter().find_map(|start| word.strip_prefix(start));
        let path = path.or_else(|| word.starts_with(".claude/").then_some(word))?;
        (!path.contains(['$', '*'])).then(|| path.to_string())
    };
    commands.flat_map(|c| c.replace("\"$CLAUDE_PROJECT_DIR\"", "$CLAUDE_PROJECT_DIR").split_whitespace().filter_map(own).collect::<Vec<_>>()).collect()
}

/// What is missing in a skill's front matter. Without a name and a description an agent has nothing to choose it by.
fn lacks(text: &str) -> Option<&'static str> {
    let Some(front) = text.trim_start_matches('\u{feff}').strip_prefix("---").and_then(|t| t.split_once("\n---")) else {
        return Some("name and no description");
    };
    let has = |key: &str| front.0.lines().any(|l| l.strip_prefix(key).is_some_and(|rest| rest.starts_with(':')));
    match (has("name"), has("description")) {
        (true, true) => None,
        (false, true) => Some("name"),
        (true, false) => Some("description"),
        _ => Some("name and no description"),
    }
}

/// Agents by name, as a person says them: "Codex and Kiro".
fn and(names: &[&str]) -> String {
    match names {
        [] => String::new(),
        [one] => one.to_string(),
        [first @ .., last] => format!("{} and {last}", first.join(", ")),
    }
}

/// `asked` is `--for`: agents to add. `path` is the computer's list of folders with programs.
pub fn build(root: &Path, project: String, files: &[Walked], asked: &[&str], path: Option<&std::ffi::OsStr>) -> Report {
    // What gal apply wrote is no text of a person, and has its own row.
    let files = &apply::without_ours(root, files)[..];
    let folder = Folder::new(root, files);
    let mut mine = yours(files, path, asked);
    let agents_found = !mine.is_empty();
    if !agents_found {
        mine.extend([CLAUDE.to_string(), CODEX.to_string()]);
    }
    let all: Vec<Agent> = portable::agents().map(|(id, now)| Agent { id: id.into(), name: name(id, now, files) }).collect();
    let agents: Vec<Agent> = all.iter().filter(|a| mine.contains(&a.id)).cloned().collect();
    let mut fixes = Vec::new();

    let mut rows: Vec<(portable::Found, Row)> = folder
        .found()
        .iter()
        .cloned()
        .filter(|found| !(found.files.iter().all(|p| p.ends_with("CLAUDE.md") && pair(&folder, &beside(p, "AGENTS.md")) == Some(Pair::One))))
        .map(|found| {
            let answer = |agent: &Agent| {
                let cells: Vec<Cell> = found.files.iter().map(|p| arrives(&folder, &agent.id, &found, p)).collect();
                let worst = cells.iter().min_by_key(|c| c.answer).cloned().unwrap_or(cell(Answer::Unknown, None));
                let mixed = cells.iter().any(|c| c.answer != worst.answer) && worst.answer == Answer::No;
                (agent.id.clone(), if mixed { cell(Answer::Partly, "some of them".to_string()) } else { worst })
            };
            let row = Row { name: found.name.clone(), files: found.files.len(), agents: all.iter().map(answer).collect() };
            (found, row)
        })
        .collect();

    broken_files(&folder, &agents, &mut fixes);
    let mut gaps = Vec::new();
    let mut tools = Vec::new();
    servers(&folder, &agents, &mut rows, &mut tools);
    missing(&folder, &rows, &agents, &mut gaps);
    cut_or_hidden(&folder, &agents, &mut rows, &mut gaps);
    only_names(&folder, &agents, &mut rows, &mut gaps);
    let once = written_once(root, &all, &agents, &mut fixes, &mut gaps);
    let waits = raptor::waits(root, path, std::env::var_os("HOME").as_deref());
    gaps.extend(waits.map(|what| run(what.into(), raptor::TRUST.into())));
    // One command for all that it does.
    tools.retain(|f| f.todo != APPLY || !gaps.iter().any(|g| g.todo == APPLY));
    gaps.extend(tools);
    // What a command settles comes first.
    gaps.sort_by_key(|f| !f.is_command);
    fixes.extend(gaps);
    // The agents and gal name what they write down after the project's real place.
    let real = root.canonicalize().unwrap_or_else(|_| root.into());
    let quiet = watch::watched(&real).into_iter().filter_map(|one| {
        let (at, name) = (one.quiet()?, one.agent.name());
        let trust = if one.agent == agent::Agent::Codex { ", type /hooks there and trust them" } else { "" };
        Some(say(format!("{name} worked here {} without asking gal about your rules.", watch::told(at)), format!("Run gal apply, and start {name} again{trust}.")))
    });
    // Nothing else that is said here counts for an agent that doesn't ask, so it comes first.
    fixes.splice(0..0, quiet);
    fixes.extend(send::problem(&real).map(|why| say(format!("What your team sees isn't up to date: {why}."), "Run gal send --keep again, or gal send --stop.".into())));
    Report {
        schema: 2,
        project,
        agents,
        agents_found,
        arrives: once.into_iter().chain(rows.into_iter().map(|(_, row)| row)).collect(),
        fixes,
        gone: Vec::new(),
        documentation_read: portable::documentation_read().to_string(),
    }
}

/// The settings and keys that are a risk (`risk.rs`). They name where a key lies, so they stay on this computer: `gal send` sends the report of `build`, which has none.
pub(crate) fn risks(root: &Path, files: &[Walked]) -> Vec<Fix> {
    let folder = Folder::new(root, files);
    let read_by_agents = folder.found().iter().flat_map(|found| found.files.iter().map(String::as_str));
    risk::found(read_by_agents, |path| folder.text(path)).into_iter().map(|(what, todo)| say(what, todo.to_string())).collect()
}

/// What the project says once for all agents, in its `.gal` file (question 024). Four agents can follow it today.
fn written_once(root: &Path, all: &[Agent], agents: &[Agent], fixes: &mut Vec<Fix>, gaps: &mut Vec<Fix>) -> Option<Row> {
    let mine = |a: &agent::Agent| agents.iter().any(|m| m.id == a.id());
    let Some(found) = apply::items(root) else {
        let rules = apply::rules_of_claude(root).into_iter().filter(|(.., found)| !found.is_empty()).count();
        if rules > 0 && mine(&agent::Agent::Codex) {
            gaps.push(run(format!("Codex doesn't get the {} in .claude/settings.json.", apply::count(rules, "rule")), "gal apply --import".into()));
        }
        return None;
    };
    let plans = found.and_then(|(_, items)| {
        let record = Record::read(root)?;
        agent::Agent::ALL.into_iter().map(|a| apply::Plan::new(root, &items, a, &record)).collect::<Result<Vec<_>, _>>()
    });
    let plans = plans.unwrap_or_else(|why| {
        fixes.insert(0, say(format!("{} can't be given to your agents.", form::FILE), format!("Mend it: {why}.")));
        Vec::new()
    });
    if plans.iter().any(|p| mine(&p.agent) && !p.is_done()) {
        gaps.push(run("Your agents don't have your last change yet.".into(), APPLY.into()));
    }
    let answer = |agent: &Agent| match plans.iter().find(|p| p.agent.id() == agent.id) {
        Some(plan) if plan.is_done() => plan.cell(),
        Some(_) => cell(Answer::No, "gal apply wasn't run since the last change".to_string()),
        None if agent::Agent::ALL.iter().any(|a| a.id() == agent.id) => cell(Answer::No, "the file can't be read".to_string()),
        None if agent.id == "grok-build" && cursor::is_set_up(root) => cell(Answer::Partly, "only the finished work is checked".to_string()),
        None => cell(Answer::No, "gal can't write it for this agent yet".to_string()),
    };
    Some(Row { name: form::FILE.into(), files: 1, agents: all.iter().map(|a| (a.id.clone(), answer(a))).collect() })
}

/// What can't be read at all comes first: nothing after it counts.
fn broken_files(folder: &Folder, agents: &[Agent], fixes: &mut Vec<Fix>) {
    let mut gone = BTreeMap::new();
    for (path, read) in [(".claude/settings.json", json as fn(&str) -> _), (".claude/settings.local.json", json), (".mcp.json", json), (".codex/config.toml", codex)] {
        match folder.text(path).map(|text| read(&text)) {
            Some(Ok(settings)) => {
                gone.extend(programs(&settings).into_iter().filter_map(|p| folder.wrong(&p).map(|why| (p, why))));
                // In `.mcp.json` a person chooses the names.
                for (name, meant) in if path == ".mcp.json" { Vec::new() } else { spelling::slips(&settings, path.starts_with(".codex")) } {
                    fixes.push(say(format!("{path} has {name}, which its documentation doesn't name."), format!("Is it {meant}? Correct the name, or take it out.")));
                }
            }
            Some(Err(why)) => fixes.push(say(format!("{path} can't be read, so nothing in it counts."), format!("Mend it: {why}."))),
            None => {}
        }
    }
    for (program, (why, to)) in gone {
        fixes.push(say(format!("A hook starts {program}, which {why}."), format!("Put the program {to}, or take the hook out of the settings.")));
    }
    for file in folder.files {
        let path = &file.path;
        if path.ends_with("/SKILL.md") && path.contains("skills/") {
            if let Some(what) = folder.text(path).as_deref().and_then(lacks) {
                fixes.push(say(format!("{path} has no {what}."), "Write both at the top, or your agents can't choose the skill.".into()));
            }
        }
        if agents.iter().any(|a| a.id == CLAUDE) && path.rsplit('/').next() == Some("CLAUDE.md") {
            let text = folder.text(path).unwrap_or_default();
            // So it looks when the line was added to a file whose last line had no end.
            if text.split_whitespace().any(|word| word.len() > "@AGENTS.md".len() && word.ends_with("@AGENTS.md")) && !imports(&text).iter().any(|p| p == "AGENTS.md") {
                fixes.push(say(format!("{path} has @AGENTS.md at the end of another word, so it does nothing."), "Put it on a line of its own.".into()));
            }
            for import in imports(&text) {
                if let Some((why, to)) = folder.wrong(&beside(path, &import)).filter(|_| !import.starts_with(['~', '/'])) {
                    let todo = folder.meant(path, &import).map_or(format!("Put the file {to}, or take @{import} out."), |right| format!("Write @{right} instead: that file is there."));
                    fixes.push(say(format!("{path} pulls in {import}, which {why}."), todo));
                }
            }
        }
    }
}

/// A path as a word that a shell reads as it is.
fn word(path: &str) -> String {
    let plain = path.chars().all(|c| c.is_ascii_alphanumeric() || "._/-".contains(c));
    if plain { path.into() } else { trial::quoted(path) }
}

/// The command that adds the line `@AGENTS.md` to the CLAUDE.md of each of these folders, and makes the file where there is none. The last line of a file may
/// have no end. What is added there is glued to it, and then it does nothing.
fn pull_in(folder: &Folder, folders: &[&str]) -> String {
    let file = |at: &str| if at.is_empty() { "CLAUDE.md".to_string() } else { format!("{at}/CLAUDE.md") };
    let open = folders.iter().any(|at| folder.text(&file(at)).is_some_and(|text| !text.is_empty() && !text.ends_with('\n')));
    let line = if open { r"printf '\n@AGENTS.md\n'" } else { "echo '@AGENTS.md'" };
    match folders {
        [one] => format!("{line} >> {}", word(&file(one))),
        many => format!("for d in {}; do {line} >> \"$d/CLAUDE.md\"; done", many.iter().map(|at| word(at)).collect::<Vec<_>>().join(" ")),
    }
}

/// What lies in one of these is written for another project, or is a part of something else.
const FOR_OTHERS: [&str; 6] = ["template", "templates", "skills", "vendor", "third_party", "fixtures"];

/// The folder of each AGENTS.md that Claude Code should get and doesn't, and why. In a subfolder with a CLAUDE.md of its own somebody has said what Claude Code
/// should know there, and the two may say different things.
fn lost<'a>(folder: &Folder, rows: &'a [(portable::Found, Row)]) -> BTreeMap<&'a str, String> {
    let mut lost = BTreeMap::new();
    for (found, _) in rows.iter().filter(|(found, _)| found.family == "AGENTS.md") {
        let meant = |path: &&String| !path.split('/').any(|part| FOR_OTHERS.contains(&part)) && (!path.contains('/') || pair(folder, path).is_none());
        for path in found.files.iter().filter(meant) {
            let Cell { answer, why } = arrives(folder, CLAUDE, found, path);
            if answer == Answer::No {
                lost.insert(path.trim_end_matches("AGENTS.md").trim_end_matches('/'), why.unwrap_or_default());
            }
        }
    }
    lost
}

/// What your agents don't get, and the shortest way to give it. A file that is written for one agent is no fault for the others, as long as each of them
/// gets some instructions: the table shows it all the same. Nor is a limit that only the agent's maker can lift.
fn missing(folder: &Folder, rows: &[(portable::Found, Row)], agents: &[Agent], fixes: &mut Vec<Fix>) {
    let is = |name: &str| rows.iter().any(|(f, _)| f.family == name && f.files.iter().any(|p| p == name));
    let row = |family: &str| rows.iter().find(|(f, _)| f.family == family).map(|(_, row)| row);
    let answer = |row: &Row, agent: &Agent| row.agents[&agent.id].answer;
    // One sentence for all agents that need the same thing.
    let mut same: Vec<(String, Vec<&str>, Fix)> = Vec::new();
    let mut need = |key: &str, agent, what: String, fix: Fix| match same.iter_mut().find(|(k, ..)| k == key) {
        Some((_, names, _)) => names.push(agent),
        None => same.push((key.into(), vec![agent], Fix { what, ..fix })),
    };
    let instructions: Vec<&Row> = rows.iter().filter(|(f, _)| f.is_instructions()).map(|(_, row)| row).collect();
    let lost = lost(folder, rows);
    let below: Vec<&str> = lost.keys().copied().filter(|at| !at.is_empty()).collect();
    for agent in agents {
        let name = agent.name.as_str();
        let claude = agent.id == CLAUDE;
        let got = instructions.iter().any(|r| answer(r, agent) == Answer::Yes);
        let all_no = !instructions.is_empty() && instructions.iter().all(|r| answer(r, agent) == Answer::No);
        if claude && is("AGENTS.md") && pair(folder, "AGENTS.md") == Some(Pair::Apart) {
            need("joined", name, "read AGENTS.md.".into(), run(String::new(), pull_in(folder, &[""])));
        } else if let Some(why) = lost.get("").filter(|_| claude) {
            let why = why.strip_suffix(" stops it").unwrap_or("A file");
            let what = format!("{}{} keeps Claude Code from AGENTS.md.", why[..1].to_uppercase(), &why[1..]);
            fixes.push(run(what, "echo '@AGENTS.md' > CLAUDE.md".into()));
        } else if let Some(from) = ["CLAUDE.md", ".claude/CLAUDE.md"].into_iter().find(|f| all_no && folder.has(f) && !folder.has("AGENTS.md")) {
            need("shared", name, format!("read {from}."), run(String::new(), format!("mv {from} AGENTS.md && echo '@AGENTS.md' > CLAUDE.md")));
        } else if all_no && (!claude || below.is_empty()) {
            need("none", name, "read any of your instructions.".into(), say(String::new(), "Write what every agent should know in AGENTS.md.".into()));
        } else if agent.id == GEMINI && !got && is("AGENTS.md") {
            fixes.push(say("Gemini CLI reads AGENTS.md only when its settings name it.".into(), "Name it under context.fileName in .gemini/settings.json.".into()));
        }
        if claude && !below.is_empty() {
            let which = if let [one] = below[..] { format!("{one}/AGENTS.md") } else { format!("AGENTS.md in {} folders", below.len()) };
            fixes.push(run(format!("{name} doesn't read {which} by itself."), pull_in(folder, &below)));
        }
        for (from, to, link) in [(".claude/skills/", ".agents/skills", "mkdir -p .agents && ln -s ../.claude/skills .agents/skills"), (".agents/skills/", ".claude/skills", "mkdir -p .claude && ln -s ../.agents/skills .claude/skills")] {
            if row(from).is_some_and(|r| answer(r, agent) == Answer::No) {
                let what = format!("read {}.", from.trim_end_matches('/'));
                let there = folder.root.join(to).exists();
                need(from, name, what, if there { say(String::new(), format!("Move them to {to}, or copy those it needs.")) } else { run(String::new(), link.into()) });
            }
        }
        let others = |wanted: &str| -> Vec<&str> {
            let fits = |(f, r): &&(portable::Found, Row)| f.is_other() && answer(r, agent) == Answer::No && r.agents[&agent.id].why.as_deref() == Some(wanted);
            rows.iter().filter(fits).map(|(_, r)| r.name.as_str()).collect()
        };
        let (import, own) = (others(portable::IMPORT), others(portable::OWN_FILE));
        if !import.is_empty() {
            fixes.push(say(format!("{name} doesn't read {}.", and(&import)), "It can copy that over once, with its own import.".into()));
        }
        if !own.is_empty() {
            fixes.push(say(format!("{name} doesn't read {}.", and(&own)), "It keeps that in files of its own. Write it there too.".into()));
        }
    }
    let same = same.into_iter().map(|(_, names, fix)| Fix { what: format!("{} {} {}", and(&names), if names.len() == 1 { "doesn't" } else { "don't" }, fix.what), ..fix });
    fixes.splice(0..0, same);
}

/// The project's settings for Codex, and the key in them that says how many bytes of instructions it reads. Codex heeds it once the person trusts the project.
const SETTINGS: &str = ".codex/config.toml";
const LIMIT: &str = "project_doc_max_bytes";

/// The command that starts the settings with a line. It adds to the file, so that two such commands one after the other keep both lines.
fn write(line: &str) -> String {
    format!("mkdir -p .codex && echo '{line}' >> {SETTINGS}")
}

/// Since version 0.176, Codex tells its model the names of the skills and not what they are for, unless this is false. Its documentation says so, and we read it in what
/// Codex sends. It matters: with a name that didn't say the task, Codex used a skill in 2 of 8 tries without the description and in 8 of 8 with it (question 024).
const OMIT: &str = "omit_skill_descriptions";

/// Do the settings of the project or of the person ask for the descriptions?
fn described(folder: &Folder) -> bool {
    let home = std::env::var_os("CODEX_HOME").map(PathBuf::from).or_else(|| Some(PathBuf::from(std::env::var_os("HOME")?).join(".codex")));
    let own = home.and_then(|h| fs::read_to_string(h.join("config.toml")).ok());
    // The project's word counts before the person's.
    let asked = [folder.settings(), own].into_iter().flatten().find_map(|t| t.parse::<toml::Table>().ok()?.get("features")?.get(OMIT)?.as_bool());
    asked == Some(false)
}

/// Codex has only the names of the skills to choose by.
fn only_names(folder: &Folder, agents: &[Agent], rows: &mut [(portable::Found, Row)], fixes: &mut Vec<Fix>) {
    let skills = rows.iter_mut().filter(|(f, _)| f.family.ends_with("skills/")).filter_map(|(_, row)| row.agents.get_mut(CODEX));
    let read: Vec<&mut Cell> = skills.filter(|c| c.answer == Answer::Yes).collect();
    if read.is_empty() || described(folder) {
        return;
    }
    for found in read {
        *found = cell(Answer::Partly, "their names only, and not what they are for".to_string());
    }
    if agents.iter().any(|a| a.id == CODEX) {
        let what = "Codex gets the names of your skills, and not what they are for.".to_string();
        let text = folder.settings().unwrap_or_default();
        fixes.push(match () {
            _ if !folder.root.join(SETTINGS).exists() => run(what, write(&format!("features.{OMIT} = false"))),
            _ if text.contains(OMIT) => say(what, format!("Set {OMIT} to false in {SETTINGS}.")),
            _ if text.contains("[features]") => say(what, format!("Add {OMIT} = false to [features] in {SETTINGS}.")),
            _ => say(what, format!("Start {SETTINGS} with features.{OMIT} = false.")),
        });
    }
}

const APPLY: &str = "gal apply";

/// Only Claude Code reads .mcp.json itself. For the others that gal can write, what counts is what stands in their own settings.
fn servers(folder: &Folder, agents: &[Agent], rows: &mut [(portable::Found, Row)], fixes: &mut Vec<Fix>) {
    let Some((_, row)) = rows.iter_mut().find(|(f, _)| f.files.iter().any(|p| p == servers::FILE)) else { return };
    let mut without = Vec::new();
    for one in agent::Agent::ALL.into_iter().filter(|a| *a != agent::Agent::Claude) {
        let all = servers::of(folder.root, one).unwrap_or_default();
        let Some(found) = row.agents.get_mut(one.id()).filter(|_| !all.is_empty()) else { continue };
        let file = one.files().0;
        let text = fs::read_to_string(folder.root.join(file)).unwrap_or_default();
        let theirs: Value = if one == agent::Agent::Codex {
            text.parse::<toml::Table>().ok().and_then(|t| serde_json::to_value(t).ok()).unwrap_or_default()
        } else {
            serde_json::from_str(&text).unwrap_or_default()
        };
        let gone: Vec<_> = all.iter().filter(|(name, _)| theirs[one.servers_key()][name].is_null()).collect();
        *found = match gone.len() {
            0 => cell(Answer::Yes, String::new()),
            n if n == all.len() => cell(Answer::No, format!("its servers aren't in {file}")),
            n => cell(Answer::Partly, format!("{n} of its {} aren't in {file}", apply::count(all.len(), "server"))),
        };
        let Some(agent) = agents.iter().find(|a| a.id == one.id()) else { continue };
        if gone.iter().any(|(_, s)| s.is_ok()) {
            without.push(agent.name.as_str());
        }
        for (name, why) in gone.iter().filter_map(|(name, s)| Some((name, s.as_ref().err()?))) {
            fixes.push(say(format!("{} can't get the tool server {name}.", agent.name), format!("{}{}.", why[..1].to_uppercase(), &why[1..])));
        }
    }
    if !without.is_empty() {
        let get = if without.len() == 1 { "doesn't" } else { "don't" };
        fixes.push(run(format!("{} {get} get the tool servers in {}.", and(&without), servers::FILE), APPLY.into()));
    }
}

/// The way to let Codex read `bytes`, with room to grow. Of 28 public projects that it cut, 27 fit in the largest size here; more than that is a file to shorten.
fn raise(folder: &Folder, bytes: u64) -> Option<Fix> {
    let size = [1 << 16, 1 << 17].into_iter().find(|size| bytes <= *size)?;
    // The command writes a new file, so the folder itself is asked: the walk may have stopped before it saw the settings.
    Some(if !folder.root.join(SETTINGS).exists() {
        run(String::new(), write(&format!("{LIMIT} = {size}")))
    } else if folder.settings().is_some_and(|text| text.contains(LIMIT)) {
        say(String::new(), format!("Set {LIMIT} to {size} in {SETTINGS}."))
    } else {
        say(String::new(), format!("Put {LIMIT} = {size} at the top of {SETTINGS}."))
    })
}

/// What question 008 saw on the agents it started: a limit that cuts a long file, and a file that another one hides.
fn cut_or_hidden(folder: &Folder, agents: &[Agent], rows: &mut [(portable::Found, Row)], fixes: &mut Vec<Fix>) {
    let settings = folder.settings().and_then(|t| t.parse::<toml::Table>().ok()).unwrap_or_default();
    let raised = settings.get(LIMIT).and_then(toml::Value::as_integer).and_then(|n| u64::try_from(n).ok());
    for agent in agents {
        // Codex is the only one here with a limit that we know, and with a way to raise it.
        let view = loading_view(folder.files, Some(&agent.id), raised.filter(|_| agent.id == CODEX));
        let mut mark = |path: &str, found: Cell| {
            let row = rows.iter_mut().find(|(f, r)| r.files == 1 && f.files.iter().any(|p| p == path));
            row.and_then(|(_, r)| r.agents.get_mut(&agent.id)).filter(|c| c.answer > found.answer).into_iter().for_each(|c| *c = found.clone());
        };
        let readings = || view.folders.iter().flat_map(|f| &f.readings);
        if let Some(cut) = readings().flat_map(|r| &r.files).find(|r| r.bytes_read < r.bytes) {
            mark(&cut.path, cell(Answer::Partly, "it is too long, and the end is cut".to_string()));
            let most = readings().map(|r| r.files.iter().map(|f| f.bytes).sum()).max().unwrap_or_default();
            let fix = raise(folder, most).unwrap_or(say(String::new(), "Shorten it, or move parts into the folders they are about.".into()));
            fixes.push(Fix { what: format!("{} is too long for {}: the end never arrives.", cut.path, agent.name), ..fix });
        }
        for hidden in view.hidden.iter().filter(|h| !h.path.ends_with("CLAUDE.md")) {
            mark(&hidden.path, cell(Answer::No, "another file hides it".to_string()));
            fixes.push(say(format!("{} hides {} from {}.", and(&hidden.behind.iter().map(String::as_str).collect::<Vec<_>>()), hidden.path, agent.name), "Join the two, or take one away.".into()));
        }
    }
}
