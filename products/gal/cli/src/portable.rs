//! Question 004's table of what each agent does with configuration written for another, pinned by hash.
//!
//! `research/agent-configuration/004-what-is-portable/data/portable-20261214.json` is read at build time. The study's own script writes it from the coded
//! data; it is never edited by hand. It holds what each agent's documentation says on one day. Nothing was run, so nothing here says what an agent does.
//!
//! An item is a family of files ("skills from another agent's or a shared folder"), and agents differ in which of them they read. The study's detail says
//! which, so an answer about one agent always carries it.

use crate::compose;
use crate::parts::{self, Parts};
use crate::registry;
use crate::report::Answer;
use crate::walk::Walked;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/004-what-is-portable/data/portable-20261214.json");

/// sha256 of `data/portable-20261214.json`.
pub const PORTABLE_SHA256: &str = "138fcc3b25b89ace76296adc1dab9aa98fb3c64aaa7a93dadfed2b2bba630f34";

#[derive(Deserialize)]
struct Table {
    documentation_read: String,
    items: Vec<ItemEntry>,
    agents: Vec<Agent>,
}

#[derive(Deserialize)]
struct ItemEntry {
    id: String,
    paths: Vec<String>,
}

#[derive(Deserialize)]
struct Agent {
    id: String,
    name: String,
    items: BTreeMap<String, Said>,
}

#[derive(Deserialize)]
struct Said {
    code: String,
    detail: Option<String>,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 004 table is valid JSON"))
}

/// What one agent's documentation says it does with an item.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Reader {
    pub agent: String,
    pub name: String,
    /// The study's code, or `none` when the agent has no such mechanism.
    pub code: String,
    /// Which files, and under which limit.
    pub detail: Option<String>,
    /// The files listed that question 002's table names for this agent: its own, or shared by name.
    pub own: Vec<String>,
}

/// An item of question 004 that is in the folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Item {
    pub item: String,
    pub files: Vec<String>,
    pub agents: Vec<Reader>,
}

/// The question 004 view of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Portability {
    pub source: String,
    pub items: Vec<Item>,
}

/// Two agents have a new name, and their documentation moved with it (question 001, V15 and V7): the old name as it is typed and as it is written, and the id.
pub const ONCE: [(&str, &str, &str); 2] = [("cursor", "Cursor", "grok-build"), ("windsurf", "Windsurf", "devin-desktop")];

/// The id of an agent given by id or by name, in any case.
pub fn agent_id(given: &str) -> Option<&'static str> {
    table().agents.iter().find(|a| a.id.eq_ignore_ascii_case(given) || a.name.eq_ignore_ascii_case(given)).map(|a| a.id.as_str()).or_else(|| {
        // The names a person types.
        let short = [("claude", "claude-code"), ("codex", "openai-codex"), ("copilot", "github-copilot"), ("gemini", "gemini-cli")];
        short.into_iter().chain(ONCE.map(|(old, _, now)| (old, now))).find(|(short, _)| given.eq_ignore_ascii_case(short)).map(|(_, id)| id)
    })
}

pub fn agent_ids() -> Vec<&'static str> {
    table().agents.iter().map(|a| a.id.as_str()).collect()
}

pub fn agents() -> impl Iterator<Item = (&'static str, &'static str)> {
    // A person says "Codex", and the study "OpenAI Codex".
    table().agents.iter().map(|a| (a.id.as_str(), if a.id == "openai-codex" { "Codex" } else { a.name.as_str() }))
}

pub fn documentation_read() -> &'static str {
    &table().documentation_read
}

/// One file or folder that is here and that some agent reads, as the simple report lists it.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Found {
    /// As a person sees it: `CLAUDE.md` or `.claude/skills`.
    pub name: String,
    /// As the study names it. A folder ends with `/`.
    pub family: String,
    pub files: Vec<String>,
    /// The study's item. `None` for a file that only the registry of question 001 knows: other agents weren't asked about it.
    item: Option<&'static str>,
}

