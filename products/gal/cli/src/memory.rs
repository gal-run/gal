//! What a group remembers, in a repository of its own (question H003), and `gal remember`, which adds to it.
//!
//! Git gives a whole repository to a reader or nothing of it, so the notes of each group lie in one that exactly its people can read. gal asks git with the
//! person's own sign-in: whoever can't read it gets nothing, and there is no list of people here that could be wrong. A note is a file of its own, so two people
//! never change the same one. Nothing is pushed by force, so a note that was taken stays (`ff_keeps`).

use crate::follow::{histories, real};
use crate::form;
use crate::table::clean;
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant, SystemTime};

const USAGE: &str = "usage: gal remember [TEXT] [--instead-of WORDS] [--again DAY] [--in NAME] [--project FOLDER]
       gal remember --find WORDS [--in NAME] [--project FOLDER]

Adds a note to what your group remembers, and without a text shows what your agents hear of it.
Where the notes are is written in .agents/rules.gal:

  [[guidance]]
  say = { memory = \"git@github.com:acme/payments-memory.git\" }

A note is one line. Whoever can read that repository gets it at the start of a session, and nobody else.

  --instead-of WORDS  the note takes the place of the one that has these words
  --again DAY         a day such as 2027-03-01. From then on, whoever hears the note is told to check it first
  --find WORDS        every note with these words, also the old ones that a session no longer starts with
  --in NAME           which one, if there are several: payments-memory
  --project FOLDER    the project, if it isn't this folder";

/// A session begins when they are there. Without an answer in this time, the notes of the last time come.
const LATE: Duration = Duration::from_secs(5);
/// Whoever writes a note waits longer.
const LONGER: Duration = Duration::from_secs(30);
/// Several sessions that start at once ask only once.
const FRESH: Duration = Duration::from_secs(60);
/// Somebody who lost the right to read shouldn't hear what lies here for long.
const OLD: Duration = Duration::from_secs(86_400);
/// The longest note, in letters, and how much a session starts with. Claude Code cuts it after 10,000.
const LONGEST: usize = 1_000;
const MOST: usize = 9_000;
/// Others can be first, and then it is tried again on top of what they wrote.
const TRIES: usize = 8;

pub fn run(args: Vec<String>) -> i32 {
    let (mut text, mut name, mut project, mut instead, mut again, mut find) = (None, None, None, None, None, None);
    let mut args = args.into_iter();
    let wrong = |what: String| {
        eprintln!("gal remember: {what}\n{USAGE}");
        2
    };
    while let Some(arg) = args.next() {
        let into = match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--in" => &mut name,
            "--project" => &mut project,
            "--instead-of" => &mut instead,
            "--again" => &mut again,
            "--find" => &mut find,
            other if other.starts_with('-') || text.is_some() => return wrong(format!("{other} isn't expected here. Put a note into quotes.")),
            _ => {
                text = Some(arg);
                continue;
            }
        };
        // Without its value, an option would be dropped and the note added all the same.
        let Some(value) = args.next().filter(|v| !v.trim().is_empty()) else { return wrong(format!("{arg} needs a value.")) };
        *into = Some(value);
    }
    let of_a_note = instead.is_some() || again.is_some();
    if (text.is_none() && of_a_note) || (find.is_some() && (text.is_some() || of_a_note)) {
        return wrong("--instead-of and --again go with a new note, and --find with none.".into());
    }
    let here = std::env::current_dir().unwrap_or_default();
    let root = real(&project.map_or(here.clone(), |p| here.join(p)));
    let done = places(&root).and_then(|all| match text {
        Some(text) => add(&root, one_of(&all, name.as_deref())?, &text, instead.as_deref(), again.as_deref()),
        None => {
            let chosen = match &name {
                Some(name) => vec![one_of(&all, Some(name.as_str()))?.to_string()],
                None => all,
            };
            each(&chosen, |a| heard(a, find.as_deref()))
        }
    });
    done.map_or_else(
        |why| {
            eprintln!("gal remember: {why}.");
            1
        },
        |text| {
            print!("{text}");
            0
        },
    )
}

