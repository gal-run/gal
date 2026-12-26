//! Question 002's table of the parts of agent configuration, pinned by hash: what each file does (its effect) and when it reaches the agent (its trigger).
//!
//! `research/agent-configuration/002-what-are-the-parts/data/parts-20261213.json` is read at build time. The study's own script writes it from the coded
//! data; it is never edited by hand. Effects and triggers are the study's proposal, applied by one coder, and a kind whose trigger it does not state has none.
//!
//! A path can fit several kinds: Kiro keeps instruction files, scoped rules and commands in one folder, and only the file's own text says which it is. This
//! scanner opens no file, so it reports every kind the path can be.

use crate::walk::Walked;
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/002-what-are-the-parts/data/parts-20261213.json");

/// sha256 of `data/parts-20261213.json`.
pub const PARTS_SHA256: &str = "7972877c94439d2380a62bc8b83d05370f4235974c54dcc8c0f6ec1678c534bb";

#[derive(Deserialize)]
struct Table {
    documentation_read: String,
    kinds: Vec<Kind>,
    files: Vec<Entry>,
}

#[derive(Deserialize)]
struct Kind {
    id: String,
    effects: Vec<Effect>,
    trigger: Option<String>,
}

#[derive(Deserialize)]
struct Effect {
    effect: String,
}

#[derive(Deserialize)]
struct Entry {
    path: String,
    folder: bool,
    kind: String,
    agents: Vec<String>,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 002 table is valid JSON"))
}

/// One kind a path can be, as the study describes it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Part {
    pub kind: String,
    pub effects: Vec<String>,
    /// `None` when the study does not state a trigger for the kind.
    pub trigger: Option<String>,
    /// The agents whose documentation names this path for this kind.
    pub agents: Vec<String>,
}

/// Whether one name fits one pattern segment, where `*` is any run of characters (at least one).
fn name_fits(pattern: &str, name: &str) -> bool {
    match pattern.split_once('*') {
        None => pattern == name,
        Some((start, end)) => name.len() > start.len() + end.len() && name.starts_with(start) && name.ends_with(end),
    }
}

/// Whether the whole of `path` fits the whole of `pattern`; `**` is any number of folders, none included.
fn fits(pattern: &[&str], path: &[&str]) -> bool {
    match pattern.split_first() {
        None => path.is_empty(),
        Some((&"**", rest)) => (0..=path.len()).any(|i| fits(rest, &path[i..])),
        Some((first, rest)) => path.split_first().is_some_and(|(name, left)| name_fits(first, name) && fits(rest, left)),
    }
}

/// Whether `pattern` names the file at `path`, at any depth. A folder names the files inside it, never the folder itself.
pub(crate) fn names(pattern: &str, folder: bool, path: &[&str]) -> bool {
    // Nearly every file lacks one of its plain names, and a project can have 50,000 files.
    if pattern.split('/').any(|part| !part.contains('*') && !path.contains(&part)) {
        return false;
    }
    let pattern: Vec<&str> = pattern.split('/').collect();
    (0..path.len()).any(|start| {
        let rest = &path[start..];
        if folder { rest.len() > pattern.len() && fits(&pattern, &rest[..pattern.len()]) } else { fits(&pattern, rest) }
    })
}

/// How closely an entry describes a path: the number of its segments that are plain names.
fn closeness(entry: &Entry) -> usize {
    entry.path.split('/').filter(|s| !s.contains('*')).count()
}

/// The kinds a path (`/`-separated, relative) can be, in the study's order, or none. The closest entries win: a SKILL.md inside `.claude/skills` is what
/// that folder says it is, not what another agent makes of the bare name.
pub fn classify(path: &str) -> Vec<Part> {
    let segments: Vec<&str> = path.split('/').collect();
    let found: Vec<&Entry> = table().files.iter().filter(|e| names(&e.path, e.folder, &segments)).collect();
    let closest = found.iter().map(|e| closeness(e)).max().unwrap_or(0);
    let found: Vec<&Entry> = found.into_iter().filter(|e| closeness(e) == closest).collect();
    table()
        .kinds
        .iter()
        .filter_map(|kind| {
            let mut agents: Vec<String> = found.iter().filter(|e| e.kind == kind.id).flat_map(|e| e.agents.iter().cloned()).collect();
            agents.sort();
            agents.dedup();
            (!agents.is_empty()).then(|| Part { kind: kind.id.clone(), effects: kind.effects.iter().map(|e| e.effect.clone()).collect(), trigger: kind.trigger.clone(), agents })
        })
        .collect()
}

/// A file and the kinds it can be.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct PartFile {
    pub path: String,
    pub parts: Vec<Part>,
}

/// The question 002 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Parts {
    pub source: String,
    pub files: Vec<PartFile>,
}

/// Build the view from a walk: every file whose path the table names.
pub fn parts_view(walked: &[Walked]) -> Parts {
    let mut files: Vec<PartFile> = walked.iter().map(|w| PartFile { path: w.path.clone(), parts: classify(&w.path) }).filter(|f| !f.parts.is_empty()).collect();
    files.sort_by(|a, b| a.path.cmp(&b.path));
    Parts { source: format!("question 002 table of {} (gal-run/gal)", table().documentation_read), files }
}

/// "a", "a or b", "a, b or c", without repeats.
fn either<'a>(items: impl Iterator<Item = &'a str>) -> String {
    let mut seen: Vec<&str> = Vec::new();
    for item in items {
        if !seen.contains(&item) {
            seen.push(item);
        }
    }
    match seen.split_last() {
        None => String::new(),
        Some((last, [])) => last.to_string(),
        Some((last, rest)) => format!("{} or {last}", rest.join(", ")),
    }
}

