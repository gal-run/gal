//! `gal scan`: does what you wrote for your agents arrive? One screen, from [`crate::report`].
//!
//! `--studies` prints what every study says about each file, as `--all` did before question 015: the half (001), the effect and the trigger (002), what
//! happens to a deny when someone else adds a rule (003), what other agents do with the file (004), which standard defines it (005), whether a rule about
//! a file holds in the shell (006), and which files reach six clients (008 to 012). That part reads names and sizes only.
//!
//! Read-only: nothing is written, started or sent.

use crate::apply;
use crate::compose::{self, combinations_view, Combinations};
use crate::gone;
use crate::loading::{self, loading_view, Loading};
use crate::parts::{self, parts_view, Parts};
use crate::portable::{self, portability_view, Portability};
use crate::reach::{self, reach_view, Reaches};
use crate::registry::{self, configuration_view, Configuration};
use crate::report;
use crate::standards::{self, standards_view, Standards};
use crate::table;
use crate::trial;
use crate::walk::{walk, Limits, MAX_FILES};
use crate::worth;
use serde::Serialize;
use std::path::{Path, PathBuf};

/// What `--json` prints. Field order is the order in the output.
#[derive(Serialize)]
struct JsonReport<'a> {
    schema: u32,
    configuration: &'a Configuration,
    #[serde(skip_serializing_if = "Option::is_none")]
    parts: Option<&'a Parts>,
    #[serde(skip_serializing_if = "Option::is_none")]
    combinations: Option<&'a Combinations>,
    #[serde(skip_serializing_if = "Option::is_none")]
    portability: Option<&'a Portability>,
    #[serde(skip_serializing_if = "Option::is_none")]
    standards: Option<&'a Standards>,
    #[serde(skip_serializing_if = "Option::is_none")]
    reach: Option<&'a Reaches>,
    #[serde(skip_serializing_if = "Option::is_none")]
    loading: Option<&'a Loading>,
    truncated: bool,
}

const USAGE: &str = "usage: gal scan [FOLDER] [--for AGENT] [--all] [--check] [--json] [--gal] [--needs]

Shows what you wrote for your coding agents in FOLDER (default: here), whether it arrives at
each of them, and how to fix what doesn't.

  --for AGENT   add an agent, by name: --for \"Gemini CLI\". Can be given more than once
  --all         every file and everything to fix, however long
  --check       end with exit code 1 when there is something to fix, for a pipeline
  --json        print the report as JSON
  --gal         print everything that decides what Claude Code does here as one .gal text
  --needs       print the names of the files that the scan opens, as JSON
  --studies     print what each of our studies says about these files. Very long";

/// The project's name: the folder's.
pub fn project(folder: &Path) -> String {
    let name = folder.canonicalize().ok().and_then(|p| p.file_name().map(|n| n.to_string_lossy().into_owned()));
    name.unwrap_or_else(|| "project".into())
}

/// Runs the scan on the arguments that follow the command's name and returns the exit code.
pub fn run(args: Vec<String>) -> i32 {
    let mut folder: Option<String> = None;
    let mut json = false;
    let mut all = false;
    let mut studies = false;
    let mut halves_only = false;
    let mut check = false;
    let mut gal = false;
    let mut needs = false;
    let mut asked: Vec<&'static str> = Vec::new();
    let mut args = args.iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--for" => {
                let Some(id) = args.next().and_then(|given| portable::agent_id(given)) else {
                    eprintln!("gal scan: --for needs one of: {}", portable::agent_ids().join(", "));
                    return 2;
                };
                asked.push(id);
            }
            "--json" => json = true,
            "--check" => check = true,
            "--gal" => gal = true,
            "--needs" => needs = true,
            "--all" => all = true,
            "--studies" => studies = true,
            "--halves-only" => halves_only = true,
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
    if gal {
        print!("{}", crate::everything::text(&folder, all));
        return 0;
    }
    let found = match walk(&folder, Limits::default()) {
        Ok(found) => found,
        Err(e) => {
            eprintln!("gal scan: cannot read {}: {e}", folder.display().to_string().escape_debug());
            return 1;
        }
    };
    if needs {
        println!("{}", serde_json::json!(report::needs(&folder, &found.files)));
        return 0;
    }
    if !studies && !halves_only {
        let mut report = report::build(&folder, project(&folder), &found.files, &asked, std::env::var_os("PATH").as_deref());
        report.gone = gone::gone(&folder, &apply::without_ours(&folder, &found.files));
        // Only this computer hears where a key lies and what is set here: gal send builds its report without them.
        report.fixes.splice(0..0, report::risks(&folder, &found.files));
        if json {
            println!("{}", serde_json::to_string_pretty(&report).unwrap_or_default());
        } else {
            print!("{}", table::render(&report, all, table::colour()));
            for line in [trial::known(&folder), worth::outdated(&folder)].into_iter().flatten() {
                println!("{line}");
            }
            if found.stopped {
                println!("The folder holds more than {MAX_FILES} files. The scan stopped there.");
            }
        }
        return i32::from(check && !report.fixes.is_empty());
    }
    let only = asked.first().copied();
    let view = configuration_view(&found.files);
    let parts = (!halves_only).then(|| parts_view(&found.files));
    let combinations = parts.as_ref().map(combinations_view);
    let portability = parts.as_ref().map(|parts| portability_view(&found.files, parts, only));
    let reach = combinations.as_ref().map(reach_view);
    let standards = parts.as_ref().map(standards_view);
    let loading = parts.as_ref().map(|_| loading_view(&found.files, only, None));
    if json {
        let report = JsonReport { schema: 1, configuration: &view, parts: parts.as_ref(), combinations: combinations.as_ref(), portability: portability.as_ref(), standards: standards.as_ref(), reach: reach.as_ref(), loading: loading.as_ref(), truncated: found.stopped };
        println!("{}", serde_json::to_string_pretty(&report).unwrap_or_default());
        return 0;
    }
    let title = if halves_only { " \u{2014} question 001's view" } else { " \u{2014} the view of questions 001 to 006 and 008 to 012" };
    println!("GAL agent configuration{title} of {}", folder.display().to_string().escape_debug());
    let sections = [
        registry::render(&view),
        parts.as_ref().map(parts::render).unwrap_or_default(),
        loading.as_ref().map(loading::render).unwrap_or_default(),
        combinations.as_ref().map(compose::render).unwrap_or_default(),
        reach.as_ref().map(reach::render).unwrap_or_default(),
        portability.as_ref().map(|p| portable::render(p, only)).unwrap_or_default(),
        standards.as_ref().map(standards::render).unwrap_or_default(),
    ];
    if sections.iter().all(Vec::is_empty) {
        println!("\nNo agent configuration file found.");
    }
    for section in sections.iter().filter(|s| !s.is_empty()) {
        println!("\n{}", section.join("\n"));
    }
    if found.stopped {
        println!("\nThe folder holds more than {MAX_FILES} files; the scan stopped there, so the list above may be incomplete.");
    }
    0
}