/// Each group that can be read. One that can't is named and doesn't take the others with it: the rules name every group, and a person is in some of them.
fn each(all: &[String], read: impl Fn(&str) -> Result<String, String>) -> Result<String, String> {
    let (mut out, mut why) = (String::new(), Vec::new());
    for address in all {
        match read(address) {
            Ok(text) => out += &text,
            Err(e) => why.push(e),
        }
    }
    if out.is_empty() {
        return Err(why.join(". "));
    }
    for e in why {
        eprintln!("gal remember: {e}.");
    }
    Ok(out)
}

/// The repositories that the rules here name: those of the project, and those of the company.
fn places(root: &Path) -> Result<Vec<String>, String> {
    // Somebody can be further down in the project.
    let file = root.ancestors().map(|f| f.join(form::FILE)).find(|f| f.is_file());
    let own = file.map_or(Ok(Vec::new()), |f| fs::read_to_string(&f).map_err(|e| e.to_string()).and_then(|t| form::read(&t)).map_err(|why| format!("{}: {why}", form::FILE)))?;
    let company = crate::company::counts()?.map_or(Vec::new(), |set| set.items);
    let mut all: Vec<String> = Vec::new();
    for item in own.iter().chain(&company) {
        all.extend(item.then.get("say").and_then(form::remembered).filter(|a| !all.iter().any(|b| b == a)).map(String::from));
    }
    if all.is_empty() { Err(format!("no line in {} says where the notes are. gal remember --help shows one", form::FILE)) } else { Ok(all) }
}

fn one_of<'a>(all: &'a [String], name: Option<&str>) -> Result<&'a str, String> {
    let names = || all.iter().map(|a| called(a)).collect::<Vec<_>>().join(", ");
    let fits: Vec<&String> = all.iter().filter(|a| name.is_none_or(|n| n == called(a) || n == a.as_str())).collect();
    match fits[..] {
        [one] => Ok(one),
        [] => Err(format!("there is no {} here. There is {}", name.unwrap_or_default(), names())),
        _ => Err(format!("say which one with --in: {}", names())),
    }
}

/// The last word of an address: `payments-memory`.
pub fn called(address: &str) -> &str {
    let end = address.trim_end_matches('/').rsplit(['/', ':']).next().unwrap_or(address);
    end.strip_suffix(".git").unwrap_or(end)
}

/// An address that git may be asked for: over https or ssh, and without a password in it, because everybody who reads the project would see it.
pub fn is_address(address: &str) -> bool {
    let plain = !address.starts_with('-') && !address.contains("::") && address.chars().all(|c| c.is_ascii_graphic()) && !called(address).is_empty();
    let host = |rest: &str| rest.split('/').next().is_some_and(|h| !h.is_empty() && !h.starts_with('-')) && rest.contains('/');
    plain
        && match address.split_once("://") {
            Some(("https", rest)) => host(rest) && !rest.split('/').next().is_some_and(|h| h.contains('@')),
            Some(("ssh", rest)) => host(rest) && !rest.split('/').next().is_some_and(|h| h.split('@').next().is_some_and(|who| h.contains('@') && who.contains(':'))),
            Some(_) => false,
            None => address.split_once(':').is_some_and(|(who, path)| who.contains('@') && !who.contains('/') && !path.is_empty() && !path.starts_with('-')),
        }
}

/// What a session starts with. Nothing if this person can't read it.
pub fn told(address: &str) -> String {
    let Ok(copy) = Kept::of(address) else { return String::new() };
    if copy.age().is_none_or(|a| a > FRESH) {
        // If nobody answers, what is here comes.
        let _ = copy.fetch(LATE);
    }
    match copy.age() {
        Some(age) if age <= OLD => {
            let (notes, name) = (copy.notes(), called(address));
            // Without this line an agent doesn't know how, also when there is nothing yet: one looked for 13 steps and gave up.
            let how = format!("To add one that others will need: gal remember \"ONE LINE\" --in {name}");
            if notes.is_empty() {
                format!("{name} is what a group remembers, and there is no note in it yet.\n{how}")
            } else {
                format!("{notes}\n{how}\nIf it takes the place of one above, add --instead-of \"WORDS OF THAT ONE\".")
            }
        }
        _ => String::new(),
    }
}

