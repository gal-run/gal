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

const USAGE: &str = "usage: gal remember [TEXT] [--in NAME] [--project FOLDER]

Adds a note to what your group remembers, and without a text shows what your agents hear of it.
Where the notes are is written in .agents/rules.gal:

  [[guidance]]
  say = { memory = \"git@github.com:acme/payments-memory.git\" }

A note is one line. Whoever can read that repository gets it at the start of a session, and nobody else.

  --in NAME         which one, if there are several: payments-memory
  --project FOLDER  the project, if it isn't this folder";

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
    let (mut text, mut name, mut project) = (None, None, None);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--in" => name = args.next(),
            "--project" => project = args.next(),
            other if other.starts_with('-') || text.is_some() => {
                eprintln!("gal remember: {other} isn't expected here. Put a note into quotes.\n{USAGE}");
                return 2;
            }
            _ => text = Some(arg),
        }
    }
    let here = std::env::current_dir().unwrap_or_default();
    let root = real(&project.map_or(here.clone(), |p| here.join(p)));
    let done = places(&root).and_then(|all| match text {
        Some(text) => add(&root, one_of(&all, name.as_deref())?, &text),
        None => all.iter().filter(|a| name.as_deref().is_none_or(|n| n == called(a))).map(|a| heard(a)).collect(),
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
            if notes.is_empty() { format!("{name} is what a group remembers, and there is no note in it yet.\n{how}") } else { format!("{notes}\n{how}") }
        }
        _ => String::new(),
    }
}

/// For a person, who also wants to know why nothing comes.
fn heard(address: &str) -> Result<String, String> {
    let copy = Kept::of(address)?;
    copy.fetch(LONGER)?;
    let notes = copy.notes();
    Ok(if notes.is_empty() { format!("{}: there is no note yet.\n", called(address)) } else { notes + "\n" })
}

fn add(root: &Path, address: &str, text: &str) -> Result<String, String> {
    let text = text.split_whitespace().collect::<Vec<_>>().join(" ");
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
        let new = copy.with(root, &name, &format!("{text}\n"))?;
        match copy.git(&["push", "--quiet", address, &format!("{new}:refs/heads/main")], None, LONGER) {
            Ok(_) => {
                copy.fetch(LONGER)?;
                return Ok(format!("Noted in {}.\n", called(address)));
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
    who: String,
    day: String,
    text: String,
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
        let all = self.texts();
        for note in &all {
            let line = format!("- {} ({}, {})", note.text, note.who, note.day);
            if line.len() + 1 > left {
                break;
            }
            left -= line.len() + 1;
            some.push(line);
        }
        if some.is_empty() {
            return String::new();
        }
        let older = if some.len() < all.len() { " Older ones are left out here." } else { "" };
        some.reverse();
        let name = called(&self.address);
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
        let texts = self.git(&["cat-file", "--batch=%(objecttype) %(objectsize)"], Some(&ask), LATE).unwrap_or_default();
        let mut rest = texts.as_str();
        let mut notes = Vec::new();
        for (_, who, day) in found {
            let Some((head, after)) = rest.split_once('\n') else { break };
            // It was taken out since.
            let Some(size) = head.strip_prefix("blob ").and_then(|n| n.parse::<usize>().ok()) else {
                rest = after;
                continue;
            };
            let Some(text) = after.get(..size) else { break };
            rest = after.get(size + 1..).unwrap_or_default();
            let text: String = clean(&text.split_whitespace().collect::<Vec<_>>().join(" ")).chars().take(LONGEST).collect();
            if !text.is_empty() {
                notes.push(Note { who, day, text });
            }
        }
        notes
    }

    /// A commit with this file on top of what is there.
    fn with(&self, root: &Path, name: &str, text: &str) -> Result<String, String> {
        // A list of its own: with a common one, two at once would mix theirs, and one would take the other one's note out again. Git would let that through, because
        // it is on top of what was there.
        let list = self.folder.join(format!("index-{}", crate::trial::word()));
        let done = self.on_top(root, name, text, &list);
        let _ = fs::remove_file(&list);
        done
    }

    fn on_top(&self, root: &Path, name: &str, text: &str, list: &Path) -> Result<String, String> {
        let git = |args: &[&str], given: Option<&str>| self.start(args, given, LATE, Some(list)).map(|t| t.trim().to_string());
        let blob = git(&["hash-object", "-w", "--stdin"], Some(text))?;
        let there = self.main();
        git(&["read-tree", there.as_deref().unwrap_or("--empty")], None)?;
        git(&["update-index", "--add", "--cacheinfo", &format!("100644,{blob},{name}")], None)?;
        let tree = git(&["write-tree"], None)?;
        // Whoever works in the project wrote it, so the name comes from there.
        let mut all: Vec<String> = Vec::new();
        for word in ["user.name", "user.email"] {
            let said = Command::new("git").args(["config", word]).current_dir(root).stdin(Stdio::null()).stderr(Stdio::null()).output().ok().map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string());
            all.extend(said.filter(|s| !s.is_empty()).into_iter().flat_map(|s| ["-c".to_string(), format!("{word}={s}")]));
        }
        all.extend(["commit-tree".into(), tree, "-m".into(), "A note".into()]);
        all.extend(there.into_iter().flat_map(|t| ["-p".to_string(), t]));
        git(&all.iter().map(String::as_str).collect::<Vec<_>>(), None)
    }

    fn git(&self, args: &[&str], given: Option<&str>, most: Duration) -> Result<String, String> {
        self.start(args, given, most, None)
    }

    /// Git with the person's own sign-in. It asks nobody anything, and starts no program that lies in a project.
    fn start(&self, args: &[&str], given: Option<&str>, most: Duration, list: Option<&Path>) -> Result<String, String> {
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
        let text = |from: std::sync::mpsc::Receiver<String>| from.recv_timeout(Duration::from_secs(2)).unwrap_or_default();
        if good {
            return Ok(text(out));
        }
        let why: Vec<String> = text(err).lines().map(|l| clean(l.trim_start_matches("fatal: ").trim_start_matches("error: ").trim())).filter(|l| !l.is_empty()).collect();
        Err(format!("{} can't be read or written: {}", called(&self.address), why.join(" ").trim_end_matches('.')))
    }
}

/// Reads in a thread of its own, so that git never waits for us.
fn all_of(from: Option<impl Read + Send + 'static>) -> std::sync::mpsc::Receiver<String> {
    let (send, text) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        let mut all = Vec::new();
        let _ = from.map(|mut f| f.read_to_end(&mut all));
        send.send(String::from_utf8_lossy(&all).into_owned())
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
