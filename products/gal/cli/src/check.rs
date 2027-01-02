//! `gal check`: the same rules, where a change is merged. Not every change comes from an agent that follows them, and an agent can go around a rule. What is
//! merged passes here, whoever wrote it (Theorem 4: whoever stands at the only way to the effect needs to know none of the ways there).

use crate::apply::{self, count};
use crate::agent::Agent;
use crate::follow::{self, real, Checked};
use crate::form::{self, Item};
use crate::table::{clean, colour, paint};
use crate::{finish, managed, scan};
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::path::{Component, Path, PathBuf};

const USAGE: &str = "usage: gal check [FOLDER] [--since STATE] [--reviewed]

Checks what you changed against the rules in .agents/rules.gal, whoever changed it. In a pipeline
it stops a change that is against them.

  --since STATE  compare with this state of git, such as origin/main. Default: your last commit
  --reviewed     a person looks at every change here, so what needs a person's yes doesn't stop it

It ends with exit code 1 when something is against a rule or needs a person's yes, and with 2 when
something couldn't be checked.";

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut since, mut reviewed) = (None, "HEAD".to_string(), false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--reviewed" => reviewed = true,
            "--since" => match args.next() {
                Some(state) => since = state,
                None => {
                    eprintln!("gal check: --since needs a state of git, such as origin/main");
                    return 2;
                }
            },
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal check: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let here = std::env::current_dir().unwrap_or_default();
    let root = real(&folder.map_or(here.clone(), |f| here.join(f)));
    let found = changed(&root, &since).and_then(|change| Ok((judged(&root, &change)?.ok_or(format!("there is no {} here", form::FILE))?, change.files.len())));
    match found {
        Ok((found, files)) => {
            print!("{}", show(&scan::project(&root), files, &found, reviewed, colour()));
            match (&found.against[..], &found.asks[..], &found.unknown[..]) {
                ([], [], []) => 0,
                ([], _, []) if reviewed => 0,
                ([], [], _) => 2,
                ([], ..) if reviewed => 2,
                _ => 1,
            }
        }
        Err(why) => {
            eprintln!("gal check: {why}.");
            2
        }
    }
}

/// What is different here from a state of git, by file and with what it held before. The work began at `base`, and others may have gone on to `tip` since.
pub(crate) struct Change {
    tip: String,
    base: String,
    pub files: BTreeMap<String, Option<finish::Kept>>,
}

pub(crate) fn changed(root: &Path, since: &str) -> Result<Change, String> {
    let missing = || format!("git doesn't know {since} here, or not where your work began. In a pipeline, get the project with its history first");
    let tip = finish::state(root, since).ok_or_else(missing)?;
    let base = finish::apart(root, &tip).ok_or_else(missing)?;
    let files = finish::changed(root, &base, &|_| true).ok_or("git can't say what was changed")?;
    Ok(Change { tip, base, files })
}

/// What the rules say about it. None if the project has none.
pub(crate) fn judged(root: &Path, Change { tip, base, files: changed }: &Change) -> Result<Option<Checked>, String> {
    // A change doesn't decide by which rules it is checked. Those from before it count too, and those that came into the other state since, and the strictest wins.
    let mut items: Vec<Item> = Vec::new();
    let now = match std::fs::read_to_string(root.join(form::FILE)) {
        Ok(text) => Some(text),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
        Err(e) => return Err(format!("{}: {}", form::FILE, e.kind())),
    };
    let all = [finish::held(root, base, form::FILE)?, finish::held(root, tip, form::FILE)?, now];
    if all.iter().all(Option::is_none) {
        return Ok(None);
    }
    for text in all.into_iter().flatten() {
        for item in form::in_force(form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?) {
            if !items.contains(&item) {
                items.push(item);
            }
        }
    }
    // Who changes the rules, the programs or what can switch them off changes what holds. That is for a person. So does who changes a folder or a link on the way to
    // them, or a project inside the project, of which git names only the folder.
    let mut own = own_names(root);
    let on_the_way = changed.keys().map(|name| name.trim_end_matches('/')).filter(|name| own.iter().any(|own| form::next_below(own, name).is_some()));
    // A pattern takes no `/` at its end, so what lies in a folder has its own.
    let on_the_way: Vec<String> = on_the_way.map(form::exactly).flat_map(|name| [format!("{name}/*"), name]).collect();
    own.extend(on_the_way);
    let own = follow::of_a_change(root, apply::guards(own).collect(), changed)?;
    let mut found = follow::of_a_change(root, items, changed)?;
    found.asks.extend(own.asks);
    Ok(Some(found))
}

