//! What a group remembers (question H003). Its contract is the specification here: a reader gets a scope exactly if it is one of the scope's readers (`isolated`),
//! and no accepted note is lost (`ff_keeps`).
//!
//! Git is real, and each repository is a folder. Whether somebody can read one is said by their own settings of git: without the line for it, the address leads to
//! a port where nobody answers.
#![cfg(unix)]

use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime};
use tempfile::TempDir;

const PEOPLE: [&str; 3] = ["Ana", "Ben", "Cleo"];
/// Who may read which: Ana works on payments, Ben on the web, and Cleo on nothing yet.
const SCOPES: [(&str, &[&str]); 3] = [("everyone", &["Ana", "Ben", "Cleo"]), ("payments", &["Ana"]), ("web", &["Ben"])];

struct Firm(TempDir);

fn address(scope: &str) -> String {
    format!("https://127.0.0.1:9/acme/{scope}-memory.git")
}

impl Firm {
    fn new() -> Self {
        let it = Firm(tempfile::tempdir().unwrap());
        for (scope, _) in SCOPES {
            it.git(&["init", "-q", "--bare", "-b", "main", it.at(&format!("{scope}.git")).to_str().unwrap()]);
        }
        for who in PEOPLE {
            it.may_read(who, &SCOPES.iter().filter(|(_, readers)| readers.contains(&who)).map(|(s, _)| *s).collect::<Vec<_>>());
        }
        it.names(&SCOPES.map(|(scope, _)| scope));
        it
    }

    fn at(&self, name: &str) -> PathBuf {
        self.0.path().join(name)
    }

    /// The project's file, which all three have. It names every group, and that shows nobody a note.
    fn names(&self, scopes: &[&str]) {
        fs::create_dir_all(self.at("shop/.agents")).unwrap();
        let rules: String = scopes.iter().map(|s| format!("[[guidance]]\nsay = {{ memory = \"{}\" }}\n\n", address(s))).collect();
        fs::write(self.at("shop/.agents/rules.gal"), rules + "[end]\n").unwrap();
    }

    fn may_read(&self, who: &str, scopes: &[&str]) {
        fs::create_dir_all(self.at(who)).unwrap();
        let ways: String = scopes.iter().map(|s| format!("[url \"file://{}\"]\n\tinsteadOf = {}\n", self.at(&format!("{s}.git")).display(), address(s))).collect();
        fs::write(self.at(&format!("{who}/.gitconfig")), format!("[user]\n\tname = {who}\n\temail = {who}@example.com\n{ways}")).unwrap();
    }

    fn git(&self, args: &[&str]) -> String {
        let out = Command::new("git").args(["-c", "user.name=Host", "-c", "user.email=host@example.com"]).args(args).current_dir(self.0.path()).env("GIT_CONFIG_NOSYSTEM", "1").env("HOME", self.0.path()).output().unwrap();
        assert!(out.status.success(), "{args:?}: {}", String::from_utf8_lossy(&out.stderr));
        String::from_utf8(out.stdout).unwrap()
    }

    fn command(&self, who: &str, args: &[&str]) -> Command {
        let mut to = Command::new(env!("CARGO_BIN_EXE_gal"));
        to.args(args).env_clear().env("PATH", "/usr/bin:/bin").env("HOME", self.at(who)).env("GAL_TEST_GIT", "1").env("GIT_CONFIG_NOSYSTEM", "1").env("GAL_TEST_MANAGED", self.at("none")).current_dir(self.at("shop"));
        to
    }

    fn gal(&self, who: &str, args: &[&str]) -> (i32, String) {
        let out = self.command(who, args).output().unwrap();
        (out.status.code().unwrap(), String::from_utf8(out.stdout).unwrap() + &String::from_utf8(out.stderr).unwrap())
    }

    /// What an agent of this person hears when a session starts.
    fn hears(&self, who: &str) -> String {
        self.hears_on(who, "")
    }

