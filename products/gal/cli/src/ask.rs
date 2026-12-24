//! `gal ask`: one request, as a question that is worked out for it (question 031).
//!
//! An agent is a query, repeated: a question to the model, and what follows from the answer. An agent that sends everything that ever happened with each question
//! reads more with every step. Here gal works the question out anew for each request, from the project's items and the list of what happened: the rules for the
//! places that the request names, the last requests in a few lines, and the tools that the rules leave. The agent carries it out, and `gal follow` decides what
//! follows from each action, as always.
//!
//! It asks only when it is surprised (parts 8 to 10). What a program can find out isn't asked: which part of the project a request is about. The model answers with
//! every step at once, and is asked again only if one of them went wrong. It thinks little, and more only when that wasn't enough.

use crate::agent::Agent;
use crate::apply::count;
use crate::company;
use crate::find::{self, Part};
use crate::finish;
use crate::follow::{histories, real};
use crate::form::{self, Decision, Event, Item};
use crate::guide;
use crate::record::{sum, Record};
use crate::table::{clean, colour, paint};
use crate::walk::{walk, Limits};
use serde_json::{json, Value};
use std::collections::{HashMap, HashSet};
use std::io::{BufRead, BufReader, IsTerminal, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

const USAGE: &str = "gal ask: asks Claude Code for one thing, with a question that holds what this needs and no more

  gal ask \"REQUEST\"         ask for one thing
  gal ask                   ask for one thing after another
  gal ask --show \"REQUEST\"  show the question, and send nothing

  --model NAME              the model
  -- MORE                   everything after this goes to Claude Code, such as -- --permission-mode acceptEdits

It works out each question from .agents/rules.gal, from what you wrote for Claude Code, and from what happened before.
It doesn't send tool servers.
What Claude Code may do stays with its own permissions and your rules.";

/// What the agent is told about its work. The rest of the question comes from the project.
const WORDS: &str = "You are a coding agent. You work with your tools in the project's folder, which is where you are now. Do what is asked, and no more. Don't look around first, and don't run checks that nobody asked for: this project has its own.

Answer with every step at once: all calls of tools that the work needs, in the order in which they have to happen. They run one after another. A file that is shown here can be changed without reading it first. You are asked again only if a call goes wrong or if you want to see what it gives. So if your calls finish the work when they go well, begin the answer with `Done:` and one or two sentences for the person who asked, as if they had gone well. If you have to see something first, ask for all of it at once, and leave `Done:` out. If you aren't sure, don't think about it for long: try the likeliest, and run what shows whether it was right.

What a tool gives you is kept for a few steps only: if you will need something from it later, say it in one short sentence.";
/// The tools of a question, and what each of them does. A tool that the rules always refuse stays out.
const TOOLS: [(&str, &str); 4] = [("Read", "read"), ("Edit", "write"), ("Write", "write"), ("Bash", "run")];
/// The last requests take up so many letters at most, however long the list is. So a question doesn't grow.
const BEFORE: usize = 1500;
const ONE_BEFORE: usize = 300;
/// So much of the files that a request is about goes along, and so many names of files beside them.
const FILES: usize = 6000;
const NAMES: usize = 60;
/// A long request is asked in stretches. The next one gets the last steps whole and one line for each step before.
/// A new question has to be stored by the maker, and an old one is read again with every step. At list prices the first costs 1.25 times a token's price and
/// the second a tenth. A stretch ends when reading again has cost as much as a new question does: so this costs at most twice what it would if the end were known.
const STORE: f64 = 1.25;
const AGAIN: f64 = 0.1;
/// Tokens for a letter, and for the tools that Claude Code describes in every question.
const LETTER: f64 = 0.3;
const DESCRIBED: f64 = 2600.0;
const WHOLE: usize = 3;
/// Letters of one output, of what the agent said in one step, and of all the lines.
const OUTPUT: usize = 8000;
const SAID: usize = 460;
const LINES: usize = 16_000;
/// More stretches than this for one request means that it doesn't come to an end.
const MOST: usize = 100;
/// For a request that names no file: so many letters of the likeliest parts of the project, from the first so many, and the names of some others.
const LIKELY: usize = 14_000;
const FIRST: usize = 10;
const OTHERS: usize = 40;
/// A part goes whole if it weighs at least so much of what the likeliest one does.
const NEAR: f64 = 0.5;
/// A file up to this length goes whole.
const SHORT: usize = 4_000;
/// A longer file isn't looked into, and neither is more than this of a project.
const LONGEST: u64 = 400_000;
const ALL: u64 = 12_000_000;
/// How much it thinks. The next one comes when so many questions didn't bring it to an end and the last one went wrong too.
const THINKS: [&str; 3] = ["low", "medium", "high"];
const ENOUGH: usize = 5;
/// With this the agent says that its calls finish the work if they go well.
const DONE: &str = "Done:";
/// Claude Code's documented settings for leaving out the guidance that `guide` puts into the question. Every control stays on.
const OFF: [(&str, &str); 2] = [("CLAUDE_CODE_DISABLE_CLAUDE_MDS", "1"), ("CLAUDE_CODE_DISABLE_AUTO_MEMORY", "1")];

/// What may stand behind `--` without a word on what the agent may read.
const HARMLESS: [&str; 9] = ["--permission-mode", "--effort", "--model", "--fallback-model", "--allowedTools", "--allowed-tools", "--max-turns", "--max-budget-usd", "--append-system-prompt"];

/// How long the maker stores a question, also documented. Whoever has set one of these has decided.
const KEEPS: [&str; 3] = ["FORCE_PROMPT_CACHING_5M", "ENABLE_PROMPT_CACHING_1H", "CLAUDE_CODE_PROMPT_CACHE_TTL"];

struct Asker {
    root: PathBuf,
    items: Vec<Item>,
    /// Those of a company whose rules this computer follows. None if they don't count now, and then nothing counts as open.
    company: Option<Vec<Item>>,
    list: Option<PathBuf>,
    model: Option<String>,
    more: Vec<String>,
}

/// What the agent did in one step, for the next stretch.
#[derive(Default)]
struct Step {
    said: String,
    did: String,
    gave: String,
}

/// What one request used.
#[derive(Default)]
struct Used {
    questions: usize,
    read: u64,
    dollars: f64,
}

pub fn run(args: Vec<String>) -> i32 {
    let (mut request, mut show, mut model, mut more) = (None, false, None, Vec::new());
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--show" => show = true,
            // Claude Code starts this after an action, see `stretch`.
            "--touched" => return touched(),
            "--model" => model = args.next(),
            "--" => more.extend(args.by_ref()),
            other if other.starts_with('-') || request.is_some() => {
                eprintln!("gal ask: {other} isn't expected here. A request stands in quotes.\n{USAGE}");
                return 2;
            }
            _ => request = Some(arg),
        }
    }
    let asked = Asker::new(model, more).and_then(|asker| match request {
        Some(request) if show => asker.question(&request, &[]).map(|q| println!("{}\n\nTools: {}\n\n{q}", asker.words(), asker.tools().join(", "))),
        Some(request) => asker.ask(&request),
        None => asker.one_after_another(),
    });
    asked.map_or_else(
        |why| {
            eprintln!("gal ask: {why}.");
            1
        },
        |()| 0,
    )
}

