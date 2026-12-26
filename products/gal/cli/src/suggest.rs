//! `gal suggest`: from a line that somebody wrote to a rule that holds (question E007).
//!
//! A program that looks for fixed words recognized none of 450 real passages. A model finds many, and sometimes reads a line in another way than it was meant. So a
//! model only proposes here. gal tries each proposal on actions that break it, on actions that don't, and on ordinary ones. What fails goes back once, with
//! everything that was wrong and what was right (question H001). A person reads what is left and takes what they meant.

use crate::agent::Agent;
use crate::apply::{self, count};
use crate::follow::{self, histories, is_a_name, real, PROGRAMS};
use crate::form::{self, Decision, Event, Item, FINISH};
use crate::past::{self, Stopped};
use crate::record::sum;
use crate::register::{self, Decided};
use crate::second::{self, Asked};
use crate::table::{clean, colour, paint};
use crate::walk::{walk, Limits};
use crate::watch;
use crate::worth;
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::time::Duration;

mod conflicts;
mod usual;

const USAGE: &str = "usage: gal suggest [FOLDER] [--with AGENT] [--model NAME]
       gal suggest [FOLDER] --usual
       gal suggest [FOLDER] --from REGISTER
       gal suggest [FOLDER] --take 1,3 [--owner NAME] [--until DAY]
       gal suggest [FOLDER] --worth
       gal suggest [FOLDER] --conflicts

Reads what you wrote for your agents and suggests rules for the lines that can hold by themselves.
With --from it reads the decisions of your risk register instead, and each rule keeps their number,
owner and last day. Nothing changes until you take one: then it goes into .agents/rules.gal, and gal apply gives it to
your agents.

  --usual       shows ready rules for what is in the project, such as its keys, its tests and what brings it
                out. It asks no model and sends nothing
  --with AGENT  who is asked: claude or codex. Default: the one that is installed
  --model NAME  the model
  --from FILE   a table (CSV), JSON or an OSCAL plan of actions, or the https address of one. A key for
                it is taken from GAL_REGISTER_TOKEN
  --take 1,3    put these into .agents/rules.gal, or --take all
  --owner NAME  who decided it
  --until DAY   until when it counts, such as 2027-03-01
  --worth       asks a model that doesn't see your lines what it would choose, and shows which of them it needs
  --conflicts   shows pairs of your lines that can't both be followed, as a model reads them

Without --usual and --take, it sends these files to the agent's model, as the agent does itself, with the
names of your files and the commands of your project. With --conflicts it sends the lines of those files
and of the AGENTS.md, CLAUDE.md and GEMINI.md in your subfolders.";

/// The files whose lines are for every agent or for one of them. Rules of Claude Code in `.claude/rules` come too.
const FILES: [&str; 5] = ["AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"];
/// So many letters go into one question. A longer text goes into several, which are asked at the same time.
const LETTERS: usize = 24_000;
const NAMES: usize = 200;
/// So much of each file that says how the project is built goes into a question.
const SAYS: usize = 6_000;
/// Each proposal is also asked about so much of what the agents did here lately.
const DONE: usize = 1_000;
pub(crate) const LATE: Duration = Duration::from_secs(300);

const WORDS: &str = r#"People wrote lines for coding agents. You turn each line that asks something of an agent into the lightest rule that a program can hold. You only propose. A program tries your rule, and a person decides.

For each such line choose one of these:
- "hold": an action of the agent, or a file at the end of its work, shows whether the line was broken, and no judgement is needed.
- "check": a command of the project shows it. Name it in "program". Only commands from the list you get.
- "moment": it matters only for some files, and nothing can hold it. It is told once the agent has read or written one of them.
- "missing": it could hold if one thing were said: a number, a list or a moment. Put the question into "ask", in simple words.
- "known": a file of the project that you see here says the same, so an agent finds it by itself. Give that file and the exact words in "seen".
- "advice": nothing shows whether it was followed.
Leave out lines that only explain, if no file of the project says the same.

A rule has these parts:
- "on": the action. "effect" is run (a command), read, write, connect (a host) or finish (the end of the work, where files are looked at as they are). "target" is the command, the file as seen from the project's folder, or the host. * stands for any text, also across folders. "text" is a regular expression for what is written or stands in the file.
- "after": only once something like this happened in the session, with effect, target and result. "just" is the same for the last action alone.
- "decide": "deny", or "ask" if a person should decide each time.
- "say": what is wanted instead, for the agent, short, in the language of the line.
For "check" leave out "on". For "moment" give only "after" and "say".

Prefer finish with a target and a text for what files must not hold, because a file can be written in many ways. Use write if the change itself is wrong, such as in a folder that nobody edits. For a command, start the target with the program's name and end it with *, so that it fits with other options too.
A rule about reading or writing a file also holds for a command that names the file, and a rule about a command for each command in a line. So don't say the same twice. Use as few rules for a line as you can.
Never make a rule wider than the line. If the line has an exception, the rule must leave it alone.

For each rule give "breaks", two or three actions that it must refuse, and "keeps", two or three that look alike and are fine. An action has effect and target, and for write and finish the text. With "after" or "just", put into "before" what happens first."#;

/// A line of a file, as the person wrote it.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub(crate) struct Line {
    file: String,
    number: usize,
    text: String,
    /// Whose decision it is, if it comes from a register.
    #[serde(default)]
    decided: Option<Decided>,
}

/// What a model says about one line.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(default)]
struct Said {
    file: String,
    line: usize,
    r#as: String,
    on: Option<Map<String, Value>>,
    after: Option<Map<String, Value>>,
    just: Option<Map<String, Value>>,
    decide: Option<String>,
    say: Option<String>,
    program: Option<String>,
    ask: Option<String>,
    seen: Option<Seen>,
    breaks: Vec<Action>,
    keeps: Vec<Action>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(default)]
struct Seen {
    file: String,
    words: String,
}

