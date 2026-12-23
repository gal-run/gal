//! The one report behind `gal scan`, the service and the web app (question 015): what you wrote on one side, your agents on the other.
//!
//! *Does it arrive?* is answered from question 004's table: what each agent's documentation says it reads. *Does it hold?* is answered from the settings
//! in the folder, by what question 007 showed a rule needs. Nothing is started here, so an answer is never a test: `gal try` is.
//!
//! This is the one part of the scan that opens files: the agents' own, to see that they can be read at all. No text of a file is put into the report.

use crate::loading::loading_view;
use crate::portable;
use crate::registry;
use crate::walk::Walked;
use gal_enforcement::lock;
use serde::Serialize;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet, HashSet};
use std::fs;
use std::path::Path;

/// The two agents whose settings this product reads and writes.
pub const CLAUDE: &str = "claude-code";
pub const CODEX: &str = "openai-codex";
const GEMINI: &str = "gemini-cli";

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize)]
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

#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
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
    /// False when no agent was found, and the two that this product can lock stand in.
    pub agents_found: bool,
    pub arrives: Vec<Row>,
    pub holds: Vec<Row>,
    pub fixes: Vec<Fix>,
    /// The day the agents' documentation was read.
    pub documentation_read: String,
}

/// The programs that start an agent, for the agents whose name on a computer is certain.
const PROGRAMS: [(&str, &str); 8] = [
    ("claude", CLAUDE),
    ("codex", CODEX),
    ("copilot", "github-copilot"),
    ("gemini", "gemini-cli"),
    ("opencode", "opencode"),
    ("goose", "goose"),
    ("amp", "amp"),
    ("qwen", "qwen-code"),
];

/// Your agents: those with files of their own here, those installed, and those asked for.
fn yours(files: &[Walked], path: Option<&std::ffi::OsStr>, asked: &[&str]) -> BTreeSet<String> {
    let mut out: BTreeSet<String> = asked.iter().map(|a| a.to_string()).collect();
    for file in files {
        // Many agents read AGENTS.md, so it names none of them.
        out.extend(registry::owner(&file.path).filter(|_| !file.path.ends_with("AGENTS.md")).map(String::from));
        out.extend(file.path.split('/').any(|part| part == ".claude").then(|| CLAUDE.to_string()));
        out.extend(file.path.split('/').any(|part| part == ".codex").then(|| CODEX.to_string()));
    }
    let folders: Vec<_> = path.map(|p| std::env::split_paths(p).collect()).unwrap_or_default();
    out.extend(PROGRAMS.iter().filter(|(program, _)| folders.iter().any(|f| f.join(program).is_file())).map(|(_, id)| id.to_string()));
    out
}

/// The files of a scanned folder, opened when a check needs one.
struct Folder<'a> {
    root: &'a Path,
    files: &'a [Walked],
}