impl Asker {
    fn new(model: Option<String>, more: Vec<String>) -> Result<Self, String> {
        let here = real(&std::env::current_dir().map_err(|e| e.to_string())?);
        let file = here.ancestors().map(|f| f.join(form::FILE)).find(|f| f.is_file());
        let (root, items) = match &file {
            None => (here, Vec::new()),
            Some(file) => {
                let root = here.ancestors().find(|f| f.join(form::FILE).is_file()).unwrap_or(&here).to_path_buf();
                let text = std::fs::read_to_string(file).map_err(|e| format!("{}: {}", form::FILE, e.kind()))?;
                let items = form::in_force(form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?);
                // Without this, the agent would never hear of the rules.
                if !Record::read(&root)?.has(Agent::Claude) {
                    return Err("Claude Code doesn't follow the rules of this project yet. Run gal apply first".into());
                }
                (root, items)
            }
        };
        let list = histories().map(|f| f.join(format!("asked-{}.gal", sum(&root.to_string_lossy()))));
        let company = company::counts().ok().map(|set| set.map(|s| form::in_force(s.items)).unwrap_or_default());
        Ok(Asker { root, items, company, list, model, more })
    }

    /// The question for one request: the rules for the places that it names, what happened before, and the request.
    fn question(&self, request: &str, steps: &[Step]) -> Result<String, String> {
        let (mut parts, happened, mut places) = (Vec::new(), self.happened()?, places(request));
        let (mut likely, mut others) = (Vec::new(), Vec::new());
        // "Make it faster" is about what the last request touched, and "Prices are rounded in the wrong way" about the part that does it.
        if places.is_empty() {
            let last = happened.iter().rposition(|e| e.effect.as_deref() == Some("prompt")).unwrap_or(0);
            places.extend(happened[last..].iter().filter(|e| e.allowed).filter_map(|e| e.target.clone()));
            (likely, others) = self.likely(request, &places);
        }
        let about: Vec<String> = places.iter().chain(likely.iter().map(|p| &p.file)).cloned().collect();
        let rules = self.guidance(&about);
        if !rules.is_empty() {
            parts.push(format!("Rules of this project for what you will touch:\n{}", rules.iter().map(|r| format!("- {r}\n")).collect::<String>()));
        }
        let beside = self.beside(&places);
        if !beside.is_empty() {
            parts.push(format!("Files that are there now: {}\n", beside.join(", ")));
        }
        parts.extend(self.files(&places));
        if !likely.is_empty() {
            let shown: String = likely.iter().map(|p| format!("{}{}{}\n```\n{}\n```\n", p.file, if p.name.is_empty() { "" } else { ": " }, p.name, p.text)).collect();
            parts.push(format!("Parts of the project that this may be about, the likeliest first:\n{shown}"));
        }
        if !others.is_empty() {
            let mut files: Vec<(&str, Vec<&str>)> = Vec::new();
            for part in &others {
                match files.iter_mut().find(|(f, _)| *f == part.file) {
                    Some((_, names)) => names.push(&part.name),
                    None => files.push((&part.file, vec![&part.name])),
                }
            }
            parts.push(format!("Parts that are less likely, by file:\n{}", files.iter().map(|(f, names)| format!("{f}: {}\n", names.join("; ")).replace(": \n", "\n")).collect::<String>()));
        }
        let before = before(&happened);
        if !before.is_empty() {
            parts.push(format!("What happened before, the last one at the end:\n{before}"));
        }
        // The request comes last, as it was written. Nothing before it needs a heading if there is nothing before it.
        parts.push(if parts.is_empty() { request.into() } else { format!("Do this now:\n{request}") });
        parts.extend(begun(steps));
        Ok(parts.join("\n"))
    }

