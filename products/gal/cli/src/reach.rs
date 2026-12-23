//! Question 006's table, pinned by hash: whether a rule about a file or a host also holds in the shell.
//!
//! `research/agent-configuration/006-what-must-a-standard-guarantee/data/reach-20261214.json` is read at build time. The study's own script writes it from
//! the coded data; it is never edited by hand. It holds what each agent's documentation says on one day. The scanner opens no file and runs nothing.
//!
//! "Some commands" never means all: in question 007's runs, Claude Code's own deny rule stopped `cat` and let a Python one-liner read the file.

use crate::compose::Combinations;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/006-what-must-a-standard-guarantee/data/reach-20261214.json");

/// sha256 of `data/reach-20261214.json`.
pub const REACH_SHA256: &str = "48332a95eeddb95050c48bc29d3910032954f6184fbb31f980ca520a319f5992";

#[derive(Deserialize)]
struct Table {
    documentation_read: String,
    agents: Vec<Agent>,
}

#[derive(Deserialize)]
struct Agent {
    id: String,
    reach: BTreeMap<String, Said>,
}

/// What an agent's documentation says in one dimension: `some`, `available`, `default`, `names` or `not-documented`.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
pub struct Said {
    pub code: String,
    pub detail: Option<String>,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 006 table is valid JSON"))
}

/// An agent whose rule files are in the folder, and how far a rule reaches there.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Reach {
    pub agent: String,
    pub name: String,
    pub reach: BTreeMap<String, Said>,
}

/// The question 006 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Reaches {
    pub source: String,
    pub agents: Vec<Reach>,
}

/// Build the view for the agents question 003's view reports: those whose settings, permission or hook file is here.
pub fn reach_view(combinations: &Combinations) -> Reaches {
    let agents = combinations.agents.iter().map(|c| {
        let agent = table().agents.iter().find(|a| a.id == c.agent).expect("questions 003 and 006 have the same agents");
        Reach { agent: c.agent.clone(), name: c.name.clone(), reach: agent.reach.clone() }
    });
    Reaches { source: format!("question 006 table of {} (gal-run/gal)", table().documentation_read), agents: agents.collect() }
}

pub(crate) fn rules(code: &str) -> &'static str {
    match code {
        "some" => "some commands only",
        _ => "not found in the documentation read",
    }
}

fn sandbox(code: &str) -> &'static str {
    match code {
        "default" => "on unless turned off",
        "available" => "available; not documented as on by default",
        _ => "not found in the documentation read",
    }
}

/// The lines of the report, or none when no agent's rule file is here.
pub fn render(view: &Reaches) -> Vec<String> {
    if view.agents.is_empty() {
        return Vec::new();
    }
    let mut out = vec!["Does a rule about a file also hold in the shell? (question 006: what the documentation says; nothing was run)".to_string()];
    for agent in &view.agents {
        out.push(format!("  {}", agent.name));
        let lines = [("rules-reach-shell", "the rule reaches shell commands", rules as fn(&str) -> &'static str), ("sandbox-files", "a sandbox limits the files they open", sandbox), ("sandbox-network", "a sandbox limits the network", sandbox)];
        for (dimension, question, says) in lines {
            let said = &agent.reach[dimension];
            out.push(format!("    {question}: {}{}", says(&said.code), said.detail.as_ref().map(|d| format!(" ({d})")).unwrap_or_default()));
        }
        if let Some(left_out) = &agent.reach["outside-named"].detail {
            out.push(format!("    its documentation names what is left out: {left_out}"));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::compose::combinations_view;
    use crate::parts::parts_view;
    use crate::walk::Walked;
    use sha2::{Digest, Sha256};

    fn view(paths: &[&str]) -> Reaches {
        reach_view(&combinations_view(&parts_view(&paths.iter().map(|p| Walked { path: p.to_string(), bytes: 1 }).collect::<Vec<_>>())))
    }

    #[test]
    fn the_embedded_table_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, REACH_SHA256);
    }

    #[test]
    fn it_holds_what_the_study_counted() {
        let count = |dimension: &str, code: &str| table().agents.iter().filter(|a| a.reach[dimension].code == code).count();
        assert_eq!((table().agents.len(), count("rules-reach-shell", "some")), (27, 7));
        assert_eq!((count("sandbox-files", "default"), count("sandbox-files", "available")), (4, 17));
        assert_eq!((count("sandbox-network", "default"), count("sandbox-network", "available")), (3, 13));
    }

    #[test]
    fn some_commands_never_reads_as_all_and_available_never_as_on() {
        let text = render(&view(&[".claude/settings.json"])).join("\n");
        assert!(text.contains("the rule reaches shell commands: some commands only (Read and Edit deny rules apply to Bash file commands it recognizes; not to a script that opens the file)"), "{text}");
        assert!(text.contains("a sandbox limits the files they open: available; not documented as on by default"), "{text}");
        assert!(text.contains("names what is left out: a WebFetch deny rule does not stop curl"), "{text}");
        assert!(render(&view(&[".codex/config.toml"])).join("\n").contains("a sandbox limits the files they open: on unless turned off"));
    }

    #[test]
    fn only_agents_with_a_rule_file_here_are_reported() {
        assert!(view(&["AGENTS.md", "CLAUDE.md"]).agents.is_empty() && render(&view(&["AGENTS.md"])).is_empty());
        assert_eq!(view(&[".gemini/settings.json"]).agents.iter().map(|a| a.agent.as_str()).collect::<Vec<_>>(), ["gemini-cli"]);
    }
}
