//! The rules of a company, the same on many computers (question 014, and Theorem 12 of the paper on governance).
//!
//! `gal sign` makes one file of them: the rules as somebody wrote them, and above them a number, a last day and a signature. `gal join` takes that file on a
//! computer. From then on each agent asks a second `gal follow` before its actions, in every project and beside the project's own rules. It can refuse and ask, and
//! it can't allow. So with it nothing gets looser (Theorem 11), and no project has to know of it.
//!
//! The signature comes first, then the last day, then the number. If one of them is wrong, the rules aren't even read, and a person is asked about every action.

use crate::agent::{Agent, CLAUDE, GEMINI, PLUGIN_TEXT};
use crate::apply::{self, count};
use crate::follow::real;
use crate::form::{self, is_date, names_a_program, today, Item};
use crate::managed;
use base64::{engine::general_purpose::URL_SAFE_NO_PAD as B64, Engine};
use ring::rand::SystemRandom;
use ring::signature::{Ed25519KeyPair, KeyPair, UnparsedPublicKey, ED25519};
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::BTreeSet;
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const SIGN: &str = "usage: gal sign [FILE] --until DATE [--as NAME] [--to FILE] [--key FILE]

Makes one signed file of your rules, for all computers of your company.

  FILE         the rules, .agents/rules.gal without it
  --until      the last day on which they count, such as 2027-03-01. After it, agents ask a
               person about everything, so sign the next ones before that
  --as         what your company is called. Needed the first time only
  --to         the signed file, company.gal without it. If it is there, the next number is given
  --key        the file with your key, ~/.config/gal/signing.key without it. The first time, one
               is made. Who has this file can give rules to all of your computers";

const JOIN: &str = "usage: gal join [ADDRESS|FILE --key KEY] [--leave]

Takes the signed rules of your company on this computer. They count in every project, for each
agent that is installed, and beside the project's own rules: the stricter one counts. gal looks
for new ones at the address at most once an hour, when a session starts.

  --key        whose signature is good here. gal sign prints it. Needed the first time only
  --leave      take them out again

Without anything it says whose rules this computer follows.";

const FILE: &str = ".agents/company.gal";
const PIN: &str = ".agents/company.json";
const OURS_IN_OPENCODE: &str = ".config/opencode/plugins/gal-company.js";
/// Whoever changes these takes the rules off this computer.
const OWN: [&str; 6] = [FILE, PIN, CLAUDE, ".codex/hooks.json", GEMINI, OURS_IN_OPENCODE];
const HEAD: &str = "# gal set ";
const SEAL: &str = "# signed ";
/// No set of rules is as long as this.
const MOST: u64 = 1_000_000;
const HOUR: u64 = 3_600;

/// Signed rules, after the signature was checked.
#[derive(Debug)]
pub struct Set {
    pub name: String,
    pub number: u64,
    pub until: String,
    pub items: Vec<Item>,
}

impl Set {
    /// The set, if it is the newest that this computer knows and its last day isn't over.
    fn counts(self, newest: u64) -> Result<Set, String> {
        if self.number < newest {
            return Err(format!("number {} was replaced: this computer has had number {newest}", self.number));
        }
        if self.until < today() {
            return Err(format!("number {} was good until {}", self.number, self.until));
        }
        Ok(self)
    }
}

/// What this computer keeps beside them.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
struct Pin {
    key: String,
    /// The highest number that was ever here. An older set is good no more, although its signature is.
    number: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    from: Option<String>,
    /// When gal last looked for new ones.
    #[serde(default)]
    looked: u64,
}

/// The first line, the signature and the rules. The rules begin where the second line ends, and are signed as they are, to the last sign.
fn parts(text: &str) -> Option<(&str, &str, &str)> {
    let (head, rest) = text.split_once('\n').filter(|(head, _)| head.starts_with(HEAD))?;
    let (seal, rules) = rest.strip_prefix(SEAL)?.split_once('\n')?;
    Some((head, seal, rules))
}

fn signed(head: &str, rules: &str) -> Vec<u8> {
    format!("{head}\n{rules}").into_bytes()
}

