//! Cursor, which its maker calls Grok Build now. It starts `gal` when its agent has finished, and `gal` says once what is wrong with the work. What may be said
//! then, and what may happen to the file in which people keep hooks of their own, is in `formal/Cursor.lean`.
//!
//! Cursor sends what a hook says at the end as the next message of the person. So only sentences that stand here go into it, and no word of a rule, a file or a
//! model: the agent reads those in what a command prints, where nobody takes them for an order of the person.

use crate::agent::WAITS;
use crate::apply::{self, carry_out, inside, Change};
use crate::evaluation;
use crate::follow::{histories, LATE_AT_THE_END};
use crate::record::sum;
use crate::{check, finish, form};
use advisory_eval::{digest, Status};
use serde_json::{json, Value};
use std::fs;
use std::io::Read;
use std::ops::Range;
use std::path::{Path, PathBuf};

pub const FILE: &str = ".cursor/hooks.json";
const STARTS: &str = "gal follow cursor";

const AGAINST: &str = "gal: the work is against a rule of this project. Run `gal check` to see which one. Put right what you changed yourself, run it again, and tell me what is left.";
const ASKS: &str = "gal: a person has to say yes to a part of the work. Run `gal check`, and tell me what it names. Don't decide it yourself.";
const UNKNOWN: &str = "gal: the work wasn't checked, or not all of it. Run `gal check`, and tell me what it says.";
const FINDING: &str = "GAL Review: a model found something in the work. Run `gal review --last` to read it. It can be wrong, so look for yourself. Put right what is wrong, and tell me what you did.";
const UNCLEAR: &str = "GAL Review: there is no answer about the work, so nobody looked at it. Run `gal review --last`, and tell me why.";

/// One of these sentences, and what it is about.
type Said = (&'static str, String);

/// What Cursor starts when its agent has finished. At the end, nothing that goes wrong here can hold the agent.
pub fn run(review: Vec<String>) -> i32 {
    let mut given = String::new();
    let read = std::io::stdin().read_to_string(&mut given).is_ok();
    let stop: Value = serde_json::from_str(&given).unwrap_or_default();
    let root = std::env::current_dir().and_then(|here| here.canonicalize());
    let say = match root {
        Ok(root) if read && is_first(&stop) => news(&root, look(&root, review)),
        _ => Vec::new(),
    };
    println!("{}", message(&say));
    0
}

/// Only work that is done, and only once for each message of the person: each answer costs them a turn of the model. What they type sets the count back, as
/// Cursor's own staff says (https://forum.cursor.com/t/ralph-loop-running-non-stop/160898).
fn is_first(stop: &Value) -> bool {
    stop["hook_event_name"] == "stop" && stop["status"] == "completed" && stop["loop_count"] == 0
}

fn message(say: &[&str]) -> Value {
    if say.is_empty() { json!({}) } else { json!({ "followup_message": say.join("\n\n") }) }
}

fn look(root: &Path, review: Vec<String>) -> Vec<Said> {
    // Cursor goes on without a word when a hook is late, and that would look as if all was well.
    std::thread::spawn(|| {
        std::thread::sleep(LATE_AT_THE_END);
        println!("{}", message(&[UNKNOWN]));
        std::process::exit(0)
    });
    let changed = check::changed(root, "HEAD");
    if changed.as_ref().is_ok_and(|change| change.files.is_empty()) {
        return Vec::new();
    }
    let rules = match changed.and_then(|change| Ok((check::judged(root, &change)?, change.files))) {
        Ok((None, _)) => None,
        Ok((Some(found), files)) => {
            let worst = [(AGAINST, found.against), (ASKS, found.asks), (UNKNOWN, found.unknown)].into_iter().find(|(_, all)| !all.is_empty());
            worst.map(|(say, all)| (say, as_they_are(root, &all.join("\n"), files.keys())))
        }
        Err(why) => {
            eprintln!("gal check: {why}.");
            Some((UNKNOWN, why))
        }
    };
    let review = match review.is_empty() {
        true => None,
        false => match evaluation::finished(review) {
            (Status::Clear | Status::Skipped, _) => None,
            (Status::Finding, about) => Some((FINDING, about)),
            (_, about) => Some((UNCLEAR, about)),
        },
    };
    rules.into_iter().chain(review).collect()
}

/// What is wrong, with the files that it names as they are now. Where it names none, all that was changed counts.
fn as_they_are<'f>(root: &Path, wrong: &str, files: impl Iterator<Item = &'f String>) -> String {
    let (named, others): (Vec<_>, Vec<_>) = files.partition(|file| wrong.contains(file.as_str()));
    let files = if named.is_empty() { others } else { named };
    files.into_iter().fold(wrong.to_string(), |all, file| all + &format!("\n{file} {}", digest(fs::read(root.join(file)).unwrap_or_default())))
}

