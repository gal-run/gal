//! Question 005's table, pinned by hash: which published specification defines each kind of configuration, and how many agents support it.
//!
//! `research/agent-configuration/005-who-standardizes-what/data/standard-table-20261214.json` is read at build time. The study's own script writes it from
//! the coded data; it is never edited by hand. A specification can define a part of a kind only, so the study's detail is always shown with it.

use crate::parts::Parts;
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/005-who-standardizes-what/data/standard-table-20261214.json");

/// sha256 of `data/standard-table-20261214.json`.
pub const STANDARDS_SHA256: &str = "7b0f3c26532eee4e0cc0df4ca1fef4d0cafdbee6a68c6917e955d976050745f0";

#[derive(Deserialize)]
struct Table {
    specifications_read: String,
    specifications: Vec<Specification>,
    items: Vec<Item>,
}

#[derive(Deserialize)]
struct Specification {
    id: String,
    name: String,
}

#[derive(Deserialize)]
struct Item {
    id: String,
    defined_by: Vec<Defines>,
}

#[derive(Deserialize)]
struct Defines {
    id: String,
    agents: usize,
    detail: String,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 005 table is valid JSON"))
}

/// A specification that defines a kind, or a part of it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Standard {
    pub name: String,
    /// How many of 27 agents support the specification; 0 for what only a draft defines.
    pub agents: usize,
    /// Which part of the kind it defines.
    pub defines: String,
}

/// A kind of configuration in the folder and the specifications that define it, most supported first.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct KindStandards {
    pub kind: String,
    pub standards: Vec<Standard>,
}

/// The question 005 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Standards {
    pub source: String,
    pub kinds: Vec<KindStandards>,
}

/// Build the view from question 002's: every kind a file here can be, in the study's order.
pub fn standards_view(parts: &Parts) -> Standards {
    let name = |id: &str| table().specifications.iter().find(|s| s.id == id).expect("every specification has a name").name.clone();
    let kinds = table().items.iter().filter(|item| parts.files.iter().any(|f| f.parts.iter().any(|p| p.kind == item.id))).map(|item| KindStandards {
        kind: item.id.clone(),
        standards: item.defined_by.iter().map(|d| Standard { name: name(&d.id), agents: d.agents, defines: d.detail.clone() }).collect(),
    });
    Standards { source: format!("question 005 table of {} (gal-run/gal)", table().specifications_read), kinds: kinds.collect() }
}

/// The lines of the report, or none when no kind is here.
pub fn render(view: &Standards) -> Vec<String> {
    if view.kinds.is_empty() {
        return Vec::new();
    }
    let mut out = vec!["Is there a standard for it? (question 005: 17 specifications, and how many of 27 agents support each)".to_string()];
    for kind in &view.kinds {
        let (adopted, proposed): (Vec<&Standard>, Vec<&Standard>) = kind.standards.iter().partition(|s| s.agents > 0);
        match (adopted.is_empty(), proposed.len()) {
            (true, 0) => out.push(format!("  {}: none found", kind.kind)),
            (true, n) => out.push(format!("  {}: none that an agent supports; proposed in {n}: {}", kind.kind, proposed.iter().map(|s| s.name.as_str()).collect::<Vec<_>>().join(", "))),
            _ => out.push(format!("  {}:", kind.kind)),
        }
        out.extend(adopted.iter().map(|s| format!("    {} ({} agents) defines: {}", s.name, s.agents, s.defines)));
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::parts::parts_view;
    use crate::walk::Walked;
    use sha2::{Digest, Sha256};

    fn view(paths: &[&str]) -> Standards {
        standards_view(&parts_view(&paths.iter().map(|p| Walked { path: p.to_string(), bytes: 1 }).collect::<Vec<_>>()))
    }

    #[test]
    fn the_embedded_table_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, STANDARDS_SHA256);
    }

    #[test]
    fn what_the_model_reads_has_a_standard_and_what_the_harness_enforces_has_proposals() {
        let supported = |kind: &str| table().items.iter().find(|i| i.id == kind).unwrap().defined_by.iter().map(|d| d.agents).max();
        assert_eq!((supported("instruction-file"), supported("skill"), supported("mcp-server")), (Some(26), Some(26), Some(26)));
        assert_eq!((supported("hook"), supported("settings-file")), (Some(0), Some(0)));
        assert_eq!((supported("managed-policy"), supported("scoped-rule"), supported("ignore-file")), (None, None, None));
    }

    #[test]
    fn a_draft_is_not_shown_as_supported() {
        // Agent Plugins is supported by 11 agents, but only its 1.1.0 draft defines hooks
        let hook = table().items.iter().find(|i| i.id == "hook").unwrap();
        assert_eq!(hook.defined_by.iter().find(|d| d.id == "C4").unwrap().agents, 0);
        let settings = render(&view(&[".claude/settings.json"])).join("\n");
        assert!(settings.contains("settings-file: none that an agent supports; proposed in 1: agent-perms"), "{settings}");
    }

    #[test]
    fn each_standard_says_which_part_it_defines() {
        let text = render(&view(&["AGENTS.md", ".mcp.json"])).join("\n");
        assert!(text.contains("  instruction-file:\n    AGENTS.md (26 agents) defines: "), "{text}");
        assert!(text.contains("Agent Plugins (11 agents) defines: mcp.json with an mcpServers object"), "{text}");
        assert!(table().items.iter().flat_map(|i| &i.defined_by).all(|d| !d.detail.is_empty() && d.detail != "-"));
        assert!(render(&view(&["README.md"])).is_empty());
    }
}