    /// The same on a day of our choosing.
    fn hears_on(&self, who: &str, day: &str) -> String {
        let call = json!({ "hook_event_name": "SessionStart", "session_id": "one", "cwd": self.at("shop") });
        let mut to = self.command(who, &["follow", "claude"]);
        if !day.is_empty() {
            to.env("GAL_TEST_TODAY", day);
        }
        let mut child = to.stdin(Stdio::piped()).stdout(Stdio::piped()).spawn().unwrap();
        child.stdin.take().unwrap().write_all(call.to_string().as_bytes()).unwrap();
        let said: Value = serde_json::from_slice(&child.wait_with_output().unwrap().stdout).unwrap();
        said["hookSpecificOutput"]["additionalContext"].as_str().unwrap_or_default().to_string()
    }

    /// As if this person had last asked so long ago.
    fn asked(&self, who: &str, ago: Duration) {
        for one in fs::read_dir(self.at(&format!("{who}/.local/state/gal/memory"))).unwrap() {
            let file = fs::File::options().write(true).open(one.unwrap().path().join("fetched"));
            let _ = file.map(|f| f.set_modified(SystemTime::now() - ago).unwrap());
        }
    }

    /// A hundred notes as somebody wrote them by hand: more than a session starts with.
    fn many(&self) {
        self.git(&["clone", "-q", "everyone.git", "copy"]);
        fs::create_dir_all(self.at("copy/notes")).unwrap();
        for n in 100..200 {
            fs::write(self.at(&format!("copy/notes/{n}.md")), format!("Number {n} {}\n", "\u{fc}".repeat(80))).unwrap();
        }
        let copy = self.at("copy");
        let copy = copy.to_str().unwrap();
        self.git(&["-C", copy, "add", "-A"]);
        self.git(&["-C", copy, "commit", "-qm", "all"]);
        self.git(&["-C", copy, "push", "-q", "origin", "HEAD:main"]);
    }

    fn remember(&self, who: &str, scope: &str, text: &str) {
        let (code, said) = self.gal(who, &["remember", text, "--in", &format!("{scope}-memory")]);
        assert_eq!((code, said), (0, format!("Noted in {scope}-memory.\n")));
    }
}

/// `isolated`: for each person and each group, what they hear is there exactly if they are one of its readers. There is no list of ours that could say otherwise.
#[test]
fn everyone_hears_exactly_the_groups_that_they_can_read() {
    let it = Firm::new();
    for (scope, readers) in SCOPES {
        it.remember(readers[0], scope, &format!("The word of {scope} is {scope}-7."));
    }
    for who in PEOPLE {
        let heard = it.hears(who);
        for (scope, readers) in SCOPES {
            assert_eq!(heard.contains(&format!("- The word of {scope} is {scope}-7. ({}, 20", readers[0])), readers.contains(&who), "{who} and {scope}: {heard}");
            assert_eq!(heard.contains(&format!("{scope}-7")), readers.contains(&who));
            assert_eq!(heard.contains(&format!("--in {scope}-memory")), readers.contains(&who));
            // Whoever can't read it can't write into it, and hears why.
            let (code, said) = it.gal(who, &["remember", "x", "--in", &format!("{scope}-memory")]);
            assert_eq!(code == 0, readers.contains(&who), "{said}");
            assert!(code == 0 || said.contains(&format!("{scope}-memory can't be read or written: ")), "{said}");
        }
    }
    // And nothing of it is in the project.
    let out = Command::new("grep").args(["-rl", "The word of", it.at("shop").to_str().unwrap()]).output().unwrap();
    assert!(out.stdout.is_empty());
}

