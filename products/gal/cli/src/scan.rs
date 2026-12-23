//! `gal scan [FOLDER] [--json]`: the agent configuration files a folder holds, each with the half question 001 gives it and the effect and trigger
//! question 002 gives its kind, what question 003 says happens to a deny when someone else adds a rule, what question 004 says
//! other agents do with it, what question 005 says defines it, and what question 006 says of a rule about a file once a shell command opens
//! that file, and which instruction files question 008 saw reach six clients.
//! Read-only: it reads names and sizes and opens no file. No network, nothing written.

use crate::brief;
use crate::compose::{self, combinations_view, Combinations};
use crate::loading::{self, loading_view, Loading};
use crate::parts::{self, parts_view, Parts};
use crate::portable::{self, portability_view, Portability};
use crate::reach::{self, reach_view, Reaches};
use crate::registry::{self, configuration_view, Configuration};
use crate::standards::{self, standards_view, Standards};
use crate::walk::{walk, Limits, MAX_FILES};
use serde::Serialize;
use std::path::PathBuf;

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

pub const USAGE: &str = "usage: gal scan [FOLDER] [--for AGENT] [--all] [--json]

Says in a few lines what the agent configuration in FOLDER does. With --all, it answers in full:

It lists the agent configuration files in FOLDER (default: the current folder) and, for each, the half question 001 gives it:
guidance (the model reads it and can ignore it) or controls (the harness enforces it). The half comes only from the study's
public registry; a file the registry does not name is listed as not coded in 001.

Then, for each file question 002's table names, what it does (its effect) and when it reaches the agent (its trigger).
A path can fit several kinds; this opens no file, so it lists them all. Effects and triggers are the study's proposal.

Then, for each agent whose settings, permission or hook file is here, whether its documentation says a deny holds when
someone else adds a rule (question 003). Nothing was run: this is what the documentation says, not what the agent does.

Then, for each file another agent might read, how many of 27 agents read it, convert it or do not mention it
(question 004). With --for, what that one agent does with each, and under which limit.

Then, for each agent whose rules are here, whether a rule about a file also holds when a shell command opens the file
(question 006), and for each kind of file, which published standard defines it (question 005).

For AGENTS.md, AGENTS.override.md and CLAUDE.md, it also says which of them reach six clients from each folder (question
008), which clients see the same (009), which file one of them followed when two disagreed (010), where a client's limit
cuts a chain of files (011) and which file is hidden behind another (012). Those clients were started and observed; Claude Code was not one of them.

  --for AGENT    one agent, by id or name: openai-codex, \"Gemini CLI\"
  --all          the full report: every file, every limit and the standards
  --json         print the result as JSON (schema 1)
  --halves-only  question 001's two halves and nothing else
  -h, --help     show this text";

/// Runs the scan on the arguments that follow the command's name and returns the exit code.
pub fn run(args: Vec<String>) -> i32 {
    let mut folder: Option<String> = None;
    let mut json = false;
    let mut all = false;
    let mut halves_only = false;
    let mut only: Option<&'static str> = None;
    let mut args = args.iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--for" => {
                only = args.next().and_then(|given| portable::agent_id(given));
                if only.is_none() {
                    eprintln!("gal scan: --for needs one of: {}", portable::agent_ids().join(", "));
                    return 2;
                }
            }
            "--json" => json = true,
            "--all" => all = true,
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
    let found = match walk(&folder, Limits::default()) {
        Ok(found) => found,
        Err(e) => {
            eprintln!("gal scan: cannot read {}: {e}", folder.display().to_string().escape_debug());
            return 1;
        }
    };
    let view = configuration_view(&found.files);
    let parts = (!halves_only).then(|| parts_view(&found.files));
    let combinations = parts.as_ref().map(combinations_view);
    let portability = parts.as_ref().map(|parts| portability_view(&found.files, parts, only));
    let reach = combinations.as_ref().map(reach_view);
    let standards = parts.as_ref().map(standards_view);
    let loading = parts.as_ref().map(|_| loading_view(&found.files, only));
    if json {
        let report = JsonReport { schema: 1, configuration: &view, parts: parts.as_ref(), combinations: combinations.as_ref(), portability: portability.as_ref(), standards: standards.as_ref(), reach: reach.as_ref(), loading: loading.as_ref(), truncated: found.stopped };
        println!("{}", serde_json::to_string_pretty(&report).unwrap_or_default());
        return 0;
    }
    let title = if halves_only { " \u{2014} question 001's view" } else if all { " \u{2014} the view of questions 001 to 006 and 008 to 012" } else { "" };
    println!("GAL agent configuration{title} of {}", folder.display().to_string().escape_debug());
    let short = match (&parts, &loading, &combinations, &reach, &portability) {
        (Some(parts), Some(loading), Some(combinations), Some(reach), Some(portability)) if !all => Some(brief::render(&view, parts, loading, combinations, reach, portability, only)),
        _ => None,
    };
    let sections = short.map(|short| vec![short]).unwrap_or_else(|| vec![
        registry::render(&view),
        parts.as_ref().map(parts::render).unwrap_or_default(),
        loading.as_ref().map(loading::render).unwrap_or_default(),
        combinations.as_ref().map(compose::render).unwrap_or_default(),
        reach.as_ref().map(reach::render).unwrap_or_default(),
        portability.as_ref().map(|p| portable::render(p, only)).unwrap_or_default(),
        standards.as_ref().map(standards::render).unwrap_or_default(),
    ]);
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