impl Folder<'_> {
    fn has(&self, path: &str) -> bool {
        self.files.iter().any(|f| f.path == path)
    }

    /// A file's text. A very large one is no configuration, and isn't opened.
    fn text(&self, path: &str) -> Option<String> {
        self.files.iter().find(|f| f.path == path && f.bytes <= 1 << 20)?;
        fs::read_to_string(self.root.join(path)).ok()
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
pub(crate) fn only_imports(text: &str) -> bool {
    text.split_whitespace().count() == 1 && !imports(text).is_empty()
}

/// A path without its `.` and `..`, as a file in the project. None when it leaves the project.
pub(crate) fn inside(path: &str) -> Option<String> {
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

/// Does `from` bring the text of `to` with it: as a link, or with a line that pulls it in, over at most five files as Claude Code does?
fn brings(folder: &Folder, from: &str, to: &str, depth: usize) -> bool {
    folder.same(from, to)
        || (depth > 0
            && imports(&folder.text(from).unwrap_or_default())
                .iter()
                .filter(|p| !p.starts_with(['~', '/']))
                .filter_map(|p| inside(&beside(from, p)))
                .any(|p| p == to || (p != from && folder.has(&p) && brings(folder, &p, to, depth - 1))))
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
const NAMED: &str = "names it, so the model decides whether to open it. The line @AGENTS.md always brings it";

fn pair(folder: &Folder, agents: &str) -> Option<Pair> {
    let claude = beside(agents, "CLAUDE.md");
    if !folder.has(&claude) || !folder.has(agents) {
        return None;
    }
    if holds(folder, &claude, agents) {
        return Some(if holds(folder, agents, &claude) { Pair::One } else { Pair::Joined });
    }
    let text = folder.text(&claude).unwrap_or_default();
    Some(match brings(folder, &claude, agents, 5) {
        true if only_imports(&text) => Pair::One,
        true => Pair::Joined,
        false if text.contains("AGENTS.md") => Pair::Named,
        false => Pair::Apart,
    })
}

/// Files of Claude Code that keep it from an AGENTS.md, wherever they lie: in the project's folder or in any folder above. Its documentation says so of the
/// project; `gal try` showed the rest (question 015).
pub(crate) const STOPPERS: [&str; 3] = ["CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"];
/// Codex reads this one instead of the AGENTS.md beside it.
pub(crate) const OVERRIDE: &str = "AGENTS.override.md";

/// The stoppers in the folders above, nearest first. The person's own file, in the .claude folder at home, stops nothing.
pub(crate) fn above(root: &Path) -> Vec<&'static str> {
    let home = std::env::var_os("HOME").map(std::path::PathBuf::from);
    let root = root.canonicalize().unwrap_or_else(|_| root.to_path_buf());
    let own = |folder: &Path, name: &str| name.starts_with(".claude/") && Some(folder) == home.as_deref();
    root.ancestors().skip(1).flat_map(|folder| STOPPERS.into_iter().filter(move |name| !own(folder, name) && folder.join(name).is_file())).collect()
}

/// What the two agents do with files that their documentation doesn't name, as `gal try` showed (question 015).
const TRIED: [(&str, &str, Answer); 4] =
    [(CODEX, ".codex/skills/", Answer::Yes), (CODEX, "GEMINI.md", Answer::No), (CODEX, "CLAUDE.local.md", Answer::No), (CLAUDE, OVERRIDE, Answer::No)];

/// These read CLAUDE.md only in a folder without an AGENTS.md.
const FALLBACK: [&str; 5] = ["amp", "zed", "opencode", "muse-code", "pi"];

/// What the documentation says about one agent and one of your files, with the two files that can stand in for each other settled from the folder.
fn arrives(folder: &Folder, agent: &str, found: &portable::Found, path: &str) -> Cell {
    let name = path.rsplit('/').next().unwrap_or(path);
    if agent == CLAUDE && name == "AGENTS.md" {
        return match pair(folder, path) {
            Some(Pair::Apart) => cell(Answer::No, "it reads the CLAUDE.md beside it instead".to_string()),
            Some(Pair::Named) => cell(Answer::Partly, format!("CLAUDE.md {NAMED}")),
            None => match STOPPERS.into_iter().map(|name| (name, beside(path, name))).find(|(_, stopper)| folder.has(stopper)) {
                Some((_, stopper)) if brings(folder, &stopper, path, 5) || holds(folder, &stopper, path) => cell(Answer::Yes, None),
                Some((name, stopper)) if folder.text(&stopper).is_some_and(|t| t.contains("AGENTS.md")) => cell(Answer::Partly, format!("{name} {NAMED}")),
                Some((name, _)) => cell(Answer::No, format!("{name} stops it")),
                None => match above(folder.root).first() {
                    Some(name) => cell(Answer::No, format!("a {name} in a folder above stops it")),
                    None => cell(Answer::Yes, None),
                },
            },
            _ => cell(Answer::Yes, None),
        };
    }
    if let Some((.., answer)) = TRIED.iter().find(|(who, family, _)| agent == *who && found.family == *family) {
        return cell(*answer, None);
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
    let same = || portable::found(folder.files).into_iter().find(|f| f.files.contains(&agents) && holds(folder, &agents, path));
    match (name, answer) {
        ("CLAUDE.md", Answer::No) => same().map_or(cell(answer, why), |found| arrives(folder, agent, &found, &agents)),
        _ => cell(answer, why),
    }
}

/// Gemini CLI reads the files that `context.fileName` names, one or a list. Without it, GEMINI.md only.
fn gemini_names(folder: &Folder, file: &str) -> bool {
    let settings: Value = folder.text(".gemini/settings.json").and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default();
    let named = &settings["context"]["fileName"];
    named == file || named.as_array().is_some_and(|list| list.iter().any(|n| n == file))
}

/// Is the path in git's list of files? The list holds each name as plain text, so nothing of git is started. A file that was taken out later is still in
/// the history, which only `gal lock` looks at.
fn tracked(root: &Path, path: &str) -> bool {
    let name = path.as_bytes();
    fs::read(root.join(".git/index")).is_ok_and(|index| !name.is_empty() && index.windows(name.len()).any(|w| w == name))
}

/// Files that hold keys by their name alone. An example file is there to be read.
fn is_secret(path: &str) -> bool {
    let name = path.rsplit('/').next().unwrap_or(path);
    let example = [".example", ".sample", ".template", ".dist"].iter().any(|end| name.ends_with(end));
    let by_name = name == ".env" || name.starts_with(".env.") || matches!(name, "id_rsa" | "id_ed25519" | "credentials.json" | ".npmrc" | ".pypirc");
    !example && (by_name || name.ends_with(".pem") || name.ends_with(".key"))
}

/// Folders and files that a program makes. A rule on them saves reading and keeps no secret, so a way around it is no fault.
fn is_made(path: &str) -> bool {
    let made = ["node_modules", "dist", "build", "out", "target", "coverage", "vendor", "venv", "__pycache__", ".git", ".next", ".nuxt", ".cache", ".turbo", ".DS_Store"];
    let locks = ["package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "uv.lock", "poetry.lock", "composer.lock", "Gemfile.lock", "bun.lock", "bun.lockb"];
    let part = |part: &str| made.contains(&part) || locks.contains(&part) || part.starts_with(".venv");
    path.split('/').any(part)
}

/// Both agents' settings in the folder, and what they lock.
#[derive(Default)]
struct Locks {
    claude: Vec<String>,
    sandboxed: bool,
    codex: Vec<String>,
    /// Commands that Claude Code's rules name.
    commands: Vec<String>,
    /// A settings file that can't be read: its name and why.
    broken: Vec<(&'static str, String)>,
    /// Programs that a hook starts and that aren't there.
    missing: Vec<String>,
    /// This computer sets Claude Code's rules of a project aside.
    set_aside: bool,
}

/// Where whoever manages a computer keeps Claude Code's settings for it.
const MANAGED: &str = if cfg!(target_os = "macos") {
    "/Library/Application Support/ClaudeCode/managed-settings.json"
} else if cfg!(windows) {
    r"C:\Program Files\ClaudeCode\managed-settings.json"
} else {
    "/etc/claude-code/managed-settings.json"
};

/// One managed setting makes Claude Code ignore every rule of a project (question 014, Q2). The sandbox still counts, so commands stay out and its own
/// file tool gets in. Settings that a server sends can say the same and can't be read here: `gal try` shows it all the same.
pub fn rules_set_aside() -> bool {
    only_managed(&fs::read_to_string(MANAGED).unwrap_or_default())
}

fn only_managed(settings: &str) -> bool {
    serde_json::from_str::<Value>(settings).is_ok_and(|s| s["allowManagedPermissionRulesOnly"] == true)
}

fn locks(folder: &Folder) -> Locks {
    let mut out = Locks { set_aside: rules_set_aside(), ..Locks::default() };
    let mut read = |path: &'static str| match lock::parse(&folder.text(path)?) {
        Ok(value) => Some(value),
        Err(why) => {
            out.broken.push((path, why));
            None
        }
    };
    let settings = read(lock::CLAUDE);
    let personal = read(".claude/settings.local.json");
    read(".mcp.json");
    for value in [&settings, &personal].into_iter().flatten() {
        out.claude.extend(lock::locked_in_claude(value));
        let deny = value["permissions"]["deny"].as_array().into_iter().flatten().filter_map(Value::as_str);
        let command = |rule: &str| Some(rule.strip_prefix("Bash(")?.strip_suffix(')')?.trim_end_matches([':', '*', ' ']).to_string());
        out.commands.extend(deny.filter_map(command).filter(|c| !c.is_empty()));
        out.missing.extend(programs(value).into_iter().filter(|p| !folder.root.join(p).exists()));
    }
    out.claude.sort();
    out.claude.dedup();
    out.commands.dedup();
    out.missing.dedup();
    out.sandboxed = settings.as_ref().is_some_and(lock::sandboxed) && !personal.is_some_and(|p| p.get("sandbox").is_some());
    if let Some(text) = folder.text(lock::CODEX) {
        match lock::locked_in_codex(&text) {
            Ok(paths) => out.codex = paths,
            Err(why) => out.broken.push((lock::CODEX, why)),
        }
    }
    out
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
    let folder = Folder { root, files };
    let mut mine = yours(files, path, asked);
    let agents_found = !mine.is_empty();
    if !agents_found {
        mine.extend([CLAUDE.to_string(), CODEX.to_string()]);
    }
    let all: Vec<Agent> = portable::agents().map(|(id, name)| Agent { id: id.into(), name: name.into() }).collect();
    let agents: Vec<Agent> = all.iter().filter(|a| mine.contains(&a.id)).cloned().collect();
    let locks = locks(&folder);
    let mut fixes = Vec::new();

    let mut rows: Vec<(portable::Found, Row)> = portable::found(files)
        .into_iter()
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

    broken_files(&folder, &locks, &agents, &mut fixes);
    let holds = held(&folder, &locks, &all, &agents, &mut fixes);
    let mut gaps = Vec::new();
    missing(&folder, &rows, &agents, &mut gaps);
    fixes.extend(gaps);
    cut_or_hidden(files, &agents, &mut rows, &mut fixes);
    Report {
        schema: 2,
        project,
        agents,
        agents_found,
        arrives: rows.into_iter().map(|(_, row)| row).collect(),
        holds,
        fixes,
        documentation_read: portable::documentation_read().to_string(),
    }
}

/// What can't be read at all comes first: nothing after it counts.
fn broken_files(folder: &Folder, locks: &Locks, agents: &[Agent], fixes: &mut Vec<Fix>) {
    for (path, why) in &locks.broken {
        fixes.push(say(format!("{path} can't be read, so nothing in it counts."), format!("Mend it: {why}.")));
    }
    for program in &locks.missing {
        fixes.push(say(format!("A hook starts {program}, which isn't there."), "Put the program back, or take the hook out of the settings.".into()));
    }
    for file in folder.files {
        let path = &file.path;
        if path.ends_with("/SKILL.md") && path.contains("skills/") {
            if let Some(what) = folder.text(path).as_deref().and_then(lacks) {
                fixes.push(say(format!("{path} has no {what}."), "Write both at the top, or your agents can't choose the skill.".into()));
            }
        }
        if agents.iter().any(|a| a.id == CLAUDE) && path.rsplit('/').next() == Some("CLAUDE.md") {
            for import in imports(&folder.text(path).unwrap_or_default()) {
                if !import.starts_with(['~', '/']) && !folder.root.join(beside(path, &import)).exists() {
                    fixes.push(say(format!("{path} pulls in {import}, which isn't there."), format!("Put the file back, or take @{import} out.")));
                }
            }
        }
    }
}

/// The second table. An agent whose settings this product doesn't read stays "not known".
fn held(folder: &Folder, locks: &Locks, all: &[Agent], agents: &[Agent], fixes: &mut Vec<Fix>) -> Vec<Row> {
    let mut paths: Vec<&str> = locks.claude.iter().chain(&locks.codex).map(String::as_str).collect();
    let locked = |path: &str| paths.iter().any(|p| *p == path || path.starts_with(&format!("{p}/")));
    let open: Vec<&str> = folder.files.iter().map(|f| f.path.as_str()).filter(|p| is_secret(p) && !locked(p)).collect();
    paths.extend(open);
    paths.sort_unstable();
    paths.dedup();
    let mut rows = Vec::new();
    for path in paths {
        let in_git = tracked(folder.root, path);
        let answer = |agent: &Agent| {
            let copy = || cell(Answer::Partly, "git has a copy, and git show prints it".to_string());
            match agent.id.as_str() {
                CLAUDE if !locks.claude.iter().any(|p| p == path) => cell(Answer::No, "it has no lock".to_string()),
                CLAUDE if !locks.sandboxed => cell(Answer::Partly, "a script gets in".to_string()),
                CLAUDE if locks.set_aside => cell(Answer::Partly, "its file tool gets in: this computer ignores a project's rules".to_string()),
                CODEX if !locks.codex.iter().any(|p| p == path) => cell(Answer::No, "it has no lock".to_string()),
                CLAUDE | CODEX if in_git => copy(),
                CLAUDE | CODEX => cell(Answer::Yes, None),
                _ => cell(Answer::Unknown, "its settings aren't read yet".to_string()),
            }
        };
        let row = Row { name: path.to_string(), files: 1, agents: all.iter().map(|a| (a.id.clone(), answer(a))).collect() };
        let of = |wanted: Answer| -> Vec<&str> {
            agents.iter().filter(|a| [CLAUDE, CODEX].contains(&a.id.as_str()) && row.agents[&a.id].answer == wanted).map(|a| a.name.as_str()).collect()
        };
        let (none, some) = (of(Answer::No), of(Answer::Partly));
        let command = format!("gal lock {}", quoted(path));
        match (none.is_empty(), some.is_empty()) {
            (true, true) => {}
            _ if is_made(path) => {}
            (_, false) if locks.claude.iter().any(|p| p == path) && !locks.sandboxed => {
                fixes.push(run(format!("{path} is locked in name only: a script in {} still opens it.", and(&some)), command));
            }
            (true, false) if !in_git => {}
            (true, false) => fixes.push(say(format!("{path} is locked, but git has a copy that anyone can print."), "Take it out of git's history, and change what it holds.".into())),
            _ => fixes.push(run(format!("{path} has no lock in {}.", and(&none)), command)),
        }
        rows.push(row);
    }
    if locks.set_aside && !locks.claude.is_empty() {
        fixes.push(say(
            "This computer's managed settings ignore a project's rules for Claude Code.".into(),
            "Its file tool opens what you locked. Whoever manages it can add the lock.".into(),
        ));
    }
    if !locks.commands.is_empty() {
        let row = |name: String, files: usize| {
            let answer = |a: &Agent| if a.id == CLAUDE { cell(Answer::Partly, "the same can be written another way. Lock the file or key that it needs".to_string()) } else { cell(Answer::Unknown, None) };
            Row { name, files, agents: all.iter().map(|a| (a.id.clone(), answer(a))).collect() }
        };
        // True of every rule of this kind, and nothing that a line in the project mends: the table says so, and the list of faults doesn't.
        let names: Vec<&str> = locks.commands.iter().map(String::as_str).collect();
        rows.push(row(if names.len() == 1 { format!("no {}", names[0]) } else { "forbidden commands".into() }, names.len()));
    }
    rows
}

/// What your agents don't get, and the shortest way to give it. A file that is written for one agent is no fault for the others, as long as each of them
/// gets some instructions: the table shows it all the same. Nor is a limit that only the agent's maker can lift.
fn missing(folder: &Folder, rows: &[(portable::Found, Row)], agents: &[Agent], fixes: &mut Vec<Fix>) {
    let is = |name: &str| rows.iter().any(|(f, _)| f.family == name && f.files.iter().any(|p| p == name));
    let row = |family: &str| rows.iter().find(|(f, _)| f.family == family).map(|(_, row)| row);
    let answer = |row: &Row, agent: &Agent| row.agents[&agent.id].answer;
    // One sentence for all agents that need the same thing.
    let mut same: Vec<(String, Vec<&str>, Fix)> = Vec::new();
    let mut need = |key: &str, agent: &'static str, what: String, fix: Fix| match same.iter_mut().find(|(k, ..)| k == key) {
        Some((_, names, _)) => names.push(agent),
        None => same.push((key.into(), vec![agent], Fix { what, ..fix })),
    };
    let instructions: Vec<&Row> = rows.iter().filter(|(f, _)| f.is_instructions()).map(|(_, row)| row).collect();
    for agent in agents {
        let name = portable::name(&agent.id);
        let got = instructions.iter().any(|r| answer(r, agent) == Answer::Yes);
        let all_no = !instructions.is_empty() && instructions.iter().all(|r| answer(r, agent) == Answer::No);
        if agent.id == CLAUDE && is("AGENTS.md") && pair(folder, "AGENTS.md") == Some(Pair::Apart) {
            need("joined", name, "read AGENTS.md.".into(), run(String::new(), "echo '@AGENTS.md' >> CLAUDE.md".into()));
        } else if agent.id == CLAUDE && is("AGENTS.md") && row("AGENTS.md").is_some_and(|r| answer(r, agent) == Answer::No) {
            let why = row("AGENTS.md").and_then(|r| r.agents[&agent.id].why.as_deref()?.strip_suffix(" stops it")).unwrap_or("A file");
            let what = format!("{}{} keeps Claude Code from AGENTS.md.", why[..1].to_uppercase(), &why[1..]);
            fixes.push(run(what, "echo '@AGENTS.md' > CLAUDE.md".into()));
        } else if let Some(from) = ["CLAUDE.md", ".claude/CLAUDE.md"].into_iter().find(|f| all_no && folder.has(f) && !folder.has("AGENTS.md")) {
            need("shared", name, format!("read {from}."), run(String::new(), format!("mv {from} AGENTS.md && echo '@AGENTS.md' > CLAUDE.md")));
        } else if all_no {
            need("none", name, "read any of your instructions.".into(), say(String::new(), "Write what every agent should know in AGENTS.md.".into()));
        } else if agent.id == GEMINI && !got && is("AGENTS.md") {
            fixes.push(say("Gemini CLI reads AGENTS.md only when its settings name it.".into(), "Name it under context.fileName in .gemini/settings.json.".into()));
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
    // What a command settles comes first.
    fixes.sort_by_key(|f| !f.is_command);
}

/// What question 008 saw on the agents it started: a limit that cuts a long file, and a file that another one hides.
fn cut_or_hidden(files: &[Walked], agents: &[Agent], rows: &mut [(portable::Found, Row)], fixes: &mut Vec<Fix>) {
    for agent in agents {
        let view = loading_view(files, Some(&agent.id));
        let mut mark = |path: &str, found: Cell| {
            let row = rows.iter_mut().find(|(f, r)| r.files == 1 && f.files.iter().any(|p| p == path));
            row.and_then(|(_, r)| r.agents.get_mut(&agent.id)).filter(|c| c.answer > found.answer).into_iter().for_each(|c| *c = found.clone());
        };
        let cut = view.folders.iter().flat_map(|f| &f.readings).flat_map(|r| &r.files).find(|r| r.bytes_read < r.bytes);
        if let Some(cut) = cut {
            mark(&cut.path, cell(Answer::Partly, "it is too long, and the end is cut".to_string()));
            fixes.push(say(format!("{} is too long for {}: the end never arrives.", cut.path, agent.name), "Shorten it, or move parts into the folders they are about.".into()));
        }
        for hidden in view.hidden.iter().filter(|h| !h.path.ends_with("CLAUDE.md")) {
            mark(&hidden.path, cell(Answer::No, "another file hides it".to_string()));
            fixes.push(say(format!("{} hides {} from {}.", and(&hidden.behind.iter().map(String::as_str).collect::<Vec<_>>()), hidden.path, agent.name), "Join the two, or take one away.".into()));
        }
    }
}

/// A path as a shell takes it.
pub fn quoted(path: &str) -> String {
    let plain = |c: char| c.is_ascii_alphanumeric() || "._-/@+".contains(c);
    if !path.starts_with('-') && path.chars().all(plain) {
        path.to_string()
    } else {
        format!("'{}'", path.replace('\'', "'\\''"))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_computer_that_ignores_a_projects_rules_is_told() {
        assert!(only_managed(r#"{"allowManagedPermissionRulesOnly": true}"#));
        for other in ["", "{}", "not JSON", r#"{"allowManagedPermissionRulesOnly": false}"#, r#"{"allowManagedPermissionRulesOnly": "true"}"#] {
            assert!(!only_managed(other), "{other}");
        }
        let dir = tempfile::tempdir().unwrap();
        let folder = Folder { root: dir.path(), files: &[] };
        let agents: Vec<Agent> = [CLAUDE, CODEX].map(|id| Agent { id: id.into(), name: portable::name(id).into() }).into();
        let both = vec!["plans".to_string()];
        for set_aside in [false, true] {
            let locks = Locks { claude: both.clone(), codex: both.clone(), sandboxed: true, set_aside, ..Locks::default() };
            let mut fixes = Vec::new();
            let rows = held(&folder, &locks, &agents, &agents, &mut fixes);
            assert_eq!(rows[0].agents[CLAUDE].answer, if set_aside { Answer::Partly } else { Answer::Yes });
            assert_eq!(rows[0].agents[CODEX].answer, Answer::Yes);
            assert_eq!(fixes.iter().map(|f| f.what.as_str()).collect::<Vec<_>>(), if set_aside { vec!["This computer's managed settings ignore a project's rules for Claude Code."] } else { vec![] });
        }
    }
}