/// Checks the signature, and only then reads what the file says.
fn open(text: &str, key: &str) -> Result<Set, String> {
    let (head, seal, rules) = parts(text).ok_or("this isn't a file that gal sign made")?;
    let good = B64.decode(key).ok().zip(B64.decode(seal).ok()).is_some_and(|(key, seal)| UnparsedPublicKey::new(&ED25519, key).verify(&signed(head, rules), &seal).is_ok());
    if !good {
        return Err("the signature isn't good: it was made with another key, or the file was changed after it".into());
    }
    let said = || {
        let (number, rest) = head.strip_prefix(HEAD)?.split_once(" of ")?;
        let (name, until) = rest.rsplit_once(" until ")?;
        Some((name.to_string(), number.parse().ok()?, until.to_string())).filter(|(_, _, until)| is_date(until))
    };
    let (name, number, until) = said().ok_or("its first line says no number and no last day")?;
    let items = form::read(rules)?;
    travels(&items)?;
    Ok(Set { name, number, until, items })
}

/// Can `gal follow` carry each of them on a computer that has nothing but this file?
fn travels(items: &[Item]) -> Result<(), String> {
    for item in items {
        let has_program = ["program", "perform"].iter().any(|w| item.when.contains_key(*w) || item.then.contains_key(*w)) || item.then.values().any(names_a_program);
        let why = match item.word() {
            _ if has_program => "it names a program, and only the rules are sent",
            Some(("set", _)) => "a setting belongs in the project's own rules",
            Some(("decide", v)) if v == "allow" => "these rules can only refuse and ask. A project's own rules can allow",
            _ => continue,
        };
        return Err(format!("{}: {why}", apply::label(item)));
    }
    Ok(())
}

pub fn home() -> Result<PathBuf, String> {
    let home = std::env::var_os("HOME").or_else(|| std::env::var_os("USERPROFILE")).filter(|h| !h.is_empty()).ok_or("there is no home folder")?;
    Ok(real(Path::new(&home)))
}

fn now() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |t| t.as_secs())
}

fn text_of(path: &Path) -> Result<Option<String>, String> {
    match fs::read_to_string(path) {
        Ok(text) => Ok(Some(text)),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(None),
        Err(e) => Err(format!("{} can't be read: {}", path.display(), e.kind())),
    }
}

impl Pin {
    fn read(home: &Path) -> Result<Option<Pin>, String> {
        let Some(text) = text_of(&home.join(PIN))? else { return Ok(None) };
        serde_json::from_str(&text).map(Some).map_err(|_| format!("~/{PIN} is damaged"))
    }

    fn write(&self, home: &Path) -> Result<(), String> {
        let text = serde_json::to_string_pretty(self).map_err(|e| e.to_string())? + "\n";
        apply::write(&home.join(PIN), &text).map_err(|e| format!("~/{PIN} can't be written: {}", e.kind()))
    }

    /// Takes a set, if it is good and newer than what was here.
    fn take(&mut self, home: &Path, text: &str) -> Result<Set, String> {
        let set = open(text, &self.key)?.counts(self.number)?;
        let there = text_of(&home.join(FILE))?.filter(|t| open(t, &self.key).is_ok());
        if set.number == self.number && there.as_ref().is_some_and(|t| t != text) {
            return Err(format!("there are two different sets with number {}. Sign yours again", set.number));
        }
        if there.as_deref() != Some(text) {
            apply::write(&home.join(FILE), text).map_err(|e| format!("~/{FILE} can't be written: {}", e.kind()))?;
        }
        self.number = set.number;
        self.write(home)?;
        Ok(set)
    }
}

/// The set that counts on this computer now. An error says why there is none that does.
pub fn here() -> Result<Set, String> {
    let home = home()?;
    let pin = Pin::read(&home)?.ok_or(format!("~/{PIN} isn't there"))?;
    open(&text_of(&home.join(FILE))?.ok_or(format!("~/{FILE} isn't there"))?, &pin.key)?.counts(pin.number)
}