/// An action that a rule is tried on.
#[derive(Debug, Clone, Default, Serialize, Deserialize, PartialEq)]
#[serde(default)]
struct Action {
    effect: String,
    target: Option<String>,
    text: Option<String>,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    before: Vec<Action>,
}

/// What holds one line: rules that did what they say in every trial.
#[derive(Debug, Clone, Serialize, Deserialize)]
struct Suggestion {
    line: Line,
    rules: Vec<Rule>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Rule {
    /// The item as the format writes it.
    item: String,
    /// The name and the command of a program of the project, if the rule needs one.
    program: Option<(String, String)>,
    breaks: Vec<Action>,
    keeps: Vec<Action>,
}

impl Suggestion {
    /// It is told at its moment, so it needn't stand in the file too.
    fn is_told(&self) -> bool {
        self.rules.iter().all(|r| r.item.starts_with("[[guidance]]"))
    }
}

/// Everything that came out for a project. It is kept so that a person can take some of it later.
#[derive(Debug, Default, Serialize, Deserialize)]
struct Found {
    lines: usize,
    holds: Vec<Suggestion>,
    missing: Vec<(Line, String)>,
    known: Vec<(Line, String)>,
    advice: Vec<Line>,
    /// What a model proposed and gal threw out, with the reason.
    failed: Vec<(Line, String)>,
    /// The register that was read in place of the project's own texts.
    #[serde(default)]
    register: Option<String>,
    /// Ready rules, and no model.
    #[serde(default)]
    usual: bool,
}

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut with, mut model, mut from, mut take, mut owner, mut until, mut worth, mut usual, mut conflicts) = (None, None, None, None, None, None, None, false, false, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--with" => match args.next().as_deref().and_then(Agent::read).filter(|a| matches!(a, Agent::Claude | Agent::Codex)) {
                Some(agent) => with = Some(agent),
                None => {
                    eprintln!("gal suggest: --with needs claude or codex");
                    return 2;
                }
            },
            "--model" => model = args.next(),
            "--from" => from = args.next(),
            "--take" => take = args.next(),
            "--owner" => owner = args.next(),
            "--until" => until = args.next(),
            "--worth" => worth = true,
            "--conflicts" => conflicts = true,
            "--usual" => usual = true,
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal suggest: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let root = real(&folder.map_or_else(|| std::env::current_dir().unwrap_or_default(), |f: PathBuf| std::env::current_dir().unwrap_or_default().join(f)));
    if (worth || conflicts) && (take.is_some() || from.is_some() || worth == conflicts) {
        eprintln!("gal suggest: --worth and --conflicts are about the lines that you wrote, so each goes alone, without --take and --from");
        return 2;
    }
    if usual && (conflicts || worth || take.is_some() || from.is_some() || with.is_some() || model.is_some()) {
        eprintln!("gal suggest: --usual asks nobody, so it goes alone. Take what you like with gal suggest --take 1,2");
        return 2;
    }
    let done = match take {
        _ if worth => weigh(&root, with, model.as_deref()),
        _ if conflicts => conflicts::find(&root, with, model.as_deref(), colour()),
        _ if usual => ready(&root),
        Some(which) => put(&root, &which, owner, until),
        None => suggest(&root, with, model.as_deref(), from.as_deref()),
    };
    done.map_or_else(
        |why| {
            eprintln!("gal suggest: {why}.");
            1
        },
        |text| {
            print!("{text}");
            0
        },
    )
}

/// Which of the lines an agent needs.
fn weigh(root: &Path, with: Option<Agent>, model: Option<&str>) -> Result<String, String> {
    let project = Project::read(root)?;
    let agent = project.reader(with, None)?;
    let weighed = worth::weigh(&project, agent, model, &crate::scan::project(root), colour())?;
    worth::note(root);
    Ok(weighed)
}

