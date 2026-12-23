//! The gate as a program, to try it before the `gal` command has it.
//!
//!   cargo run --example gate -- settings RULES WORKSPACE   # writes WORKSPACE/.claude/settings.json
//!   cargo run --example gate -- hook RULES WORKSPACE SECONDS < event.json   # what Claude Code then runs
//!   cargo run --example gate -- codex RULES WORKSPACE      # prints a permission profile for Codex: rules about access only

use std::io::Read;
use std::path::Path;
use std::process::ExitCode;

use gal_enforcement::{access, claude, gate, rules::Document};

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.iter().map(String::as_str).collect::<Vec<_>>()[..] {
        ["hook", rules, workspace, seconds] => {
            let mut event = Vec::new();
            // An event that can't be read is not JSON, so the gate refuses it.
            let _ = std::io::stdin().read_to_end(&mut event);
            let started = std::env::var_os("CLAUDE_PROJECT_DIR");
            let started = started.as_deref().map(Path::new);
            let answer = gate::answer(Path::new(rules), Path::new(workspace), started, seconds.parse().unwrap_or(0), &event);
            print!("{}", answer.stdout);
            eprint!("{}", answer.stderr);
            ExitCode::from(answer.code as u8)
        }
        ["settings", rules, workspace] => say(write(Path::new(rules), Path::new(workspace)).map(|path| path + "\n")),
        ["codex", rules, workspace] => {
            say(Document::load(Path::new(rules)).and_then(|doc| access::codex(&doc, Path::new(workspace))))
        }
        _ => {
            eprintln!("usage: gate settings RULES WORKSPACE | gate codex RULES WORKSPACE | gate hook RULES WORKSPACE SECONDS");
            ExitCode::from(2)
        }
    }
}

fn say(done: Result<String, String>) -> ExitCode {
    match done {
        Ok(text) => {
            print!("{text}");
            ExitCode::SUCCESS
        }
        Err(why) => {
            eprintln!("{why}");
            ExitCode::FAILURE
        }
    }
}

fn write(rules: &Path, workspace: &Path) -> Result<String, String> {
    let doc = Document::load(rules)?;
    let workspace = workspace.canonicalize().map_err(|e| e.to_string())?;
    let quote = |p: &Path| format!("'{}'", p.display().to_string().replace('\'', r"'\''"));
    let program = std::env::current_exe().map_err(|e| e.to_string())?;
    let gate = format!("{} hook {} {}", quote(&program), quote(&doc.path), quote(&workspace));
    claude::install(&doc, &workspace, &gate).map(|path| path.display().to_string())
}
