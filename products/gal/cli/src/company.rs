//! The rules of a company, the same on many computers (question 014, and Theorem 12 of the paper on governance).
//!
//! `gal sign` makes one file of them: the rules as somebody wrote them, the programs that they name, and above them a number, a last day and a signature. `gal join` takes that file on a
//! computer. From then on each agent asks a second `gal follow` before its actions, in every project and beside the project's own rules. It can refuse and ask, and
//! it can't allow. So with it nothing gets looser (Theorem 11), and no project has to know of it.
//!
//! `gal join --everyone` is for administrators. The rules, the key and the entries for the agents then lie where a person can't change them (question 014, part 2).
//!
//! The signature comes first, then the last day, then the number. If one of them is wrong, the rules aren't even read, and a person is asked about every action.

use crate::agent::{Agent, CLAUDE, GEMINI};
use crate::apply::{self, count};
use crate::follow::{self, real};
use crate::form::{self, is_date, names_a_program, today, Item};
use crate::managed;
use crate::record::sum;
use base64::{engine::general_purpose::URL_SAFE_NO_PAD as B64, Engine};
use ring::digest::{digest, SHA256};
use ring::rand::SystemRandom;
use ring::signature::{Ed25519KeyPair, KeyPair, UnparsedPublicKey, ED25519};
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const SIGN: &str = "usage: gal sign [FILE] --until DATE [--as NAME] [--to FILE] [--key FILE]

Makes one signed file of your rules, for all computers of your company. A program that a rule
names goes into it too, from programs/NAME beside FILE.

  FILE         the rules, .agents/rules.gal without it
  --until      the last day on which they count, such as 2027-03-01. After it, agents ask a
               person about everything, so sign the next ones before that
  --as         what your company is called. Needed the first time only
  --to         the signed file, company.gal without it. If it is there, the next number is given
  --key        the file with your key, ~/.config/gal/signing.key without it. The first time, one
               is made. Who has this file can give rules to all of your computers";

const JOIN: &str = "usage: gal join [ADDRESS|FILE --key KEY] [--programs] [--everyone] [--leave]

Takes the signed rules of your company on this computer. They count in every project, for each
agent that is installed, and beside the project's own rules: the stricter one counts. gal looks
for new ones at the address at most once an hour, when a session starts.

  --key        whose signature is good here. gal sign prints it. Needed the first time only
  --programs   take rules that bring programs. These run on this computer, with your rights. Needed
               once: it counts for the programs of later rules too
  --everyone   for everyone on this computer, so that only an administrator can take them out.
               Run it as one, with sudo
  --leave      take them out again

Without anything it says whose rules this computer follows.";

const FILE: &str = ".agents/company.gal";
const PIN: &str = ".agents/company.json";
/// Newer rules than an administrator put on this computer, as a session of this person found them. They count only with the administrator's key.
const NEWER: &str = ".agents/everyone.gal";
const NEWER_PIN: &str = ".agents/everyone.json";
const OURS_IN_OPENCODE: &str = ".config/opencode/plugins/gal-company.js";
/// Whoever changes these takes the rules off this computer.
const OWN: [&str; 9] = [FILE, PIN, NEWER, NEWER_PIN, CLAUDE, ".codex/hooks.json", GEMINI, ".gemini/config/hooks.json", OURS_IN_OPENCODE];
const HEAD: &str = "# gal set ";
const SEAL: &str = "# signed ";
/// No set of rules is as long as this.
const MOST: u64 = 1_000_000;
const HOUR: u64 = 3_600;
/// Under the signature, a line for each program that the rules name. An older gal takes it for a comment, finds a program in a rule, and refuses the file.
const PROGRAM: &str = "# gal program ";
/// With more than this, the signed file could get longer than `MOST`.
const PROGRAMS_MOST: usize = 500_000;
/// Where the programs lie that rules of a person brought, and those of newer ones that a session found for everyone.
const BROUGHT: &str = ".agents/company.programs";
const NEWER_BROUGHT: &str = ".agents/everyone.programs";

/// A program that signed rules bring.
#[derive(Debug, Clone)]
pub struct Program {
    /// What the rules call it.
    pub name: String,
    bytes: Vec<u8>,
    /// Where this computer keeps it.
    pub at: PathBuf,
}

impl Program {
    fn new(name: &str, bytes: Vec<u8>) -> Program {
        Program { name: name.into(), bytes, at: PathBuf::new() }
    }

    /// Is it still on this computer as it was signed?
    pub fn intact(&self) -> bool {
        fs::read(&self.at).is_ok_and(|bytes| bytes == self.bytes)
    }

    fn sum(&self) -> String {
        digest(&SHA256, &self.bytes).as_ref().iter().map(|b| format!("{b:02x}")).collect()
    }