/// The names under which git can report a change of what decides what holds: the rules, the programs, the settings of the agents and the hooks files that a list of
/// plugins names, also where links lead to them.
fn own_names(root: &Path) -> Vec<String> {
    let patterns = apply::OWN.iter().map(|path| path.replace("/**", "/*"));
    let patterns = patterns.chain(Agent::ALL.into_iter().flat_map(|agent| managed::switches(agent).iter()).map(|name| name.to_string()));
    let (mut names, mut seen) = (Vec::new(), BTreeSet::new());
    for pattern in patterns {
        // The pattern of a folder covers all in it. What a link to the folder or in it leads to counts too, also once a file there is gone.
        match pattern.strip_suffix("/*") {
            Some(folder) => {
                let folder = root.join(folder);
                names.extend(covering(root, &folder));
                behind(root, &folder, &mut seen, &mut names);
            }
            None => names.extend(managed::there(root, &pattern).iter().flat_map(|file| git_names(root, file))),
        }
        names.push(pattern);
    }
    names.extend(managed::listed(root).iter().flat_map(|file| git_names(root, file)));
    names
}

/// The names under which git can report a change behind a link or a folder: the way there and all in what it leads to.
fn covering(root: &Path, path: &Path) -> impl Iterator<Item = String> {
    git_names(root, path).into_iter().flat_map(|name| [format!("{name}/*"), name])
}

/// Adds those behind each link in this folder of the repository. A link can lead in a circle, so each folder is read once.
fn behind(root: &Path, folder: &Path, seen: &mut BTreeSet<PathBuf>, names: &mut Vec<String>) {
    // Outside the repository nothing can change with it, and there can be no end to read.
    let Some(real) = folder.canonicalize().ok().filter(|real| real.starts_with(root) && seen.insert(real.clone())) else { return };
    for entry in std::fs::read_dir(real).into_iter().flatten().flatten().map(|entry| folder.join(entry.file_name())) {
        if entry.is_symlink() {
            names.extend(covering(root, &entry));
        }
        if entry.is_dir() {
            behind(root, &entry, seen, names);
        }
    }
}

/// The names under which git can report a change that matters for this file: each link on the way to it, which a change can point somewhere else, and where the way
/// ends. A program may take `..` out of the text before it opens the file, so the way counts with that too.
fn git_names(root: &Path, file: &Path) -> Vec<String> {
    let plain = file.components().fold(PathBuf::new(), |mut plain, part| {
        match part {
            Component::CurDir => {}
            Component::ParentDir => drop(plain.pop()),
            part => plain.push(part),
        }
        plain
    });
    let names = way(file).into_iter().chain(way(&plain));
    names.filter_map(|way| Some(form::exactly(&way.strip_prefix(root).ok()?.display().to_string()))).collect()
}

/// Every link that the system follows to open this file, and where it arrives.
fn way(file: &Path) -> Vec<PathBuf> {
    let parts = |path: &Path| path.components().map(|part| part.as_os_str().to_owned()).collect::<Vec<_>>();
    let (mut rest, mut at, mut way) = (VecDeque::from(parts(file)), PathBuf::new(), Vec::new());
    while let Some(part) = rest.pop_front() {
        if part == ".." {
            at.pop();
        } else if part != "." {
            at.push(part);
            // Links can lead in a circle, and then nobody opens the file.
            if let Some(to) = (way.len() < 40).then(|| std::fs::read_link(&at).ok()).flatten() {
                way.push(at.clone());
                at.pop();
                parts(&to).into_iter().rev().for_each(|part| rest.push_front(part));
            }
        }
    }
    way.push(at);
    way
}

fn show(name: &str, files: usize, found: &Checked, reviewed: bool, colour: bool) -> String {
    let mut out = format!("{}: {} changed\n", paint(&clean(name), "1", colour), count(files, "file"));
    let mut part = |title: &str, shade: &str, all: &[String]| {
        if !all.is_empty() {
            let dot = if colour { format!("{} ", paint("\u{25cf}", shade, true)) } else { String::new() };
            out.push_str(&format!("\n{dot}{}\n", paint(title, "1", colour)));
            all.iter().flat_map(|one| one.lines()).for_each(|l| out.push_str(&format!("  {}\n", clean(l))));
        }
    };
    part("Against the rules", "31", &found.against);
    part(if reviewed { "For whoever reviews this" } else { "A person has to say yes to this" }, "33", &found.asks);
    part("Couldn't be checked", "33", &found.unknown);
    let elsewhere = match found.elsewhere {
        0 => String::new(),
        n => format!(" {} about what an agent does, and a change doesn't show that.", if n == 1 { "1 is".into() } else { format!("{n} are") }),
    };
    out + &format!("\n{} hold{}.{elsewhere}\n", count(found.holds, "rule"), if found.holds == 1 { "s" } else { "" })
}