/// What is here, in the study's order. A skill is a folder with a `SKILL.md`, and counts once.
pub fn found(walked: &[Walked]) -> Vec<Found> {
    let mut out: Vec<Found> = Vec::new();
    let families = || table().items.iter().flat_map(|i| i.paths.iter().map(move |p| (p.as_str(), i.id.as_str())));
    let mut others: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for file in walked {
        let segments: Vec<&str> = file.path.split('/').collect();
        let known = families().any(|(p, _)| parts::names(p.trim_end_matches('/'), p.ends_with('/'), &segments));
        let own = || SEEN.iter().find(|(name, _)| file.path == *name).map(|(name, _)| name.to_string());
        if let Some(family) = registry::instructions(&file.path).or_else(own).filter(|_| !known) {
            others.entry(family).or_default().push(file.path.clone());
        }
    }
    let listed = families().filter(|(_, item)| !matches!(*item, "hook-format" | "plugin-format")).map(|(family, item)| {
        let holds = |path: &str| parts::names(family.trim_end_matches('/'), family.ends_with('/'), &path.split('/').collect::<Vec<_>>());
        let skill = |path: &str| item != "foreign-skill-paths" || path.ends_with("/SKILL.md");
        (family.to_string(), Some(item), walked.iter().map(|w| w.path.clone()).filter(|p| holds(p) && skill(p)).collect::<Vec<_>>())
    });
    for (family, item, files) in listed.chain(others.into_iter().map(|(family, files)| (family, None, files))) {
        if !files.is_empty() {
            // One file alone goes by its own path: it may lie in a folder.
            let name = if files.len() == 1 && !family.ends_with('/') { files[0].clone() } else { family.trim_end_matches('/').to_string() };
            out.push(Found { name, family, files, item });
        }
    }
    out
}

/// Files of one agent that the studies' tables don't name, and whose they are: question 008 saw the second one, and question 015 both.
const SEEN: [(&str, &str); 2] = [("CLAUDE.local.md", "claude-code"), ("AGENTS.override.md", "openai-codex")];

/// Why some agents don't read a file, in the words of the report.
pub(crate) const IMPORT: &str = "it has an import that copies this over once";
pub(crate) const OWN_FILE: &str = "it keeps this in a file of its own";

impl Found {
    /// A file that tells an agent how to work, whoever it is written for.
    pub fn is_instructions(&self) -> bool {
        matches!(self.item, None | Some("agents-md" | "other-instruction-files")) || self.family == "CLAUDE.md"
    }

    /// Tool servers, commands, subagents and rules for some paths.
    pub fn is_other(&self) -> bool {
        !self.is_instructions() && self.item != Some("foreign-skill-paths")
    }

    /// What the documentation of `agent` says about the file, and why it isn't a plain yes.
    pub fn answer(&self, agent: &str, path: &str) -> (Answer, Option<String>) {
        let Some(item) = self.item else {
            let own = registry::owner(path) == Some(agent) || SEEN.contains(&(path, agent));
            return (if own { Answer::Yes } else { Answer::Unknown }, None);
        };
        let said = &table().agents.iter().find(|a| a.id == agent).expect("an id of the table").items[item];
        let detail = said.detail.clone().unwrap_or_default();
        let own = item != "agents-md" && parts::classify(path).iter().any(|k| k.agents.iter().any(|a| a == agent));
        // Another agent's folder that is only carried over is no folder that is read.
        let kept: String = detail.split(';').filter(|c| !["migration", "/import", "global"].iter().any(|w| c.contains(w))).collect::<Vec<_>>().join(";");
        match said.code.as_str() {
            _ if own => (Answer::Yes, None),
            "reads" | "reads-with-limits" => match self.named(item, &kept, path) {
                Some(true) if said.code == "reads" => (Answer::Yes, None),
                Some(true) => (Answer::Partly, Some(detail)),
                // The documentation lists every folder that skills are read from. Of the other files it lists some, and says nothing about the rest.
                Some(false) if item == "foreign-skill-paths" => (Answer::No, Some("it reads skills from another folder".into())),
                _ => (Answer::Unknown, None),
            },
            // The documentation names the file for some of these agents, beside a way to carry it over: that isn't a plain no.
            "imports" if item == "mcp-config" && detail.contains(".mcp.json") => (Answer::Unknown, None),
            "imports" => (Answer::No, Some(IMPORT.into())),
            "own-format" | "same-shape" | "other-shape" => (Answer::No, Some(OWN_FILE.into())),
            "none" => (Answer::No, Some("it has nothing like it".into())),
            _ => (Answer::Unknown, None),
        }
    }