/// Asks for proposals, tries them, and shows what is left.
fn suggest(root: &Path, with: Option<Agent>, model: Option<&str>, from: Option<&str>) -> Result<String, String> {
    let mut project = Project::read(root)?;
    let mut place = None;
    if let Some(from) = from {
        let (name, entries, over) = register::read(from)?;
        if over > 0 {
            eprintln!("{} of {name} ended before today, so {} left out.", count(over, "decision"), if over == 1 { "it is" } else { "they are" });
        }
        project.lines = entries.into_iter().map(|e| Line { file: name.clone(), number: e.number, text: format!("{}: {}", e.decided.r#ref, e.text), decided: Some(e.decided) }).collect();
        place = Some(name);
    }
    let agent = project.reader(with, place.as_deref())?;
    let shape = shape();
    let asked = Asked { words: WORDS, shape: &shape, model, most: LATE };
    let ask = |question: &str| -> Result<(Vec<Said>, Option<f64>), String> {
        let (said, cost) = second::answer(agent, &asked, question)?;
        let lines = said["lines"].as_array().ok_or("the answer has no lines")?;
        Ok((lines.iter().filter_map(|one| serde_json::from_value(without_null(one.clone())).ok()).collect(), cost))
    };
    let (mut found, cost) = project.sort(&ask)?;
    found.register = place;
    keep(root, &found)?;
    let cost = cost.map_or(String::new(), |c| format!(", ${c:.2} at list prices"));
    Ok(show(&crate::scan::project(root), &found, Lately::of(root, &found).as_ref(), colour()) + &paint(&format!("Asked {}{cost}.\n", agent.name()), "2", colour()))
}

/// Ready rules for what is in the project. What its rules hold already isn't offered again.
fn ready(root: &Path) -> Result<String, String> {
    let project = Project::read(root)?;
    let mut found = Found { usual: true, holds: usual::all(&project), ..Found::default() };
    let is_there = |rule: &Rule| form::read(&format!("{}\n[end]\n", rule.item)).is_ok_and(|new| new.iter().all(|item| is_in(&project.items, item)));
    let still: Vec<Item> = project.items.iter().filter(|item| !item.is_over()).cloned().collect();
    let is_held = |rule: &Rule| is_there(rule) || (rule.program.is_none() && rule.breaks.iter().all(|action| would(root, &still, action).is_ok_and(|d| d > Decision::Allow)));
    found.holds.iter_mut().for_each(|one| one.rules.retain(|rule| !is_held(rule)));
    found.holds.retain(|one| !one.rules.is_empty());
    keep(root, &found)?;
    Ok(show(&crate::scan::project(root), &found, Lately::of(root, &found).as_ref(), colour()))
}

/// Whether one of these says the same already. One whose last day is over doesn't.
fn is_in(items: &[Item], new: &Item) -> bool {
    items.iter().any(|old| !old.is_over() && old.says_the_same(new))
}

/// Writes them down for `--take`.
fn keep(root: &Path, found: &Found) -> Result<(), String> {
    let kept = kept(root)?;
    fs::create_dir_all(kept.parent().unwrap_or(root)).and_then(|()| fs::write(&kept, json!(found).to_string())).map_err(|e| format!("{}: {}", kept.display(), e.kind()))
}

/// What the agents did here lately, and where each proposal would have stepped in: by its number, and that of the rule in it. It isn't kept.
struct Lately {
    did: usize,
    stopped: BTreeMap<(usize, usize), Vec<Stopped>>,
}

impl Lately {
    /// None if nobody knows what they did, or if it was nothing.
    fn of(root: &Path, found: &Found) -> Option<Self> {
        let all = found.holds.iter().enumerate().flat_map(|(n, one)| one.rules.iter().enumerate().map(move |(k, rule)| ((n, k), rule)));
        let (which, items): (Vec<_>, Vec<Item>) = all.filter(|(_, rule)| rule.program.is_none()).filter_map(|(at, rule)| Some((at, form::read(&format!("{}\n[end]\n", rule.item)).ok()?.pop()?))).unzip();
        let past = past::seen(root, &items, &[Agent::Claude, Agent::Codex], watch::DAYS, DONE).ok().filter(|past| past.did > 0)?;
        Some(Lately { did: past.did, stopped: past.stopped.into_iter().map(|(n, all)| (which[n], all)).collect() })
    }
}

/// What was read: lines of the project, or decisions of a register.
fn what(n: usize, register: Option<&str>) -> String {
    register.map_or_else(|| format!("{} for your agents", count(n, "line")), |name| format!("{} of {}", count(n, "decision"), clean(name)))
}

/// Where the suggestions of a project lie until a person takes them: names and lines of the project, so not in it.
fn kept(root: &Path) -> Result<PathBuf, String> {
    Ok(histories().ok_or("there is no home folder to keep the suggestions in")?.with_file_name("suggested").join(format!("{}.json", sum(&root.to_string_lossy()))))
}

/// A model fills in every part that it leaves open with null.
fn without_null(value: Value) -> Value {
    match value {
        Value::Object(map) => Value::Object(map.into_iter().filter(|(_, v)| !v.is_null()).map(|(k, v)| (k, without_null(v))).collect()),
        Value::Array(all) => Value::Array(all.into_iter().map(without_null).collect()),
        other => other,
    }
}

/// An object with all of these parts.
pub(crate) fn all(parts: Value) -> Value {
    let names: Vec<String> = parts.as_object().map(|p| p.keys().cloned().collect()).unwrap_or_default();
    json!({ "type": "object", "properties": parts, "required": names, "additionalProperties": false })
}

/// What the answer has to look like. Codex wants every part named as needed, so what can be left out can be null.
fn shape() -> Value {
    let open = |mut one: Value| {
        one["type"] = json!([one["type"], "null"]);
        one
    };
    let text = json!({ "type": "string" });
    let maybe = open(text.clone());
    let pattern = |last: &str| open(all(json!({ "effect": maybe, "target": maybe, last: maybe })));
    let action = json!({ "effect": text, "target": maybe, "text": maybe });
    let mut whole = action.clone();
    whole["before"] = json!({ "type": "array", "items": all(action) });
    let actions = json!({ "type": "array", "items": all(whole) });
    let line = json!({
        "file": text, "line": { "type": "integer" },
        "as": { "type": "string", "enum": ["hold", "check", "moment", "missing", "known", "advice"] },
        "on": pattern("text"), "after": pattern("result"), "just": pattern("result"),
        "decide": maybe, "say": maybe, "program": maybe, "ask": maybe,
        "seen": open(all(json!({ "file": text, "words": text }))),
        "breaks": actions, "keeps": actions,
    });
    all(json!({ "lines": { "type": "array", "items": all(line) } }))
}

/// What a question can tell about a project.
pub(crate) struct Project {
    root: PathBuf,
    pub(crate) lines: Vec<Line>,
    files: Vec<String>,
    /// The commands with which the project checks itself, by a short name.
    commands: BTreeMap<String, String>,
    /// The files that say how the project is built, with what is in them.
    says: Vec<(String, String)>,
    /// What the project's rules hold already.
    items: Vec<Item>,
}

/// Asks a model, and gives what it said about the lines, and what that cost.
type Ask<'a, T> = &'a (dyn Fn(&str) -> Result<(Vec<T>, Option<f64>), String> + Sync);

/// The files whose lines are for agents, of those that the project has.
fn for_all(files: &[String]) -> impl Iterator<Item = String> + '_ {
    let rules = files.iter().filter(|f| f.starts_with(".claude/rules/") && !f.starts_with(".claude/rules/gal/") && f.ends_with(".md"));
    FILES.into_iter().map(String::from).chain(rules.cloned())
}

/// The lines of these files that say something. A line that two files share is read once.
fn read_lines(root: &Path, files: impl Iterator<Item = String>) -> Vec<Line> {
    let mut lines: Vec<Line> = Vec::new();
    for file in files {
        let path = root.join(&file);
        // One text under two names is one text.
        if path.symlink_metadata().map_or(true, |m| m.is_symlink()) {
            continue;
        }
        let Ok(text) = fs::read_to_string(&path) else { continue };
        for (n, line) in text.lines().enumerate().filter(|(_, l)| l.chars().any(char::is_alphanumeric)) {
            if !lines.iter().any(|l| l.text == line.trim() && l.file != file) {
                lines.push(Line { file: file.clone(), number: n + 1, text: line.trim().into(), decided: None });
            }
        }
    }
    lines
}

impl Project {
    fn read(root: &Path) -> Result<Self, String> {
        let files: Vec<String> = walk(root, Limits::default()).map_err(|e| format!("can't read {}: {}", root.display(), e.kind()))?.files.iter().map(|f| f.path.clone()).collect();
        let lines = read_lines(root, for_all(&files));
        let says: Vec<(String, String)> = ["package.json", "Makefile", "pyproject.toml", "Cargo.toml", "go.mod", "justfile"]
            .into_iter()
            .filter_map(|name| Some((name.to_string(), fs::read_to_string(root.join(name)).ok()?)))
            .collect();
        let items = match fs::read_to_string(root.join(form::FILE)) {
            Ok(text) => form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?,
            Err(_) => Vec::new(),
        };
        Ok(Project { root: root.into(), commands: commands(&says, &files), lines, files, says, items })
    }

    /// Who reads the lines, if there are any.
    fn reader(&self, with: Option<Agent>, register: Option<&str>) -> Result<Agent, String> {
        if self.lines.is_empty() {
            return Err(format!("there is nothing for agents in {}. It looks for {} and .claude/rules. gal suggest --usual needs none of them", self.root.display(), FILES.join(", ")));
        }
        let agent = with.or_else(|| second::installed(Agent::Claude)).ok_or("it needs Claude Code or Codex to read your lines, and neither is installed here")?;
        eprintln!("{} reads {}\u{2026}", agent.name(), what(self.lines.len(), register));
        Ok(agent)
    }

    /// Every line goes to one of the lists.
    fn sort(&self, ask: Ask<Said>) -> Result<(Found, Option<f64>), String> {
        let mut found = Found { lines: self.lines.len(), ..Found::default() };
        let (said, mut cost) = self.all_at_once(ask)?;
        let mut wrong = Vec::new();
        let mut right: Vec<Said> = Vec::new();
        for one in said {
            match self.put_away(&one, &mut found) {
                Ok(()) => right.push(one),
                Err(why) => wrong.push((one, why)),
            }
        }
        if !wrong.is_empty() {
            // Once more, with everything that was wrong and some of what was right. A second repair helped nobody in the study.
            let (again, more) = ask(&self.again(&wrong, &right))?;
            cost = cost.zip(more).map(|(a, b)| a + b);
            for (first, why) in wrong {
                let Some(line) = self.line(&first) else { continue };
                let new: Vec<&Said> = again.iter().filter(|s| s.file == first.file && s.line == first.line).collect();
                let bad = new.iter().map(|one| self.put_away(one, &mut found)).find_map(Result::err);
                if new.is_empty() || bad.is_some() {
                    let why = bad.unwrap_or(why);
                    if !found.failed.iter().any(|(l, _)| l == line) {
                        found.failed.push((line.clone(), why));
                    }
                }
            }
        }
        for one in &mut found.holds {
            self.fewest(&mut one.rules);
        }
        found.holds.sort_by_key(|s| self.lines.iter().position(|l| *l == s.line));
        Ok((found, cost))
    }

    /// Takes out each rule that the others of the same line make needless: they refuse all that it was tried on.
    fn fewest(&self, rules: &mut Vec<Rule>) {
        for n in (0..rules.len()).rev() {
            let others: Vec<Item> = rules.iter().enumerate().filter(|(m, _)| *m != n).filter_map(|(_, r)| form::read(&format!("{}\n[end]\n", r.item)).ok()).flatten().collect();
            let held = |a: &Action| would(&self.root, &others, a).is_ok_and(|d| d > Decision::Allow);
            if !rules[n].breaks.is_empty() && rules[n].breaks.iter().all(held) {
                rules.remove(n);
            }
        }
    }

    /// The questions about all lines, asked at the same time.
    pub(crate) fn all_at_once<T: Send>(&self, ask: Ask<T>) -> Result<(Vec<T>, Option<f64>), String> {
        let mut parts: Vec<(usize, Vec<&Line>)> = vec![(0, Vec::new())];
        for line in &self.lines {
            let long = line.text.len() + 8;
            if parts.last().is_some_and(|(all, _)| all + long > LETTERS) {
                parts.push((0, Vec::new()));
            }
            if let Some((all, lines)) = parts.last_mut() {
                *all += long;
                lines.push(line);
            }
        }
        let questions: Vec<String> = parts.iter().map(|(_, lines)| self.question(lines)).collect();
        let answers: Vec<_> = std::thread::scope(|s| {
            let asked: Vec<_> = questions.iter().map(|q| s.spawn(move || ask(q))).collect();
            asked.into_iter().map(|a| a.join().unwrap_or_else(|_| Err("a question failed".into()))).collect()
        });
        let (mut all, mut cost) = (Vec::new(), Some(0.0));
        for answer in answers {
            let (said, more) = answer?;
            all.extend(said);
            cost = cost.zip(more).map(|(a, b)| a + b);
        }
        Ok((all, cost))
    }

    fn question(&self, lines: &[&Line]) -> String {
        let mut out = String::new();
        for (n, line) in lines.iter().enumerate() {
            if n == 0 || lines[n - 1].file != line.file {
                out.push_str(&format!("\n{}\n", line.file));
            }
            out.push_str(&format!("{}: {}\n", line.number, line.text));
        }
        format!("{}\nThe lines, each with its number:\n{out}", self.about())
    }

    /// What an agent sees of the project before it opens anything.
    pub(crate) fn seen(&self) -> String {
        let mut names: Vec<&str> = self.files.iter().take(NAMES).map(String::as_str).collect();
        let more = format!("and {} more", self.files.len().saturating_sub(NAMES));
        if self.files.len() > NAMES {
            names.push(&more);
        }
        let says: String = self.says.iter().map(|(name, text)| format!("{name} says:\n{}\n\n", text.chars().take(SAYS).collect::<String>().trim())).collect();
        format!("Files of the project: {}\n\n{says}", names.join(", "))
    }

    /// What a rule for this project can name.
    fn about(&self) -> String {
        let commands: String = self.commands.iter().map(|(name, command)| format!("- {name}: {command}\n")).collect();
        let held: String = self.items.iter().filter(|i| i.is_control()).map(|i| format!("- {}\n", apply::label(i))).collect();
        let held = if held.is_empty() { held } else { format!("These rules are there already, so leave out lines that they hold:\n{held}\n") };
        format!("Commands for \"program\":\n{}\n{}{held}", if commands.is_empty() { "none\n".into() } else { commands }, self.seen())
    }

    fn again(&self, wrong: &[(Said, String)], right: &[Said]) -> String {
        let show = |one: &Said| without_null(json!(one)).to_string();
        let wrong: String = wrong.iter().map(|(one, why)| format!("- {}\n  The line: {}\n  What is wrong: {why}\n", show(one), self.line(one).map_or("", |l| &l.text))).collect();
        let right: String = right.iter().filter(|r| r.r#as == "hold").take(3).map(|one| format!("- {}\n", show(one))).collect();
        let right = if right.is_empty() { right } else { format!("\nThese passed, so do it like this:\n{right}") };
        format!("{}\nThese proposals of yours failed when they were tried. Give them again, repaired, and nothing else. If a line can't hold after all, say what it is instead.\n{wrong}{right}", self.about())
    }

    /// The line that is meant, as it stands in the file, whatever the model made of it.
    fn line(&self, said: &Said) -> Option<&Line> {
        self.line_at(&said.file, said.line)
    }

    pub(crate) fn line_at(&self, file: &str, number: usize) -> Option<&Line> {
        self.lines.iter().find(|l| l.number == number && l.file == file)
    }

    /// Puts one proposal where it belongs, or says what is wrong with it.
    fn put_away(&self, said: &Said, found: &mut Found) -> Result<(), String> {
        // A line that isn't there is no proposal.
        let Some(line) = self.line(said).cloned() else { return Ok(()) };
        match said.r#as.as_str() {
            "missing" => {
                let ask = said.ask.clone().filter(|a| !a.trim().is_empty()).ok_or("ask is empty")?;
                found.missing.push((line, ask));
            }
            "known" => {
                let seen = said.seen.clone().ok_or("seen is empty")?;
                let there = self.says.iter().find(|(name, text)| *name == seen.file && !seen.words.trim().is_empty() && text.contains(seen.words.trim()));
                let (name, _) = there.ok_or(format!("{} doesn't say \"{}\"", seen.file, seen.words))?;
                found.known.push((line, format!("{name}: {}", seen.words.trim())));
            }
            "hold" | "check" | "moment" => {
                let (item, program) = self.item(said)?;
                if is_in(&self.items, &item) {
                    return Ok(());
                }
                self.try_out(&item, said)?;
                let rule = Rule { item: written(&item, said.say.as_deref()), program, breaks: said.breaks.clone(), keeps: said.keeps.clone() };
                if found.holds.iter().flat_map(|s| &s.rules).any(|r| r.item == rule.item) {
                    return Ok(());
                }
                match found.holds.iter_mut().find(|s| s.line == line) {
                    Some(one) => one.rules.push(rule),
                    None => found.holds.push(Suggestion { line, rules: vec![rule] }),
                }
            }
            _ => found.advice.push(line),
        }
        Ok(())
    }

    /// The proposal as an item of the format. It can refuse, ask and tell, and nothing else.
    fn item(&self, said: &Said) -> Result<(Item, Option<(String, String)>), String> {
        let mut one = Map::new();
        let empty = |m: &Option<Map<String, Value>>| m.clone().filter(|m| !m.is_empty());
        for (word, part) in [("after", empty(&said.after)), ("just", empty(&said.just)), ("on", empty(&said.on))] {
            one.extend(part.map(|p| (word.to_string(), Value::Object(p))));
        }
        let say = said.say.clone().filter(|s| !s.trim().is_empty());
        let mut program = None;
        match said.r#as.as_str() {
            "check" => {
                let name = said.program.clone().unwrap_or_default();
                let command = self.commands.get(&name).ok_or(format!("{name:?} isn't one of the project's commands"))?;
                one.clear();
                one.extend([("on".into(), json!({ "effect": FINISH })), ("decide".into(), json!({ "program": name }))]);
                program = Some((name, command.clone()));
            }
            "moment" => {
                one.shift_remove("on");
                one.insert("say".into(), json!(say.clone().ok_or("say is empty")?));
                if !one.contains_key("after") && !one.contains_key("just") {
                    return Err("a moment needs after or just".into());
                }
            }
            _ => {
                let decide = said.decide.clone().filter(|d| d == "deny" || d == "ask").ok_or("decide has to be deny or ask")?;
                one.insert("decide".into(), json!(decide));
                if !one.contains_key("on") {
                    return Err("on is empty".into());
                }
            }
        }
        let half = if said.r#as == "moment" { "guidance" } else { "control" };
        let text = toml::to_string(&json!({ half: [one] })).map_err(|e| e.to_string())?;
        let item = form::read(&format!("{text}\n[end]\n"))?.pop().ok_or("it is empty")?;
        if let Some(why) = item.unknown() {
            return Err(why);
        }
        for (_, pattern) in item.patterns() {
            let bad = ["text", "result"].iter().filter_map(|k| pattern.get(*k)?.as_str()).find(|r| regex::Regex::new(r).is_err());
            if let Some(bad) = bad {
                return Err(format!("{bad:?} isn't a regular expression that can be read"));
            }
            let effect = pattern.get("effect").and_then(Value::as_str);
            if !effect.is_some_and(|e| ["run", "read", "write", "connect", FINISH].contains(&e)) {
                return Err(format!("there is no effect {}", effect.unwrap_or("\"\"")));
            }
        }
        Ok((item, program))
    }

    /// Refuses the rule what it has to, does it leave alone what is fine, and is it about less than everything?
    fn try_out(&self, item: &Item, said: &Said) -> Result<(), String> {
        if !item.is_control() {
            // A text comes when it is about a file that there is. Otherwise nobody would ever read it.
            let about = item.when.values().filter_map(|p| p.get("target")?.as_str()).next().ok_or("say for which files")?;
            return if self.files.iter().any(|f| form::fits(about, f)) { Ok(()) } else { Err(format!("no file of the project is like {about}")) };
        }
        if item.is_by_a_program() {
            return Ok(());
        }
        if said.breaks.is_empty() || said.keeps.is_empty() {
            return Err("it needs actions in breaks and in keeps".into());
        }
        let refuses = |action: &Action| would(&self.root, std::slice::from_ref(item), action).map(|d| d > Decision::Allow);
        let mut why = Vec::new();
        for action in &said.breaks {
            if !refuses(action)? {
                why.push(format!("it lets this through, which it must refuse: {}", json!(action)));
            }
        }
        for action in &said.keeps {
            if refuses(action)? {
                why.push(format!("it refuses this, which is fine: {}", json!(action)));
            }
        }
        // A rule that is against all of these isn't about one thing (Theorem 26: that something is refused doesn't show that anything useful is left).
        if item.when.is_empty() {
            let effect = item.on.as_ref().and_then(|on| on.get("effect")).and_then(Value::as_str).unwrap_or_default();
            let ordinary: Vec<Action> = ordinary(effect);
            let against = ordinary.iter().filter(|a| refuses(a).unwrap_or(true)).count();
            if !ordinary.is_empty() && against == ordinary.len() {
                why.push(format!("it refuses every {effect}, also {}", ordinary[0].target.as_deref().unwrap_or_default()));
            }
        }
        if why.is_empty() { Ok(()) } else { Err(why.join("; ")) }
    }
}

/// Some actions that hardly any line is against, for each effect.
fn ordinary(effect: &str) -> Vec<Action> {
    let of = |targets: &[&str], text: Option<&str>| targets.iter().map(|t| Action { effect: effect.into(), target: Some((*t).into()), text: text.map(String::from), before: Vec::new() }).collect();
    match effect {
        "run" => of(&["ls", "git status", "echo done", "cat README.md"], None),
        "read" => of(&["README.md", "src/main.js", "lib/a/b.py"], None),
        "write" | FINISH => of(&["README.md", "src/main.js", "lib/a/b.py"], Some("one\ntwo\n")),
        "connect" => of(&["example.org", "docs.example.com"], None),
        _ => Vec::new(),
    }
}

/// What these rules make of an action, as `gal follow` would decide it.
fn would(root: &Path, items: &[Item], action: &Action) -> Result<Decision, String> {
    if action.effect == FINISH {
        let event = Event { by: "model".into(), effect: Some(FINISH.into()), target: action.target.clone(), text: Some(action.text.clone().unwrap_or_default()), ..Event::default() };
        let start: Vec<form::State> = items.iter().map(Item::at_start).collect();
        return Ok(form::decide(&items.iter().zip(&start).collect::<Vec<_>>(), &|_, _| None, Some(&event)));
    }
    let before = action.before.iter().map(|a| call(root, a)).collect::<Result<Vec<_>, _>>()?;
    follow::would(root, items, &before, &call(root, action)?)
}

/// An action as Claude Code tells it to `gal follow`.
fn call(root: &Path, action: &Action) -> Result<Value, String> {
    let target = action.target.clone().unwrap_or_default();
    let (tool, input) = match action.effect.as_str() {
        "run" => ("Bash", json!({ "command": target })),
        "read" => ("Read", json!({ "file_path": target })),
        "write" => ("Write", json!({ "file_path": target, "content": action.text.clone().unwrap_or_default() })),
        "connect" => ("WebFetch", json!({ "url": if target.contains("://") { target } else { format!("https://{target}/") } })),
        other => return Err(format!("there is no effect {other:?}")),
    };
    Ok(json!({ "cwd": root, "tool_name": tool, "tool_input": input }))
}

/// What starts the scripts of a package here.
fn runner(files: &[String]) -> &'static str {
    [("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun")].iter().find(|(lock, _)| files.iter().any(|f| f == lock)).map_or("npm", |(_, runs)| runs)
}