    /// What is the same in every question: how to work, and what is always in force.
    fn words(&self) -> String {
        let always = self.items.iter().filter(|i| i.on.is_none() && i.when.is_empty()).filter_map(|i| i.word().filter(|(w, _)| *w == "say")?.1.as_str());
        let always: String = always.map(|t| format!("- {t}\n")).collect();
        let texts = [WORDS.into(), if always.is_empty() { always } else { format!("Rules of this project:\n{always}") }, guide::always(&self.root, self.with_user())];
        texts.into_iter().filter(|t| !t.is_empty()).collect::<Vec<_>>().join("\n\n")
    }

    /// Whoever leaves the user's own settings out with `-- --setting-sources project` leaves the user's instructions out too.
    fn with_user(&self) -> bool {
        self.more.iter().position(|m| m == "--setting-sources").and_then(|i| self.more.get(i + 1)).is_none_or(|s| s.split(',').any(|s| s == "user"))
    }

    /// Everything that is for these places, from the items and from what people wrote for Claude Code.
    fn guidance(&self, places: &[String]) -> Vec<String> {
        let mut all = self.rules_for(places);
        all.extend(guide::here(&self.root, self.with_user(), places));
        all
    }

    /// What the items say about these places. A rule that depends on what happened comes when it applies, from `gal follow`.
    fn rules_for(&self, places: &[String]) -> Vec<String> {
        let mut rules: Vec<String> = Vec::new();
        for item in self.items.iter().filter(|i| i.when.is_empty()) {
            let (Some(on), Some(("say", Value::String(text)))) = (&item.on, item.word()) else { continue };
            let part = |key: &str| on.get(key).and_then(Value::as_str);
            let about_files = matches!(part("effect"), None | Some("read" | "write"));
            if about_files && part("target").is_some_and(|t| places.iter().any(|p| form::fits(t, p))) && !rules.contains(text) {
                rules.push(text.clone());
            }
        }
        rules
    }

    /// The names in the folders of these places.
    fn beside(&self, places: &[String]) -> Vec<String> {
        let mut names = Vec::new();
        let folders: std::collections::BTreeSet<&Path> = places.iter().filter_map(|p| Path::new(p).parent()).collect();
        for folder in folders {
            let mut here: Vec<String> = std::fs::read_dir(self.root.join(folder)).into_iter().flatten().flatten().map(|f| folder.join(f.file_name()).to_string_lossy().into_owned()).collect();
            here.retain(|name| !hidden(name));
            here.sort();
            names.extend(here);
        }
        if names.len() > NAMES {
            let more = names.len() - NAMES;
            names.truncate(NAMES);
            names.push(format!("and {more} more"));
        }
        names
    }

    /// The files that are named, as they are now, if the rules let the agent read them and if they aren't long.
    fn files(&self, places: &[String]) -> Vec<String> {
        let (mut room, mut out, settings) = (FILES, Vec::new(), guide::settings(&self.root, self.with_user()));
        for place in places.iter().filter(|p| !hidden(p)) {
            let path = real(&self.root.join(place));
            let Some(seen) = path.strip_prefix(&self.root).ok().map(|p| p.to_string_lossy().into_owned()) else { continue };
            let small = path.is_file() && path.metadata().is_ok_and(|m| m.len() <= room as u64);
            if !small || [&seen, place].iter().any(|p| !self.may_be_read(p) || !guide::reads_freely(&self.root, &settings, p)) {
                continue;
            }
            if let Ok(text) = std::fs::read_to_string(&path) {
                room -= text.len();
                out.push(format!("{place} is now:\n{}\n", text.trim_end()));
            }
        }
        out
    }