/// Leaves out what was said here the last time, about the same files as they are now. People go on for many messages before they commit.
fn news(root: &Path, all: Vec<Said>) -> Vec<&'static str> {
    let list = histories().map(|lists| lists.with_file_name("cursor").join(sum(&root.to_string_lossy())));
    let before = list.as_ref().and_then(|list| fs::read_to_string(list).ok()).unwrap_or_default();
    let now: Vec<String> = all.iter().map(|(say, about)| digest(format!("{say}\n{about}"))).collect();
    if let Some(list) = list.filter(|_| now.iter().map(String::as_str).ne(before.lines())) {
        let _ = apply::write(&list, &now.iter().map(|one| format!("{one}\n")).collect::<String>());
    }
    all.into_iter().zip(now).filter(|(_, one)| !before.lines().any(|old| old == one)).map(|((say, _), _)| say).collect()
}

/// `gal apply --for cursor`. No plain `gal apply` writes this, because what it says costs turns of the model.
pub(crate) fn apply(args: Vec<String>) -> i32 {
    let (mut folder, mut dry, mut remove, mut review) = (None, false, false, Vec::new());
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{}", apply::USAGE);
                return 0;
            }
            "--dry-run" => dry = true,
            "--remove" => remove = true,
            "--send" => review.push(arg),
            "--plan" | "--provider" => review.extend([arg].into_iter().chain(args.next())),
            "--for" => {
                if args.next().as_deref() != Some("cursor") {
                    eprintln!("gal apply: --for cursor goes without another agent");
                    return 2;
                }
            }
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal apply: {other} isn't expected here\n{}", apply::USAGE);
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    if remove && !review.is_empty() {
        eprintln!("gal apply: --remove takes the whole hook out, so it goes without --plan, --provider and --send");
        return 2;
    }
    match set_up(&folder.unwrap_or_else(|| ".".into()), review, dry, remove) {
        Ok(text) => {
            print!("{text}");
            0
        }
        Err(why) => {
            eprintln!("gal apply: {why}.\nNothing was changed.");
            1
        }
    }
}

fn set_up(folder: &Path, review: Vec<String>, dry: bool, remove: bool) -> Result<String, String> {
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let review = if review.is_empty() {
        review
    } else {
        // The plan is read where the hook will run.
        std::env::set_current_dir(&root).map_err(|e| format!("can't go to {}: {}", root.display(), e.kind()))?;
        evaluation::chosen(review).map_err(|why| why.trim_end_matches('.').to_string())?
    };
    let rules = apply::items(&root);
    if !remove {
        if finish::state(&root, "HEAD").is_none() {
            return Err("gal compares the work with your last commit, and git knows none here. Commit once, and run this again".into());
        }
        if let Some(Err(why)) = &rules {
            return Err(format!("{}: {why}", form::FILE));
        }
        if rules.is_none() && review.is_empty() {
            return Err(format!("there is no {} here and no --plan, so there is nothing to look for", form::FILE));
        }
    }
    let ours = (!remove).then(|| entry(&review));
    let Some(change) = change(&root, ours.as_deref())? else {
        return Ok(if remove { "There is nothing here that gal wrote for Cursor.\n" } else { "Cursor has this already, so nothing was changed.\n" }.into());
    };
    let path = inside(&root, FILE)?;
    if !dry {
        carry_out(&change, &path).map_err(|e| format!("{FILE} can't be written: {}", e.kind()))?;
    }
    let Some(ours) = ours else {
        return Ok(format!("{} {FILE}. What you have in it stays as it is.\n", if dry { "Would take gal out of" } else { "Took gal out of" }));
    };
    let mut out = format!("{} {FILE}. What you have in it stays as it is.\n\n  {ours}\n\n", if dry { "Would write" } else { "Wrote" });
    out += "When Cursor's agent has finished, gal looks at what you haven't committed yet, and tells the agent once\n";
    out += if rules.is_some() { "  what is against the rules in .agents/rules.gal\n" } else { "" };
    if let Some(plan) = review.get(1) {
        out += &format!("  what GAL Review finds with {plan}. The files that it names go to the service you chose\n");
    }
    if matches!(&change, Change::Write(_, text) if way(text).is_ok_and(|way| pieces(text, way[way.len() - 1]).len() > 1)) {
        out += "\nCursor sends one message at the end, and no more. If a hook of your own has one too, yours is sent and gal's isn't.\n";
    }
    if !dry {
        out += &format!("\nCommit {FILE} now. Until then, gal wants your yes for it, as for everything that controls your agents.\n");
    }
    Ok(out)
}

