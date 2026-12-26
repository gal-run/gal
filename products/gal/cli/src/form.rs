//! GAL, the format of the governing agentic layer: guidance and controls for every agent (question 024), written in TOML (question 025).
//!
//! An item says when it applies, on which action, and what happens then, with one of five words: say, set, replace, perform, decide. Guidance is what the
//! model gets before it answers. A control is what the program around the model carries out. The last line is `[end]`, so that a file that was cut is an error.
//!
//! The rules are those of the study's `form.py`, whose properties are proved there. `tests/form.rs` compares the two on cases that the study's program made.
//! Two of them matter most: the strictest decision wins, and what this reader doesn't know never makes anything looser.

use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::cell::RefCell;
use std::collections::HashMap;
use std::thread::LocalKey;
use std::time::{SystemTime, UNIX_EPOCH};

/// Where a project keeps it: beside the skills that every agent shares.
pub const FILE: &str = ".agents/rules.gal";
/// The action with which an agent hands its work over.
pub const FINISH: &str = "finish";
/// A person's request, as a step of what happened. Its words are the step's `result`.
pub const PROMPT: &str = "prompt";
const END: &str = "[end]";
const WHEN: [&str; 4] = ["after", "just", "events", "program"];
const PATTERN: [&str; 4] = ["by", "effect", "target", "result"];
/// An action that hasn't happened has no result, but it holds a text: what it is about to write or run.
const ACTION: [&str; 4] = ["by", "effect", "target", "text"];
const STEP: [&str; 6] = ["by", "effect", "target", "result", "part", "allowed"];
const WORDS: [&str; 5] = ["say", "set", "replace", "perform", "decide"];

/// Something that happened, or is about to happen.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Event {
    pub by: String,
    /// The study's program calls it `do`. Here an event has the words of a pattern, so that a rule is an event with some of its parts left open.
    #[serde(alias = "do", default, skip_serializing_if = "Option::is_none")]
    pub effect: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub target: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub result: Option<String>,
    /// What the action itself holds: the text that it writes, or the command. It can be long and private, so it is never kept.
    #[serde(skip)]
    pub text: Option<String>,
    #[serde(default)]
    pub allowed: bool,
    /// It belongs to the action that comes after it: a file that a command names, or one of several files in a patch. A limit on the steps doesn't count it.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub part: bool,
    /// Nobody knows whether it happens, as for a file that a command could make.
    #[serde(skip)]
    pub perhaps: bool,
    /// It is about a file that the command doesn't name, in a folder that it goes through.
    #[serde(skip)]
    pub found: bool,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Decision {
    Allow,
    Ask,
    Deny,
}

impl Decision {
    pub fn read(word: &str) -> Option<Self> {
        [("allow", Self::Allow), ("ask", Self::Ask), ("deny", Self::Deny)].into_iter().find(|(w, _)| *w == word).map(|(_, d)| d)
    }
}

/// One item, with its three parts. A part that was left out is empty, except `on`: without it, the item acts before the model answers.
#[derive(Debug, Clone, PartialEq)]
pub struct Item {
    pub when: Map<String, Value>,
    pub on: Option<Map<String, Value>>,
    pub then: Map<String, Value>,
    /// Who decided it, its first day, and the day until whose end it counts, written as 2027-03-01. See `waits` and `in_force`.
    pub owner: Option<String>,
    pub from: Option<String>,
    pub until: Option<String>,
    /// The number of the decision in the register that it comes from.
    pub r#ref: Option<String>,
}

/// The items as they count today. A decision whose date is over doesn't answer by itself any more: it asks a person (Theorem 10 of the paper on governance).
pub fn in_force(mut items: Vec<Item>) -> Vec<Item> {
    for item in &mut items {
        if item.is_over() && item.then.contains_key("decide") {
            item.then.insert("decide".into(), "ask".into());
        }
    }
    items
}

/// Today's date by the clock in Greenwich, written like the date of an item.
pub fn today() -> String {
    #[cfg(debug_assertions)]
    if let Ok(day) = std::env::var("GAL_TEST_TODAY") {
        return day;
    }
    date(SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |t| t.as_secs() / 86_400))
}