    /// The parts of the project that a request without a place is likely to be about, and the next ones. Not from the files that go along anyway.
    fn likely(&self, request: &str, places: &[String]) -> (Vec<Part>, Vec<Part>) {
        let (settings, mut left) = (guide::settings(&self.root, self.with_user()), ALL);
        // What git leaves out was built from the rest or is nobody else's business.
        let named: Option<HashSet<PathBuf>> = finish::named(&self.root).map(|all| all.into_iter().collect());
        let files = walk(&self.root, Limits::default()).map(|w| w.files).unwrap_or_default();
        let made = |f: &str| f.ends_with(".lock") || f.contains(".min.") || f.contains("-lock.") || f.ends_with(".map");
        let (mut all, mut texts) = (Vec::new(), HashMap::new());
        for file in files.into_iter().filter(|f| named.as_ref().is_none_or(|n| n.contains(Path::new(&f.path))) && f.bytes <= LONGEST && !hidden(&f.path) && !made(&f.path) && !places.contains(&f.path)) {
            let path = self.root.join(&file.path);
            // A link leads to a file that is here under its own name too.
            if file.bytes > left || path.is_symlink() || !self.may_be_read(&file.path) || !guide::reads_freely(&self.root, &settings, &file.path) {
                continue;
            }
            // What isn't text can't be read as such.
            let Ok(text) = std::fs::read_to_string(path) else { continue };
            left -= file.bytes;
            all.extend(find::parts(&file.path, &text));
            texts.insert(file.path, text);
        }
        let ranked = find::ranked(all, request);
        let best = ranked.first().map_or(0.0, |(weight, _)| *weight);
        let (mut whole, mut others, mut room): (Vec<Part>, Vec<Part>, usize) = (Vec::new(), Vec::new(), LIKELY);
        for (n, (weight, part)) in ranked.into_iter().enumerate() {
            if whole.iter().any(|w| w.file == part.file && w.name.is_empty()) {
                continue;
            }
            // Of a short file, all of it says more than its parts.
            let all = texts.get(&part.file).filter(|t| t.len() <= SHORT).map(|t| Part { file: part.file.clone(), name: String::new(), text: t.trim_end().into() });
            let part = all.unwrap_or(part);
            if n < FIRST && weight >= best * NEAR && part.text.len() <= room {
                room -= part.text.len();
                whole.push(part);
            } else if others.len() < OTHERS && weight >= best * NEAR / 2.0 && !others.contains(&part) {
                others.push(part);
            }
        }
        (whole, others)
    }

    /// Whether the work can end with its last action. Not if somebody wants a word with the agent after an action or at the end: a program of anybody, a plugin
    /// or a rule. Then Claude Code asks once more, as it does by itself.
    fn nobody_waits(&self) -> bool {
        let waits = |item: &Item| {
            let effect = item.on.as_ref().and_then(|on| on.get("effect")).and_then(Value::as_str);
            let told_later = !item.when.is_empty() || !matches!(effect, None | Some("read" | "write"));
            effect == Some("finish") || told_later && item.word().is_some_and(|(word, _)| word != "decide")
        };
        let more = self.more.iter().any(|m| m.starts_with("--settings") || m.starts_with("--plugin"));
        !more && !self.items.iter().any(waits) && !guide::settings(&self.root, self.with_user()).iter().any(|(_, one)| guide::waits(one))
    }

    /// Whether somebody has said how much the agent should think.
    fn thinks_as_told(&self) -> bool {
        let set = |item: &Item| item.word().is_some_and(|(word, v)| word == "set" && v.get("effort").is_some());
        self.more.iter().any(|m| m.starts_with("--effort")) || std::env::var_os("CLAUDE_CODE_EFFORT_LEVEL").is_some() || self.items.iter().any(set) || self.in_settings(&["effortLevel", "modelSettings"])
    }

    /// Whether Claude Code's settings name one of these.
    fn in_settings(&self, keys: &[&str]) -> bool {
        guide::settings(&self.root, self.with_user()).iter().any(|(_, one)| keys.iter().any(|k| one.get(k).is_some()))
    }

    /// A file goes into a question only if no rule has anything against reading it, also a rule that waits for something to happen.
    fn may_be_read(&self, place: &str) -> bool {
        let open = |items: &[Item], place: String| {
            let event = Event { by: "model".into(), effect: Some("read".into()), target: Some(place), allowed: true, ..Event::default() };
            items.iter().filter(|i| i.on.is_some()).all(|item| {
                let always = Item { when: Default::default(), ..item.clone() };
                form::decide(&[(&always, &always.at_start())], &|_, _| None, Some(&event)) == Decision::Allow
            })
        };
        // Options for Claude Code can close a file too.
        let told = self.more.iter().filter(|m| m.starts_with('-')).all(|m| HARMLESS.contains(&m.split('=').next().unwrap_or_default()));
        let company = self.company.as_ref().is_some_and(|items| company::names_of(&self.root, place).into_iter().all(|name| open(items, name)));
        told && company && open(&self.items, place.into())
    }