    /// Does what the documentation says cover this file? An item is a family of files, and agents differ in which of them they read. `None` when the
    /// words name none of them in a project, or only one in the person's home folder.
    fn named(&self, item: &str, said: &str, path: &str) -> Option<bool> {
        let entry = table().items.iter().find(|i| i.id == item)?;
        let word = |family: &str| match item {
            "foreign-skill-paths" => family.split('/').next().unwrap_or(family).to_string(),
            _ => family.trim_end_matches('/').trim_end_matches(".md").trim_start_matches(".github/").to_string(),
        };
        let mentions = |word: &str| {
            said.match_indices(word).any(|(at, _)| {
                let (before, after) = (&said[..at], &said[at + word.len()..]);
                !before.ends_with("~/") && !after.starts_with(|c: char| c.is_ascii_alphanumeric())
            })
        };
        let here = |family: &str| parts::names(family.trim_end_matches('/'), family.ends_with('/'), &path.split('/').collect::<Vec<_>>());
        let named: Vec<&String> = entry.paths.iter().filter(|f| mentions(&word(f))).collect();
        match named.iter().any(|f| here(f)) {
            true => Some(true),
            // One file and no name for it in the words: they are about that file.
            false if named.is_empty() && !entry.paths[0].ends_with('/') && here(&entry.paths[0]) && !said.contains("~/") => Some(true),
            false if named.is_empty() => None,
            false => Some(false),
        }
    }
}

/// Build the view: every item with a file here and, for each agent (or the one asked for), what it does with it.
pub fn portability_view(walked: &[Walked], parts: &Parts, only: Option<&str>) -> Portability {
    let items = table().items.iter().filter_map(|entry| {
        let holds = |path: &str| {
            let segments: Vec<&str> = path.split('/').collect();
            entry.paths.iter().any(|p| parts::names(p.trim_end_matches('/'), p.ends_with('/'), &segments))
        };
        let mut files: Vec<String> = walked.iter().map(|w| w.path.clone()).filter(|p| holds(p)).collect();
        files.sort();
        let own = |agent: &str| {
            let names_it = |f: &&String| parts.files.iter().any(|p| p.path == **f && p.parts.iter().any(|k| k.agents.iter().any(|a| a == agent)));
            files.iter().filter(names_it).cloned().collect()
        };
        let agents = table().agents.iter().filter(|a| only.is_none_or(|o| o == a.id)).map(|a| {
            let said = &a.items[&entry.id];
            Reader { agent: a.id.clone(), name: a.name.clone(), code: said.code.clone(), detail: said.detail.clone(), own: own(&a.id) }
        });
        let agents = agents.collect();
        (!files.is_empty()).then(|| Item { item: entry.id.clone(), files, agents })
    });
    Portability { source: format!("question 004 table of {} (gal-run/gal)", table().documentation_read), items: items.collect() }
}

/// What the item is, as the study asks about it.
pub(crate) fn about(item: &str) -> &'static str {
    match item {
        "agents-md" => "AGENTS.md",
        "claude-md" => "CLAUDE.md or .claude/rules",
        "other-instruction-files" => "another agent's rule file",
        "foreign-skill-paths" => "skills in another agent's or a shared folder",
        "mcp-config" => "tool servers written for another agent",
        "plugin-format" => "Claude Code or Agent Plugins packages",
        "hook-format" => "hooks written for Claude Code",
        "command-agent-files" => "another agent's commands or subagents",
        _ => "this item",
    }
}

fn answer(code: &str) -> &'static str {
    match code {
        "reads" => "reads as written",
        "reads-with-limits" => "reads with a limit",
        "imports" => "imports or converts",
        "same-shape" => "uses the same shape, so an entry can be copied",
        "other-shape" => "uses its own shape, so an entry must be rewritten",
        "own-format" => "documents its own files only",
        "none" => "has no such mechanism",
        _ => "not mentioned in the documentation read",
    }
}