/// The date that is so many days after 1 January 1970 (the method of Howard Hinnant).
fn date(days: u64) -> String {
    let z = days + 719_468;
    let (era, of_era) = (z / 146_097, z % 146_097);
    let year = (of_era - of_era / 1460 + of_era / 36_524 - of_era / 146_096) / 365;
    let of_year = of_era - (365 * year + year / 4 - year / 100);
    let part = (5 * of_year + 2) / 153;
    let (day, month) = (of_year - (153 * part + 2) / 5 + 1, if part < 10 { part + 3 } else { part - 9 });
    format!("{:04}-{month:02}-{day:02}", year + era * 400 + u64::from(month <= 2))
}

/// How many days after 1 January 1970 this day is, by the same method.
pub fn days(text: &str) -> Option<i64> {
    let part = |at: std::ops::Range<usize>| text.get(at)?.parse::<i64>().ok();
    let (year, month, day) = is_date(text).then_some((part(0..4)?, part(5..7)?, part(8..10)?))?;
    let year = year - i64::from(month <= 2);
    let of_year = (153 * (month + if month > 2 { -3 } else { 9 }) + 2) / 5 + day - 1;
    let (era, of_era) = (year / 400, year % 400);
    Some(era * 146_097 + of_era * 365 + of_era / 4 - of_era / 100 + of_year - 719_468)
}

/// Is this a day that the calendar has, written as 2027-03-01?
pub fn is_date(text: &str) -> bool {
    let number = |at: std::ops::Range<usize>| text.get(at).filter(|p| p.bytes().all(|b| b.is_ascii_digit())).and_then(|p| p.parse::<usize>().ok());
    let (Some(year), Some(month), Some(day)) = (number(0..4), number(5..7), number(8..10)) else { return false };
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    let days = [31, 28 + usize::from(leap), 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    text.len() == 10 && &text[4..5] == "-" && &text[7..8] == "-" && (1..=12).contains(&month) && (1..=days[month - 1]).contains(&day)
}

impl Item {
    /// The one word of the item with its value, or none if there isn't exactly one that is known.
    pub fn word(&self) -> Option<(&str, &Value)> {
        let (word, value) = self.then.iter().next().filter(|_| self.then.len() == 1)?;
        WORDS.contains(&word.as_str()).then_some((word, value))
    }

    fn is(&self, word: &str) -> bool {
        self.word().is_some_and(|(w, _)| w == word)
    }

    /// Does it matter for this item what happened before?
    pub fn looks_back(&self) -> bool {
        !self.when.is_empty() || self.word().is_some_and(|(_, value)| names_a_program(value))
    }

    /// Is it about the moment at which the agent hands its work over?
    pub fn is_at_the_end(&self) -> bool {
        self.on.as_ref().is_some_and(|on| on.get("effect").is_some_and(|e| e == FINISH))
    }

    /// The sentence that another agent looks at, if one decides here.
    pub fn is_judged(&self) -> Option<&str> {
        judged(self.then.get("decide")?)
    }

    /// Does a program decide?
    pub fn is_by_a_program(&self) -> bool {
        self.is("decide") && self.word().is_some_and(|(_, value)| names_a_program(value))
    }

    /// Its first day hasn't come, so it says nothing yet.
    pub fn waits(&self) -> bool {
        self.from.as_ref().is_some_and(|day| *day > today())
    }

    pub fn is_control(&self) -> bool {
        self.on.is_some() || !self.then.keys().all(|w| ["say", "set", "replace"].contains(&w.as_str()))
    }

    /// The patterns in the item, with the part that each stands in.
    pub fn patterns(&self) -> impl Iterator<Item = (&str, &Map<String, Value>)> {
        let when = self.when.iter().filter(|(k, _)| *k == "after" || *k == "just").filter_map(|(k, v)| Some((k.as_str(), v.as_object()?)));
        when.chain(self.on.iter().map(|on| ("on", on)))
    }

    /// Does it look at what a person asks for?
    pub fn looks_at_requests(&self) -> bool {
        self.patterns().any(|(_, p)| p.get("effect").is_some_and(|e| e == PROMPT))
    }

    /// What this reader can't follow, or none.
    pub fn unknown(&self) -> Option<String> {
        let mut words: Vec<&str> = self.when.keys().map(String::as_str).filter(|k| !WHEN.contains(k)).collect();
        words.extend(self.then.keys().map(String::as_str).filter(|k| !WORDS.contains(k)));
        words.extend(self.on.iter().flat_map(|on| on.keys()).map(String::as_str).filter(|k| !ACTION.contains(k)));
        words.extend(self.patterns().filter(|(part, _)| *part != "on").flat_map(|(_, p)| p.keys()).map(String::as_str).filter(|k| !PATTERN.contains(k)));
        if !words.is_empty() {
            return Some(format!("it doesn't know {}", words.join(", ")));
        }
        (self.then.len() != 1).then(|| "it needs exactly one of say, set, replace, perform and decide".into())
    }
}

/// All that an item has to know about the past. Study 026 proves that this is enough, and that the next one follows from this one and the new event alone.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct State {
    after: Option<bool>,
    just: Option<bool>,
    /// The last event was only a part of an action.
    goes_on: bool,
    steps: u64,
}

