//! Question 001's registry of agent configuration files, pinned by hash, and the report built from it.
//!
//! `research/agent-configuration/001-what-is-it-called/data/registry-20261210.json` is read at build time, so there is one copy of the registry and no other:
//! 27 coding agents, the instruction and settings file each one's documentation names, the half each belongs to (guidance or controls, question 001
//! section 3.3) and the standards each reads. It is never edited by hand: when the study replaces it, [`REGISTRY_SHA256`] changes with it and a test says so.
//!
//! The half of a file comes ONLY from this registry. A file the registry does not name has no half and is reported as "not coded in 001". A file listed
//! here is a file an agent's documentation names; it does not show that the agent loaded or followed it, and no rule reads it.

use crate::recognize;
use crate::walk::Walked;
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/001-what-is-it-called/data/registry-20261210.json");

/// sha256 of `data/registry-20261210.json`.
pub const REGISTRY_SHA256: &str = "d586fd46fc40e5d9e81358e71dc9d08c755994c4ac824a6f5a4d725262f740f5";

#[derive(Deserialize)]
struct Registry {
    documentation_read: String,
    agents: Vec<RegAgent>,
}

#[derive(Deserialize)]
struct RegAgent {
    id: String,
    name: String,
    files: Vec<RegFile>,
}

#[derive(Deserialize)]
struct RegFile {
    kind: String,
    half: String,
    path: String,
    base: String,
    is_dir: bool,
    generic: bool,
}

struct Entry {
    agent: String,
    name: String,
    kind: String,
    half: String,
    segments: Vec<String>,
    dir: bool,
}

struct Loaded {
    documentation_read: String,
    entries: Vec<Entry>,
}

/// The scanner's own ids for the four registry agents it also recognises (the registry says claude-code, openai-codex, github-copilot and gemini-cli),
/// so a repository with GEMINI.md and .gemini/settings.json shows one agent, not two.
fn product_id(id: &str) -> &str {
    match id {
        "claude-code" => "claude",
        "openai-codex" => "codex",
        "github-copilot" => "copilot",
        "gemini-cli" => "gemini",
        other => other,
    }
}

fn loaded() -> &'static Loaded {
    static LOADED: OnceLock<Loaded> = OnceLock::new();
    LOADED.get_or_init(|| {
        let registry: Registry = serde_json::from_str(RAW).expect("the embedded question 001 registry is valid JSON");
        // Paths relative to a folder. Home-directory files and generic names (settings.json, config.toml) are left out: a scan of a folder cannot tell
        // whose they are.
        let entries = registry
            .agents
            .iter()
            .flat_map(|agent| {
                agent.files.iter().filter(|f| f.base == "project" && !f.generic).map(move |f| Entry {
                    agent: product_id(&agent.id).to_string(),
                    name: agent.name.clone(),
                    kind: f.kind.clone(),
                    half: f.half.clone(),
                    segments: f.path.split('/').filter(|s| !s.is_empty()).map(str::to_string).collect(),
                    dir: f.is_dir,
                })
            })
            .collect();
        Loaded { documentation_read: registry.documentation_read, entries }
    })
}

/// The day the study read the agents' documentation (ISO date).
pub fn documentation_read() -> &'static str {
    &loaded().documentation_read
}

/// What the registry says about a path.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Coded {
    pub agent: &'static str,
    pub name: &'static str,
    pub kind: &'static str,
    pub half: &'static str,
}

/// Whether an entry names the path (given as its segments), at any depth. A file entry matches when the path ends with its segments; a directory entry
/// matches a file inside it, never the directory alone.
fn matches(e: &Entry, segments: &[&str]) -> bool {
    let n = e.segments.len();
    if e.dir {
        (0..segments.len()).any(|i| i + n < segments.len() && e.segments.iter().enumerate().all(|(j, s)| segments[i + j] == s))
    } else {
        segments.len() >= n && e.segments.iter().enumerate().all(|(j, s)| segments[segments.len() - n + j] == s)
    }
}

/// The registry entry for a path (`/`-separated, relative), or `None`. The first entry in the registry's order wins.
pub fn classify(path: &str) -> Option<Coded> {
    let segments: Vec<&str> = path.split('/').collect();
    loaded().entries.iter().find(|e| matches(e, &segments)).map(|e| Coded { agent: &e.agent, name: &e.name, kind: &e.kind, half: &e.half })
}

/// The agent whose own file or folder this is, and the pattern that names it. A name that any project may use for something else, and one that several
/// agents share, say nothing.
fn own(path: &str) -> Option<&'static Entry> {
    let segments: Vec<&str> = path.split('/').collect();
    let sure = |e: &&Entry| e.segments[0].starts_with('.') || ["CLAUDE.md", "GEMINI.md", "QWEN.md", "opencode.json"].contains(&e.segments[0].as_str());
    loaded().entries.iter().filter(sure).find(|e| matches(e, &segments))
}