/// Does Cursor start `gal` here?
pub(crate) fn is_set_up(root: &Path) -> bool {
    apply::text_of(root, FILE).is_ok_and(|text| text.is_some_and(|text| ours(&text).is_ok_and(|ours| ours.is_some())))
}

/// Our hook, on a line of its own.
fn entry(review: &[String]) -> String {
    let command = [&[STARTS.to_string()], review].concat().join(" ");
    format!("{{ \"command\": {}, \"timeout\": {WAITS}, \"loop_limit\": 1 }}", json!(command))
}

/// The whole file, where there was none.
fn alone(entry: &str) -> String {
    format!("{{\n  \"version\": 1,\n  \"hooks\": {{\n    \"stop\": [\n      {entry}\n    ]\n  }}\n}}\n")
}

/// What has to change, so that the file holds this entry of ours, or none. None if it is so already.
pub(crate) fn change(root: &Path, entry: Option<&str>) -> Result<Option<Change>, String> {
    let now = apply::text_of(root, FILE)?;
    // Of a file that can't be read, this much is sure.
    if entry.is_none() && !now.as_ref().is_some_and(|text| text.contains(STARTS)) {
        return Ok(None);
    }
    let theirs = match &now {
        Some(text) if ours(text)?.is_none_or(|ours| *text != alone(ours)) => Some(without(text)?),
        _ => None,
    };
    let new = match (theirs, entry) {
        (Some(text), Some(entry)) => Some(with(&text, entry)?),
        (None, Some(entry)) => Some(alone(entry)),
        (theirs, None) => theirs,
    };
    Ok(match new {
        new if new == now => None,
        Some(text) => Some(Change::Write(FILE, text)),
        None => Some(Change::Remove(FILE.into())),
    })
}

/// Puts our entry first into the list of hooks for the end, and leaves every other byte where it is. Cursor sends only what the last hook says, so the person's
/// own is heard.
fn with(text: &str, entry: &str) -> Result<String, String> {
    let way = way(text)?;
    let open = way[way.len() - 1];
    // A list that we make has a blank on both sides of our entry, and nobody else's has. So it goes with the entry.
    let ours = match way.len() {
        3 => entry.to_string(),
        2 => format!("\"stop\": [ {entry} ]"),
        _ => format!("\"hooks\": {{ \"stop\": [ {entry} ] }}"),
    };
    let rest = &text[open + 1..];
    let space = &rest[..rest.len() - rest.trim_start().len()];
    let piece = if pieces(text, open).is_empty() { ours } else { format!("{space}{ours},") };
    let new = format!("{}{piece}{rest}", &text[..=open]);
    if without(&new)? == text { Ok(new) } else { Err(format!("{FILE} can't be changed so that all of yours stays. Add this to \"stop\" in it yourself: {entry}")) }
}