impl Item {
    /// Whether both say the same, whoever decided it, and from which day or until which day it counts.
    pub fn says_the_same(&self, other: &Item) -> bool {
        (&self.when, &self.on, &self.then) == (&other.when, &other.on, &other.then)
    }

    /// Its last day is over.
    pub fn is_over(&self) -> bool {
        self.until.as_ref().is_some_and(|until| *until < today())
    }

    fn past(&self, word: &str) -> Option<&Map<String, Value>> {
        self.when.get(word)?.as_object()
    }

    /// The state before anything happened but the start itself.
    pub fn at_start(&self) -> State {
        let start = Event { by: "harness".into(), effect: Some("start".into()), result: Some(String::new()), allowed: true, ..Event::default() };
        State { after: self.past("after").map(|_| false), just: self.past("just").and_then(|p| like(p, None, &start)), goes_on: false, steps: 0 }
    }

    pub fn next(&self, old: &State, event: &Event) -> State {
        let steps = old.steps + u64::from(!event.part);
        if !event.allowed {
            return State { steps, ..old.clone() };
        }
        // What the harness does belongs to the action before it.
        let harness = event.by == "harness";
        let before = if harness || old.goes_on { old.just } else { Some(false) };
        State {
            after: self.past("after").and_then(|p| either(like(p, None, event), old.after)),
            just: self.past("just").and_then(|p| either(like(p, None, event), before)),
            goes_on: if harness { old.goes_on } else { event.part },
            steps,
        }
    }
}

/// The states of some items after some more events.
pub fn go_on<'a>(items: &[Item], states: &[State], events: impl IntoIterator<Item = &'a Event>) -> Vec<State> {
    let mut states = states.to_vec();
    for event in events {
        states = items.iter().zip(&states).map(|(item, state)| item.next(state, event)).collect();
    }
    states
}

/// One step as the format writes it: one word on each line, and `allowed` as its last one. It is TOML.
pub fn step(event: &Event) -> String {
    let words = serde_json::to_value(event).unwrap_or_default();
    // A text in TOML is the same as in JSON, but for the delete sign.
    let line = |word: &&str| words.get(*word).map(|v| format!("{word} = {}\n", v.to_string().replace('\u{7f}', "\\u007f")));
    format!("[[query]]\n{}\n", STEP.iter().filter_map(line).collect::<String>())
}

/// The steps in a text that `step` wrote, and how much of the text they take up. The rest is a step that isn't finished. This is much faster than a reader for all
/// of TOML, and a rule can wait for a long session to be read.
pub fn steps(text: &str) -> Result<(Vec<Event>, usize), String> {
    let (mut out, mut open, mut done, mut at) = (Vec::new(), None::<Event>, 0, 0);
    for line in text.split_inclusive('\n') {
        at += line.len();
        let Some(line) = line.strip_suffix('\n') else { break };
        let wrong = || format!("the list of what happened is damaged near byte {at}");
        if line == "[[query]]" {
            if open.replace(Event::default()).is_some() {
                return Err(wrong());
            }
        } else if !line.is_empty() {
            let ((word, value), event) = line.split_once(" = ").zip(open.as_mut()).ok_or_else(wrong)?;
            let text = || serde_json::from_str::<String>(value).map_err(|_| wrong());
            match word {
                "by" => event.by = text()?,
                "effect" => event.effect = Some(text()?),
                "target" => event.target = Some(text()?),
                "result" => event.result = Some(text()?),
                "part" => event.part = value.parse().map_err(|_| wrong())?,
                "allowed" => {
                    event.allowed = value.parse().map_err(|_| wrong())?;
                    out.extend(open.take());
                }
                _ => return Err(wrong()),
            }
        }
        if open.is_none() {
            done = at;
        }
    }
    Ok((out, done))
}

