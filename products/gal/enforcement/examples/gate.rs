//! The gate as a program, to try it before the `gal` command has it.
//!
//!   cargo run --example gate -- settings RULES WORKSPACE   # writes WORKSPACE/.claude/settings.json
//!   cargo run --example gate -- hook RULES WORKSPACE < event.json   # what Claude Code then runs

use std::io::Read;
use std::path::Path;
use std::process::ExitCode;

use gal_enforcement::{claude, gate, rules::Document};

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.iter().map(String::as_str).collect::<Vec<_>>()[..] {
        ["hook", rules, workspace] => {
            let mut event = Vec::new();
            // An event that can't be read is not JSON, so the gate refuses it.
            let _ = std::io::stdin().read_to_end(&mut event);
            let answer = gate::answer(Path::new(rules), Path::new(workspace), &event);
            print!("{}", answer.stdout);
            eprint!("{}", answer.stderr);
            ExitCode::from(answer.code as u8)
        }
        ["settings", rules, workspace] => match write(Path::new(rules), Path::new(workspace)) {
            Ok(path) => {
                println!("{path}");
                ExitCode::SUCCESS
            }
            Err(why) => {
                eprintln!("{why}");
                ExitCode::FAILURE
            }
        },
        _ => {
            eprintln!("usage: gate settings RULES WORKSPACE | gate hook RULES WORKSPACE");
            ExitCode::from(2)
        }
    }
}

fn write(rules: &Path, workspace: &Path) -> Result<String, String> {
    let doc = Document::load(rules)?;
    let workspace = workspace.canonicalize().map_err(|e| e.to_string())?;
    let path = workspace.join(".claude/settings.json");
    let existing = match std::fs::read(&path) {
        Ok(bytes) => serde_json::from_slice(&bytes).map_err(|e| format!("{}: {e}", path.display()))?,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => serde_json::json!({}),
        Err(e) => return Err(format!("{}: {e}", path.display())),
    };
    let quote = |p: &Path| format!("'{}'", p.display().to_string().replace('\'', r"'\''"));
    let gate = std::env::current_exe().map_err(|e| e.to_string())?;
    let hook = format!("{} hook {} {}", quote(&gate), quote(&doc.path), quote(&workspace));
    let inside = doc.path.strip_prefix(&workspace).ok().and_then(Path::to_str);
    let settings = claude::settings(&doc, &existing, &hook, inside)?;
    std::fs::create_dir_all(workspace.join(".claude")).map_err(|e| e.to_string())?;
    std::fs::write(&path, format!("{settings:#}\n")).map_err(|e| format!("{}: {e}", path.display()))?;
    Ok(path.display().to_string())
}
