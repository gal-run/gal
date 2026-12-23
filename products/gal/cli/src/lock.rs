//! `gal lock PATH`: closes a file or a folder to your agents, with one small settings file for each. [`gal_enforcement::lock`] says how and why.

use crate::attempt::word;
use crate::report::{self, quoted, CLAUDE, CODEX};
use crate::walk::{walk, Limits};
use gal_enforcement::lock;
use std::fs;
use std::io::Write;
use std::path::{Component, Path, PathBuf};

const USAGE: &str = "usage: gal lock PATH [--for AGENT] [--remove]

Closes a file or a folder to your agents: their file tools, and every command they start.
It writes .claude/settings.json and .codex/config.toml in this project. Run it in the
project's main folder.

  --for AGENT   only for this agent: \"Claude Code\" or Codex
  --remove      open it again";

/// A path from the project's folder, as it is written into the settings.
pub fn inside(root: &Path, given: &str) -> Result<String, String> {
    let given = Path::new(given);
    let full = if given.is_absolute() { given.to_path_buf() } else { root.join(given) };
    let mut out = PathBuf::new();
    for part in full.components() {
        match part {
            Component::CurDir => {}
            Component::ParentDir => drop(out.pop()),
            part => out.push(part),
        }
    }
    let path = out.strip_prefix(root).ok().and_then(Path::to_str).filter(|p| !p.is_empty());
    let path = path.ok_or(format!("{} isn't inside this project", given.display()))?;
    if path.contains(['*', '?', '[', ']', '(', ')', '\\']) || path.contains(char::is_control) {
        return Err("a path with * ? [ ] ( ) or \\ can't be locked: the agents read those as signs".into());
    }
    if [".claude", ".codex", ".git"].iter().any(|own| Path::new(path).starts_with(own)) {
        return Err(format!("{path} belongs to the agent or to git, which need it to work"));
    }
    Ok(path.to_string())
}

/// What the sandbox of Claude Code needs on Linux and what isn't on this computer. Without them it doesn't start at all.
pub fn lacking() -> Vec<&'static str> {
    let folders: Vec<PathBuf> = std::env::var_os("PATH").map(|p| std::env::split_paths(&p).collect()).unwrap_or_default();
    let there = |program: &str| folders.iter().any(|f| f.join(program).is_file());
    [("bwrap", "bubblewrap"), ("socat", "socat")].into_iter().filter(|(program, _)| cfg!(target_os = "linux") && !there(program)).map(|(_, package)| package).collect()
}

fn read(path: &Path) -> Result<String, String> {
    match fs::read_to_string(path) {
        Ok(text) => Ok(text),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(String::new()),
        Err(e) => Err(format!("can't read {}: {}", path.display(), e.kind())),
    }
}

/// Writes the whole file or nothing: a settings file that is cut short locks nothing.
fn write(path: &Path, text: &str) -> Result<(), String> {
    let say = |e: std::io::Error| format!("can't write {}: {}", path.display(), e.kind());
    let folder = path.parent().expect("a file in a folder");
    if let Some(link) = [folder, path].into_iter().find(|p| p.is_symlink()) {
        return Err(format!("{} is a link: write the lock where it leads", link.display()));
    }
    fs::create_dir_all(folder).map_err(say)?;
    // A name that nobody can put there first, and `create_new` follows no link.
    let new = folder.join(format!(".gal-{}", word(0)));
    let written = fs::File::options().write(true).create_new(true).open(&new).and_then(|mut file| file.write_all(text.as_bytes())).and_then(|()| fs::rename(&new, path));
    written.map_err(|e| {
        let _ = fs::remove_file(&new);
        say(e)
    })
}

pub(crate) fn claude(root: &Path, path: &str, remove: bool) -> Result<String, String> {
    let named = |why: String| format!("{}: {why}", lock::CLAUDE);
    let old = lock::parse(&read(&root.join(lock::CLAUDE))?).map_err(named)?;
    if remove {
        return lock::open_claude(&old, path).map(pretty);
    }
    let personal = lock::parse(&read(&root.join(".claude/settings.local.json"))?).map_err(|why| format!(".claude/settings.local.json: {why}"))?;
    if personal.get("sandbox").is_some() {
        return Err(".claude/settings.local.json has sandbox settings of its own, and they win: take \"sandbox\" out of it first".into());
    }
    lock::claude(&old, &[path.to_string()]).map(pretty).map_err(named)
}

fn pretty(value: serde_json::Value) -> String {
    serde_json::to_string_pretty(&value).unwrap_or_default() + "\n"
}

pub(crate) fn codex(root: &Path, path: &str, remove: bool, locks_claude: bool) -> Result<String, String> {
    let old = read(&root.join(lock::CODEX))?;
    let mut paths = lock::locked_in_codex(&old).map_err(|why| format!("{}: {why}", lock::CODEX))?;
    paths.retain(|p| p != path);
    if !remove {
        paths.push(path.to_string());
    }
    // Codex may not open Claude Code's lock either: not in its settings, and not with a personal file that wins over them.
    let others: Vec<&str> = [".claude"].into_iter().filter(|f| locks_claude || root.join(f).is_dir()).collect();
    lock::codex(&old, &paths, &others)
}