/// Six sessions of one person share what this computer keeps, and none of them may work on what another one has begun.
#[test]
fn one_person_can_write_in_several_sessions_at_once() {
    let it = Firm::new();
    it.remember("Ana", "payments", "The first.");
    let all: Vec<_> = (0..6).map(|n| it.command("Ana", &["remember", &format!("Note {n}."), "--in", "payments-memory"]).stderr(Stdio::piped()).stdout(Stdio::null()).spawn().unwrap()).collect();
    for one in all {
        let out = one.wait_with_output().unwrap();
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
    }
    let there = it.git(&["--git-dir", "payments.git", "ls-tree", "-r", "--name-only", "main"]);
    assert_eq!(there.lines().count(), 7, "{there}");
    // Each one brought its own file, and took nothing out.
    let changes = it.git(&["--git-dir", "payments.git", "log", "--format=", "--name-status", "main"]);
    assert!(changes.lines().filter(|l| !l.is_empty()).all(|l| l.starts_with("A\tnotes/")), "{changes}");
}

/// `ff_keeps`: whoever comes second goes on top of the first one.
#[test]
fn no_note_is_lost_when_many_write_at_once() {
    let it = Firm::new();
    let all: Vec<_> = (0..12).map(|n| it.command(PEOPLE[n % 3], &["remember", &format!("Note {n}."), "--in", "everyone-memory"]).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap()).collect();
    let taken: Vec<usize> = all.into_iter().map(|c| c.wait_with_output().unwrap()).enumerate().filter(|(_, o)| o.status.success()).map(|(n, _)| n).collect();
    // Somebody can give up when it is so busy, and is told. What was taken is there.
    assert!(taken.len() >= 6, "{taken:?}");
    it.asked("Cleo", Duration::from_secs(120));
    let heard = it.hears("Cleo");
    for n in 0..12 {
        assert_eq!(heard.contains(&format!("- Note {n}. ({},", PEOPLE[n % 3])), taken.contains(&n), "{n}: {heard}");
    }
    let log = it.git(&["--git-dir", "everyone.git", "log", "--format=%p", "main"]);
    assert!(log.lines().count() == taken.len() && log.lines().all(|parents| !parents.contains(' ')), "one line of commits, each on top of the one before: {log}");
}

#[test]
fn who_may_not_read_it_any_more_stops_hearing_it() {
    let it = Firm::new();
    it.remember("Ana", "payments", "Refunds go by hand.");
    assert!(it.hears("Ana").contains("Refunds go by hand."));
    it.may_read("Ana", &["everyone"]);
    // Within a minute nobody asks again, and for a day without an answer the last notes still come: somebody can be on a train.
    for (ago, hears) in [(10, true), (3_600, true), (90_000, false)] {
        it.asked("Ana", Duration::from_secs(ago));
        assert_eq!(it.hears("Ana").contains("Refunds go by hand."), hears, "{ago}");
    }
}

#[test]
fn what_is_taken_out_there_isnt_told_any_more() {
    let it = Firm::new();
    it.remember("Ana", "everyone", "Keep this.");
    it.remember("Ana", "everyone", "The key is made-up-key.");
    it.git(&["clone", "-q", "everyone.git", "copy"]);
    // A person writes by hand too, over several lines, and with signs that a terminal would follow.
    fs::write(it.at("copy/notes/2999-by-hand.md"), "By hand,\nin two \u{1b}[31mlines.\n").unwrap();
    fs::write(it.at("copy/notes/picture.png"), "a stray file").unwrap();
    fs::write(it.at("copy/README.md"), "a stray file too").unwrap();
    let key = fs::read_dir(it.at("copy/notes")).unwrap().map(|f| f.unwrap().path()).find(|f| fs::read_to_string(f).unwrap().contains("made-up-key")).unwrap();
    fs::remove_file(key).unwrap();
    // Even out of the history: a new first commit in place of all of them.
    let copy = it.at("copy");
    let copy = copy.to_str().unwrap();
    it.git(&["-C", copy, "checkout", "-q", "--orphan", "new"]);
    it.git(&["-C", copy, "add", "-A"]);
    it.git(&["-C", copy, "commit", "-qm", "new"]);
    it.git(&["-C", copy, "push", "-qf", "origin", "new:main"]);
    it.asked("Ana", Duration::from_secs(120));
    let heard = it.hears("Ana");
    assert!(heard.contains("- Keep this. (Host, ") && heard.contains("- By hand, in two \\u{1b}[31mlines. (Host, ") && !heard.contains("made-up-key") && !heard.contains("stray"), "{heard}");
    // The next note goes on top of the new history.
    it.remember("Ana", "everyone", "After that.");
    assert_eq!(it.git(&["--git-dir", "everyone.git", "log", "--format=%s", "main"]), "A note\nnew\n");
}

