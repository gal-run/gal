//! `gal check`: the same rules, where a change is merged. Not every change comes from an agent that follows them, and an agent can go around a rule. What is
//! merged passes here, whoever wrote it (Theorem 4: whoever stands at the only way to the effect needs to know none of the ways there).

use crate::apply::{self, count};
use crate::follow::{self, real, Checked};
use crate::form::{self, Item};
use crate::table::{clean, colour, paint};
use crate::{finish, managed, scan};
use std::path::{Path, PathBuf};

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
    match check(&root, &since) {
        Ok((files, found)) => {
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

fn check(root: &Path, since: &str) -> Result<(usize, Checked), String> {
    let missing = || format!("git doesn't know {since} here, or not where your work began. In a pipeline, get the project with its history first");
    let tip = finish::state(root, since).ok_or_else(missing)?;
    let base = finish::apart(root, &tip).ok_or_else(missing)?;
    let changed = finish::changed(root, &base, &|_| true).ok_or("git can't say what was changed")?;
    // A change doesn't decide by which rules it is checked. Those from before it count too, and those that came into the other state since, and the strictest wins.
    let mut items: Vec<Item> = Vec::new();
    let now = match std::fs::read_to_string(root.join(form::FILE)) {
        Ok(text) => Some(text),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
        Err(e) => return Err(format!("{}: {}", form::FILE, e.kind())),
    };
    let all = [finish::held(root, &base, form::FILE)?, finish::held(root, &tip, form::FILE)?, now];
    if all.iter().all(Option::is_none) {
        return Err(format!("there is no {} here", form::FILE));
    }
    for text in all.into_iter().flatten() {
        for item in form::in_force(form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?) {
            if !items.contains(&item) {
                items.push(item);
            }
        }
    }
    // Who changes the rules or the programs changes what holds. That is for a person. A list of plugins names more of their files.
    let listed = managed::listed(root).iter().filter_map(|f| Some(form::exactly(&f.strip_prefix(root).ok()?.display().to_string()))).collect();
    let own = follow::of_a_change(root, apply::guards(listed).collect(), &changed)?;
    let mut found = follow::of_a_change(root, items, &changed)?;
    found.asks.extend(own.asks);
    Ok((changed.len(), found))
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