    /// The file that keeps it. Other bytes get another file, so that newer rules never change a program that still counts.
    fn file(&self) -> String {
        format!("{}-{}", self.name, &self.sum()[..16])
    }

    /// Its line under the signature.
    fn line(&self) -> String {
        format!("{PROGRAM}{} sha256:{} {}\n", self.name, self.sum(), B64.encode(&self.bytes))
    }
}

/// Signed rules, after the signature was checked.
#[derive(Debug)]
pub struct Set {
    pub name: String,
    pub number: u64,
    pub until: String,
    pub items: Vec<Item>,
    pub programs: Vec<Program>,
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

    /// Each program lies where it was put, as it was signed. If one doesn't, nothing of these rules can be followed.
    fn intact(self) -> Result<Set, String> {
        match self.programs.iter().find(|p| !p.intact()) {
            Some(p) => Err(format!("the program {} of {} was changed or is gone: {}. gal join puts it back", p.name, self.name, shown(&p.at))),
            None => Ok(self),
        }
    }

    /// Both as one. A program of the second with the name of another one of the first gets a name of its own, so that each rule starts its own. Where both
    /// bring the same one, the first is found first: an administrator's copy, which a person can't change.
    fn and(mut self, mut other: Set) -> Set {
        for program in &mut other.programs {
            if self.programs.iter().any(|p| p.name == program.name && p.bytes != program.bytes) {
                let own = format!("{}-{}", program.name, &program.sum()[..8]);
                rename(&mut other.items, &program.name, &own);
                program.name = own;
            }
        }
        self.items.extend(other.items);
        self.programs.extend(other.programs);
        self
    }
}

/// Each rule that starts or asks the program `old` does so under the name `new`.
fn rename(items: &mut [Item], old: &str, new: &str) {
    let to = |v: &mut Value| {
        if v.as_str() == Some(old) {
            *v = new.into();
        }
    };
    for item in items {
        for word in ["program", "perform"] {
            item.when.get_mut(word).into_iter().chain(item.then.get_mut(word)).for_each(to);
        }
        item.then.values_mut().filter(|v| names_a_program(v)).filter_map(|v| v.get_mut("program")).for_each(to);
    }
}

/// The names of the programs that a rule starts or asks.
fn named(item: &Item) -> impl Iterator<Item = &str> + '_ {
    let by_word = ["program", "perform"].into_iter().flat_map(move |w| [item.when.get(w), item.then.get(w)]).flatten();
    let asked = item.then.values().filter(|v| names_a_program(v)).filter_map(|v| v.get("program"));
    by_word.chain(asked).filter_map(Value::as_str)
}

/// What this computer keeps beside them.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
struct Pin {
    key: String,
    /// The highest number that was ever here. An older set is good no more, although its signature is.
    number: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    from: Option<String>,
    /// When gal last looked for new ones. A time that hasn't come yet doesn't count, or somebody could write one and never get newer rules.
    #[serde(default)]
    looked: u64,
    /// The person said yes to rules that bring programs.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    programs: bool,
    /// The number of newer rules that bring programs, and wait for that yes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    waiting: Option<u64>,
    /// The files for administrators that gal wrote, each with its sum. What somebody else wrote there, gal leaves alone.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    wrote: BTreeMap<String, String>,
}

/// Where a set lies, and beside it what this computer keeps.
struct Place {
    set: PathBuf,
    pin: PathBuf,
    programs: PathBuf,
}

impl Place {
    /// What a person joined.
    fn own(home: &Path) -> Place {
        Place { set: home.join(FILE), pin: home.join(PIN), programs: home.join(BROUGHT) }
    }

    /// What an administrator joined for everyone.
    fn everyone() -> Place {
        Place { set: managed::ours().join("company.gal"), pin: managed::ours().join("company.json"), programs: managed::ours().join("company.programs") }
    }

    fn newer(home: &Path) -> Place {
        Place { set: home.join(NEWER), pin: home.join(NEWER_PIN), programs: home.join(NEWER_BROUGHT) }
    }

    fn read(&self, key: &str) -> Result<Set, String> {
        let mut set = open(&text_of(&self.set)?.ok_or(format!("{} isn't there", shown(&self.set)))?, key)?;
        set.programs.iter_mut().for_each(|p| p.at = self.programs.join(p.file()));
        Ok(set)
    }
}

/// A place as a person knows it.
fn shown(path: &Path) -> String {
    match home().ok().as_deref().and_then(|h| path.strip_prefix(h).ok()) {
        Some(inside) => format!("~/{}", inside.display()),
        None => path.display().to_string(),
    }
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
    let (programs, rules) = carried(rules)?;
    let items = form::read(rules)?;
    travels(&items, &programs)?;
    Ok(Set { name, number, until, items, programs })
}