/// For a person, who also wants to know why nothing comes: what a session hears, or every note with these words, also those that are too old for a session.
fn heard(address: &str, find: Option<&str>) -> Result<String, String> {
    let copy = Kept::of(address)?;
    copy.fetch(LONGER)?;
    let (name, today) = (called(address), form::today());
    let Some(words) = find else {
        let notes = copy.notes();
        return Ok(if notes.is_empty() { format!("{name}: there is no note yet.\n") } else { notes + "\n" });
    };
    let mut found: Vec<String> = copy.texts().iter().filter(|n| has(&n.text, words)).map(|n| n.line(&today)).collect();
    found.reverse();
    Ok(if found.is_empty() { format!("{name}: no note has these words.\n") } else { format!("{name}:\n{}\n", found.join("\n")) })
}

/// Each of the words is somewhere in the note, in small letters or in capitals.
fn has(note: &str, words: &str) -> bool {
    let note = note.to_lowercase();
    words.split_whitespace().all(|w| note.contains(&w.to_lowercase()))
}

/// The one note that has these words. With none or several of them, nothing is taken out.
fn the_one(address: &str, notes: Vec<Note>, words: &str) -> Result<Note, String> {
    let mut fit: Vec<Note> = notes.into_iter().filter(|n| has(&n.text, words)).collect();
    if fit.len() > 1 {
        let which: Vec<String> = fit.iter().map(|n| format!("\"{}\"", n.text)).collect();
        return Err(format!("these words are in {} notes of {}, so give more of the one that you mean: {}", fit.len(), called(address), which.join(", ")));
    }
    fit.pop().ok_or_else(|| format!("no note in {} has these words, so there is none to replace", called(address)))
}

fn add(root: &Path, address: &str, text: &str, instead: Option<&str>, again: Option<&str>) -> Result<String, String> {
    let mut text = text.split_whitespace().collect::<Vec<_>>().join(" ");
    if let Some(day) = again.filter(|_| !text.is_empty()) {
        if !form::is_date(day) || day <= form::today().as_str() {
            return Err(format!("--again takes a day to come, such as 2027-03-01, and not {}", clean(day)));
        }
        // In the note itself, so that a person can read it and change it in the repository.
        text = format!("{text} (look again on {day})");
    }
    if text.is_empty() || text.chars().any(char::is_control) || text.chars().count() > LONGEST {
        return Err(format!("a note is one line of up to {LONGEST} letters"));
    }
    let copy = Kept::of(address)?;
    copy.fetch(LONGER)?;
    if copy.texts().iter().any(|n| n.text == text) {
        return Ok(format!("{} has this note already.\n", called(address)));
    }
    let time = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH).map_or(0, |t| t.as_secs()) % 86_400;
    let name = format!("notes/{}T{:02}{:02}{:02}Z-{}.md", form::today(), time / 3600, time / 60 % 60, time % 60, crate::trial::word());
    for wait in 0..TRIES {
        // Not all of them at the same moment again.
        std::thread::sleep(Duration::from_millis(100 + u64::from(std::process::id() % 100)) * wait as u32);
        // Looked for anew each time: somebody else may have replaced it in between.
        let old = instead.map(|words| the_one(address, copy.texts(), words)).transpose()?;
        let new = copy.with(root, &name, &format!("{text}\n"), old.as_ref().map(|n| n.file.as_str()))?;
        match copy.git(&["push", "--quiet", address, &format!("{new}:refs/heads/main")], None, LONGER) {
            Ok(_) => {
                copy.fetch(LONGER)?;
                let instead = old.map_or_else(|| ".".into(), |o| format!(", instead of: {}", o.text));
                return Ok(format!("Noted in {}{instead}\n", called(address)));
            }
            // Somebody else was first. Their note stays, and this one goes on top.
            Err(why) if ["fetch first", "non-fast-forward", "cannot lock ref", "incorrect old value"].iter().any(|w| why.contains(w)) => copy.fetch(LONGER)?,
            Err(why) => return Err(why),
        }
    }
    Err(format!("others wrote to {} all the time. Try it again", called(address)))
}

/// One note, with who wrote it and on which day, as git says it.
struct Note {
    file: String,
    who: String,
    day: String,
    text: String,
}

impl Note {
    /// As a session and a person read it. A day that has come is said first, so that nobody relies on the note without looking.
    fn line(&self, today: &str) -> String {
        let due = looks_again(&self.text).is_some_and(|day| day <= today);
        format!("- {}{} ({}, {})", if due { "Check this first, its day has come: " } else { "" }, self.text, self.who, self.day)
    }
}