/// The items of a file, in its order. An error says what is wrong with it.
pub fn read(text: &str) -> Result<Vec<Item>, String> {
    whole(text).map(|(items, _)| items)
}

/// The items of a file, and what happened before, if the file tells it.
pub fn whole(text: &str) -> Result<(Vec<Item>, Vec<Event>), String> {
    let mut lines: Vec<&str> = text.trim_end().lines().collect();
    if lines.pop().map(str::trim) != Some(END) || lines.iter().any(|l| l.trim() == END) {
        return Err(format!("its last line has to be {END}. Was it cut?"));
    }
    let halves: toml::Table = lines.join("\n").parse().map_err(|e: toml::de::Error| format!("it isn't TOML: {}", e.message().lines().next().unwrap_or_default()))?;
    let (mut out, mut past) = (Vec::new(), Vec::new());
    for (half, some) in halves {
        if !["guidance", "control", "query"].contains(&half.as_str()) {
            return Err(format!("it can have [[guidance]], [[control]] and [[query]], and not {half}"));
        }
        let Some(some) = some.as_array() else { return Err(format!("{half} needs two brackets: [[{half}]]")) };
        for (n, one) in some.iter().enumerate() {
            let which = format!("{half} {}", n + 1);
            let Ok(Value::Object(mut one)) = serde_json::to_value(one) else { return Err(format!("{half} needs two brackets: [[{half}]]")) };
            if half == "query" {
                let known = one.keys().all(|k| STEP.contains(&k.as_str())) && one.contains_key("allowed");
                let step = serde_json::from_value(Value::Object(one)).ok().filter(|_| known);
                past.push(step.ok_or(format!("{which} needs by and allowed, and can have {}", STEP[1..5].join(", ")))?);
                continue;
            }
            // `decide` and `say` in one item: the consequence, and what is wanted instead. It means the same as two items.
            let also = (half == "control" && one.contains_key("on") && one.contains_key("decide")).then(|| one.shift_remove("say")).flatten();
            let item = split(one).map_err(|why| format!("{which}: {why}"))?;
            if item.is_control() != (half == "control") {
                return Err(format!("{which} isn't {}", if half == "control" { "a control. Guidance is what the model gets before it answers" } else { "guidance. Everything with on, perform or decide is a control" }));
            }
            if half == "control" && item.on.is_none() && item.when.is_empty() {
                return Err(format!("{which} needs on, after, just, events or program"));
            }
            if let Some(say) = also {
                needs(say.is_string() || names_a_program(&say), "say needs a text").map_err(|why| format!("{which}: {why}"))?;
                out.push(Item { then: Map::from_iter([("say".to_string(), say)]), ..item.clone() });
            }
            out.push(item);
        }
    }
    Ok((out, past))
}