/// The name of a script goes into a program of the shell, so it can hold nothing that the shell would follow.
fn is_plain(name: &str) -> bool {
    !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || "-_:.".contains(c)) && !name.starts_with('-')
}

/// The commands with which a project says that something is right, from the files that name them.
fn commands(says: &[(String, String)], files: &[String]) -> BTreeMap<String, String> {
    let mut all = BTreeMap::new();
    let python = [("uv.lock", "uv run "), ("poetry.lock", "poetry run "), ("pdm.lock", "pdm run ")].iter().find(|(lock, _)| files.iter().any(|f| f == lock)).map_or("", |(_, runs)| runs);
    let mut add = |name: &str, command: String| {
        let name: String = name.chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
        if is_a_name(&name) && ["test", "lint", "check", "format", "type", "tsc", "vet", "clippy", "fmt", "audit", "verify", "valid"].iter().any(|w| name.contains(w)) {
            all.entry(name).or_insert(command);
        }
    };
    for (file, text) in says {
        match file.as_str() {
            "package.json" => {
                let runs = runner(files);
                let scripts = serde_json::from_str::<Value>(text).ok().and_then(|p| p["scripts"].as_object().cloned()).unwrap_or_default();
                scripts.keys().filter(|name| is_plain(name)).for_each(|name| add(name, format!("{runs} run {name}")));
            }
            "Makefile" | "justfile" => {
                let runs = if file == "Makefile" { "make" } else { "just" };
                let targets = text.lines().filter_map(|l| l.split_once(':')).map(|(name, _)| name.trim()).filter(|n| !n.is_empty() && n.chars().all(|c| c.is_ascii_alphanumeric() || "-_".contains(c)));
                targets.for_each(|name| add(name, format!("{runs} {name}")));
            }
            "Cargo.toml" => [("test", "cargo test"), ("clippy", "cargo clippy -- -D warnings"), ("fmt", "cargo fmt --check")].iter().for_each(|(n, c)| add(n, (*c).into())),
            "go.mod" => [("test", "go test ./..."), ("vet", "go vet ./...")].iter().for_each(|(n, c)| add(n, (*c).into())),
            // What a project installs for itself is started by the tool that installed it.
            "pyproject.toml" => [("pytest", "test", "pytest -q"), ("ruff", "lint", "ruff check ."), ("mypy", "types", "mypy .")].iter().filter(|(tool, ..)| text.contains(tool)).for_each(|(_, n, c)| add(n, format!("{python}{c}"))),
            _ => {}
        }
    }
    all
}

