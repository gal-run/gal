//! What `gal scan` prints without `--all`: one short answer to each question, from the same views as the full report.

use crate::compose::{self, Combinations};
use crate::loading::{Loading, Read};
use crate::parts::Parts;
use crate::portable::{self, Portability};
use crate::reach::{self, Reaches};
use crate::registry::Configuration;
use std::collections::BTreeSet;

/// What an item is called here. The full report has the study's longer words.
fn label(item: &str) -> &'static str {
    match item {
        "claude-md" => "CLAUDE.md",
        "other-instruction-files" => "another agent's rules",
        "foreign-skill-paths" => "skills",
        "mcp-config" => "tool servers",
        "hook-format" => "hooks for Claude Code",
        "command-agent-files" => "commands or subagents",
        "plugin-format" => "plugins",
        _ => portable::about(item),
    }
}

/// The lines of the short report, or none when the scan found nothing. Paths come from the scanned folder, so they are printed escaped.
pub fn render(files: &Configuration, parts: &Parts, loading: &Loading, combinations: &Combinations, reach: &Reaches, portability: &Portability, only: Option<&str>) -> Vec<String> {
    let half = |half: &str| files.files.iter().filter(|f| f.half == half).count();
    // a file can be known to one study and not to the other
    let sorted = files.files.iter().map(|f| &f.path);
    let all: BTreeSet<&String> = sorted.chain(files.not_coded.iter().map(|f| &f.path)).chain(parts.files.iter().map(|f| &f.path)).collect();
    if all.is_empty() {
        return Vec::new();
    }
    let mut out = vec![format!("Files: {}. Guidance: {}, controls: {}, not sorted by the study: {}", all.len(), half("guidance"), half("controls"), all.len() - files.files.len())];
    let mut section = |title: String, rows: Vec<(String, String)>| {
        if !rows.is_empty() {
            let width = rows.iter().map(|(name, _)| name.chars().count()).max().unwrap_or_default();
            out.push(format!("\n{title}"));
            out.extend(rows.iter().map(|(name, says)| format!("  {name:width$}  {says}")));
        }
    };
    if let Some(root) = loading.folders.iter().find(|f| f.folder.is_empty()) {
        // a client that reads them only under a setting is named, and not counted
        let counted = |client: &&String| loading.clients[*client].is_none();
        let paths: BTreeSet<&str> = root.readings.iter().flat_map(|r| &r.files).map(|f| f.path.as_str()).collect();
        let mut rows: Vec<(String, String)> = paths.iter().map(|path| {
            let read = |how: fn(&Read) -> bool| root.readings.iter().filter(|r| r.files.iter().any(|f| f.path == *path && how(f))).flat_map(|r| &r.clients).filter(counted).count();
            let (reached, cut) = (read(|f| f.bytes_read > 0 || f.bytes == 0), read(|f| f.bytes_read > 0 && f.bytes_read < f.bytes));
            let says = match (only, reached, cut) {
                (None, _, 0) => format!("{reached} of {}", loading.clients.len()),
                (None, ..) => format!("{reached} of {} ({cut} only the first part)", loading.clients.len()),
                (_, 0, _) => "no".into(),
                (_, _, 0) => "yes".into(),
                _ => "only the first part".into(),
            };
            (path.escape_debug().to_string(), says)
        }).collect();
        rows.extend(loading.clients.iter().filter_map(|(client, only_if)| only_if.as_ref().map(|only_if| (client.clone(), format!("only if {only_if}")))));
        section(if only.is_some() { "Which files reach it when it starts here? (the study ran it)" } else { "Which files reach an agent started here? (six agents that the study ran; Claude Code wasn't one)" }.into(), rows);
    }
    let asked = |agent: &str| only.is_none_or(|only| only == agent);
    let rows = portability.items.iter().map(|item| (label(&item.item).to_string(), portable::short(item, only)));
    let who = portability.items.first().map(|item| item.agents[0].name.as_str());
    section(match (only, who) {
        (Some(_), Some(name)) => format!("What does {name} do with them? (its documentation)"),
        _ => "How many other agents use them as they are? (their documentation)".into(),
    }, rows.collect());
    section("Does a deny hold when someone adds an allow? (as each one documents it)".into(), combinations.agents.iter().filter(|a| asked(&a.agent)).map(|a| {
        let stated = a.rules[0].stated.as_ref().map(|s| format!(" (stated {s})")).unwrap_or_default();
        (a.name.clone(), format!("{}{stated}", compose::answer(&a.rules[0].code)))
    }).collect());
    section("Does a rule about a file hold when a shell command opens it? (as each one documents it)".into(), reach.agents.iter().filter(|a| asked(&a.agent)).map(|a| {
        (a.name.clone(), reach::rules(&a.reach["rules-reach-shell"].code).to_string())
    }).collect());
    out.push("\nEvery file, its limits and its standards: gal scan --all".into());
    out
}
