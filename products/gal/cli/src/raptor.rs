//! GAL Raptor reads `.agents/rules.gal` itself, once the person said yes to it there with `gal-raptor trust`. `gal` writes nothing for Raptor and only
//! asks whether that yes is there. It never says it for anybody.

use crate::form;
use ring::digest::{digest, SHA256};
use std::ffi::OsStr;
use std::path::Path;
use std::process::{Command, Stdio};

/// The command with which a person says yes.
pub const TRUST: &str = "gal-raptor trust";

/// What to say if GAL Raptor is installed and doesn't follow the rules of this folder. `path` is where programs lie, and `home` the person's folder.
pub fn waits(folder: &Path, path: Option<&OsStr>, home: Option<&OsStr>) -> Option<&'static str> {
    let program = std::env::split_paths(path?).map(|dir| dir.join("gal-raptor")).find(|file| file.is_file())?;
    // As Raptor does it: the nearest folder upward that brings rules, under its real name.
    let folder = folder.canonicalize().ok()?;
    let project = folder.ancestors().find(|at| at.join(form::FILE).is_file())?;
    let name: String = digest(&SHA256, project.as_os_str().as_encoded_bytes()).as_ref()[..16].iter().map(|byte| format!("{byte:02x}")).collect();
    let note = Path::new(home?).join(".local/state/gal-raptor/projects").join(name + ".json");
    let note: Option<serde_json::Value> = std::fs::read(note).ok().and_then(|bytes| serde_json::from_slice(&bytes).ok());
    let Some(yes) = note.as_ref().and_then(|note| note["content"].as_str()) else { return Some("GAL Raptor doesn't follow these rules yet.") };
    // Its own number for the rules and their programs as they are now, which it prints last. This starts nothing of the project.
    let shown = Command::new(program).args(["trust", "--show"]).arg(project).stdin(Stdio::null()).output().ok()?;
    let now = String::from_utf8_lossy(&shown.stdout).trim_end().lines().last()?.to_string();
    (now.len() == 64 && now != yes).then_some("The rules changed since your yes to GAL Raptor, so it doesn't follow them.")
}
