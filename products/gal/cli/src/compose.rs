//! Question 003's table of how an agent combines rules, pinned by hash: whether a deny survives what other people add.
//!
//! `research/agent-configuration/003-how-do-the-parts-compose/data/compose-20261214.json` is read at build time. The study's own script writes it from the
//! coded data; it is never edited by hand. It holds what each agent's documentation says on one day. Nothing was run, so nothing here says what an agent does.
//!
//! An agent is reported when the folder holds a settings, permission or hook file that its documentation names. The scanner opens no file, so it does not
//! say whether the folder has a rule to undo.

use crate::parts::Parts;
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/003-how-do-the-parts-compose/data/compose-20261214.json");

/// sha256 of `data/compose-20261214.json`.
pub const COMPOSE_SHA256: &str = "ef93fdff2422aaca5413c481da402e2c22b8a10b06adf2f2e40c4f05e5c220ac";

/// The kinds of file that hold rules an agent enforces.
const RULE_FILES: [&str; 3] = ["settings-file", "permission", "hook"];

/// The three dimensions in which a deny can be lost, and the question each one asks.
const QUESTIONS: [(&str, &str); 3] = [
    ("permission-conflict", "an allow and a deny rule both match"),
    ("list-merge", "a list is set at several scopes"),
    ("hook-combination", "several hooks match one event"),
];

#[derive(Deserialize)]
struct Table {
    documentation_read: String,
    dimensions: Vec<Dimension>,
    agents: Vec<Agent>,
}

#[derive(Deserialize)]
struct Dimension {
    id: String,
    codes: Vec<Code>,
}

#[derive(Deserialize)]
struct Code {
    code: String,
    law: Option<String>,
    holds: Option<String>,
}

#[derive(Deserialize)]
struct Agent {
    id: String,
    name: String,
    rules: std::collections::BTreeMap<String, Stated>,
    without: Vec<String>,
}

#[derive(Deserialize)]
struct Stated {
    code: String,
    detail: Option<String>,
    stated: Option<String>,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 003 table is valid JSON"))
}

/// What one agent documents for one question. `code` is the study's, `not-documented`, or `none` when the agent has no such mechanism.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Rule {
    pub dimension: String,
    pub code: String,
    /// `join`, `rank`, `order` or `chain`; `None` when the study names no law.
    pub law: Option<String>,
    /// `yes` or `no`: whether a control holds when someone else adds an item. `None` when the study does not say.
    pub holds: Option<String>,
    pub detail: Option<String>,
    /// Set when the documentation states the rule for one part only, such as "for MCP servers only".
    pub stated: Option<String>,
}

/// An agent whose rule files are in the folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Combination {
    pub agent: String,
    pub name: String,
    pub files: Vec<String>,
    pub rules: Vec<Rule>,
}

/// The question 003 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Combinations {
    pub source: String,
    pub agents: Vec<Combination>,
}

fn rule(agent: &Agent, dimension: &str) -> Rule {
    let Some(stated) = agent.rules.get(dimension) else {
        let code = if agent.without.iter().any(|d| d == dimension) { "none" } else { "not-documented" };
        return Rule { dimension: dimension.into(), code: code.into(), law: None, holds: None, detail: None, stated: None };
    };
    let known = table().dimensions.iter().filter(|d| d.id == dimension).flat_map(|d| &d.codes).find(|c| c.code == stated.code);
    let known = known.expect("every code an agent has is one the table describes");
    Rule { dimension: dimension.into(), code: stated.code.clone(), law: known.law.clone(), holds: known.holds.clone(), detail: stated.detail.clone(), stated: stated.stated.clone() }
}

/// Build the view from question 002's: the agents whose documentation names a rule file found here, in the study's order.
pub fn combinations_view(parts: &Parts) -> Combinations {
    let agents = table().agents.iter().filter_map(|agent| {
        let holds_rules = |file: &&crate::parts::PartFile| file.parts.iter().any(|p| RULE_FILES.contains(&p.kind.as_str()) && p.agents.contains(&agent.id));
        let files: Vec<String> = parts.files.iter().filter(holds_rules).map(|f| f.path.clone()).collect();
        (!files.is_empty()).then(|| Combination { agent: agent.id.clone(), name: agent.name.clone(), files, rules: QUESTIONS.iter().map(|(d, _)| rule(agent, d)).collect() })
    });
    Combinations { source: format!("question 003 table of {} (gal-run/gal)", table().documentation_read), agents: agents.collect() }
}

/// Whether an agent's documentation says a hook's block holds whatever other hooks return.
pub(crate) fn a_block_holds(agent: &str) -> bool {
    table().agents.iter().any(|a| a.id == agent && rule(a, "hook-combination").holds.as_deref() == Some("yes"))
}

pub(crate) fn answer(code: &str) -> &'static str {
    match code {
        "deny-wins" => "the strictest wins, so a deny holds",
        "ordered-match" => "their order decides, so an added rule can undo a deny",
        "merged" => "the lists are combined, so a deny in one stays",
        "replaced" => "the higher scope's list replaces the others, so a deny can be dropped",
        "all-run-any-blocks" => "all run and any block wins, so a block holds",
        "all-run" => "all run; how their results combine is not stated",
        "chain" => "they run in order, and a block stops the rest",
        "none" => "this agent has none",
        _ => "not found in the documentation read",
    }
}

