//! One file with a project's rules and what happened in a session, so that another agent can go on where this one stopped (study 030, U11 and U12). The format has a
//! place for both, so nothing has to be turned into something else, and taking out the `[[query]]` parts gives the rules back as they were.

use crate::follow::{histories, real};
use crate::form;
use crate::watch;
use std::fs;
use std::path::Path;

const USAGE: &str = "gal export: one file with this project's rules and what happened in a session

  gal export            the session in which an agent asked gal here last
  gal export SESSION    that one

The file goes to the screen, so keep it with: gal export > session.gal
As .agents/rules.gal of another project, or on another computer, it tells the rules there what happened. Run `gal apply` there once.";

/// The file, and what a person should know about it.
fn file(here: &Path, session: Option<String>) -> Result<(String, String), String> {
    let root = here.ancestors().find(|f| f.join(form::FILE).is_file()).ok_or(format!("no {} is here or above", form::FILE))?;
    let rules = fs::read_to_string(root.join(form::FILE)).map_err(|e| format!("{} can't be read: {}", form::FILE, e.kind()))?;
    form::whole(&rules).map_err(|why| format!("{}: {why}", form::FILE))?;
    let lists = histories().ok_or("there is no home folder")?;
    let list = |session: &str| {
        let name: String = session.chars().filter(|c| c.is_ascii_alphanumeric() || *c == '-').collect();
        fs::read_to_string(lists.join(format!("{name}.gal"))).ok().filter(|list| !list.is_empty())
    };
    let sessions = session.map_or_else(|| watch::sessions(root), |session| vec![session]);
    let kept = sessions.into_iter().find_map(|session| list(&session).map(|list| (session, list)));
    let (session, list) = kept.ok_or("there is no session here of which gal kept what happened. It does that where a rule looks back, such as one with `after`")?;
    // Everything but the last line, which ends the file.
    let all = format!("{}\n\n{list}[end]\n", rules.trim_end().rsplit_once('\n').map_or("", |(all, _)| all).trim_end());
    let steps = form::whole(&all).map_err(|why| format!("the list of the session {session} can't be read: {why}"))?.1.len();
    let note = format!("The rules of this project and {steps} steps of the session {session}. It names files and commands, and can hold a password: don't commit it.");
    Ok((all, note))
}

pub fn run(args: Vec<String>) -> i32 {
    let mut session = None;
    for arg in args {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            other if other.starts_with('-') || session.is_some() => {
                eprintln!("gal export: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => session = Some(arg),
        }
    }
    match std::env::current_dir().map_err(|e| e.to_string()).and_then(|here| file(&real(&here), session)) {
        Ok((file, note)) => {
            print!("{file}");
            eprintln!("{note}");
            0
        }
        Err(why) => {
            eprintln!("gal export: {why}.");
            1
        }
    }
}
