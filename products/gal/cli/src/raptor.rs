//! GAL Raptor reads `.agents/rules.gal` itself, once the person said yes to it there with `gal-raptor trust`. `gal` writes nothing for Raptor and only
//! asks whether that yes is there. It never says it for anybody.

use crate::form;
use ring::digest::{digest, SHA256};
use std::ffi::OsStr;
use std::path::Path;
use std::process::{Command, Stdio};

/// The command with which a person says yes.
pub const TRUST: &str = "gal-raptor trust";

/// The number of the content that a person said yes to for this project, if they did. `project` is its real path.
pub fn yes(project: &Path, home: &OsStr) -> Option<String> {
    let name: String = digest(&SHA256, project.as_os_str().as_encoded_bytes()).as_ref()[..16].iter().map(|byte| format!("{byte:02x}")).collect();
    let note = Path::new(home).join(".local/state/gal-raptor/projects").join(name + ".json");
    let note: serde_json::Value = serde_json::from_slice(&std::fs::read(note).ok()?).ok()?;
    note["content"].as_str().map(String::from)
}

/// What `gal-raptor trust --show` says of a project.
struct Shown {
    /// Its number for the rules and their programs as they are now.
    now: String,
    /// Is there a rule that it can't follow? Then it takes none of the project's rules.
    cant: bool,
}

/// Asks GAL Raptor itself, which starts and changes nothing of the project. `None` if no whole answer came: nothing is known then.
fn show(program: &Path, project: &Path) -> Option<Shown> {
    let out = Command::new(program).args(["trust", "--show"]).arg(project).stdin(Stdio::null()).output().ok()?;
    let text = String::from_utf8_lossy(&out.stdout);
    // A whole answer ends with the number.
    let now = text.trim_end().lines().last()?;
    let whole = out.status.success() && now.len() == 64 && now.bytes().all(|byte| byte.is_ascii_hexdigit());
    // What it shows of the project's own text has a mark in front of each line, so no rule can say this.
    whole.then(|| Shown { now: now.into(), cant: text.contains("\nRaptor can't follow these") })
}

/// Is there a rule here that GAL Raptor can't follow? `None` if it didn't say.
pub fn cant_follow(folder: &Path) -> Option<bool> {
    show(Path::new("gal-raptor"), folder).map(|shown| shown.cant)
}

/// Does GAL Raptor follow the rules of this project: did a person say yes to them as they are now?
pub fn follows(project: &Path, home: Option<&OsStr>) -> bool {
    let yes = project.canonicalize().ok().zip(home).and_then(|(project, home)| yes(&project, home));
    yes.is_some_and(|yes| show(Path::new("gal-raptor"), project).is_some_and(|shown| shown.now == yes))
}

/// What to say if GAL Raptor is installed and doesn't follow the rules of this folder. `path` is where programs lie, and `home` the person's folder.
pub fn waits(folder: &Path, path: Option<&OsStr>, home: Option<&OsStr>) -> Option<&'static str> {
    let program = std::env::split_paths(path?).map(|dir| dir.join("gal-raptor")).find(|file| file.is_file())?;
    // As Raptor does it: the nearest folder upward that brings rules, under its real name.
    let folder = folder.canonicalize().ok()?;
    let project = folder.ancestors().find(|at| at.join(form::FILE).is_file())?;
    let Some(yes) = yes(project, home?) else { return Some("GAL Raptor doesn't follow these rules yet.") };
    match show(&program, project) {
        Some(shown) if shown.now == yes => None,
        Some(_) => Some("The rules changed since your yes to GAL Raptor, so it doesn't follow them."),
        None => Some("GAL Raptor can't say whether it follows these rules."),
    }
}