/// The parts of an item. The words of `when` and `then` can't be confused, so a file leaves the two names out.
fn split(one: Map<String, Value>) -> Result<Item, String> {
    let mut item = Item { when: Map::new(), on: None, then: Map::new(), owner: None, from: None, until: None, r#ref: None };
    for (key, value) in one {
        let table = |v: &Value| v.as_object().cloned().ok_or(format!("{key} needs braces, such as {{ effect = \"read\", target = \"docs/*\" }}"));
        let fits = match key.as_str() {
            "owner" => {
                item.owner = Some(value.as_str().filter(|o| !o.trim().is_empty()).ok_or("owner needs a name, such as owner = \"Dana\"")?.into());
                continue;
            }
            "ref" => {
                item.r#ref = Some(value.as_str().filter(|r| !r.trim().is_empty()).ok_or("ref needs the number of a decision in quotes, such as ref = \"R-12\"")?.into());
                continue;
            }
            "from" | "until" => {
                let day = value.as_str().filter(|d| is_date(d)).ok_or(format!("{key} needs a date in quotes, such as {key} = \"2027-03-01\""))?;
                if key == "from" { &mut item.from } else { &mut item.until }.replace(day.into());
                continue;
            }
            "on" => {
                item.on = Some(texts(table(&value)?)?);
                continue;
            }
            "after" | "just" => needs(!texts(table(&value)?)?.is_empty(), "say what it is like"),
            "events" => needs(value.is_u64(), "events needs a number"),
            "say" => needs(value.is_string() || names_a_program(&value) || remembered(&value).is_some(), "say needs a text"),
            "perform" | "program" => needs(value.is_string(), "the name of a program is a text"),
            "set" => needs(value.is_object(), "set needs braces, such as { effort = \"high\" }"),
            "replace" => needs(is_pair(&value) || value.is_string() || names_a_program(&value), "replace needs two texts: [\"find\", \"with\"]"),
            "decide" => needs(value.as_str().and_then(Decision::read).is_some() || names_a_program(&value) || judged(&value).is_some(), "decide needs allow, ask or deny"),
            _ => Ok(()),
        };
        fits?;
        let part = if WHEN.contains(&key.as_str()) { &mut item.when } else { &mut item.then };
        part.insert(key, value);
    }
    if item.from.as_ref().zip(item.until.as_ref()).is_some_and(|(from, until)| from > until) {
        return Err("it ends before it begins: until is an earlier day than from".into());
    }
    Ok(item)
}

fn needs(fits: bool, why: &str) -> Result<(), String> {
    fits.then_some(()).ok_or_else(|| why.into())
}

fn texts(pattern: Map<String, Value>) -> Result<Map<String, Value>, String> {
    let wrong = pattern.iter().find(|(k, v)| (PATTERN.contains(&k.as_str()) || *k == "text") && !v.is_string());
    wrong.map_or(Ok(pattern.clone()), |(k, _)| Err(format!("{k} needs a text")))
}

/// What a program of this computer makes of what happened and of the action, or none if there is no such program or if it fails. A configuration can name one and
/// can't bring one. Whoever gives the programs also gives them what happened.
pub type Programs<'a> = &'a dyn Fn(&str, Option<&Event>) -> Option<Value>;

/// An item, with what it knows about the past.
pub type Known<'a> = (&'a Item, &'a State);

/// The value itself, or what its program makes of the facts.
fn value(given: &Value, programs: Programs, event: Option<&Event>) -> Option<Value> {
    match (judged(given), remembered(given)) {
        (Some(what), _) => programs(&format!("{JUDGE}{what}"), event),
        (_, Some(address)) => programs(&format!("{REMEMBERS}{address}"), event),
        _ if names_a_program(given) => programs(given["program"].as_str()?, event),
        _ => Some(given.clone()),
    }
}

/// `{ judge = "SENTENCE" }`: another agent says whether the sentence is true of the action. It stands for a program with this name, which no program can have.
pub const JUDGE: &str = "judge: ";

pub fn judged(value: &Value) -> Option<&str> {
    value.as_object().filter(|v| v.len() == 1)?.get("judge")?.as_str().filter(|what| !what.trim().is_empty())
}

/// `{ memory = "ADDRESS" }`: what a group remembers, from a repository of its own. It stands for a program in the same way.
pub const REMEMBERS: &str = "memory: ";

pub fn remembered(value: &Value) -> Option<&str> {
    value.as_object().filter(|v| v.len() == 1)?.get("memory")?.as_str().filter(|address| !address.trim().is_empty())
}

/// `{ program = "NAME" }`: a value that a program works out.
pub fn names_a_program(value: &Value) -> bool {
    value.as_object().is_some_and(|v| v.len() == 1 && v.get("program").is_some_and(Value::is_string))
}

fn is_pair(value: &Value) -> bool {
    value.as_array().is_some_and(|v| v.len() == 2 && v.iter().all(Value::is_string))
}

/// One name for each place: a, /a, ./a and b/../a are the same.
pub fn place(target: &str) -> String {
    let mut parts = Vec::new();
    for part in target.split('/') {
        match part {
            "" | "." => {}
            ".." => drop(parts.pop()),
            part => parts.push(part),
        }
    }
    parts.join("/")
}

/// A pattern of places as an expression: `*` is any text, also over folders, `?` one character, and `[ab]` one of them.
fn glob(pattern: &str) -> Option<Regex> {
    let chars: Vec<char> = pattern.chars().collect();
    let (mut out, mut n) = (String::from(r"(?s)\A"), 0);
    while n < chars.len() {
        let c = chars[n];
        n += 1;
        match c {
            '*' => out.push_str(".*"),
            '?' => out.push('.'),
            '[' => {
                let start = n + usize::from(chars.get(n) == Some(&'!'));
                // A bracket right after the first one is one of the characters.
                let Some(end) = (start + 1..chars.len()).find(|i| chars[*i] == ']') else {
                    out.push_str(r"\[");
                    continue;
                };
                out.push_str(if start > n { "[^" } else { "[" });
                chars[start..end].iter().for_each(|c| if c.is_alphanumeric() || *c == '-' { out.push(*c) } else { out.extend(['\\', *c]) });
                out.push(']');
                n = end + 1;
            }
            c => out.push_str(&regex::escape(&c.to_string())),
        }
    }
    Regex::new(&(out + r"\z")).ok()
}

type Kept = RefCell<HashMap<String, Option<Regex>>>;
thread_local! {
    static PLACES: Kept = RefCell::default();
    static COMMANDS: Kept = RefCell::default();
    static RESULTS: Kept = RefCell::default();
}

/// Does the text fit the pattern? None if the pattern can't be read. A session can have thousands of events, so each pattern is made only once.
fn matches(kept: &'static LocalKey<Kept>, make: fn(&str) -> Option<Regex>, pattern: &str, text: &str) -> Option<bool> {
    kept.with_borrow_mut(|kept| {
        if !kept.contains_key(pattern) {
            kept.insert(pattern.into(), make(pattern));
        }
        kept[pattern].as_ref().map(|r| r.is_match(text))
    })
}

fn is_at(pattern: &str, path: &str) -> Option<bool> {
    matches(&PLACES, |p| glob(&place(p)), pattern, path)
}

/// The name that a pattern spells, and where in it the pattern leaves something open. `[[]id]` is the name `[id]` and leaves nothing open.
pub fn name_of(pattern: &str) -> (String, Option<usize>) {
    let (mut name, mut open, mut rest) = (String::new(), None, pattern);
    while let Some(c) = rest.chars().next() {
        let one = rest.strip_prefix('[').and_then(|r| r.chars().next().filter(|c| r[c.len_utf8()..].starts_with(']')));
        if one.is_none() && "*?[".contains(c) {
            open = open.or(Some(name.len()));
        }
        name.push(one.unwrap_or(c));
        rest = &rest[one.map_or(c.len_utf8(), |c| c.len_utf8() + 2)..];
    }
    (name, open)
}

/// A path as a pattern that names only itself. A folder can be called `[id]`, and a place outside starts with `..`, which `place` would drop from a pattern.
pub fn exactly(path: &str) -> String {
    let one = |part: &str| if part == ".." { "[.][.]".into() } else { part.chars().map(|c| if "*?[".contains(c) { format!("[{c}]") } else { c.into() }).collect::<String>() };
    path.split('/').map(one).collect::<Vec<_>>().join("/")
}

/// What the pattern names next below this folder or file, if that lies on the way to what the pattern names. A `*` in the pattern stands for every name.
pub fn next_below<'p>(pattern: &'p str, name: &str) -> Option<&'p str> {
    let mut parts = pattern.split('/');
    let mut names = name.split('/').filter(|at| !at.is_empty()).peekable();
    names.peek()?;
    names.all(|at| parts.next().is_some_and(|part| fits(part, at))).then(|| parts.next())?
}