/// The lines of the report, or none when no agent's rule file is here. Paths come from the scanned folder, so they are printed escaped.
pub fn render(view: &Combinations) -> Vec<String> {
    if view.agents.is_empty() {
        return Vec::new();
    }
    let mut out = vec!["Does a deny hold when someone else adds a rule? (question 003: what the documentation says; nothing was run)".to_string()];
    for agent in &view.agents {
        let files: Vec<String> = agent.files.iter().map(|f| f.escape_debug().to_string()).collect();
        out.push(format!("  {}: {}", agent.name, files.join(", ")));
        for (rule, (_, question)) in agent.rules.iter().zip(QUESTIONS) {
            // a rule stated for one part only must not read as the agent's rule for everything
            let narrow = rule.stated.as_ref().map(|s| format!("stated {s}")).or_else(|| rule.detail.clone());
            out.push(format!("    {question}: {}{}", answer(&rule.code), narrow.map(|n| format!(" ({n})")).unwrap_or_default()));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::parts::parts_view;
    use crate::walk::Walked;
    use sha2::{Digest, Sha256};

    fn view(paths: &[&str]) -> Combinations {
        combinations_view(&parts_view(&paths.iter().map(|p| Walked { path: p.to_string(), bytes: 1 }).collect::<Vec<_>>()))
    }

    #[test]
    fn the_embedded_table_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, COMPOSE_SHA256);
    }

    #[test]
    fn it_holds_what_the_study_counted() {
        let count = |dimension: &str, holds: &str| table().agents.iter().filter(|a| rule(a, dimension).holds.as_deref() == Some(holds)).count();
        assert_eq!(table().agents.len(), 27);
        assert_eq!((count("permission-conflict", "yes"), count("permission-conflict", "no")), (12, 5));
        assert_eq!((count("list-merge", "yes"), count("list-merge", "no")), (11, 4));
        assert_eq!((count("hook-combination", "yes"), count("hook-combination", "no")), (5, 0));
    }

    #[test]
    fn every_code_has_its_own_answer() {
        for (dimension, _) in QUESTIONS {
            for code in table().dimensions.iter().filter(|d| d.id == dimension).flat_map(|d| &d.codes) {
                let said = answer(&code.code);
                assert_ne!(said, answer("not-documented"), "{}", code.code);
                assert_eq!(said.contains("holds") || said.contains("stays"), code.holds.as_deref() == Some("yes"), "{}", code.code);
                assert_eq!(said.contains("undo") || said.contains("dropped"), code.holds.as_deref() == Some("no"), "{}", code.code);
            }
        }
    }

    #[test]
    fn only_agents_with_a_rule_file_here_are_reported() {
        assert!(view(&["AGENTS.md", "CLAUDE.md", ".mcp.json", ".claude/skills/a/SKILL.md"]).agents.is_empty());
        let found = view(&[".claude/settings.json", ".claude/settings.local.json", ".gemini/settings.json", "AGENTS.md"]);
        assert_eq!(found.agents.iter().map(|a| a.agent.as_str()).collect::<Vec<_>>(), ["claude-code", "gemini-cli"]);
        assert_eq!(found.agents[0].files, [".claude/settings.json", ".claude/settings.local.json"]);
    }

    #[test]
    fn a_silent_agent_and_one_without_the_mechanism_are_told_apart() {
        let found = view(&[".pi/settings.json", ".codex/config.toml"]);
        let codes = |i: usize| found.agents[i].rules.iter().map(|r| r.code.as_str()).collect::<Vec<_>>();
        assert_eq!((found.agents[0].agent.as_str(), codes(0)), ("openai-codex", vec!["deny-wins", "not-documented", "all-run"]));
        assert_eq!((found.agents[1].agent.as_str(), codes(1)), ("pi", vec!["none", "not-documented", "all-run"]));
    }

    #[test]
    fn a_rule_stated_for_one_part_only_says_so() {
        let stated = |id: &str, dimension: &str| rule(table().agents.iter().find(|a| a.id == id).unwrap(), dimension).stated;
        assert_eq!(stated("vs-code", "permission-conflict").as_deref(), Some("for MCP servers only"));
        assert_eq!(stated("claude-code", "permission-conflict"), None);
        assert_eq!(table().agents.iter().flat_map(|a| a.rules.values()).filter(|r| r.stated.is_some()).count(), 7);
        let text = render(&view(&[".devin/config.json"])).join("\n");
        assert!(text.contains("so a deny holds (stated against the default allow)"), "{text}");
    }

    #[test]
    fn render_answers_for_each_agent_and_escapes_paths() {
        let text = render(&view(&[".gemini/settings.json", ".claude/settings.json", "a\x1b[31m/.claude/settings.json"])).join("\n");
        assert!(text.contains("  Claude Code: .claude/settings.json, a\\u{1b}[31m/.claude/settings.json\n    an allow and a deny rule both match: the strictest wins, so a deny holds"), "{text}");
        assert!(text.contains("  Gemini CLI: .gemini/settings.json\n    an allow and a deny rule both match: their order decides, so an added rule can undo a deny"), "{text}");
        assert!(!text.contains('\x1b'));
        assert!(render(&view(&["AGENTS.md"])).is_empty());
    }
}