/// The file as the person has it without us.
fn without(text: &str) -> Result<String, String> {
    let way = way(text)?;
    let Some(ours) = ours(text)? else { return Ok(text.into()) };
    let made = [format!("{{ \"stop\": [ {ours} ] }}"), format!("[ {ours} ]")];
    // The outermost thing that we made: `hooks`, the list, or only the entry.
    let depth = (1..3).find(|n| text[way[*n]..].starts_with(&made[n - 1])).map_or(2, |n| n - 1);
    let all = pieces(text, way[depth]);
    let holds = |piece: &Range<usize>| if way.len() > depth + 1 { piece.contains(&way[depth + 1]) } else { text[piece.clone()] == *ours };
    let n = all.iter().position(holds).ok_or(format!("{FILE} can't be read"))?;
    let (from, to) = match (n, all.get(n + 1)) {
        // Up to the comma behind it, as we put it there.
        (0, Some(next)) => (way[depth] + 1, all[0].end + text[all[0].end..next.start].find(',').map_or(0, |comma| comma + 1)),
        (0, None) => (all[0].start, all[0].end),
        _ => (all[n - 1].end, all[n].end),
    };
    without(&format!("{}{}", &text[..from], &text[to..]))
}

/// Our entry, as it stands in the file.
fn ours(text: &str) -> Result<Option<&str>, String> {
    let way = way(text)?;
    let all = way.get(2).map(|stop| pieces(text, *stop)).unwrap_or_default();
    Ok(all.into_iter().map(|piece| &text[piece]).find(|piece| {
        let hook: Value = serde_json::from_str(piece).unwrap_or_default();
        hook["command"].as_str().is_some_and(|starts| starts.split(' ').take(3).eq(STARTS.split(' ')))
    }))
}

/// Where the brackets open on the way to the hooks for the end: those of the file, of `hooks` and of `stop`, as far as they are there.
fn way(text: &str) -> Result<Vec<usize>, String> {
    let all: Value = serde_json::from_str(text).map_err(|e| format!("{FILE} can't be read: {e}"))?;
    if all["version"] != 1 {
        return Err(format!("{FILE} needs \"version\": 1, which is the only one that gal knows"));
    }
    let mut way = vec![text.find('{').unwrap_or_default()];
    for (name, bracket) in [("hooks", '{'), ("stop", '[')] {
        let found: Vec<usize> = pieces(text, way[way.len() - 1]).into_iter().filter_map(|piece| value(text, piece, name)).collect();
        match found[..] {
            [] => break,
            [at] if text[at..].starts_with(bracket) => way.push(at),
            // Nobody can say which one of two counts.
            _ => return Err(format!("{FILE} has a \"{name}\" that gal can't add to")),
        }
    }
    Ok(way)
}

/// Where the value of this member of an object begins, if the member has that name.
fn value(text: &str, member: Range<usize>, name: &str) -> Option<usize> {
    let mut read = serde_json::Deserializer::from_str(&text[member.clone()]).into_iter::<String>();
    let is_it = read.next()?.ok()? == name;
    let behind = member.start + read.byte_offset();
    let colon = behind + text[behind..].find(':')? + 1;
    is_it.then(|| colon + text[colon..].len() - text[colon..].trim_start().len())
}

/// What stands between these brackets, piece by piece, without the blanks around each. The text is known to be JSON.
fn pieces(text: &str, open: usize) -> Vec<Range<usize>> {
    let (mut all, mut from, mut deep) = (Vec::new(), open + 1, 0);
    let (mut quoted, mut escaped) = (false, false);
    for (at, sign) in text.bytes().enumerate().skip(open + 1) {
        match sign {
            _ if escaped => escaped = false,
            b'\\' => escaped = true,
            b'"' => quoted = !quoted,
            _ if quoted => {}
            b'{' | b'[' => deep += 1,
            b'}' | b']' if deep > 0 => deep -= 1,
            b',' | b'}' | b']' if deep == 0 => {
                let (piece, lead) = (text[from..at].trim(), text[from..at].len() - text[from..at].trim_start().len());
                if !piece.is_empty() {
                    all.push(from + lead..from + lead + piece.len());
                }
                if sign != b',' {
                    break;
                }
                from = at + 1;
            }
            _ => {}
        }
    }
    all
}