/// Does the pattern of places fit this path?
pub fn fits(pattern: &str, path: &str) -> bool {
    is_at(pattern, path) == Some(true)
}

/// False if one part is false, not known if one can't be known, else true.
fn all_of(parts: impl IntoIterator<Item = Option<bool>>) -> Option<bool> {
    let parts: Vec<_> = parts.into_iter().collect();
    if parts.contains(&Some(false)) { Some(false) } else if parts.contains(&None) { None } else { Some(true) }
}

/// Is the event like the pattern? None if that can't be known, as for a place that an action should have and doesn't name.
fn like(pattern: &Map<String, Value>, by: Option<&str>, event: &Event) -> Option<bool> {
    let text = |key: &str| pattern.get(key).and_then(Value::as_str);
    let no_place = text("target").is_some() && event.target.is_none();
    let should_have_one = event.by != "harness" && !matches!(event.effect.as_deref(), Some("say" | "prompt"));
    let unknown = pattern.keys().any(|k| !PATTERN.contains(&k.as_str()) && k != "text") || (text("result").is_some() && event.result.is_none()) || (no_place && should_have_one);
    let mut parts = if unknown { vec![None] } else { Vec::new() };
    parts.extend(text("by").or(by).map(|by| Some(by == event.by)));
    parts.extend(text("effect").map(|effect| Some(Some(effect) == event.effect.as_deref())));
    if let Some(target) = text("target") {
        match &event.target {
            // A command isn't a place, so it also counts as it is written: `rm -rf a/..` is like `rm *`.
            Some(command) if event.effect.as_deref() == Some("run") => parts.push(is_at(target, command).map(|is| is || matches(&COMMANDS, glob, target, command) == Some(true))),
            Some(path) => parts.push(is_at(target, path)),
            None if !unknown => parts.push(Some(false)),
            None => {}
        }
    }
    if let Some(find) = text("text") {
        // Only what writes or runs has one.
        parts.push(event.text.as_ref().map_or(Some(false), |got| matches(&RESULTS, |r| Regex::new(r).ok(), find, got)));
    }
    if let (Some(result), Some(got)) = (text("result"), &event.result) {
        parts.push(matches(&RESULTS, |r| Regex::new(r).ok(), result, got));
    }
    all_of(parts)
}