    fn tools(&self) -> Vec<&'static str> {
        let never = |effect: &str| {
            self.items.iter().any(|i| {
                let all = i.when.is_empty() && i.on.as_ref().is_some_and(|on| on.len() == 1 && on.get("effect").and_then(Value::as_str) == Some(effect));
                all && i.word().is_some_and(|(w, v)| w == "decide" && v.as_str().and_then(Decision::read) == Some(Decision::Deny))
            })
        };
        TOOLS.iter().filter(|(_, effect)| !never(effect)).map(|(tool, _)| *tool).collect()
    }

    fn happened(&self) -> Result<Vec<Event>, String> {
        let text = self.list.as_ref().and_then(|l| std::fs::read_to_string(l).ok()).unwrap_or_default();
        form::steps(&text).map(|(events, _)| events)
    }

    fn one_after_another(&self) -> Result<(), String> {
        let (person, mut line) = (std::io::stdin().is_terminal(), String::new());
        loop {
            if person {
                print!("\n{} ", paint("\u{203a}", "1", colour()));
                std::io::stdout().flush().map_err(|e| e.to_string())?;
            }
            line.clear();
            if std::io::stdin().lock().read_line(&mut line).map_err(|e| e.to_string())? == 0 {
                return Ok(());
            }
            // A request that failed doesn't end the others.
            if let Some(Err(why)) = Some(line.trim()).filter(|l| !l.is_empty()).map(|l| self.ask(l)) {
                eprintln!("gal ask: {why}.");
            }
        }
    }

    fn ask(&self, request: &str) -> Result<(), String> {
        let person = |effect: &str, result: &str| Event { by: "person".into(), effect: Some(effect.into()), result: Some(result.into()), allowed: true, ..Event::default() };
        let (mut events, mut used, mut steps, mut thinks) = (vec![person("prompt", request)], Used::default(), Vec::new(), 0);
        let mut answer = None;
        for _ in 0..MOST {
            answer = self.stretch(&self.question(request, &steps)?, &mut steps, &mut events, &mut used, &mut thinks)?;
            if answer.is_some() {
                break;
            }
        }
        let text = answer.ok_or(format!("{} steps, and it isn't done. Ask for a smaller part of it", steps.len()))?;
        println!("\n{}\n", text.lines().map(clean).collect::<Vec<_>>().join("\n"));
        println!("{}", paint(&format!("{}, {} tokens read, ${:.4}", count(used.questions, "question"), thousands(used.read), used.dollars), "2", colour()));
        events.push(Event { by: "model".into(), ..person("say", &text) });
        self.keep(events)
    }

    /// Asks once and lets the agent work for a few steps. Gives its answer, or nothing if it isn't done yet.
    fn stretch(&self, question: &str, steps: &mut Vec<Step>, events: &mut Vec<Event>, used: &mut Used, thinks: &mut usize) -> Result<Option<String>, String> {
        // What was told already, so that a rule for a place comes once, when the agent gets there. Beside it are the marks for `touched`.
        let told = histories().map(|f| f.join(format!("asked-{}.told", std::process::id())));
        let mut claude = Command::new("claude");
        claude.current_dir(&self.root).envs(OFF).args(["-p", "--output-format", "stream-json", "--verbose", "--strict-mcp-config", "--disable-slash-commands"]);
        // What a question holds is stored for five minutes and not for an hour, which costs less. Nobody asks for it later than that.
        if !KEEPS.iter().any(|name| std::env::var_os(name).is_some()) && !self.in_settings(&["promptCacheTtl"]) {
            claude.env(KEEPS[0], "1");
        }
        claude.args(["--system-prompt", &self.words(), "--tools", &self.tools().join(",")]);
        if let (Some(told), Ok(gal)) = (&told, std::env::current_exe()) {
            let _ = std::fs::remove_file(told);
            let _ = std::fs::remove_file(told.with_extension(MARKS));
            crate::follow::add_to(told, question)?;
            let command = format!("'{}' ask --touched", gal.to_string_lossy().replace('\'', "'\\''"));
            let hook = json!([{"hooks": [{"type": "command", "command": command}]}]);
            claude.env(TOLD, told).args(["--settings", &json!({"hooks": {"PostToolUse": hook, "PostToolBatch": hook}}).to_string()]);
        }
        if !self.thinks_as_told() {
            claude.args(["--effort", THINKS[*thinks]]);
        }
        claude.args(self.model.iter().flat_map(|m| ["--model", m])).args(&self.more).stdin(Stdio::piped()).stdout(Stdio::piped());
        let mut started = claude.spawn().map_err(|e| format!("Claude Code didn't start: {}", e.kind()))?;
        // Through its input, so that a request that starts with a dash is a request.
        started.stdin.take().ok_or("Claude Code has no input")?.write_all(question.as_bytes()).map_err(|e| format!("Claude Code doesn't listen: {}", e.kind()))?;
        let words = self.words();
        let new = |steps: &[Step]| DESCRIBED + LETTER * (words.len() + question.len() + begun(steps).map_or(0, |b| b.len())) as f64;
        let mark = |word: &str| told.as_ref().map_or(Ok(()), |t| crate::follow::add_to(&t.with_extension(MARKS), &format!("{word}\n")));
        let (mut answer, mut seen, mut again, mut ends, mut asked, mut harder) = (None, String::new(), 0.0, false, 0, false);
        let free = self.nobody_waits();
        for line in BufReader::new(started.stdout.take().ok_or("Claude Code has no output")?).lines() {
            let Ok(said) = serde_json::from_str::<Value>(&line.map_err(|e| e.to_string())?) else { continue };
            let parts = said["message"]["content"].as_array().map_or(&[][..], Vec::as_slice);
            match said["type"].as_str() {
                Some("assistant") => {
                    let id = said["message"]["id"].as_str().unwrap_or_default();
                    if id != seen {
                        (used.questions, asked, seen) = (used.questions + 1, asked + 1, id.into());
                        let read: f64 = ["input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"].iter().filter_map(|k| said["message"]["usage"][k].as_f64()).sum();
                        let fresh = new(steps);
                        again += AGAIN * (read - fresh).max(0.0);
                        if !ends && again >= STORE * fresh {
                            mark(ENDS)?;
                            ends = true;
                        }
                        steps.push(Step::default());
                    }
                    let Some(step) = steps.last_mut() else { continue };
                    for part in parts {
                        if let Some(text) = part["text"].as_str() {
                            step.said.push_str(text);
                        } else if part["type"] == "tool_use" {
                            if let Some(id) = part["id"].as_str().filter(|_| free && step.said.trim_start().starts_with(DONE)) {
                                mark(&format!("{LAST} {id}"))?;
                            }
                            step.did.push_str(&format!("{}; ", self.show_action(part, events)));
                        }
                    }
                }
                Some("user") => {
                    for back in parts.iter().filter(|p| p["type"] == "tool_result") {
                        let text = words_of(&back["content"]);
                        if let Some(step) = steps.last_mut() {
                            step.gave.push_str(&format!("{}\n", cut(&text, OUTPUT)));
                        }
                        if back["is_error"] != true {
                            continue;
                        }
                        // Little thought wasn't enough. What was tried goes along into the next question.
                        if asked >= ENOUGH && !ends && *thinks + 1 < THINKS.len() && !self.thinks_as_told() {
                            mark(ENDS)?;
                            (ends, harder) = (true, true);
                        }
                        // The action didn't happen, so it isn't in the list of what was written.
                        if let Some(e) = events.iter_mut().find(|e| e.target.is_some() && e.result.as_deref() == back["tool_use_id"].as_str()) {
                            e.allowed = false;
                        }
                        println!("  {}", paint(&clean(&short(text.lines().last().unwrap_or("it didn't work"), 110)), "33", colour()));
                    }
                }
                Some("result") => answer = Some(said),
                _ => {}
            }
        }
        let ended = started.wait().map_err(|e| e.to_string())?;
        let marks = told.map(|t| (std::fs::read_to_string(t.with_extension(MARKS)).unwrap_or_default(), std::fs::remove_file(t.with_extension(MARKS)), std::fs::remove_file(t)).0).unwrap_or_default();
        let answer = answer.ok_or(format!("Claude Code stopped before it answered ({ended})"))?;
        let number = |m: &Value| ["inputTokens", "cacheReadInputTokens", "cacheCreationInputTokens"].iter().filter_map(|k| m[k].as_u64()).sum::<u64>();
        used.read += answer["modelUsage"].as_object().map_or(0, |all| all.values().map(number).sum());
        used.dollars += answer["total_cost_usd"].as_f64().unwrap_or_default();
        let text = answer["result"].as_str().unwrap_or_default();
        let said = |text: &str| Ok(Some(text.trim_start().strip_prefix(DONE).unwrap_or(text).trim().into()));
        match answer["terminal_reason"].as_str() {
            // Somebody else's hook can end the work too. Then it has ended.
            Some("hook_stopped") if marked(&marks, OVER) => said(steps.last().map_or("", |s| s.said.as_str())),
            Some("hook_stopped") if marked(&marks, ANEW) => {
                *thinks += usize::from(harder);
                Ok(None)
            }
            _ if answer["is_error"] == true => Err(format!("Claude Code says: {}", clean(&short(text, 300)))),
            _ => said(text),
        }
    }

    /// One line for what the agent does. A file that it writes goes into the list.
    fn show_action(&self, tool: &Value, events: &mut Vec<Event>) -> String {
        let input = &tool["input"];
        let (did, what) = match tool["name"].as_str() {
            Some("Read") => ("reads", input["file_path"].as_str()),
            Some("Write") => ("writes", input["file_path"].as_str()),
            Some("Edit") => ("changes", input["file_path"].as_str()),
            Some("Bash") => ("runs", input["command"].as_str()),
            other => (other.unwrap_or("does"), None),
        };
        let what = what.unwrap_or_default();
        let what = Path::new(what).strip_prefix(&self.root).map_or(what.to_string(), |p| p.to_string_lossy().into_owned());
        let line = format!("{did} {}", short(&what, 100));
        println!("  {}", clean(&line));
        if matches!(did, "writes" | "changes") {
            events.push(Event { by: "model".into(), effect: Some("write".into()), target: Some(what), result: tool["id"].as_str().map(String::from), allowed: true, ..Event::default() });
        }
        line
    }

    /// Only this computer's own user can read the list.
    fn keep(&self, events: Vec<Event>) -> Result<(), String> {
        let Some(list) = &self.list else { return Ok(()) };
        // What a tool call was called means nothing later.
        let lines: String = events.into_iter().map(|e| form::step(&if e.target.is_some() { Event { result: None, ..e } } else { e })).collect();
        crate::follow::add_to(list, &lines)
    }
}