/// How many agents this format belongs to, so that they aren't counted as other agents.
fn owners(item: &Item) -> usize {
    if item.item == "command-agent-files" { 0 } else { item.agents.iter().filter(|a| a.code == "own-format").count() }
}

/// As section 3.2 counts: without the agents that have no such thing, and without the one whose format it is.
fn others(item: &Item) -> usize {
    item.agents.iter().filter(|a| a.code != "none").count() - owners(item)
}

fn shown(files: &[String]) -> String {
    let named: Vec<String> = files.iter().take(3).map(|f| f.escape_debug().to_string()).collect();
    if files.len() > 3 { format!("{} and {} more", named.join(", "), files.len() - 3) } else { named.join(", ") }
}

/// The lines of the report, or none when no item is here. With one agent asked for, what it does with each item; otherwise how many do what.
pub fn render(view: &Portability, only: Option<&str>) -> Vec<String> {
    if view.items.is_empty() {
        return Vec::new();
    }
    let who = only.map_or("another agent", |_| view.items[0].agents[0].name.as_str());
    let mut out = vec![format!("What does {who} do with these files? (question 004: what the documentation says; nothing was run)")];
    for item in &view.items {
        let files = shown(&item.files);
        out.push(if files == about(&item.item) { format!("  {files}") } else { format!("  {}: {files}", about(&item.item)) });
        if only.is_some() {
            let reader = &item.agents[0];
            if !reader.own.is_empty() && item.item != "agents-md" {
                out.push(format!("    its own documentation names {}", shown(&reader.own)));
            }
            if reader.own.len() < item.files.len() || item.item == "agents-md" {
                out.push(format!("    {}{}", answer(&reader.code), reader.detail.as_ref().map(|d| format!(": {d}")).unwrap_or_default()));
            }
            continue;
        }
        let count = |code: &str| item.agents.iter().filter(|a| a.code == code).count();
        let owner = owners(item);
        let codes = [("reads", "read as written by"), ("reads-with-limits", "with a limit by"), ("same-shape", "the same shape in"), ("other-shape", "another shape in"), ("imports", "imported or converted by"), ("own-format", "only their own by"), ("not-documented", "not mentioned by")];
        let counts: Vec<String> = codes.iter().filter(|(code, _)| count(code) > 0 && !(*code == "own-format" && owner > 0)).map(|(code, says)| format!("{says} {}", count(code))).collect();
        out.push(format!("    of the {} {}agents that have such files: {}", others(item), if owner > 0 { "other " } else { "" }, counts.join(", ")));
        if item.item == "hook-format" {
            // section 2.6: the text of a hook can move while the rule that made its block hold stays behind
            let run: Vec<&Reader> = item.agents.iter().filter(|a| a.code.starts_with("reads")).collect();
            let keep: Vec<&str> = run.iter().filter(|a| compose::a_block_holds(&a.agent)).map(|a| a.name.as_str()).collect();
            out.push(format!("    of the {} that run them, {} document that any block wins: {}", run.len(), keep.len(), keep.join(", ")));
        }
    }
    if only.is_none() {
        out.push("  Which files, and which limit, differ by agent: gal scan --for AGENT, for example --for openai-codex".into());
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::parts::parts_view;
    use sha2::{Digest, Sha256};

    fn view(paths: &[&str], only: Option<&str>) -> Portability {
        let walked: Vec<Walked> = paths.iter().map(|p| Walked { path: p.to_string(), bytes: 1 }).collect();
        portability_view(&walked, &parts_view(&walked), only)
    }

    #[test]
    fn the_embedded_table_is_the_pinned_one() {
        let hex: String = Sha256::digest(RAW.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
        assert_eq!(hex, PORTABLE_SHA256);
    }

    #[test]
    fn it_holds_what_the_study_counted() {
        let count = |item: &str, code: &str| table().agents.iter().filter(|a| a.items[item].code == code).count();
        assert_eq!((table().agents.len(), table().items.len()), (27, 10));
        assert_eq!((count("agents-md", "reads"), count("agents-md", "reads-with-limits")), (21, 5));
        assert_eq!((count("claude-md", "reads"), count("claude-md", "reads-with-limits"), count("claude-md", "imports")), (7, 8, 4));
        assert_eq!((count("hook-format", "reads"), count("hook-format", "reads-with-limits"), count("hook-format", "imports")), (3, 4, 2));
        assert_eq!((count("mcp-config", "same-shape"), count("mcp-config", "other-shape")), (9, 3));
    }

    #[test]
    fn every_limit_says_what_it_is() {
        for agent in &table().agents {
            assert!(agent.items.values().all(|s| s.code != "reads-with-limits" || s.detail.is_some()), "{}", agent.id);
        }
    }

    #[test]
    fn each_file_is_under_the_item_the_study_asks_about() {
        let found = view(&["AGENTS.md", "src/CLAUDE.md", ".claude/rules/a.md", "GEMINI.md", ".agents/skills/x/SKILL.md", ".mcp.json", ".claude/settings.json", ".claude/agents/r.md", "notes.md", ".claude/rules"], None);
        let items: Vec<(&str, Vec<&str>)> = found.items.iter().map(|i| (i.item.as_str(), i.files.iter().map(String::as_str).collect())).collect();
        assert_eq!(items, [
            ("agents-md", vec!["AGENTS.md"]),
            ("claude-md", vec![".claude/rules/a.md", "src/CLAUDE.md"]),
            ("other-instruction-files", vec!["GEMINI.md"]),
            ("foreign-skill-paths", vec![".agents/skills/x/SKILL.md"]),
            ("mcp-config", vec![".mcp.json"]),
            ("hook-format", vec![".claude/settings.json"]),
            ("command-agent-files", vec![".claude/agents/r.md"]),
        ]);
        assert!(view(&["README.md"], None).items.is_empty() && render(&view(&["README.md"], None), None).is_empty());
    }

    #[test]
    fn the_guarantee_of_a_hook_moves_to_two_agents_only() {
        let text = render(&view(&[".claude/settings.json"], None), None).join("\n");
        assert!(text.contains("of the 24 other agents that have such files: read as written by 3, with a limit by 4, imported or converted by 2, not mentioned by 15"), "{text}");
        assert!(text.contains("of the 7 that run them, 2 document that any block wins: Factory, ZCode"), "{text}");
    }

    #[test]
    fn one_agent_gets_its_answer_with_the_limit() {
        let ask = |paths: &[&str], id: &str| render(&view(paths, Some(id)), Some(id)).join("\n");
        let zed = ask(&["AGENTS.md"], "zed");
        assert!(zed.starts_with("What does Zed do with these files?") && zed.contains("reads with a limit: "), "{zed}");
        assert!(ask(&[".claude/settings.json"], "openhands").contains("reads as written: hooks/hooks.json in a Claude Code plugin; its own tool names"), "a bare yes would mislead");
        assert!(ask(&["CLAUDE.md"], "kiro").contains("not mentioned in the documentation read"));
        assert!(!ask(&["CLAUDE.md"], "kiro").contains("another agent"));
    }

    #[test]
    fn an_agents_own_file_is_not_called_foreign() {
        let ask = |paths: &[&str], id: &str| render(&view(paths, Some(id)), Some(id)).join("\n");
        let gemini = ask(&["GEMINI.md"], "gemini-cli");
        assert!(gemini.contains("its own documentation names GEMINI.md") && !gemini.contains("not mentioned"), "{gemini}");
        let claude = ask(&[".claude/skills/a/SKILL.md", ".claude/rules/a.md", "GEMINI.md"], "claude-code");
        assert!(claude.contains("its own documentation names .claude/rules/a.md"), "{claude}");
        assert!(claude.contains("its own documentation names .claude/skills/a/SKILL.md"), "{claude}");
        assert!(claude.contains("imports or converts: /init folds"), "{claude}");
    }

    #[test]
    fn an_agent_is_found_by_id_or_name_and_paths_are_escaped() {
        assert_eq!((agent_id("OpenAI Codex"), agent_id("CLAUDE-CODE"), agent_id("nobody")), (Some("openai-codex"), Some("claude-code"), None));
        let text = render(&view(&["a\x1b[31m/AGENTS.md"], None), None).join("\n");
        assert!(!text.contains('\x1b') && text.contains("a\\u{1b}[31m/AGENTS.md"), "{text}");
    }
}