/// True if one of the two is, not known if one can't be known, else false.
fn either(a: Option<bool>, b: Option<bool>) -> Option<bool> {
    if a == Some(true) || b == Some(true) { Some(true) } else { a.and(b) }
}

/// What a program says to a question: yes or no, or true or false.
fn yes(said: &Value) -> Option<bool> {
    said.as_bool().or_else(|| match said.as_str()?.trim().to_lowercase().as_str() {
        "yes" | "true" => Some(true),
        "no" | "false" => Some(false),
        _ => None,
    })
}

/// Does the item apply here? None if that can't be known.
pub fn applies((item, state): Known, programs: Programs, event: Option<&Event>) -> Option<bool> {
    if item.waits() {
        return Some(false);
    }
    let mut parts = Vec::new();
    for (key, value) in &item.when {
        parts.push(match (key.as_str(), value) {
            ("after", _) => state.after,
            ("just", _) => state.just,
            ("events", n) => n.as_u64().map(|n| state.steps >= n),
            ("program", Value::String(name)) => programs(name, event).and_then(|said| yes(&said)),
            _ => None,
        });
    }
    if let Some(on) = &item.on {
        parts.push(event.and_then(|e| like(on, Some("model"), e)));
    }
    all_of(parts)
}

/// The values of this word in the items that surely apply. None for a value that its program didn't give.
pub fn follow(items: &[Known], word: &str, programs: Programs, event: Option<&Event>) -> Vec<Option<Value>> {
    let here = items.iter().filter(|i| i.0.is(word) && applies(**i, programs, event) == Some(true));
    here.map(|(i, _)| value(&i.then[word], programs, event)).collect()
}

/// The texts that go in before the model answers. Where it can't be known, the text goes in: one too many is better than one that is lost.
pub fn said(items: &[Known], programs: Programs) -> Vec<String> {
    let here = items.iter().filter(|i| i.0.on.is_none() && i.0.is("say") && applies(**i, programs, None) != Some(false));
    here.filter_map(|(i, _)| Some(value(&i.then["say"], programs, None)?.as_str()?.to_string())).collect()
}

/// The strictest decision of all items that may apply, and `Allow` when none of them says anything.
pub fn decide(items: &[Known], programs: Programs, event: Option<&Event>) -> Decision {
    let vote = |known: &Known| {
        let (item, sure) = (known.0, applies(*known, programs, event));
        let silent = sure == Some(false) || item.is("say") || (sure == Some(true) && !item.is("decide") && item.word().is_some());
        // An item that can't be followed counts as a refusal.
        let said = || if item.is("decide") { value(&item.then["decide"], programs, event)?.as_str().and_then(Decision::read) } else { None };
        if silent { Decision::Allow } else { said().unwrap_or(Decision::Deny) }
    };
    items.iter().map(vote).max().unwrap_or(Decision::Allow)
}

/// The text after a `replace`: another text, or what is found in it replaced. None if that can't be done.
pub fn change(text: &str, new: &Value) -> Option<String> {
    if let Some(new) = new.as_str() {
        return Some(new.into());
    }
    let [find, with] = new.as_array()?.as_slice() else { return None };
    Some(Regex::new(find.as_str()?).ok()?.replace_all(text, groups(with.as_str()?)?).into_owned())
}