/// The lines of the report, or none when the table names no file here. Paths come from the scanned folder, so they are printed escaped.
pub fn render(view: &Parts) -> Vec<String> {
    if view.files.is_empty() {
        return Vec::new();
    }
    let mut out = vec!["What each file does (question 002's proposal: an effect and a trigger)".to_string()];
    for file in &view.files {
        out.push(format!("  {}", file.path.escape_debug()));
        let kinds = either(file.parts.iter().map(|p| p.kind.as_str()));
        let effects = either(file.parts.iter().flat_map(|p| p.effects.iter().map(String::as_str)));
        let stated = either(file.parts.iter().filter_map(|p| p.trigger.as_deref()));
        let triggers = match (stated.is_empty(), file.parts.iter().all(|p| p.trigger.is_some())) {
            (true, _) => "trigger not stated in 002".to_string(),
            (false, true) => stated,
            (false, false) => format!("{stated}, or a trigger 002 does not state"),
        };
        out.push(format!("    {kinds}: {effects}; {triggers}"));
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use sha2::{Digest, Sha256};

    fn kinds(path: &str) -> Vec<String> {
        classify(path).into_iter().map(|p| p.kind).collect()
    }

    #[test]
    fn the_embedded_table_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, PARTS_SHA256);
    }

    #[test]
    fn a_folder_that_names_an_agent_is_that_agents_in_the_study() {
        for (folder, id) in crate::report::FOLDERS.into_iter().filter(|(folder, _)| !folder.ends_with("rules")) {
            let (its, others): (Vec<&Entry>, Vec<&Entry>) = table().files.iter().filter(|e| e.path.split('/').next() == Some(folder)).partition(|e| e.agents.iter().any(|a| a == id));
            assert!(its.len() > others.len() || crate::registry::owner(&format!("{folder}/rules/a.md")) == Some(id), "{folder}: {} times {id}, {} times another", its.len(), others.len());
        }
    }

    #[test]
    fn it_holds_what_the_study_answered() {
        let t = table();
        assert_eq!(t.kinds.len(), 19);
        assert_eq!(t.kinds.iter().filter(|k| k.trigger.is_some()).count(), 10);
        assert!(t.kinds.iter().all(|k| !k.effects.is_empty()));
        let mut effects: Vec<&str> = t.kinds.iter().flat_map(|k| k.effects.iter().map(|e| e.effect.as_str())).collect();
        effects.sort();
        effects.dedup();
        assert_eq!(effects.len(), 9);
        assert!(t.files.iter().all(|f| t.kinds.iter().any(|k| k.id == f.kind)), "every file entry has a kind the table describes");
    }

    #[test]
    fn it_gives_each_file_its_kind_at_any_depth() {
        for (path, kind) in [
            ("CLAUDE.md", "instruction-file"),
            ("packages/app/AGENTS.md", "instruction-file"),
            (".claude/rules/style.md", "scoped-rule"),
            (".claude/skills/review/SKILL.md", "skill"),
            (".claude/commands/ship.md", "command"),
            (".claude/agents/reviewer.md", "subagent"),
            (".claude/settings.json", "settings-file"),
            (".claude/settings.local.json", "settings-file"),
            (".codex/config.toml", "settings-file"),
            (".codex/rules/default.rules", "permission"),
            (".mcp.json", "mcp-server"),
            (".geminiignore", "ignore-file"),
            (".github/hooks/check.json", "hook"),
            (".github/instructions/ts.instructions.md", "scoped-rule"),
            (".github/instructions/web/ts.instructions.md", "scoped-rule"),
            (".kiro/skills/a/b/SKILL.md", "skill"),
            (".zcode-plugin/plugin.json", "plugin"),
        ] {
            assert_eq!(kinds(path), [kind], "{path}");
        }
    }

    #[test]
    fn it_says_every_kind_a_path_can_be() {
        assert_eq!(kinds(".kiro/steering/tests.md"), ["instruction-file", "scoped-rule", "command"]);
        assert_eq!(kinds(".kilo/agents/plan.md"), ["subagent", "mode"]);
        assert_eq!(kinds("GEMINI.md"), ["instruction-file", "memory"]);
        assert_eq!(kinds("tools/SKILL.md"), ["scoped-rule", "skill"]);
    }

    #[test]
    fn it_does_not_take_look_alikes() {
        for path in ["README.md", "settings.json", "config.toml", "xCLAUDE.md", "CLAUDE.md.bak", ".claude/rules", ".claude/skills", ".claude/other.json", ".rules.bak", "MEMORY.md", ".github/hooks/check.sh"] {
            assert!(classify(path).is_empty(), "{path}");
        }
        assert_eq!(kinds(".rules"), ["instruction-file"], "Zed's .rules file is not a Codex *.rules file");
    }

    fn walked(paths: &[&str]) -> Vec<Walked> {
        paths.iter().map(|p| Walked { path: p.to_string(), bytes: 1 }).collect()
    }

    #[test]
    fn render_states_effect_and_trigger_and_escapes_paths() {
        let view = parts_view(&walked(&["src/main.rs", "CLAUDE.md", ".mcp.json", ".kiro/steering/a\x1b[31m.md"]));
        let text = render(&view).join("\n");
        assert!(text.contains("  CLAUDE.md\n    instruction-file: text for the model; always"), "{text}");
        assert!(text.contains("  .mcp.json\n    mcp-server: a capability added; trigger not stated in 002"), "{text}");
        assert!(text.contains("instruction-file, scoped-rule or command: text for the model; always, on a condition or by the user"), "{text}");
        assert!(!text.contains('\x1b') && !text.contains("main.rs"));
        assert_eq!(view.source, "question 002 table of 2026-12-13 (gal-run/gal)");
        assert!(render(&parts_view(&walked(&["src/main.rs"]))).is_empty());
    }
}