#[test]
fn a_note_is_one_short_line_for_one_group() {
    let it = Firm::new();
    let long = "a".repeat(1_001);
    for (args, why) in [
        (&["remember", " \n "][..], "say which one with --in: everyone-memory, payments-memory, web-memory"),
        (&["remember", " \n ", "--in", "everyone-memory"], "a note is one line of up to 1000 letters"),
        (&["remember", &long, "--in", "everyone-memory"], "a note is one line of up to 1000 letters"),
        (&["remember", "a\u{1b}b", "--in", "everyone-memory"], "a note is one line of up to 1000 letters"),
        (&["remember", "a", "--in", "sales-memory"], "there is no sales-memory here. There is everyone-memory, payments-memory, web-memory"),
    ] {
        let (code, said) = it.gal("Ana", args);
        assert!(code == 1 && said.contains(why), "{said}");
    }
    assert_eq!(it.gal("Ana", &["remember", "two", "notes"]).0, 2);
    it.names(&["everyone"]);
    assert_eq!(it.gal("Ana", &["remember"]), (0, "everyone-memory: there is no note yet.\n".into()));
    assert_eq!(it.hears("Ana"), "everyone-memory is what a group remembers, and there is no note in it yet.\nTo add one that others will need: gal remember \"ONE LINE\" --in everyone-memory");
    // From a folder further down, and without --in when there is only one.
    fs::create_dir_all(it.at("shop/src")).unwrap();
    let out = it.command("Ana", &["remember", "Two\n  lines."]).current_dir(it.at("shop/src")).output().unwrap();
    assert_eq!(String::from_utf8_lossy(&out.stdout), "Noted in everyone-memory.\n");
    assert_eq!(it.gal("Ben", &["remember", "Two lines."]), (0, "everyone-memory has this note already.\n".into()));
    assert!(it.gal("Ben", &["remember"]).1.contains("- Two lines. (Ana, 20"));
    it.names(&[]);
    assert!(it.gal("Ana", &["remember", "a"]).1.contains("no line in .agents/rules.gal says where the notes are"));
}

#[test]
fn a_session_starts_with_the_newest_notes_that_fit() {
    let it = Firm::new();
    it.many();
    let heard = it.hears("Ana");
    let how = "Older ones are left out here: gal remember --find WORDS --in everyone-memory finds them.";
    assert!(heard.len() < 10_000 && heard.contains("Number 199 ") && !heard.contains("Number 100 ") && heard.contains(how), "{heard}");
    let (one, next) = (heard.find("Number 198 ").unwrap(), heard.find("Number 199 ").unwrap());
    assert!(one < next, "the oldest first, as somebody would read them");
}

#[test]
fn a_search_finds_the_old_notes_too() {
    let it = Firm::new();
    it.many();
    // In capitals or not, and every word has to be there.
    let (code, said) = it.gal("Ana", &["remember", "--find", "NUMBER  100", "--in", "everyone-memory"]);
    assert!(code == 0 && said.starts_with("everyone-memory:\n- Number 100 ") && said.lines().count() == 2, "{said}");
    assert_eq!(it.gal("Ana", &["remember", "--find", "number zebra", "--in", "everyone-memory"]), (0, "everyone-memory: no note has these words.\n".into()));
    // Without --in, each group that this person can read, and the others are named.
    let (code, said) = it.gal("Ana", &["remember", "--find", "number 150"]);
    assert!(code == 0 && said.starts_with("everyone-memory:\n- Number 150 ") && said.contains("payments-memory: no note has these words.\n"), "{said}");
    assert!(said.contains("gal remember: web-memory can't be read or written: "), "{said}");
    let (code, said) = it.gal("Ben", &["remember"]);
    assert!(code == 0 && said.contains("- Number 199 ") && said.contains("web-memory: there is no note yet.\n") && said.contains("gal remember: payments-memory can't be read or written: "), "{said}");
    assert_eq!(it.gal("Ana", &["remember", "--find", " "]).0, 2);
    let (code, said) = it.gal("Ana", &["remember", "--find", "x", "--in", "sales-memory"]);
    assert!(code == 1 && said.contains("there is no sales-memory here"), "{said}");
}