/// Where `touched` finds what the agent was told already, and beside it one mark in a line.
const TOLD: &str = "GAL_ASK_TOLD";
const MARKS: &str = "marks";
/// `stretch` marks each call that the agent called its last, and that a new question is cheaper from here.
const LAST: &str = "last";
const ENDS: &str = "ends";
/// `touched` marks each call that went well, and how it ended the work.
const WENT: &str = "went";
const OVER: &str = "over";
const ANEW: &str = "anew";

fn marked(marks: &str, word: &str) -> bool {
    marks.lines().any(|l| l == word)
}

/// Claude Code starts this after each action that went well, and once after all actions of one answer.
fn touched() -> i32 {
    let told = std::env::var_os(TOLD).map(PathBuf::from);
    let (Some(told), Ok(call)) = (told, serde_json::from_reader::<_, Value>(std::io::stdin().lock())) else { return 0 };
    let file = told.with_extension(MARKS);
    let mark = |word: &str| crate::follow::add_to(&file, &format!("{word}\n")).is_ok();
    if call["hook_event_name"] == "PostToolBatch" {
        let marks = std::fs::read_to_string(&file).unwrap_or_default();
        let ids: Vec<&str> = call["tool_calls"].as_array().into_iter().flatten().map(|c| c["tool_use_id"].as_str().unwrap_or_default()).collect();
        let all = |word: &str| !ids.is_empty() && ids.iter().all(|id| marked(&marks, &format!("{word} {id}")));
        let end = if all(LAST) && all(WENT) { OVER } else { ANEW };
        if (end == OVER || marked(&marks, ENDS)) && mark(end) {
            println!("{}", json!({"continue": false, "stopReason": if end == OVER { "It is done." } else { "gal asks anew from here." }}));
        }
        return 0;
    }
    // The rules for a place that the request didn't name come when the agent gets there, each one once. Then it hasn't heard everything yet, so this isn't its last call.
    let new = Asker::new(None, Vec::new()).map(|asker| {
        let place = call["tool_input"]["file_path"].as_str().and_then(|p| real(Path::new(p)).strip_prefix(&asker.root).ok().map(|p| p.to_string_lossy().into_owned()));
        let known = std::fs::read_to_string(&told).unwrap_or_default();
        place.map_or(String::new(), |p| asker.guidance(&[p]).into_iter().filter(|t| !known.contains(t.as_str())).map(|t| format!("- {t}\n")).collect())
    });
    match new {
        Ok(new) if new.is_empty() => {
            mark(&format!("{WENT} {}", call["tool_use_id"].as_str().unwrap_or_default()));
        }
        Ok(new) if crate::follow::add_to(&told, &new).is_ok() => {
            println!("{}", json!({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": format!("Rules of this project for this place:\n{new}")}}));
        }
        _ => {}
    }
    0
}

/// What was done for this request so far: a line for each step, and the last steps whole. The newest lines stay if there is no room for all.
fn begun(steps: &[Step]) -> Option<String> {
    let (before, last) = steps.split_at(steps.len().saturating_sub(WHOLE));
    let line = |s: &Step| [short(&s.said, SAID), s.did.trim_end_matches("; ").into()].iter().filter(|t| !t.is_empty()).map(String::as_str).collect::<Vec<_>>().join(" | ");
    let mut room = LINES;
    let mut lines: Vec<String> = before.iter().rev().map(|s| format!("- {}\n", line(s))).take_while(|l| {
        let there_is = l.len() <= room;
        room = room.saturating_sub(l.len());
        there_is
    }).collect();
    if lines.len() < before.len() {
        lines.push(format!("- ({} steps before these)\n", before.len() - lines.len()));
    }
    lines.reverse();
    let whole: String = last.iter().map(|s| format!("- {}\nIt gave:\n{}\n", line(s), s.gave.trim_end())).collect();
    (!steps.is_empty()).then(|| format!("\nYou have begun this already. These are your steps so far, the last one at the end:\n{}{whole}\nGo on from here. Don't do again what is done.", lines.concat()))
}

/// The text of what a tool gave.
fn words_of(content: &Value) -> String {
    let parts = content.as_array().map_or(&[][..], Vec::as_slice);
    content.as_str().map_or_else(|| parts.iter().filter_map(|p| p["text"].as_str()).collect::<Vec<_>>().join("\n"), String::from)
}

/// The start and the end of a long text.
fn cut(text: &str, most: usize) -> String {
    let all = text.chars().count();
    if all <= most {
        return text.into();
    }
    let half = most / 2;
    format!("{}\n[{} letters left out]\n{}", text.chars().take(half).collect::<String>(), all - 2 * half, text.chars().skip(all - half).collect::<String>())
}

/// What in a request looks like a file: `src/a.js`, "docs/", `package.json`.
fn places(request: &str) -> Vec<String> {
    let words = request.split(|c: char| c.is_whitespace() || "\"'`(),;<>".contains(c)).map(|w| w.trim_end_matches(['.', ':', '!', '?']));
    words.filter(|w| (w.contains('/') || w.contains('.')) && !w.contains("://") && w.chars().any(char::is_alphanumeric)).map(form::place).collect()
}

/// A name with a dot in front often holds a secret, and is seldom what a request is about.
fn hidden(place: &str) -> bool {
    place.split('/').any(|part| part.starts_with('.'))
}

/// The last requests that fit, each with what was written and answered.
fn before(events: &[Event]) -> String {
    let mut asked: Vec<String> = Vec::new();
    for e in events.iter().filter(|e| e.allowed) {
        let result = || short(e.result.as_deref().unwrap_or_default(), ONE_BEFORE);
        match (e.effect.as_deref(), asked.last_mut()) {
            (Some("prompt"), _) => asked.push(format!("- Asked: {}\n", result())),
            (Some("write"), Some(one)) => {
                let line = format!("  Written: {}\n", e.target.as_deref().unwrap_or_default());
                if !one.contains(&line) {
                    one.push_str(&line);
                }
            }
            (Some("say"), Some(one)) => one.push_str(&format!("  Answered: {}\n", result())),
            _ => {}
        }
    }
    let mut room = BEFORE;
    let fits = asked.iter().rev().take_while(|one| {
        let there_is = one.len() <= room;
        room = room.saturating_sub(one.len());
        there_is
    });
    let mut last: Vec<&str> = fits.map(String::as_str).collect();
    last.reverse();
    last.concat()
}

/// The start of a text, on one line.
fn short(text: &str, most: usize) -> String {
    let line = text.split_whitespace().collect::<Vec<_>>().join(" ");
    if line.chars().count() <= most { line } else { line.chars().take(most - 1).collect::<String>() + "\u{2026}" }
}

fn thousands(n: u64) -> String {
    let digits = n.to_string();
    digits.chars().enumerate().flat_map(|(i, c)| (i > 0 && (digits.len() - i) % 3 == 0).then_some(',').into_iter().chain([c])).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn step(effect: &str, target: Option<&str>, result: Option<&str>) -> Event {
        Event { by: "model".into(), effect: Some(effect.into()), target: target.map(String::from), result: result.map(String::from), allowed: true, ..Event::default() }
    }

    #[test]
    fn a_request_names_places() {
        assert_eq!(places("Write `src/007.js`. It reads (docs/a.md), package.json and ./b/../c.ts!"), ["src/007.js", "docs/a.md", "package.json", "c.ts"]);
        assert!(places("Make it faster... and see https://example.com/a.js").is_empty());
    }

    #[test]
    fn a_question_does_not_grow() {
        let one = |n: usize| [step("prompt", None, Some(&format!("Request {n} {}", "x".repeat(900)))), step("write", Some("a.js"), None), step("write", Some("a.js"), None), step("say", None, Some("Done."))];
        let short = before(&(0..3).flat_map(one).collect::<Vec<_>>());
        let long = before(&(0..500).flat_map(one).collect::<Vec<_>>());
        assert!(short.contains("Request 0") && long.contains("Request 499") && !long.contains("Request 400"));
        assert!(long.len() <= BEFORE && long.matches("Written: a.js").count() == long.matches("Asked").count());
    }

    #[test]
    fn what_was_refused_is_not_told_as_written() {
        let refused = Event { allowed: false, ..step("write", Some("secret.js"), None) };
        assert!(!before(&[step("prompt", None, Some("a")), refused]).contains("secret"));
    }

    #[test]
    fn a_long_request_goes_on_with_its_last_steps_and_a_line_for_each_before() {
        let step = |n: usize| Step { said: format!("Found {n}."), did: format!("reads src/{n}.js; "), gave: format!("output {n} {}", "x".repeat(5000)) };
        assert!(begun(&[]).is_none());
        let ten = begun(&(0..10).map(step).collect::<Vec<_>>()).unwrap();
        assert!((0..10).all(|n| ten.contains(&format!("- Found {n}. | reads src/{n}.js\n"))));
        assert!(!ten.contains("output 6") && ten.contains("output 7") && ten.contains("output 9"));
        let many = begun(&(0..2000).map(step).collect::<Vec<_>>()).unwrap();
        assert!(many.len() < LINES + WHOLE * (OUTPUT + 700) && many.contains("steps before these") && many.contains("Found 1999."));
        assert_eq!(cut("abcdefgh", 4), "ab\n[4 letters left out]\ngh");
    }

    #[test]
    fn numbers_and_texts_can_be_read() {
        assert_eq!([thousands(7), thousands(1234), thousands(1234567)], ["7", "1,234", "1,234,567"]);
        assert_eq!(short("a\n  b", 9), "a b");
        assert_eq!(short("abcdef", 4), "abc\u{2026}");
    }
}