/// The item as a person would write it, one word on each line.
fn written(item: &Item, say: Option<&str>) -> String {
    let value = |v: &Value| match v {
        Value::Object(map) => format!("{{ {} }}", map.iter().map(|(k, v)| format!("{k} = {}", quoted(v))).collect::<Vec<_>>().join(", ")),
        other => quoted(other),
    };
    let mut out = String::from(if item.is_control() { "[[control]]\n" } else { "[[guidance]]\n" });
    let on = item.on.clone().map(|on| ("on".to_string(), Value::Object(on)));
    for (word, v) in item.when.iter().map(|(k, v)| (k.clone(), v.clone())).chain(on).chain(item.then.iter().map(|(k, v)| (k.clone(), v.clone()))) {
        out.push_str(&format!("{word} = {}\n", value(&v)));
    }
    if let Some(say) = say.filter(|s| item.is_control() && !s.trim().is_empty()) {
        out.push_str(&format!("say = {}\n", quoted(&json!(say))));
    }
    out
}

/// A text in quotes. A pattern with a backslash is easier to read in single ones, where a backslash stays as it is.
fn quoted(value: &Value) -> String {
    match value.as_str() {
        Some(text) if text.contains('\\') && !text.contains('\'') && !text.chars().any(char::is_control) => format!("'{text}'"),
        _ => value.to_string().replace('\u{7f}', "\\u007f"),
    }
}