/// `\1` and `\g<name>` stand for what a group found, as in the study's program. A dollar is a dollar.
fn groups(with: &str) -> Option<String> {
    let (mut out, mut chars) = (String::new(), with.chars());
    while let Some(c) = chars.next() {
        match c {
            '$' => out.push_str("$$"),
            '\\' => match chars.next()? {
                d @ '1'..='9' => out.push_str(&format!("${{{d}}}")),
                'g' => {
                    let (name, rest) = chars.as_str().strip_prefix('<')?.split_once('>')?;
                    out.push_str(&format!("${{{name}}}"));
                    chars = rest.chars();
                }
                'n' => out.push('\n'),
                't' => out.push('\t'),
                '\\' => out.push('\\'),
                _ => return None,
            },
            c => out.push(c),
        }
    }
    Some(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn days_are_written_as_the_calendar_has_them() {
        for (days, day) in [(0, "1970-01-01"), (59, "1970-03-01"), (789, "1972-02-29"), (11_016, "2000-02-29"), (20_811, "2026-12-24"), (47_541, "2100-03-01")] {
            assert_eq!(date(days), day);
            assert!(is_date(day), "{day}");
        }
        for not in ["2027-3-01", "2027-02-29", "2100-02-29", "2027-13-01", "2027-00-10", "2027-04-31", "2027-01-00", "2027-01-01 ", "x027-01-01", "2027/01/01", "20270101", "+027-01-01", ""] {
            assert!(!is_date(not), "{not}");
        }
    }

    /// Theorem 10 of the paper on governance: a decision counts until the end of its day, and then it asks a person.
    #[test]
    fn a_decision_whose_date_is_over_asks() {
        let on = |target: &str, decide: &str, until: &str| format!("[[control]]\non = {{ effect = \"read\", target = \"{target}\" }}\ndecide = \"{decide}\"\nowner = \"Dana\"\nuntil = \"{until}\"\n\n");
        let text = [on("a", "deny", "2000-01-31"), on("b", "allow", "2000-01-31"), on("c", "deny", &today()), on("d", "allow", "9000-01-01")].concat() + "[end]\n";
        let items = read(&text).unwrap();
        assert_eq!((items[0].owner.as_deref(), items[0].until.as_deref()), (Some("Dana"), Some("2000-01-31")));
        let said: Vec<Value> = in_force(items).into_iter().map(|i| i.then["decide"].clone()).collect();
        assert_eq!(said, ["ask", "ask", "deny", "allow"]);
        // A guidance that is over stays: it lets nothing through.
        let kept = in_force(read("[[guidance]]\nsay = \"x\"\nuntil = \"2000-01-31\"\n\n[end]\n").unwrap());
        assert_eq!(kept[0].then["say"], "x");
    }

    /// Before its first day an item says nothing, whatever it is, and from then on it counts.
    #[test]
    fn an_item_whose_first_day_hasnt_come_says_nothing() {
        let on = |from: &str| format!("[[control]]\non = {{ effect = \"read\", target = \"a\" }}\ndecide = \"deny\"\nsay = \"no\"\nfrom = \"{from}\"\n\n[[guidance]]\nsay = \"x\"\nfrom = \"{from}\"\n\n[end]\n");
        let reads = Event { by: "model".into(), effect: Some("read".into()), target: Some("a".into()), ..Event::default() };
        for (day, counts) in [("2000-01-01", true), (&today(), true), ("9000-01-01", false)] {
            let items = in_force(read(&on(day)).unwrap());
            let start: Vec<State> = items.iter().map(Item::at_start).collect();
            let known: Vec<Known> = items.iter().zip(&start).collect();
            let got = (decide(&known, &|_, _| None, Some(&reads)), follow(&known, "say", &|_, _| None, Some(&reads)).len(), said(&known, &|_, _| None).len());
            assert_eq!(got, if counts { (Decision::Deny, 2, 1) } else { (Decision::Allow, 0, 0) }, "{day}");
        }
    }

    #[test]
    fn an_owner_is_a_name_and_a_date_is_a_date() {
        for (line, why) in [("owner = \" \"", "owner needs a name"), ("owner = 3", "owner needs a name"), ("until = \"soon\"", "until needs a date"), ("until = 2027-03-01", "in quotes"), ("from = \"soon\"", "from needs a date"), ("from = \"2027-01-02\"\nuntil = \"2027-01-01\"", "ends before it begins")] {
            let said = read(&format!("[[control]]\non = {{ effect = \"run\" }}\ndecide = \"deny\"\n{line}\n\n[end]\n"));
            assert!(said.as_ref().is_err_and(|e| e.contains(why)), "{line}: {said:?}");
        }
    }
}