#[test]
fn a_newer_note_takes_the_place_of_an_older_one() {
    let it = Firm::new();
    it.remember("Ana", "everyone", "The bank's API is down, refunds go by hand.");
    it.remember("Ana", "everyone", "The test card ends in 0341.");
    let (code, said) = it.gal("Ben", &["remember", "The bank's API works again.", "--instead-of", "api IS down", "--in", "everyone-memory"]);
    assert_eq!((code, said.as_str()), (0, "Noted in everyone-memory, instead of: The bank's API is down, refunds go by hand.\n"));
    it.asked("Ana", Duration::from_secs(120));
    let heard = it.hears("Ana");
    assert!(heard.contains("- The bank's API works again. (Ben, 20") && !heard.contains("is down") && heard.contains("0341"), "{heard}");
    let hint = "--in everyone-memory\nIf it takes the place of one above, add --instead-of \"WORDS OF THAT ONE\".";
    assert!(heard.contains(hint), "{heard}");
    // One commit, so nobody ever had both or neither. Git keeps the old one.
    let change = it.git(&["--git-dir", "everyone.git", "log", "-1", "--format=%s", "--name-status", "--no-renames", "main"]);
    let lines: Vec<&str> = change.lines().filter(|l| !l.is_empty()).collect();
    assert!(lines.len() == 3 && lines[0] == "A note instead of another one" && lines.iter().any(|l| l.starts_with("D\tnotes/")) && lines.iter().any(|l| l.starts_with("A\tnotes/")), "{change}");
    // `ff_keeps`: a commit on top of the others, so the one that left is still in the history.
    assert!(it.git(&["--git-dir", "everyone.git", "log", "-p", "--format=", "main"]).contains("+The bank's API is down, refunds go by hand."));
    // With no such note, or several, nothing changes.
    for (words, why) in [("the moon", "no note in everyone-memory has these words"), ("the", "these words are in 2 notes of everyone-memory")] {
        let (code, said) = it.gal("Ana", &["remember", "Other.", "--instead-of", words, "--in", "everyone-memory"]);
        assert!(code == 1 && said.contains(why), "{words}: {said}");
    }
    assert_eq!(it.git(&["--git-dir", "everyone.git", "ls-tree", "-r", "--name-only", "main"]).lines().count(), 2);
    for args in [&["remember", "--instead-of", "x"][..], &["remember", "a", "--find", "x"], &["remember", "a", "--instead-of"], &["remember", "--again", "2999-01-01"]] {
        assert_eq!(it.gal("Ana", args).0, 2, "{args:?}");
    }
}

#[test]
fn a_note_says_when_it_has_to_be_checked() {
    let it = Firm::new();
    let (code, said) = it.gal("Ana", &["remember", "Refunds go by hand.", "--again", "2999-03-01", "--in", "everyone-memory"]);
    assert_eq!(code, 0, "{said}");
    // Before that day it is a note like any other, and from that day on it is told to be checked first.
    let note = "Refunds go by hand. (look again on 2999-03-01) (Ana, ";
    for (day, told) in [("2999-02-28", format!("\n- {note}")), ("2999-03-01", format!("\n- Check this first, its day has come: {note}"))] {
        let heard = it.hears_on("Ana", day);
        assert!(heard.contains(&told), "{day}: {heard}");
    }
    for bad in ["2027-02-30", "tomorrow", "2020-01-01"] {
        let (code, said) = it.gal("Ana", &["remember", "x", "--again", bad, "--in", "everyone-memory"]);
        assert!(code == 1 && said.contains("--again takes a day to come, such as 2027-03-01, and not "), "{bad}: {said}");
    }
    let (code, said) = it.gal("Ana", &["remember", " ", "--again", "2999-01-01", "--in", "everyone-memory"]);
    assert!(code == 1 && said.contains("a note is one line"), "{said}");
}