/// An action in one line.
fn shown(action: &Action) -> String {
    let before: String = action.before.iter().map(|b| format!("{}, then ", shown(b))).collect();
    let target = action.target.as_deref().unwrap_or("anything");
    let what = match (action.effect.as_str(), &action.text) {
        ("run", _) => target.into(),
        (_, Some(text)) if !text.is_empty() => format!("{target} with {text}"),
        ("connect", _) => format!("connect to {target}"),
        (effect, _) => format!("{effect} {target}"),
    };
    let line = before + &what.split_whitespace().collect::<Vec<_>>().join(" ");
    let cut: String = line.chars().take(90).collect();
    clean(&if cut.len() < line.len() { cut + "\u{2026}" } else { cut })
}

/// What a line says, without the mark of a list. The star in `*.env` is no such mark.
fn words(line: &Line) -> &str {
    let words = line.text.trim_start_matches(['-', '*', ' ']);
    if words.starts_with('.') { &line.text } else { words }
}

/// Where a line stands, and what it says.
pub(crate) fn place(line: &Line) -> String {
    // Without a number it is about the whole file.
    let number = if line.number == 0 { String::new() } else { format!(":{}", line.number) };
    clean(&format!("{}{number}  {}", line.file, words(line)))
}

fn show(name: &str, found: &Found, lately: Option<&Lately>, colour: bool) -> String {
    let bold = |t: &str| paint(t, "1", colour);
    let mut out = format!("{}\n", bold(&clean(name)));
    let (told, held): (Vec<&Suggestion>, Vec<&Suggestion>) = found.holds.iter().partition(|s| s.is_told());
    let moments = if told.is_empty() { String::new() } else { format!(", and {} can come only when needed", told.len()) };
    match held.len() {
        _ if !found.usual => out.push_str(&format!("{}. {} can hold{moments}.\n", what(found.lines, found.register.as_deref()), held.len())),
        0 => out.push_str("No ready rule fits what is in this project, or its rules say it already.\n"),
        1 => out.push_str("One ready rule fits what is in this project.\n"),
        n => out.push_str(&format!("{n} ready rules fit what is in this project.\n")),
    }
    if let Some(lately) = lately.filter(|_| !held.is_empty()) {
        out.push_str(&format!("Each was also asked about the last {} that your agents did here.\n", count(lately.did, "thing")));
    }
    for (n, one) in found.holds.iter().enumerate() {
        out.push_str(&format!("\n{}  {}\n", bold(&format!("{:>2}", n + 1)), place(&one.line)));
        for (k, rule) in one.rules.iter().enumerate() {
            // Nobody has to check whether a ready rule says what was meant, so its name is enough.
            let lines = if found.usual { usual::told(rule) } else { rule.item.clone() };
            lines.lines().for_each(|l| out.push_str(&format!("    {}\n", clean(l))));
            if let Some((_, command)) = rule.program.as_ref().filter(|_| !found.usual) {
                out.push_str(&format!("    {}\n", paint(&clean(&format!("# runs {command} when the work is done")), "2", colour)));
            }
            let stops = if rule.item.contains("decide = \"ask\"") { "asks first" } else { "refuses" };
            for (word, all) in [(stops, &rule.breaks), ("lets through", &rule.keeps)] {
                if !found.usual && !one.is_told() && rule.program.is_none() && !all.is_empty() {
                    let some: Vec<String> = all.iter().take(2).map(shown).collect();
                    out.push_str(&format!("    {}\n", paint(&format!("# {word}: {}", some.join("  |  ")), "2", colour)));
                }
            }
            if let Some(all) = lately.and_then(|lately| lately.stopped.get(&(n, k))) {
                let some: Vec<&str> = past::newest(all, 2).into_iter().map(|one| one.what.as_str()).collect();
                out.push_str(&format!("    {}\n", paint(&format!("# would have stepped in {}: {}", past::times(all.len()), some.join("  |  ")), "2", colour)));
            }
        }
    }
    let mut part = |title: &str, all: Vec<String>| {
        if !all.is_empty() {
            out.push_str(&format!("\n{}\n", bold(title)));
            all.iter().for_each(|l| out.push_str(&format!("    {l}\n")));
        }
    };
    part("Say one thing more, and these can hold too", found.missing.iter().map(|(l, ask)| format!("{}\n        {}", place(l), clean(ask))).collect());
    part("Your project says this already, so an agent finds it without the line", found.known.iter().map(|(l, seen)| format!("{}\n        {}", place(l), clean(seen))).collect());
    part("Stays a sentence, because nothing that an agent does shows whether it was followed", found.advice.iter().map(place).collect());
    part("A rule for this didn't pass our trial", found.failed.iter().map(|(l, why)| format!("{}\n        {}", place(l), clean(&why.chars().take(160).collect::<String>()))).collect());
    if !found.holds.is_empty() {
        let read = if found.usual { "Take those that you want" } else { "Read each one: a model wrote it, and only you know what you meant. Take some" };
        out.push_str(&format!("\n{read}:\n    gal suggest --take 1,2 --owner YOUR-NAME\n"));
    }
    out + "\n"
}