/// The id of the agent whose own file this is.
pub fn owner(path: &str) -> Option<&'static str> {
    crate::portable::agent_id(&own(path)?.name)
}

/// The file or folder of instructions that the path belongs to, when it is one agent's own.
pub(crate) fn instructions(path: &str) -> Option<String> {
    let entry = own(path).filter(|e| e.half == "guidance")?;
    Some(entry.segments.join("/") + if entry.dir { "/" } else { "" })
}

/// A file the registry codes, with its half. `name` is set only for a file the scanner does not itself recognise: it is listed because the registry
/// names it, and no rule reads it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct ConfigFile {
    pub path: String,
    pub agent: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    pub kind: String,
    pub half: String,
    pub bytes: u64,
}

/// A file the scanner recognises that the registry does not code: it has no half.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct NotCoded {
    pub path: String,
    pub agent: String,
    pub kind: String,
    pub bytes: u64,
}

/// The question 001 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Configuration {
    pub source: String,
    pub files: Vec<ConfigFile>,
    pub not_coded: Vec<NotCoded>,
}

/// Build the view from a walk. A file the scanner recognises is coded by the registry or listed as not coded; a file it does not recognise is listed
/// only if the registry names it.
pub fn configuration_view(walked: &[Walked]) -> Configuration {
    let mut files = Vec::new();
    let mut not_coded = Vec::new();
    for w in walked {
        match (recognize::classify(&w.path), classify(&w.path)) {
            (Some(r), Some(c)) => files.push(ConfigFile { path: w.path.clone(), agent: r.agent.to_string(), name: None, kind: r.kind.to_string(), half: c.half.to_string(), bytes: w.bytes }),
            (Some(r), None) => not_coded.push(NotCoded { path: w.path.clone(), agent: r.agent.to_string(), kind: r.kind.to_string(), bytes: w.bytes }),
            (None, Some(c)) => files.push(ConfigFile { path: w.path.clone(), agent: c.agent.to_string(), name: Some(c.name.to_string()), kind: c.kind.to_string(), half: c.half.to_string(), bytes: w.bytes }),
            (None, None) => {}
        }
    }
    files.sort_by(|a, b| a.path.cmp(&b.path));
    not_coded.sort_by(|a, b| a.path.cmp(&b.path));
    Configuration { source: format!("question 001 registry of {} (gal-run/gal)", documentation_read()), files, not_coded }
}