/// A person can write a note by hand in another encoding, or leave a folder where one was. Neither may move the others about: a note that takes another's place
/// has to take out the right one.
#[test]
fn a_note_in_another_encoding_doesnt_move_the_others() {
    let it = Firm::new();
    it.git(&["clone", "-q", "everyone.git", "copy"]);
    fs::create_dir_all(it.at("copy/notes")).unwrap();
    let copy = it.at("copy");
    let copy = copy.to_str().unwrap();
    let push = || {
        it.git(&["-C", copy, "add", "-A"]);
        it.git(&["-C", copy, "commit", "-qm", "by hand"]);
        it.git(&["-C", copy, "push", "-q", "origin", "HEAD:main"]);
    };
    // The newest name is read first, so what comes after it would be cut at the wrong places.
    fs::write(it.at("copy/notes/4000-latin.md"), b"Caf\xe9 \xe9\xe9\xe9\xe9\xe9\xe9\xe9\xe9 is closed.\n").unwrap();
    for (name, text) in [("3000-gone", "Soon a folder."), ("2000-two", "The second note."), ("1000-one", "The first note.")] {
        fs::write(it.at(&format!("copy/notes/{name}.md")), format!("{text}\n")).unwrap();
    }
    push();
    fs::remove_file(it.at("copy/notes/3000-gone.md")).unwrap();
    fs::create_dir_all(it.at("copy/notes/3000-gone.md")).unwrap();
    fs::write(it.at("copy/notes/3000-gone.md/stray.txt"), "in a folder").unwrap();
    push();
    let (code, said) = it.gal("Ana", &["remember", "--in", "everyone-memory"]);
    let notes: Vec<&str> = said.lines().filter_map(|l| l.strip_prefix("- ")?.split(" (Host, ").next()).collect();
    assert_eq!((code, notes), (0, vec!["The first note.", "The second note.", "Caf\u{fffd} \u{fffd}\u{fffd}\u{fffd}\u{fffd}\u{fffd}\u{fffd}\u{fffd}\u{fffd} is closed."]), "{said}");
    let (code, said) = it.gal("Ana", &["remember", "A newer second one.", "--instead-of", "second note", "--in", "everyone-memory"]);
    assert_eq!(code, 0, "{said}");
    let there = it.git(&["--git-dir", "everyone.git", "ls-tree", "-r", "--name-only", "main"]);
    assert!(there.contains("notes/1000-one.md") && there.contains("notes/4000-latin.md") && !there.contains("notes/2000-two.md"), "{there}");
}

/// A wrong address is found when the rules are given to the agents, and no session asks git for it.
#[test]
fn a_wrong_address_is_shown_by_gal_apply() {
    let it = Firm::new();
    for bad in ["ext::touch pwned", "https://dana:key@github.com/a/b", "/srv/notes"] {
        fs::write(it.at("shop/.agents/rules.gal"), format!("[[guidance]]\nsay = {{ memory = \"{bad}\" }}\n\n[end]\n")).unwrap();
        let (_, said) = it.gal("Ana", &["apply", "--for", "claude-code", "--dry-run"]);
        assert!(said.contains("isn't the address of a repository"), "{said}");
        assert_eq!(it.hears("Ana"), "");
    }
    assert!(!it.at("shop/pwned").exists() && !it.at("Ana/.local/state/gal/memory").exists());
}