/// Looks for a newer set, at most once an hour. If there is none or nobody answers, what is here counts until its last day.
pub fn look() {
    let Some((home, mut pin)) = home().ok().and_then(|home| Some((home.clone(), Pin::read(&home).ok()??))) else { return };
    let Some(from) = pin.from.clone().filter(|_| now().saturating_sub(pin.looked) > HOUR) else { return };
    pin.looked = now();
    // First of all, so that a server that doesn't answer keeps nobody waiting twice.
    if pin.write(&home).is_ok() {
        let _ = fetch(&from, Duration::from_secs(3)).and_then(|text| pin.take(&home, &text));
    }
}

fn is_address(from: &str) -> bool {
    from.starts_with("https://") || from.starts_with("http://")
}

fn fetch(from: &str, most: Duration) -> Result<String, String> {
    let agent = ureq::AgentBuilder::new().timeout(most).build();
    let answer = agent.get(from).call().map_err(|e| match e {
        ureq::Error::Status(code, _) => format!("{from} answered {code}"),
        ureq::Error::Transport(_) => format!("nobody answers at {from}"),
    })?;
    let mut text = String::new();
    answer.into_reader().take(MOST).read_to_string(&mut text).map_err(|e| format!("{from}: {}", e.kind()))?;
    Ok(text)
}

/// The files that carry these rules, and those in which somebody can switch off the programs of an agent: for the person, and for a project.
pub fn own(home: &Path, projects: &[&Path]) -> BTreeSet<PathBuf> {
    let switches = || Agent::ALL.into_iter().flat_map(|a| managed::switches(a).iter().copied());
    let theirs = projects.iter().chain([&home]).flat_map(|f| switches().map(|path| f.join(path)));
    OWN.iter().map(|path| home.join(path)).chain(theirs).collect()
}