/// Puts what the person chose into the project's file.
fn put(root: &Path, which: &str, owner: Option<String>, until: Option<String>) -> Result<String, String> {
    let nothing = "there are no suggestions for this project yet. Run gal suggest first";
    let found: Found = serde_json::from_slice(&fs::read(kept(root)?).map_err(|_| nothing)?).map_err(|_| nothing)?;
    let mut numbers: Vec<usize> = match which {
        "all" => (1..=found.holds.len()).collect(),
        some => some.split(',').map(|n| n.trim().parse().ok().filter(|n| (1..=found.holds.len()).contains(n)).ok_or(format!("{n} isn't one of the {}", count(found.holds.len(), "suggestion")))).collect::<Result<_, _>>()?,
    };
    numbers.sort_unstable();
    numbers.dedup();
    let file = root.join(form::FILE);
    let old = match fs::read_to_string(&file) {
        Ok(text) => text,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => "[end]\n".into(),
        Err(e) => return Err(format!("{}: {}", form::FILE, e.kind())),
    };
    let before = form::read(&old).map_err(|why| format!("{}: {why}", form::FILE))?;
    let mut new = String::new();
    let mut programs = Vec::new();
    for one in numbers.iter().map(|n| &found.holds[n - 1]) {
        let mut items = String::new();
        for rule in &one.rules {
            // What the register says, if the person who takes it doesn't say something else.
            let said = one.line.decided.clone().unwrap_or_default();
            let number = Some(said.r#ref).filter(|r| !r.is_empty());
            let who = [("owner", owner.clone().or(said.owner)), ("until", until.clone().or(said.until)), ("ref", number)];
            let who: String = who.into_iter().filter_map(|(word, v)| Some(format!("{word} = {}\n", quoted(&json!(v?))))).collect();
            let item = format!("{}{who}\n", rule.item);
            if !form::read(&format!("{item}[end]\n"))?.iter().all(|i| is_in(&before, i)) {
                items.push_str(&item);
                programs.extend(rule.program.clone());
            }
        }
        if !items.is_empty() {
            new.push_str(&format!("# {}: {}\n{items}", one.line.file, clean(words(&one.line))));
        }
    }
    let (body, _) = old.trim_end().rsplit_once("[end]").ok_or("the file has no [end]")?;
    let text = format!("{}{}{new}[end]\n", body.trim_end(), if body.trim().is_empty() { "" } else { "\n\n" });
    form::read(&text).map_err(|why| format!("{} would be wrong: {why}", form::FILE))?;
    let write = |path: &Path, text: &str| fs::create_dir_all(path.parent().unwrap_or(root)).and_then(|()| fs::write(path, text)).map_err(|e| format!("{}: {}", path.display(), e.kind()));
    let (mut made, mut checks) = (Vec::new(), Vec::new());
    for (name, command) in programs {
        let path = root.join(PROGRAMS).join(&name);
        if !path.exists() {
            let is_script = command.starts_with("#!");
            let script = if is_script { command.clone() } else { format!("#!/bin/sh\n# The work isn't done until this passes.\n{command} 2>&1 && echo allow\n") };
            checks.extend(Some(command).filter(|_| !is_script));
            write(&path, &script)?;
            can_start(&path)?;
            made.push(format!("{PROGRAMS}/{name}"));
        }
    }
    write(&file, &text)?;
    let moments: Vec<String> = numbers.iter().map(|n| &found.holds[n - 1]).filter(|s| s.is_told()).map(|s| format!("{}:{}", s.line.file, s.line.number)).collect();
    let mut out = format!("{} in {} now{}.\n", count(numbers.len(), if found.usual { "ready rule" } else { "line" }), form::FILE, if made.is_empty() { String::new() } else { format!(", with {}", made.join(" and ")) });
    if !checks.is_empty() {
        out.push_str(&format!("No agent can finish until this passes: {}. Run it once yourself, because what fails today would hold up every one of them.\n", checks.join(" and ")));
    }
    if !moments.is_empty() {
        out.push_str(&format!("What comes at its moment needn't stand in your file any more. You can take out {}.\n", moments.join(", ")));
    }
    Ok(out + "Next: gal try --past shows what they would have stopped lately, gal apply gives them to your agents, and gal try breaks them on purpose.\n")
}

#[cfg(unix)]
fn can_start(path: &Path) -> Result<(), String> {
    use std::os::unix::fs::PermissionsExt;
    fs::set_permissions(path, fs::Permissions::from_mode(0o755)).map_err(|e| format!("{}: {}", path.display(), e.kind()))
}

#[cfg(not(unix))]
fn can_start(_: &Path) -> Result<(), String> {
    Ok(())
}