/// The lines of the report, or none when the scan found nothing. Paths come from the scanned folder, so they are printed escaped.
pub fn render(view: &Configuration) -> Vec<String> {
    if view.files.is_empty() && view.not_coded.is_empty() {
        return Vec::new();
    }
    let count = |half: &str| view.files.iter().filter(|f| f.half == half).count();
    let s = |n: usize| if n == 1 { "" } else { "s" };
    let mut out = vec!["Agent configuration (question 001's two halves, from its registry)".to_string()];
    out.push(format!("  guidance: {} file{}, controls: {} file{}", count("guidance"), s(count("guidance")), count("controls"), s(count("controls"))));
    for f in view.files.iter().filter(|f| f.name.is_some()) {
        out.push(format!("  {}: {} ({}; listed only, no rule reads it)", f.name.as_deref().unwrap_or_default(), f.path.escape_debug(), f.half));
    }
    if !view.not_coded.is_empty() {
        out.push(format!("  Found, not coded in 001 (no half): {} file{}", view.not_coded.len(), s(view.not_coded.len())));
        for f in &view.not_coded {
            out.push(format!("    - {} ({}, {})", f.path.escape_debug(), f.agent, f.kind));
        }
    }
    out.push("  A file listed here is a file the documentation names for that agent; it does not show that the agent loaded or followed it.".to_string());
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use sha2::{Digest, Sha256};
    use std::collections::HashSet;

    fn registry() -> Registry {
        serde_json::from_str(RAW).unwrap()
    }

    #[test]
    fn the_embedded_registry_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, REGISTRY_SHA256);
    }

    #[test]
    fn it_holds_what_the_study_coded() {
        let r = registry();
        let files: Vec<&RegFile> = r.agents.iter().flat_map(|a| a.files.iter()).collect();
        assert_eq!(r.agents.len(), 27);
        assert_eq!(files.len(), 54);
        assert_eq!(files.iter().filter(|f| f.half == "guidance").count(), 28);
        assert_eq!(files.iter().filter(|f| f.half == "controls").count(), 26);
        assert_eq!(documentation_read(), "2026-12-10");
    }

    #[test]
    fn classify_reads_the_registry_at_any_depth() {
        let coded = |p: &str| classify(p).map(|c| (c.agent, c.half));
        assert_eq!(coded("CLAUDE.md"), Some(("claude", "guidance")));
        assert_eq!(coded("docs/deep/CLAUDE.md"), Some(("claude", "guidance")));
        assert_eq!(coded(".claude/settings.json"), Some(("claude", "controls")));
        assert_eq!(coded(".gemini/settings.json"), Some(("gemini", "controls")));
        assert_eq!(coded("GEMINI.md"), Some(("gemini", "guidance")));
        assert_eq!(coded(".github/copilot-instructions.md"), Some(("copilot", "guidance")));
        assert_eq!(coded("AGENTS.md").map(|c| c.1), Some("guidance"));
    }

    #[test]
    fn a_file_the_registry_does_not_name_has_no_half() {
        for p in [".codex/config.toml", ".mcp.json", ".cursor/rules/style.mdc", "settings.json", "README.md", "src/main.rs", "CLAUDE.md.bak", "xCLAUDE.md"] {
            assert_eq!(classify(p), None, "{p}");
        }
    }

    #[test]
    fn a_directory_entry_matches_a_file_inside_it_but_not_the_directory_itself() {
        let r = registry();
        let dirs: Vec<&RegFile> = r.agents.iter().flat_map(|a| a.files.iter()).filter(|f| f.is_dir && f.base == "project" && !f.generic).collect();
        assert!(!dirs.is_empty());
        for d in dirs {
            let dir = d.path.trim_end_matches('/');
            let inside = classify(&format!("{dir}/x.md")).unwrap_or_else(|| panic!("{dir}/x.md is not coded"));
            assert_eq!(inside.half, d.half, "{dir}");
            assert_eq!(classify(dir), None, "{dir} alone, with nothing inside it, is not a file the registry codes");
        }
    }

    #[test]
    fn every_path_the_registry_names_has_one_half() {
        // If two entries match the same path they must agree, so "the first entry wins" can never change a result.
        let entries = &loaded().entries;
        for e in entries {
            let sample = if e.dir { format!("{}/x", e.segments.join("/")) } else { e.segments.join("/") };
            let segs: Vec<&str> = sample.split('/').collect();
            let halves: HashSet<&str> = entries.iter().filter(|o| matches(o, &segs)).map(|o| o.half.as_str()).collect();
            assert_eq!(halves.len(), 1, "{sample}: {halves:?}");
        }
    }

    fn walked(files: &[(&str, u64)]) -> Vec<Walked> {
        files.iter().map(|(p, b)| Walked { path: p.to_string(), bytes: *b }).collect()
    }

    #[test]
    fn the_view_splits_coded_files_from_files_with_no_half() {
        let view = configuration_view(&walked(&[
            (".gemini/settings.json", 7),
            ("src/main.rs", 99),
            (".mcp.json", 3),
            ("CLAUDE.md", 10),
            (".claude/settings.json", 5),
            (".codex/config.toml", 4),
        ]));
        let coded: Vec<(&str, &str)> = view.files.iter().map(|f| (f.path.as_str(), f.half.as_str())).collect();
        assert_eq!(coded, vec![(".claude/settings.json", "controls"), (".gemini/settings.json", "controls"), ("CLAUDE.md", "guidance")]);
        let none: Vec<&str> = view.not_coded.iter().map(|f| f.path.as_str()).collect();
        assert_eq!(none, vec![".codex/config.toml", ".mcp.json"]);
        let gemini = view.files.iter().find(|f| f.path == ".gemini/settings.json").unwrap();
        assert_eq!((gemini.name.as_deref(), gemini.bytes), (Some("Gemini CLI"), 7));
        assert!(view.files.iter().find(|f| f.path == "CLAUDE.md").unwrap().name.is_none(), "a file the scanner recognises carries no name");
        assert_eq!(view.source, "question 001 registry of 2026-12-10 (gal-run/gal)");
    }

    #[test]
    fn render_says_what_the_study_says_and_escapes_paths() {
        let view = Configuration {
            source: String::new(),
            files: vec![
                ConfigFile { path: "CLAUDE.md".into(), agent: "claude".into(), name: None, kind: "instruction".into(), half: "guidance".into(), bytes: 1 },
                ConfigFile { path: ".gemini/settings.json".into(), agent: "gemini".into(), name: Some("Gemini CLI".into()), kind: "settings".into(), half: "controls".into(), bytes: 1 },
            ],
            not_coded: vec![NotCoded { path: ".mcp\x1b[31m.json".into(), agent: "mcp".into(), kind: "mcp".into(), bytes: 1 }],
        };
        let text = render(&view).join("\n");
        assert!(text.contains("Agent configuration (question 001's two halves, from its registry)"));
        assert!(text.contains("  guidance: 1 file, controls: 1 file"));
        assert!(text.contains("  Gemini CLI: .gemini/settings.json (controls; listed only, no rule reads it)"));
        assert!(text.contains("  Found, not coded in 001 (no half): 1 file"));
        assert!(!text.contains('\x1b'), "a control character in a scanned path must not reach the terminal");
        assert!(text.ends_with("it does not show that the agent loaded or followed it."));
        assert!(render(&Configuration { source: String::new(), files: vec![], not_coded: vec![] }).is_empty());
    }
}