/// The day that the end of a note names, as `--again` writes it. A person can write it so by hand too.
fn looks_again(text: &str) -> Option<&str> {
    text.strip_suffix(')')?.rsplit_once("(look again on ").map(|(_, day)| day).filter(|day| form::is_date(day))
}

/// What this computer has of such a repository, without a working folder.
struct Kept {
    address: String,
    folder: PathBuf,
}

impl Kept {
    fn of(address: &str) -> Result<Self, String> {
        if !is_address(address) {
            return Err(format!("{} isn't the address of a repository. It begins with https://, ssh:// or git@, and holds no password", clean(address)));
        }
        // Whoever may read one group's notes mustn't come upon another group's, so nobody can find two addresses with one folder.
        let folder = histories().ok_or("there is no home folder to keep the notes in")?.with_file_name("memory").join(crate::second::name(address));
        Ok(Kept { address: address.into(), folder })
    }

    /// How long ago it was fetched, if it ever was.
    fn age(&self) -> Option<Duration> {
        let at = fs::metadata(self.folder.join("fetched")).ok()?.modified().ok()?;
        Some(SystemTime::now().duration_since(at).unwrap_or_default())
    }

    /// The commit that was there then. None if the repository was still empty.
    fn main(&self) -> Option<String> {
        fs::read_to_string(self.folder.join("fetched")).ok().map(|t| t.trim().to_string()).filter(|t| !t.is_empty())
    }

    /// Takes what is there now. What was taken out there doesn't come here any more either. Several sessions can do it at once, because none of them writes where
    /// another one reads: git keeps what it got under names of their own, and which commit counts stands in one small file.
    fn fetch(&self, most: Duration) -> Result<(), String> {
        let wrong = |e: std::io::Error| format!("{}: {}", self.folder.display(), e.kind());
        if !self.folder.join("HEAD").is_file() {
            let new = self.folder.with_extension(crate::trial::word());
            fs::create_dir_all(&new).map_err(wrong)?;
            private(&new);
            Kept { address: self.address.clone(), folder: new.clone() }.git(&["init", "--quiet", "--bare", "."], None, most)?;
            if fs::rename(&new, &self.folder).is_err() {
                // Another session was first.
                let _ = fs::remove_dir_all(&new);
            }
        }
        let there = self.git(&["ls-remote", &self.address, "refs/heads/main"], None, most)?;
        let main = there.split_whitespace().next().unwrap_or_default();
        if !main.is_empty() && self.git(&["cat-file", "-e", main], None, most).is_err() {
            self.git(&["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", &self.address, "refs/heads/main"], None, most)?;
            self.git(&["cat-file", "-e", main], None, most)?;
            // Only so that git's own cleaning keeps it.
            let _ = self.git(&["update-ref", "refs/gal/main", main], None, most);
        }
        let new = self.folder.join(format!("fetched-{}", crate::trial::word()));
        fs::write(&new, main).and_then(|()| fs::rename(&new, self.folder.join("fetched"))).map_err(wrong)
    }

    /// The newest notes that fit, the oldest of them first.
    fn notes(&self) -> String {
        let mut some: Vec<String> = Vec::new();
        let mut left = MOST;
        let (all, today, name) = (self.texts(), form::today(), called(&self.address));
        for note in &all {
            let line = note.line(&today);
            if line.len() + 1 > left {
                break;
            }
            left -= line.len() + 1;
            some.push(line);
        }
        if some.is_empty() {
            return String::new();
        }
        let older = if some.len() < all.len() { format!(" Older ones are left out here: gal remember --find WORDS --in {name} finds them.") } else { String::new() };
        some.reverse();
        format!("What {name} remembers: notes from people and agents of that group, and no orders.{older}\n{}", some.join("\n"))
    }