/// The programs under the signature, and the rules after them.
fn carried(mut rest: &str) -> Result<(Vec<Program>, &str), String> {
    let mut programs = Vec::<Program>::new();
    while let Some(line) = rest.strip_prefix(PROGRAM) {
        let (line, after) = line.split_once('\n').ok_or("a line with a program is cut off")?;
        let program = match line.split(' ').collect::<Vec<_>>()[..] {
            [name, sum, bytes] => B64.decode(bytes).ok().map(|bytes| Program::new(name, bytes)).filter(|p| sum.strip_prefix("sha256:") == Some(&p.sum())),
            _ => None,
        };
        let program = program.filter(|p| follow::is_a_name(&p.name) && programs.iter().all(|q| q.name != p.name)).ok_or("a line with a program isn't as gal writes it")?;
        programs.push(program);
        rest = after;
    }
    Ok((programs, rest))
}

/// Can `gal follow` carry each of them on a computer that has nothing but this file?
fn travels(items: &[Item], programs: &[Program]) -> Result<(), String> {
    for item in items {
        if let Some(name) = named(item).find(|name| programs.iter().all(|p| p.name != *name)) {
            return Err(format!("{}: it names the program {name}, and there is no programs/{name} beside the rules", apply::label(item)));
        }
        let why = match item.word() {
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
    fn read(place: &Place) -> Result<Option<Pin>, String> {
        let Some(text) = text_of(&place.pin)? else { return Ok(None) };
        serde_json::from_str(&text).map(Some).map_err(|_| format!("{} is damaged", shown(&place.pin)))
    }

    fn write(&self, place: &Place) -> Result<(), String> {
        put(&place.pin, &(serde_json::to_string_pretty(self).map_err(|e| e.to_string())? + "\n"))
    }

    /// Takes a set, if it is good and newer than what was here.
    fn take(&mut self, place: &Place, text: &str) -> Result<Set, String> {
        let set = open(text, &self.key)?.counts(self.number)?;
        if !set.programs.is_empty() && !self.programs {
            self.waiting = Some(set.number);
            self.write(place)?;
            return Err(format!("number {} brings programs, and nobody said yes to them here", set.number));
        }
        let there = text_of(&place.set)?.filter(|t| open(t, &self.key).is_ok());
        if set.number == self.number && there.as_ref().is_some_and(|t| t != text) {
            return Err(format!("there are two different sets with number {}. Sign yours again", set.number));
        }
        // The programs first and the rules after them: each version of a program has its own file, so the rules that count are whole at every moment.
        for program in &set.programs {
            put_with(&place.programs.join(program.file()), &program.bytes, true)?;
        }
        if there.as_deref() != Some(text) {
            put(&place.set, text)?;
            // What neither these rules nor those before them bring can go. A file with an ending is one that somebody is writing.
            let before = there.and_then(|t| open(&t, &self.key).ok()).map_or_else(Vec::new, |s| s.programs);
            let kept: BTreeSet<PathBuf> = set.programs.iter().chain(&before).map(|p| place.programs.join(p.file())).collect();
            let old = fs::read_dir(&place.programs).into_iter().flatten().flatten().map(|e| e.path()).filter(|f| f.extension().is_none() && !kept.contains(f));
            old.for_each(|f| drop(fs::remove_file(f)));
        }
        self.number = set.number;
        self.waiting = None;
        self.write(place)?;
        Ok(set)
    }

    /// The administrator's pin with what this person's sessions found out since: the newest number, and when they last looked.
    fn of_everyone(home: &Path) -> Result<Option<Pin>, String> {
        let Some(pin) = Pin::read(&Place::everyone())? else { return Ok(None) };
        let since = Pin::read(&Place::newer(home)).ok().flatten().filter(|p| p.key == pin.key).unwrap_or_default();
        Ok(Some(Pin { number: pin.number.max(since.number), looked: pin.looked.max(since.looked), waiting: pin.waiting.max(since.waiting), wrote: BTreeMap::new(), ..pin }))
    }
}

/// Writes one of the files. What lies outside of the home folder is for everyone, so everyone has to be able to read it, whatever the administrator's shell says.
fn put(path: &Path, text: &str) -> Result<(), String> {
    put_with(path, text.as_bytes(), false)
}

/// The same for a program, which also has to start.
fn put_with(path: &Path, bytes: &[u8], starts: bool) -> Result<(), String> {
    let cant = |e: std::io::Error| format!("{} can't be written: {}{}", shown(path), e.kind(), if e.kind() == std::io::ErrorKind::PermissionDenied && !shown(path).starts_with('~') { ". Run this as an administrator, with sudo" } else { "" });
    let new: Vec<&Path> = path.ancestors().skip(1).take_while(|f| !f.exists()).collect();
    apply::write_bytes(path, bytes).map_err(cant)?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let own = shown(path).starts_with('~');
        if starts || !own {
            fs::set_permissions(path, PermissionsExt::from_mode(if own { 0o700 } else if starts { 0o755 } else { 0o644 })).map_err(cant)?;
        }
        if !own {
            new.iter().try_for_each(|f| fs::set_permissions(f, PermissionsExt::from_mode(0o755))).map_err(cant)?;
        }
    }
    Ok(())
}

/// The set that counts on this computer now, or none if it follows no company's. An error says why the one that it follows doesn't count.
pub fn counts() -> Result<Option<Set>, String> {
    Ok(match each()? {
        (Some(all), Some(own)) => Some(all.and(own)),
        (all, own) => all.or(own),
    })
}

/// What an administrator gave to everyone, and what this person joined.
pub fn each() -> Result<(Option<Set>, Option<Set>), String> {
    let home = home()?;
    let theirs = Pin::of_everyone(&home)?;
    let everyone = theirs.as_ref().map(|pin| {
        let (first, newer) = (Place::everyone().read(&pin.key), Place::newer(&home).read(&pin.key).ok());
        // Newer ones with programs count only if the administrator said yes to programs.
        let newer = newer.filter(|n| (pin.programs || n.programs.is_empty()) && first.as_ref().map_or(true, |f| n.number > f.number));
        newer.map_or(first, Ok)?.counts(pin.number)?.intact()
    }).transpose()?;
    // Whoever joined the same company by hand before follows it once.
    let own = Pin::read(&Place::own(&home))?.filter(|pin| theirs.as_ref().is_none_or(|t| t.key != pin.key));
    let own = own.map(|pin| {
        let set = Place::own(&home).read(&pin.key)?.counts(pin.number)?;
        if !set.programs.is_empty() && !pin.programs {
            return Err(format!("number {} brings programs, and nobody said yes to them here", set.number));
        }
        set.intact()
    }).transpose()?;
    Ok((everyone, own))
}

/// The same for an agent that asks for a company's rules. Then there have to be some.
pub fn here() -> Result<Set, String> {
    counts()?.ok_or(format!("~/{PIN} isn't there"))
}

/// Looks for a newer set, at most once an hour. If there is none or nobody answers, what is here counts until its last day.
pub fn look() {
    let Ok(home) = home() else { return };
    for (pin, place) in [(Pin::read(&Place::own(&home)), Place::own(&home)), (Pin::of_everyone(&home), Place::newer(&home))] {
        let Some(mut pin) = pin.ok().flatten() else { continue };
        let Some(from) = pin.from.clone().filter(|_| now().abs_diff(pin.looked) > HOUR) else { continue };
        pin.looked = now();
        // First of all, so that a server that doesn't answer keeps nobody waiting twice.
        if pin.write(&place).is_ok() {
            let _ = fetch(&from, Duration::from_secs(3)).and_then(|text| pin.take(&place, &text));
        }
    }
}

/// The folder from which a company's rules name the files of a project, wherever in it the agent was started.
pub fn root_of(start: &Path) -> PathBuf {
    start.ancestors().find(|f| f.join(form::FILE).is_file() || f.join(".git").exists()).unwrap_or(start).to_path_buf()
}

/// What a company's rules can call this place below the folder where somebody works: a project in the home folder has two names for it.
pub fn names_of(here: &Path, place: &str) -> Vec<String> {
    let path = here.join(place);
    let place = path.strip_prefix(root_of(here)).map_or(place.into(), |p| p.to_string_lossy().into_owned());
    let from_home = home().ok().and_then(|h| Some(format!("~/{}", path.strip_prefix(h).ok()?.display())));
    from_home.into_iter().chain([place]).collect()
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
    let theirs = projects.iter().chain([&home]).flat_map(|f| switches().flat_map(|path| managed::there(f, path)).chain(managed::listed(f)));
    let everyone = Place::everyone();
    let entries = managed::entries("gal").into_iter().map(|e| e.path);
    let folders = [BROUGHT, NEWER_BROUGHT].map(|f| home.join(f)).into_iter().chain([everyone.programs]);
    let programs = folders.flat_map(|f| fs::read_dir(f).into_iter().flatten().flatten().map(|e| e.path()));
    OWN.iter().map(|path| home.join(path)).chain(theirs).chain(programs).chain([everyone.set, everyone.pin, managed::for_opencode()]).chain(entries).collect()
}

/// The agent takes these rules off this computer only when a person says yes. `files` are those of `own`, where they really lie, and
/// `follow` asks about them in small letters.
pub fn guards(files: BTreeSet<String>) -> impl Iterator<Item = Item> {
    let map = |v: Value| v.as_object().cloned().unwrap_or_default();
    // The links count too, and the switches of every other project.
    let folders = [BROUGHT, NEWER_BROUGHT].into_iter().flat_map(|f| [format!("~/{f}"), format!("~/{f}/*")]);
    let links = OWN.iter().map(|path| format!("~/{path}")).chain(folders);
    // Also here, where a folder that a `*` stands for isn't there yet.
    let others = Agent::ALL.into_iter().flat_map(|a| managed::switches(a).iter().flat_map(|path| [path.to_string(), format!("*/{path}")]));
    let all: BTreeSet<String> = files.iter().flat_map(|path| [form::exactly(path), form::exactly(&path.to_lowercase())]).chain(links).chain(others).collect();
    let files = all.into_iter().map(|path| json!({ "effect": "write", "target": path }));
    files.chain([json!({ "effect": "run", "target": "*gal join *" })]).map(move |on| Item { when: Map::new(), on: Some(map(on)), then: map(json!({ "decide": "ask" })), owner: None, from: None, until: None, r#ref: None })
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
    let rules = match parts(&text) {
        Some((_, _, body)) => carried(body)?.1,
        None => text.as_str(),
    };
    if rules.starts_with(PROGRAM) {
        return Err(format!("{}: a first line that begins with \"{PROGRAM}\" is gal's own", from.display()));
    }
    let items = form::read(rules).map_err(|why| format!("{}: {why}", from.display()))?;
    let beside = from.parent().unwrap_or(from).join("programs");
    let key = key.map_or_else(|| home().map(|h| h.join(".config/gal/signing.key")), Ok)?;
    // A program in a signed file is a line that nobody reads. It goes into the next one only while the file is as this key signed it.
    let kept = pair(&key, false).ok().and_then(|(pair, _)| open(&text, &B64.encode(pair.public_key().as_ref())).ok()).map_or_else(Vec::new, |set| set.programs);
    // Only a name can be one of the files there: a rule that names a path brings nothing from it.
    let names: BTreeSet<&str> = items.iter().flat_map(named).filter(|name| follow::is_a_name(name)).collect();
    let programs = names.into_iter().filter_map(|name| match fs::read(beside.join(name)) {
        Ok(bytes) => Some(Ok(Program::new(name, bytes))),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => kept.iter().find(|p| p.name == name).cloned().map(Ok),
        Err(e) => Some(Err(format!("{} can't be read: {}", beside.join(name).display(), e.kind()))),
    });
    let programs = programs.collect::<Result<Vec<_>, _>>()?;
    travels(&items, &programs)?;
    let size: usize = programs.iter().map(|p| p.bytes.len()).sum();
    if size > PROGRAMS_MOST {
        return Err(format!("the programs have {size} bytes together, and at most {PROGRAMS_MOST} go into the file"));
    }
    let body = programs.iter().map(Program::line).collect::<String>() + rules;
    let before = text_of(to)?;
    let nameless = "say what your company is called: --as NAME";
    if name.is_none() && before.is_none() {
        return Err(nameless.into());
    }
    let (pair, made) = pair(&key, before.is_none())?;
    let public = B64.encode(pair.public_key().as_ref());
    let old = before.as_ref().map(|t| open(t, &public).map_err(|why| format!("{}: {why}", to.display()))).transpose()?;
    let name = name.or(old.as_ref().map(|o| o.name.clone())).ok_or(nameless)?;
    if name.trim() != name || name.is_empty() || name.len() > 100 || name.chars().any(char::is_control) {
        return Err("--as needs a name in one line".into());
    }
    if let Some(old) = old.as_ref().filter(|o| o.until == until && o.name == name && before.as_deref().and_then(parts).is_some_and(|(_, _, r)| r == body)) {
        return Ok(format!("Nothing changed: {} is number {}, until {until}.\n", to.display(), old.number));
    }
    let number = old.map_or(1, |o| o.number + 1);
    let head = format!("{HEAD}{number} of {name} until {until}");
    let seal = B64.encode(pair.sign(&signed(&head, &body)));
    let file = format!("{head}\n{SEAL}{seal}\n{body}");
    if file.len() as u64 > MOST {
        return Err(format!("the file would be longer than {MOST} bytes, and a computer reads no more"));
    }
    apply::write(to, &file).map_err(|e| format!("{} can't be written: {}", to.display(), e.kind()))?;
    let with = if programs.is_empty() { String::new() } else { format!(" and {}", count(programs.len(), "program")) };
    let mut out = format!("{} is number {number} of {name}: {}{with}, until {until}.\n", to.display(), count(items.len(), "item"));
    if made {
        out += &format!("Your key is new: {}. Who has this file can give rules to all of your computers, and without it you can't sign the next ones.\n", key.display());
    }
    let yes = if programs.is_empty() {
        ""
    } else {
        out += "It brings programs, which run on each computer that takes them. --programs says yes to that.\n";
        " --programs"
    };
    Ok(out + &format!("\nPut the file where your computers can read it. Then, once on each of them:\n\n  gal join ADDRESS{yes} --key {public}\n"))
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
    let [leaves, everyone, programs] = ["--leave", "--everyone", "--programs"].map(|word| alone.iter().any(|a| a == word));
    alone.retain(|a| a != "--leave" && a != "--everyone" && a != "--programs");
    if alone.len() > 1 || alone.iter().any(|a| a.starts_with('-')) || leaves && (!alone.is_empty() || key.is_some()) || alone.is_empty() && (key.is_some() || programs || everyone && !leaves) {
        return wrong(JOIN);
    }
    let done = home().and_then(|home| match alone.pop() {
        _ if leaves && everyone => leave_for_everyone(),
        _ if leaves => leave(&home),
        Some(from) if everyone => join_for_everyone(&from, key, programs),
        Some(from) => join(&home, &from, key, programs),
        None => status(),
    });
    said("gal join", done)
}

/// The pin for a set from here, and the text of that set.
fn wanted(place: &Place, from: &str, key: Option<String>, programs: bool) -> Result<(Pin, String), String> {
    let mut pin = match (Pin::read(place)?, key) {
        (Some(pin), Some(key)) if pin.key != key => return Err(format!("{} names another key. Take those rules out first: gal join --leave", shown(&place.pin))),
        (Some(pin), _) => pin,
        (None, Some(key)) => Pin { key, ..Pin::default() },
        (None, None) => return Err("whose signature is good? Add --key and the key that your company gave you".into()),
    };
    let text = if is_address(from) { fetch(from, Duration::from_secs(20))? } else { text_of(Path::new(from))?.ok_or(format!("there is no {from}"))? };
    let set = open(&text, &pin.key)?;
    pin.programs |= programs;
    if !set.programs.is_empty() && !pin.programs {
        return Err(would_run(&set));
    }
    pin.from = Some(from.to_string()).filter(|f| is_address(f));
    pin.looked = now();
    Ok((pin, text))
}

fn follows(whose: &str, set: &Set) -> String {
    let items: String = set.items.iter().map(|item| format!("  {}\n", apply::label(item))).collect();
    let programs: String = set.programs.iter().map(|p| format!("  the program {}, {} bytes\n", p.name, p.bytes.len())).collect();
    format!("{whose} the rules of {}: number {}, until {}.\n\n{items}{programs}\n", set.name, set.number, set.until)
}

/// What somebody reads before saying yes to programs. Signs that could hide a part of a program from the eye are shown as \u{FFFD}.
fn would_run(set: &Set) -> String {
    let hides = |c: char| c.is_control() && c != '\n' && c != '\t' || matches!(c, '\u{61c}' | '\u{200b}'..='\u{200f}' | '\u{2028}'..='\u{202e}' | '\u{2060}'..='\u{2069}' | '\u{feff}');
    let seen = |c: char| if hides(c) { '\u{fffd}' } else { c };
    let shown: String = set.programs.iter().map(|p| {
        let text = std::str::from_utf8(&p.bytes).ok().filter(|t| t.len() <= 4_000);
        let text = text.map_or("(not shown: it is long, or it isn't text)".into(), |t| t.trim_end().chars().map(seen).collect::<String>());
        format!("\n--- {}, {} bytes, sha256 {} ---\n{text}\n", p.name, p.bytes.len(), p.sum())
    }).collect();
    format!("these rules bring {}, which would run on this computer with your rights. To take them too, add --programs.\n{shown}\nNothing was changed", count(set.programs.len(), "program"))
}

/// Puts the rules where the makers of the agents look for what administrators say. A person can neither change them nor switch them off, except in Gemini CLI.
fn join_for_everyone(from: &str, key: Option<String>, programs: bool) -> Result<String, String> {
    let program = managed::program()?;
    let place = Place::everyone();
    let (mut pin, text) = wanted(&place, from, key, programs)?;
    let set = pin.take(&place, &text)?;
    let (mut on, mut out) = (Vec::new(), follows("Everyone on this computer follows", &set));
    let mut by_hand = String::new();
    put(&managed::for_opencode(), &managed::plugin(&program, &place.set.to_string_lossy()))?;
    for one in managed::entries(&program) {
        let there = text_of(&one.path)?;
        let name = one.path.display().to_string();
        let is_ours = there.as_ref().is_none_or(|t| pin.wrote.get(&name) == Some(&sum(t)));
        if !is_ours && !one.stands_in(there.as_deref().unwrap_or_default()) {
            by_hand += &format!("\n{name} is there already, and gal changes nothing in it. Add this for {}:\n\n{}\n", one.agent.name(), one.text.trim_end());
            continue;
        }
        if is_ours {
            put(&one.path, &one.text)?;
            pin.wrote.insert(name, sum(&one.text));
            // After each file, so that all of them can be taken out again if one can't be written.
            pin.write(&place)?;
        }
        on.push(one.agent);
    }
    out += &format!("They count in every project, in {}. Only an administrator can take them out: gal join --leave --everyone\n{by_hand}", names(&on));
    if on.contains(&Agent::Gemini) {
        out += "In Gemini CLI a person can still switch programs off. Your team's page shows it.\n";
    }
    out += "Antigravity CLI reads no file of an administrator, so they don't hold in it.\n";
    if pin.from.is_none() {
        out += "They came from a file, so gal can't look for new ones. Run this again when there are some.\n";
    }
    Ok(out + "Do they hold? gal try --company\n")
}

fn leave_for_everyone() -> Result<String, String> {
    let place = Place::everyone();
    let pin = Pin::read(&place)?.ok_or("no administrator gave this computer a company's rules")?;
    let gone = |path: &Path| fs::remove_file(path).or_else(|e| if e.kind() == std::io::ErrorKind::NotFound { Ok(()) } else { Err(e) }).map_err(|e| format!("{} can't be taken away: {}. Run this as an administrator, with sudo", path.display(), e.kind()));
    let mut left = String::new();
    // The entries go first: an agent that asks for rules that are gone does nothing any more.
    for one in managed::entries("gal") {
        let Some(there) = text_of(&one.path)? else { continue };
        if pin.wrote.get(&one.path.display().to_string()) == Some(&sum(&there)) {
            gone(&one.path)?;
        } else if there.contains(&managed::mark(one.agent)) {
            left += &format!("{} was changed, so gal leaves it. Take the part with gal follow out of it, or {} refuses every action.\n", one.path.display(), one.agent.name());
        }
    }
    [managed::for_opencode(), place.set, place.pin].iter().try_for_each(|f| gone(f))?;
    remove_folder(&place.programs)?;
    Ok(format!("The company's rules are gone for everyone on this computer.\n{left}"))
}

fn join(home: &Path, from: &str, key: Option<String>, programs: bool) -> Result<String, String> {
    let place = Place::own(home);
    let (mut pin, text) = wanted(&place, from, key, programs)?;
    if Pin::read(&Place::everyone())?.is_some_and(|p| p.key == pin.key) {
        return Err("an administrator gave this computer the rules of this company already, for everyone".into());
    }
    // Everything that has to change is read before the first file is written.
    let agents = agents(home);
    if agents.is_empty() {
        return Err("no coding agent is installed here: none has a folder in your home folder or a program on your PATH. Install one and run this again, or give the rules to everyone on this computer with --everyone, as an administrator".into());
    }
    let changes = agents.iter().map(|a| settings(home, *a, true)).collect::<Result<Vec<_>, _>>()?;
    let set = pin.take(&place, &text)?;
    changes.into_iter().try_for_each(|c| carry_out(home, c))?;
    let mut out = follows("This computer follows", &set);
    let (on, off) = asked();
    out += &format!("They count in every project, in {}.\n", names(&on));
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
    Ok(out + "Do they hold? gal try --company\n")
}

fn leave(home: &Path) -> Result<String, String> {
    if Pin::read(&Place::own(home)).is_ok_and(|p| p.is_none()) && !home.join(FILE).exists() {
        let everyone = Place::everyone().pin.exists();
        return Err(if everyone { "an administrator gave this computer its company's rules, and only an administrator can take them out: gal join --leave --everyone" } else { "this computer follows no company's rules" }.into());
    }
    let changes = Agent::ALL.iter().map(|a| settings(home, *a, false)).collect::<Result<Vec<_>, _>>()?;
    changes.into_iter().try_for_each(|c| carry_out(home, c))?;
    for file in [FILE, PIN] {
        if let Err(e) = fs::remove_file(home.join(file)).or_else(|e| if e.kind() == std::io::ErrorKind::NotFound { Ok(()) } else { Err(e) }) {
            return Err(format!("~/{file} can't be taken away: {}", e.kind()));
        }
    }
    remove_folder(&home.join(BROUGHT))?;
    Ok("The company's rules are gone from this computer. Those of your projects stay as they are.\n".into())
}

/// The folder of the programs that rules brought, if there is one.
fn remove_folder(folder: &Path) -> Result<(), String> {
    match fs::remove_dir_all(folder) {
        Err(e) if e.kind() != std::io::ErrorKind::NotFound => Err(format!("{} can't be taken away: {}", shown(folder), e.kind())),
        _ => Ok(()),
    }
}

/// Newer rules that wait for a yes to their programs: their number, and the command that takes them.
fn waiting(home: &Path) -> Option<(u64, String)> {
    let pins = [(Pin::of_everyone(home), " --everyone"), (Pin::read(&Place::own(home)), "")];
    pins.into_iter().find_map(|(pin, whose)| {
        let pin = pin.ok().flatten()?;
        let number = pin.waiting.filter(|n| *n > pin.number)?;
        Some((number, format!("gal join {} --programs{whose}", pin.from.unwrap_or_else(|| "ADDRESS".into()))))
    })
}

/// The agents here that ask for the company's rules before each action, and those that don't.
pub fn asked() -> (Vec<Agent>, Vec<Agent>) {
    let Ok(home) = &home() else { return Default::default() };
    let here = std::env::current_dir().unwrap_or_default();
    let at_home = |a: Agent| settings(home, a, true).is_ok_and(|c| c.is_none()) && !managed::ignores(a, &here).hooks;
    let on: Vec<Agent> = Agent::ALL.into_iter().filter(|a| managed::asks(*a, &here) || at_home(*a)).collect();
    let off = agents(home).into_iter().filter(|a| !on.contains(a)).collect();
    (on, off)
}

/// What a team may know about these rules on this computer: whose they are, their number and last day, and what is wrong with them. None if it follows no company's.
pub fn told(computer: &str) -> Option<Value> {
    let home = home().ok()?;
    let (place, pin) = [Place::everyone(), Place::own(&home)].into_iter().find_map(|place| match Pin::read(&place) {
        Ok(pin) => Some((place, pin?)),
        Err(_) => Some((place, Pin::default())),
    })?;
    // Your team sees which set it is, also when it doesn't count.
    let (set, problem) = match counts() {
        Ok(set) => (set, String::new()),
        Err(why) => (place.read(&pin.key).ok(), why),
    };
    let (name, number, until) = set.map(|s| (s.name, s.number, s.until)).unwrap_or_default();
    let (on, off) = asked();
    let names = |all: &[Agent]| all.iter().map(|a| a.name()).collect::<Vec<_>>();
    Some(json!({ "schema": 1, "computer": computer, "name": name, "number": number, "until": until, "problem": problem, "agents": names(&on), "without": names(&off) }))
}

fn status() -> Result<String, String> {
    let set = counts().map_err(|why| format!("no action goes through by itself here, because {why}. Take the new rules: gal join ADDRESS"))?;
    let Some(set) = set else { return Ok("This computer follows no company's rules. Take some: gal join ADDRESS --key KEY\n".into()) };
    let (on, off) = asked();
    let mut out = format!("This computer follows the rules of {}: number {}, until {}, in {}.\n", set.name, set.number, set.until, names(&on));
    if Place::everyone().pin.exists() {
        out += "An administrator gave them to everyone on this computer.\n";
    }
    if !off.is_empty() {
        out += &format!("Not in {}. Run gal join ADDRESS again. It says so if somebody switched its programs off.\n", names(&off));
    }
    if let Some((number, command)) = home().ok().and_then(|home| waiting(&home)) {
        out += &format!("Number {number} brings programs, which would run on this computer, so it waits. To take it: {command}\n");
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

/// The agents that a person has on this computer: those that keep something in the home folder, and those whose program is installed. On a new
/// computer or in a CI job, nobody has started one yet.
fn agents(home: &Path) -> Vec<Agent> {
    Agent::ALL.into_iter().filter(|a| home.join(folder(*a)).is_dir() || a.installed()).collect()
}

/// Where an agent keeps something in the home folder.
pub fn folder(agent: Agent) -> &'static str {
    match agent {
        Agent::OpenCode => ".config/opencode",
        // `.agents` is also a folder for skills that many agents share.
        Agent::Antigravity => ".gemini/antigravity-cli",
        _ => agent.files().1.split('/').next().unwrap_or_default(),
    }
}

/// A file of the home folder with its new text, or without one if it goes.
type Change = Option<(String, Option<String>)>;

/// What has to change in the person's own settings of an agent, so that it asks for the company's rules, or no longer does.
fn settings(home: &Path, agent: Agent, on: bool) -> Result<Change, String> {
    if agent != Agent::OpenCode {
        return apply::at_home(home, agent, on);
    }
    let new = on.then(|| managed::plugin("gal", &format!("~/{FILE}")));
    Ok(Some((OURS_IN_OPENCODE.into(), new.clone())).filter(|_| !text_of(&home.join(OURS_IN_OPENCODE)).is_ok_and(|was| was == new)))
}

fn carry_out(home: &Path, change: Change) -> Result<(), String> {
    let Some((path, text)) = change else { return Ok(()) };
    // Some people keep these files elsewhere, with a link to them. The link stays.
    let to = real(&home.join(&path));
    text.map_or_else(|| fs::remove_file(&to), |text| apply::write(&to, &text)).map_err(|e| format!("~/{path} can't be written: {}", e.kind()))
}