/// The agent takes these rules off this computer only when a person says yes. `files` are those of `own`, where they really lie, and
/// `follow` asks about them in small letters.
pub fn guards(files: BTreeSet<String>) -> impl Iterator<Item = Item> {
    let map = |v: Value| v.as_object().cloned().unwrap_or_default();
    // A folder can be called `[id]`.
    let exactly = |path: &str| path.chars().map(|c| if "*?[".contains(c) { format!("[{c}]") } else { c.into() }).collect::<String>();
    // The links count too, and the switches of every other project.
    let links = OWN.iter().map(|path| format!("~/{path}"));
    let others = Agent::ALL.into_iter().flat_map(|a| managed::switches(a).iter().map(|path| format!("*/{path}")));
    let all: BTreeSet<String> = files.iter().flat_map(|path| [exactly(path), exactly(&path.to_lowercase())]).chain(links).chain(others).collect();
    let files = all.into_iter().map(|path| json!({ "effect": "write", "target": path }));
    files.chain([json!({ "effect": "run", "target": "*gal join *" })]).map(move |on| Item { when: Map::new(), on: Some(map(on)), then: map(json!({ "decide": "ask" })), owner: None, until: None, r#ref: None })
}

/// What a command line says: what stands alone, and what follows a word.
fn read_args(args: Vec<String>, words: &[&str], usage: &str) -> Result<(Vec<String>, Vec<Option<String>>), i32> {
    let (mut alone, mut after) = (Vec::new(), vec![None; words.len()]);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        if arg == "-h" || arg == "--help" {
            println!("{usage}");
            return Err(0);
        }
        match words.iter().position(|w| *w == arg) {
            Some(n) => after[n] = args.next().filter(|v| !v.is_empty()),
            None => alone.push(arg),
        }
    }
    Ok((alone, after))
}

fn wrong(usage: &str) -> i32 {
    eprintln!("{usage}");
    2
}

fn said(command: &str, done: Result<String, String>) -> i32 {
    match done {
        Ok(text) => {
            print!("{text}");
            0
        }
        Err(why) => {
            eprintln!("{command}: {why}.");
            1
        }
    }
}

pub fn run_sign(args: Vec<String>) -> i32 {
    let (alone, after) = match read_args(args, &["--until", "--as", "--to", "--key"], SIGN) {
        Ok(read) => read,
        Err(code) => return code,
    };
    let [until, name, to, key] = after.try_into().unwrap_or_default();
    let Some(until) = until.filter(|_| alone.len() < 2 && !alone.iter().any(|a| a.starts_with('-'))) else { return wrong(SIGN) };
    let to = to.map_or("company.gal".into(), PathBuf::from);
    said("gal sign", sign(Path::new(alone.first().map_or(form::FILE, String::as_str)), &until, name, &to, key.map(PathBuf::from)))
}

fn sign(from: &Path, until: &str, name: Option<String>, to: &Path, key: Option<PathBuf>) -> Result<String, String> {
    if !is_date(until) || until < today().as_str() {
        return Err("--until needs a day that isn't over, such as 2027-03-01".into());
    }
    let text = text_of(from)?.ok_or(format!("there is no {}", from.display()))?;
    // Somebody can also keep the rules in the signed file itself.
    let rules = parts(&text).map_or(text.as_str(), |(_, _, rules)| rules);
    let items = form::read(rules).map_err(|why| format!("{}: {why}", from.display()))?;
    travels(&items)?;
    let before = text_of(to)?;
    let nameless = "say what your company is called: --as NAME";
    if name.is_none() && before.is_none() {
        return Err(nameless.into());
    }
    let key = key.map_or_else(|| home().map(|h| h.join(".config/gal/signing.key")), Ok)?;
    let (pair, made) = pair(&key, before.is_none())?;
    let public = B64.encode(pair.public_key().as_ref());
    let old = before.as_ref().map(|t| open(t, &public).map_err(|why| format!("{}: {why}", to.display()))).transpose()?;
    let name = name.or(old.as_ref().map(|o| o.name.clone())).ok_or(nameless)?;
    if name.trim() != name || name.is_empty() || name.len() > 100 || name.chars().any(char::is_control) {
        return Err("--as needs a name in one line".into());
    }
    if let Some(old) = old.as_ref().filter(|o| o.until == until && o.name == name && before.as_deref().and_then(parts).is_some_and(|(_, _, r)| r == rules)) {
        return Ok(format!("Nothing changed: {} is number {}, until {until}.\n", to.display(), old.number));
    }
    let number = old.map_or(1, |o| o.number + 1);
    let head = format!("{HEAD}{number} of {name} until {until}");
    let seal = B64.encode(pair.sign(&signed(&head, rules)));
    apply::write(to, &format!("{head}\n{SEAL}{seal}\n{rules}")).map_err(|e| format!("{} can't be written: {}", to.display(), e.kind()))?;
    let mut out = format!("{} is number {number} of {name}: {}, until {until}.\n", to.display(), count(items.len(), "item"));
    if made {
        out += &format!("Your key is new: {}. Who has this file can give rules to all of your computers, and without it you can't sign the next ones.\n", key.display());
    }
    Ok(out + &format!("\nPut the file where your computers can read it. Then, once on each of them:\n\n  gal join ADDRESS --key {public}\n"))
}

/// The key that signs. The first time it is made, and only its owner can read it.
fn pair(path: &Path, first: bool) -> Result<(Ed25519KeyPair, bool), String> {
    let bad = || format!("{} isn't a key that gal made", path.display());
    let read = |text: &str| B64.decode(text.trim()).ok().and_then(|k| Ed25519KeyPair::from_pkcs8(&k).ok()).ok_or_else(bad);
    if let Some(text) = text_of(path)? {
        return Ok((read(&text)?, false));
    }
    if !first {
        return Err(format!("there is no key at {}. The next number has to be signed with the same key as the last one", path.display()));
    }
    let new = Ed25519KeyPair::generate_pkcs8(&SystemRandom::new()).map_err(|_| "this computer can't make a key")?;
    let cant = |e: std::io::Error| format!("{} can't be written: {}", path.display(), e.kind());
    fs::create_dir_all(path.parent().unwrap_or(path)).map_err(cant)?;
    let mut file = fs::OpenOptions::new();
    file.write(true).create_new(true);
    #[cfg(unix)]
    std::os::unix::fs::OpenOptionsExt::mode(&mut file, 0o600);
    let text = B64.encode(new.as_ref());
    file.open(path).and_then(|mut f| f.write_all(format!("{text}\n").as_bytes())).map_err(cant)?;
    Ok((read(&text)?, true))
}

pub fn run_join(args: Vec<String>) -> i32 {
    let (mut alone, after) = match read_args(args, &["--key"], JOIN) {
        Ok(read) => read,
        Err(code) => return code,
    };
    let [key] = after.try_into().unwrap_or_default();
    let leaves = alone.iter().any(|a| a == "--leave");
    alone.retain(|a| a != "--leave");
    if alone.len() > 1 || alone.iter().any(|a| a.starts_with('-')) || leaves && (!alone.is_empty() || key.is_some()) || alone.is_empty() && key.is_some() {
        return wrong(JOIN);
    }
    let done = home().and_then(|home| match alone.pop() {
        _ if leaves => leave(&home),
        Some(from) => join(&home, &from, key),
        None => status(&home),
    });
    said("gal join", done)
}

fn join(home: &Path, from: &str, key: Option<String>) -> Result<String, String> {
    let before = Pin::read(home)?;
    let mut pin = match (before.clone(), key) {
        (Some(pin), Some(key)) if pin.key != key => return Err("this computer follows rules with another key. Take them out first: gal join --leave".into()),
        (Some(pin), _) => pin,
        (None, Some(key)) => Pin { key, ..Pin::default() },
        (None, None) => return Err("whose signature is good? Add --key and the key that your company gave you".into()),
    };
    let text = if is_address(from) { fetch(from, Duration::from_secs(20))? } else { text_of(Path::new(from))?.ok_or(format!("there is no {from}"))? };
    open(&text, &pin.key)?;
    // Everything that has to change is read before the first file is written.
    let agents = agents(home);
    let changes = agents.iter().map(|a| settings(home, *a, true)).collect::<Result<Vec<_>, _>>()?;
    pin.from = Some(from.to_string()).filter(|f| is_address(f));
    pin.looked = now();
    let set = pin.take(home, &text)?;
    changes.into_iter().try_for_each(|c| carry_out(home, c))?;
    let mut out = format!("This computer follows the rules of {}: number {}, until {}.\n\n", set.name, set.number, set.until);
    for item in &set.items {
        out += &format!("  {}\n", apply::label(item));
    }
    let (on, off) = asked(home);
    out += &format!("\nThey count in every project, in {}.\n", names(&on));
    if !off.is_empty() {
        out += &format!("Not in {}: somebody switched its programs off in its settings, with disableAllHooks, hooksConfig or features.hooks.\n", names(&off));
    }
    if agents.contains(&Agent::Codex) {
        out += "Codex waits until you trust it: type /hooks in Codex. Once is enough, also when the rules change.\n";
    }
    if agents.len() < Agent::ALL.len() {
        out += "If you install another agent later, run this again.\n";
    }
    if pin.from.is_none() {
        out += "They came from a file, so gal can't look for new ones. Run this again when there are some.\n";
    }
    Ok(out)
}

fn leave(home: &Path) -> Result<String, String> {
    if Pin::read(home).is_ok_and(|p| p.is_none()) && !home.join(FILE).exists() {
        return Err("this computer follows no company's rules".into());
    }
    let changes = Agent::ALL.iter().map(|a| settings(home, *a, false)).collect::<Result<Vec<_>, _>>()?;
    changes.into_iter().try_for_each(|c| carry_out(home, c))?;
    for file in [FILE, PIN] {
        if let Err(e) = fs::remove_file(home.join(file)).or_else(|e| if e.kind() == std::io::ErrorKind::NotFound { Ok(()) } else { Err(e) }) {
            return Err(format!("~/{file} can't be taken away: {}", e.kind()));
        }
    }
    Ok("The company's rules are gone from this computer. Those of your projects stay as they are.\n".into())
}

/// The agents here that ask for the company's rules before each action, and those that don't.
fn asked(home: &Path) -> (Vec<Agent>, Vec<Agent>) {
    let here = std::env::current_dir().unwrap_or_default();
    let on: Vec<Agent> = Agent::ALL.into_iter().filter(|a| settings(home, *a, true).is_ok_and(|c| c.is_none()) && !managed::ignores(*a, &here).hooks).collect();
    let off = agents(home).into_iter().filter(|a| !on.contains(a)).collect();
    (on, off)
}

/// What a team may know about these rules on this computer: whose they are, their number and last day, and what is wrong with them. None if it follows no company's.
pub fn told(computer: &str) -> Option<Value> {
    let home = home().ok()?;
    let pin = Pin::read(&home).map_or(Some(Pin::default()), |pin| pin)?;
    let set = text_of(&home.join(FILE)).ok().flatten().and_then(|t| open(&t, &pin.key).ok());
    let (name, number, until) = set.map(|s| (s.name, s.number, s.until)).unwrap_or_default();
    let (on, off) = asked(&home);
    let names = |all: &[Agent]| all.iter().map(|a| a.name()).collect::<Vec<_>>();
    Some(json!({ "schema": 1, "computer": computer, "name": name, "number": number, "until": until, "problem": here().err().unwrap_or_default(), "agents": names(&on), "without": names(&off) }))
}

fn status(home: &Path) -> Result<String, String> {
    if Pin::read(home)?.is_none() {
        return Ok("This computer follows no company's rules. Take some: gal join ADDRESS --key KEY\n".into());
    }
    let set = here().map_err(|why| format!("no action goes through by itself here, because {why}. Take the new rules: gal join ADDRESS"))?;
    let (on, off) = asked(home);
    let mut out = format!("This computer follows the rules of {}: number {}, until {}, in {}.\n", set.name, set.number, set.until, names(&on));
    if !off.is_empty() {
        out += &format!("Not in {}. Run gal join ADDRESS again. It says so if somebody switched its programs off.\n", names(&off));
    }
    Ok(out)
}

fn names(agents: &[Agent]) -> String {
    let names: Vec<&str> = agents.iter().map(|a| a.name()).collect();
    match names.split_last() {
        None => "no agent".into(),
        Some((one, [])) => one.to_string(),
        Some((last, all)) => format!("{} and {last}", all.join(", ")),
    }
}

/// The agents that a person has on this computer: those that keep something in the home folder.
fn agents(home: &Path) -> Vec<Agent> {
    let folder = |a: &Agent| if *a == Agent::OpenCode { ".config/opencode" } else { a.files().1.split('/').next().unwrap_or_default() };
    Agent::ALL.into_iter().filter(|a| home.join(folder(a)).is_dir()).collect()
}

/// A file of the home folder with its new text, or without one if it goes.
type Change = Option<(String, Option<String>)>;

/// What has to change in the person's own settings of an agent, so that it asks for the company's rules, or no longer does.
fn settings(home: &Path, agent: Agent, on: bool) -> Result<Change, String> {
    if agent != Agent::OpenCode {
        return apply::at_home(home, agent, on);
    }
    let new = on.then(|| PLUGIN_TEXT.replace("\"opencode\"]", "\"opencode\", \"company\"]").replace("Written by gal apply", "Written by gal join").replace(form::FILE, &format!("~/{FILE}")));
    Ok(Some((OURS_IN_OPENCODE.into(), new.clone())).filter(|_| !text_of(&home.join(OURS_IN_OPENCODE)).is_ok_and(|was| was == new)))
}

fn carry_out(home: &Path, change: Change) -> Result<(), String> {
    let Some((path, text)) = change else { return Ok(()) };
    // Some people keep these files elsewhere, with a link to them. The link stays.
    let to = real(&home.join(&path));
    text.map_or_else(|| fs::remove_file(&to), |text| apply::write(&to, &text)).map_err(|e| format!("~/{path} can't be written: {}", e.kind()))
}