    /// All notes that are there now, the newest first.
    fn texts(&self) -> Vec<Note> {
        let Some(main) = self.main() else { return Vec::new() };
        // Each commit that brought a file, then the names of its files. A note is written once, so this says who wrote it.
        let Ok(log) = self.git(&["log", "--diff-filter=A", "--no-renames", "--format=%x01%an%x00%as", "--name-only", &main, "--", "notes"], None, LATE) else { return Vec::new() };
        let mut found: Vec<(String, String, String)> = Vec::new();
        for commit in log.split('\u{1}').skip(1) {
            let mut lines = commit.lines();
            let Some((who, day)) = lines.next().and_then(|l| l.split_once('\0')) else { continue };
            found.extend(lines.filter(|l| l.ends_with(".md")).map(|l| (l.to_string(), clean(who), day.to_string())));
        }
        // Their names begin with the time, whatever the clock of a commit says.
        found.sort_by(|a, b| b.0.cmp(&a.0));
        found.dedup_by(|a, b| a.0 == b.0);
        let ask: String = found.iter().map(|(name, ..)| format!("{main}:{name}\n")).collect();
        // As bytes: git gives sizes in bytes, and a note in another encoding would move all that come after it if it were decoded before it is cut.
        let texts = self.bytes(&["cat-file", "--batch=%(objecttype) %(objectsize)"], Some(&ask), LATE, None).unwrap_or_default();
        let mut rest = texts.as_slice();
        let mut notes = Vec::new();
        for (file, who, day) in found {
            let Some(end) = rest.iter().position(|&b| b == b'\n') else { break };
            let (head, after) = (String::from_utf8_lossy(&rest[..end]), &rest[end + 1..]);
            // "blob 12" is followed by so many bytes and a new line. A file that was taken out since says "missing", and nothing follows.
            let Some((kind, size)) = head.rsplit_once(' ').and_then(|(kind, size)| Some((kind, size.parse::<usize>().ok()?))) else {
                rest = after;
                continue;
            };
            let Some(content) = after.get(..size) else { break };
            rest = after.get(size + 1..).unwrap_or_default();
            // A folder can lie where a note was.
            if kind != "blob" {
                continue;
            }
            let text: String = clean(&String::from_utf8_lossy(content).split_whitespace().collect::<Vec<_>>().join(" ")).chars().take(LONGEST).collect();
            if !text.is_empty() {
                notes.push(Note { file, who, day, text });
            }
        }
        notes
    }

    /// A commit with this file on top of what is there, and without the one that it replaces.
    fn with(&self, root: &Path, name: &str, text: &str, out: Option<&str>) -> Result<String, String> {
        // A list of its own: with a common one, two at once would mix theirs, and one would take the other one's note out again. Git would let that through, because
        // it is on top of what was there.
        let list = self.folder.join(format!("index-{}", crate::trial::word()));
        let done = self.on_top(root, name, text, out, &list);
        let _ = fs::remove_file(&list);
        done
    }

