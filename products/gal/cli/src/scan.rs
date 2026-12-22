//! `gal scan [FOLDER] [--json]`: the agent configuration files a folder holds, each with the half question 001 gives it.
//! Read-only: it reads names and sizes and opens no file. No network, nothing written.

use crate::registry::{configuration_view, render, Configuration};
use crate::walk::{walk, Limits, MAX_FILES};
use serde::Serialize;
use std::path::PathBuf;

/// What `--json` prints. Field order is the order in the output.
#[derive(Serialize)]
struct JsonReport<'a> {
    schema: u32,
    configuration: &'a Configuration,
    truncated: bool,
}

pub const USAGE: &str = "usage: gal scan [FOLDER] [--json]

Lists the agent configuration files in FOLDER (default: the current folder) and, for each, the half question 001 gives it:
guidance (the model reads it and can ignore it) or controls (the harness enforces it). The half comes only from the study's
public registry; a file the registry does not name is listed as not coded in 001.

  --json         print the result as JSON (schema 1)
  --halves-only  the two halves and nothing else, which is all this prints anyway
  -h, --help     show this text";

/// Runs the scan on the arguments that follow the command's name and returns the exit code.
pub fn run(args: Vec<String>) -> i32 {
    let mut folder: Option<String> = None;
    let mut json = false;
    for arg in &args {
        match arg.as_str() {
            "--json" => json = true,
            "--halves-only" => {} // the only view there is; accepted so the command in question 001's demo video runs as shown
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            other if other.starts_with('-') => {
                eprintln!("gal scan: unknown option {other}\n{USAGE}");
                return 2;
            }
            other => {
                if folder.replace(other.to_string()).is_some() {
                    eprintln!("gal scan: one folder at most\n{USAGE}");
                    return 2;
                }
            }
        }
    }
    let folder = PathBuf::from(folder.unwrap_or_else(|| ".".to_string()));
    let found = match walk(&folder, Limits::default()) {
        Ok(found) => found,
        Err(e) => {
            eprintln!("gal scan: cannot read {}: {e}", folder.display().to_string().escape_debug());
            return 1;
        }
    };
    let view = configuration_view(&found.files);
    if json {
        let report = JsonReport { schema: 1, configuration: &view, truncated: found.stopped };
        println!("{}", serde_json::to_string_pretty(&report).unwrap_or_default());
        return 0;
    }
    println!("GAL agent configuration \u{2014} question 001's view of {}", folder.display().to_string().escape_debug());
    let lines = render(&view);
    if lines.is_empty() {
        println!("\nNo agent configuration file found.");
    } else {
        println!();
        for line in lines {
            println!("{line}");
        }
    }
    if found.stopped {
        println!("\nThe folder holds more than {MAX_FILES} files; the scan stopped there, so the list above may be incomplete.");
    }
    0
}