pub fn run(args: Vec<String>) -> i32 {
    match parse(args) {
        Ok(Some((path, only, remove))) => match change(&path, only, remove) {
            Ok(text) => {
                print!("{text}");
                0
            }
            Err(why) => {
                eprintln!("gal lock: {why}. Nothing was changed.");
                1
            }
        },
        Ok(None) => {
            println!("{USAGE}");
            0
        }
        Err(why) => {
            eprintln!("gal lock: {why}\n{USAGE}");
            2
        }
    }
}

type Asked = (String, Option<&'static str>, bool);

fn parse(args: Vec<String>) -> Result<Option<Asked>, String> {
    let (mut path, mut only, mut remove) = (None, None, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => return Ok(None),
            "--remove" => remove = true,
            "--for" => only = Some(lockable(args.next())?),
            other if other.starts_with('-') => return Err(format!("unknown option {other}")),
            _ if path.is_some() => return Err("one path at a time".into()),
            _ => path = Some(arg),
        }
    }
    Ok(Some((path.ok_or("which file or folder?")?, only, remove)))
}

/// One of the two agents whose settings this product writes.
pub fn lockable(given: Option<String>) -> Result<&'static str, String> {
    crate::portable::agent_id(&given.unwrap_or_default()).filter(|id| [CLAUDE, CODEX].contains(id)).ok_or("--for takes \"Claude Code\" or Codex: gal can't lock the others yet".into())
}

/// Which of the two are yours: set up in the folder or installed, and both when neither is.
pub fn mine(root: &Path) -> Vec<&'static str> {
    let files = walk(root, Limits::default()).map(|w| w.files).unwrap_or_default();
    let report = report::build(root, String::new(), &files, &[], std::env::var_os("PATH").as_deref());
    let here: Vec<&'static str> = [CLAUDE, CODEX].into_iter().filter(|id| report.agents.iter().any(|a| a.id == *id)).collect();
    if here.is_empty() { vec![CLAUDE, CODEX] } else { here }
}

/// The project's folder. A lock written in a subfolder is not found from the others.
pub fn root() -> Result<PathBuf, String> {
    let here = std::env::current_dir().and_then(|d| d.canonicalize()).map_err(|e| format!("can't read this folder: {}", e.kind()))?;
    // A home folder that is a repository of its own isn't the project's.
    let home = std::env::var_os("HOME").map(PathBuf::from);
    match here.ancestors().take_while(|f| Some(*f) != home.as_deref()).find(|f| f.join(".git").exists()) {
        Some(main) if main != here => Err(format!("run it in the project's main folder: cd {}", quoted(&main.display().to_string()))),
        _ => Ok(here),
    }
}

fn change(path: &str, only: Option<&'static str>, remove: bool) -> Result<String, String> {
    let root = root()?;
    let path = inside(&root, path)?;
    let agents = only.map_or_else(|| mine(&root), |one| vec![one]);
    if !remove {
        if let Some(why) = lock::refused(&root, &path) {
            return Err(why);
        }
        let lacking = lacking();
        if agents.contains(&CLAUDE) && !lacking.is_empty() {
            return Err(format!("Claude Code keeps commands out with {0}, which this computer doesn't have: install it, for example with sudo apt install {1}", lacking.join(" and "), lacking.join(" ")));
        }
    }
    // Both texts first: when one can't be made, neither file changes.
    let mut files = Vec::new();
    for agent in &agents {
        let (file, text) = if *agent == CLAUDE { (lock::CLAUDE, claude(&root, &path, remove)?) } else { (lock::CODEX, codex(&root, &path, remove, agents.contains(&CLAUDE))?) };
        files.push((file, text));
    }
    for (file, text) in &files {
        write(&root.join(file), text)?;
    }
    let shown = quoted(&path);
    let wrote = files.iter().map(|(f, _)| *f).collect::<Vec<_>>().join(" and ");
    if remove {
        return Ok(format!("{shown} is open again.\n  Changed: {wrote}\n"));
    }
    let aside = agents.contains(&CLAUDE) && report::rules_set_aside();
    let what = if aside { "No command or script" } else { "No tool, command or script" };
    let mut out = format!("{shown} is locked. {what} of your agents opens it.\n  Written: {wrote}\n");
    if aside {
        out += "\n  Still open: this computer's managed settings ignore a project's rules, so the file\n  tool of Claude Code opens it. Whoever manages the computer can add the lock there.\n";
    }
    if let Some(why) = lock::copy_in_git(&root, &path) {
        out += &format!("\n  Still open: {why}.\n");
    }
    if agents.contains(&CODEX) {
        out += "\n  Codex reads this once you trust the project. It asks when you start it here.\n";
    }
    let both = if files.len() == 2 { "both files" } else { "the file" };
    Ok(out + &format!("\nTry it:    gal try {shown}\nShare it:  commit {both}, and your team has the lock too\n"))
}