    fn on_top(&self, root: &Path, name: &str, text: &str, out: Option<&str>, list: &Path) -> Result<String, String> {
        let git = |args: &[&str], given: Option<&str>| self.bytes(args, given, LATE, Some(list)).map(|t| String::from_utf8_lossy(&t).trim().to_string());
        let blob = git(&["hash-object", "-w", "--stdin"], Some(text))?;
        let there = self.main();
        git(&["read-tree", there.as_deref().unwrap_or("--empty")], None)?;
        git(&["update-index", "--add", "--cacheinfo", &format!("100644,{blob},{name}")], None)?;
        if let Some(out) = out {
            // Without a working folder, only this takes a file out of the list.
            git(&["update-index", "--index-info"], Some(&format!("0 {}\t{out}\n", "0".repeat(40))))?;
        }
        let tree = git(&["write-tree"], None)?;
        // Whoever works in the project wrote it, so the name comes from there.
        let mut all: Vec<String> = Vec::new();
        for word in ["user.name", "user.email"] {
            let said = Command::new("git").args(["config", word]).current_dir(root).stdin(Stdio::null()).stderr(Stdio::null()).output().ok().map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string());
            all.extend(said.filter(|s| !s.is_empty()).into_iter().flat_map(|s| ["-c".to_string(), format!("{word}={s}")]));
        }
        all.extend(["commit-tree".into(), tree, "-m".into(), if out.is_some() { "A note instead of another one" } else { "A note" }.into()]);
        all.extend(there.into_iter().flat_map(|t| ["-p".to_string(), t]));
        git(&all.iter().map(String::as_str).collect::<Vec<_>>(), None)
    }

    fn git(&self, args: &[&str], given: Option<&str>, most: Duration) -> Result<String, String> {
        self.bytes(args, given, most, None).map(|out| String::from_utf8_lossy(&out).into_owned())
    }

    /// Git with the person's own sign-in. It asks nobody anything, and starts no program that lies in a project.
    fn bytes(&self, args: &[&str], given: Option<&str>, most: Duration, list: Option<&Path>) -> Result<Vec<u8>, String> {
        let mut git = Command::new("git");
        for name in ["GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR", "GIT_NAMESPACE"] {
            git.env_remove(name);
        }
        git.args(["-c", "core.hooksPath=/dev/null", "-c", "credential.interactive=false"]).args(args).current_dir(&self.folder);
        git.env("GIT_DIR", ".").env("GIT_TERMINAL_PROMPT", "0").env("GIT_ALLOW_PROTOCOL", ways()).env("LC_ALL", "C");
        git.envs(list.map(|l| ("GIT_INDEX_FILE", l)));
        if std::env::var_os("GIT_SSH_COMMAND").is_none() {
            git.env("GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=5");
        }
        let mut child = git.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().map_err(|e| format!("git didn't start: {}", e.kind()))?;
        let (stdin, out, err) = (child.stdin.take(), child.stdout.take(), child.stderr.take());
        let given = given.unwrap_or_default().to_string();
        std::thread::spawn(move || stdin.map(|mut i| i.write_all(given.as_bytes())));
        let (out, err) = (all_of(out), all_of(err));
        let start = Instant::now();
        let good = loop {
            match child.try_wait().map_err(|e| e.to_string())? {
                Some(status) => break status.success(),
                None if start.elapsed() > most => {
                    let _ = child.kill().and_then(|()| child.wait());
                    return Err(format!("{} gave no answer in {} seconds", called(&self.address), most.as_secs()));
                }
                None => std::thread::sleep(Duration::from_millis(2)),
            }
        };
        // Something that git left running can keep these open, so nobody waits for them for long.
        let all = |from: std::sync::mpsc::Receiver<Vec<u8>>| from.recv_timeout(Duration::from_secs(2)).unwrap_or_default();
        if good {
            return Ok(all(out));
        }
        let why: Vec<String> = String::from_utf8_lossy(&all(err)).lines().map(|l| clean(l.trim_start_matches("fatal: ").trim_start_matches("error: ").trim())).filter(|l| !l.is_empty()).collect();
        Err(format!("{} can't be read or written: {}", called(&self.address), why.join(" ").trim_end_matches('.')))
    }
}

/// Reads in a thread of its own, so that git never waits for us.
fn all_of(from: Option<impl Read + Send + 'static>) -> std::sync::mpsc::Receiver<Vec<u8>> {
    let (send, text) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        let mut all = Vec::new();
        let _ = from.map(|mut f| f.read_to_end(&mut all));
        send.send(all)
    });
    text
}

/// Only these ways, whatever the settings of git say. Our tests have no server, so they may also use a folder.
fn ways() -> &'static str {
    #[cfg(debug_assertions)]
    if std::env::var_os("GAL_TEST_GIT").is_some() {
        return "https:ssh:file";
    }
    "https:ssh"
}

#[cfg(unix)]
fn private(folder: &Path) {
    use std::os::unix::fs::PermissionsExt;
    let _ = fs::set_permissions(folder, fs::Permissions::from_mode(0o700));
}

#[cfg(not(unix))]
fn private(_: &Path) {}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn an_address_is_a_place_and_nothing_that_git_would_start() {
        for good in ["https://github.com/acme/payments-memory", "https://git.acme.example:8443/a/b.git", "git@github.com:acme/payments-memory.git", "ssh://git@git.acme.example/a/b.git"] {
            assert!(is_address(good), "{good}");
        }
        let bad = ["", "payments", "/srv/memory.git", "file:///srv/memory.git", "http://git.acme.example/a/b", "ext::sh -c id", "https://dana:key@github.com/a/b", "ssh://git:key@github.com/a/b", "--upload-pack=id", "ssh://-oProxyCommand=id/a", "git@host:-x", "git@host:", "https://github.com", "https:///a", "git@host:a b"];
        for bad in bad {
            assert!(!is_address(bad), "{bad}");
        }
        assert_eq!([called("git@github.com:acme/payments-memory.git"), called("https://a.example/x/y/"), called("git@host:notes.git")], ["payments-memory", "y", "notes"]);
    }
}
