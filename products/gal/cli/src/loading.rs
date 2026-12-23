//! Question 008's loading rules, pinned by hash: which instruction files reach each of six clients, from each folder.
//!
//! `research/agent-configuration/008-behavioral-conformance/data/loading-20261215.json` is read at build time. The study's own script writes it and checks it against
//! every observation of the study; it is never edited by hand. The scanner looks at names and sizes only: it opens no file and starts no client.
//!
//! The same rules answer three more studies about this folder: which clients see the same text (question 009), whether a chain of files is longer than a client
//! reads even when no single file is (question 011), and which file a client reads again once another is deleted (question 012). Question 010 adds which file one
//! client followed when two of them disagreed.

use crate::walk::Walked;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::sync::OnceLock;

const RAW: &str = include_str!("../../../../research/agent-configuration/008-behavioral-conformance/data/loading-20261215.json");

/// sha256 of `data/loading-20261215.json`.
pub const LOADING_SHA256: &str = "c604f3792bdef9370ed31a784ae1a4de3b12f7630e76452170433a48d04e0ac7";

const FOLLOWED: &str = include_str!("../../../../research/agent-configuration/010-configuration-effectiveness/data/followed-20261215.json");

/// sha256 of question 010's `data/followed-20261215.json`.
pub const FOLLOWED_SHA256: &str = "20d5fd8fde40ff5cd2c83c6246a229819e9146d7db6bd13b8e838c8e7d3ef86f";

/// Folders listed in the report; `--json` lists all of them.
const MAX_SHOWN: usize = 8;

#[derive(Deserialize)]
struct Table {
    observed_on: String,
    clients: Vec<Client>,
}

#[derive(Deserialize)]
struct Client {
    agent: String,
    name: String,
    version: String,
    files: Vec<String>,
    pick: String,
    folders: String,
    order: String,
    bytes: Option<u64>,
    cut_seen_at: Option<u64>,
    only_if: Option<String>,
}

fn table() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| serde_json::from_str(RAW).expect("the embedded question 008 table is valid JSON"))
}

/// Question 010: how often one client followed the closer of two instruction files that disagreed.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
pub struct Followed {
    pub client: String,
    pub closer_file: Count,
}

#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
pub struct Count {
    pub kept: u32,
    pub of: u32,
}

/// The files of a folder that a client can read, with their sizes.
type Files = BTreeMap<String, u64>;

fn split(path: &str) -> (&str, &str) {
    path.rsplit_once('/').unwrap_or(("", path))
}

fn join(folder: &str, name: &str) -> String {
    if folder.is_empty() { name.to_string() } else { format!("{folder}/{name}") }
}

/// A start folder, as the report names it.
fn place(folder: &str) -> String {
    if folder.is_empty() { "the root folder".to_string() } else { folder.escape_debug().to_string() }
}

impl Client {
    /// The files that reach the client when it is started in `start`, in order. The scanned folder is taken as the project's root.
    fn reads(&self, files: &Files, start: &str) -> Vec<String> {
        let mut folders = vec![String::new()];
        if self.folders == "start-then-root" {
            folders.insert(0, start.to_string());
            folders.dedup();
        } else {
            folders.extend(start.char_indices().filter(|(_, c)| *c == '/').map(|(i, _)| start[..i].to_string()));
            folders.extend((!start.is_empty()).then(|| start.to_string()));
        }
        let each = self.pick == "each";
        let (mut found, mut taken) = (Vec::new(), BTreeSet::new());
        for folder in &folders {
            for name in &self.files {
                let path = join(folder, name);
                if files.contains_key(&path) && (!each || taken.insert(name)) {
                    found.push(path);
                    if !each {
                        break;
                    }
                }
            }
        }
        if self.order == "path" {
            found.sort();
        }
        found
    }
}

/// A file that reached a client, and how much of it: `bytes_read` is smaller than `bytes` when the client's limit cut it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Read {
    pub path: String,
    pub bytes: u64,
    pub bytes_read: u64,
}

/// Clients that read the same files in the same order.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Reading {
    pub clients: Vec<String>,
    pub files: Vec<Read>,
}

/// What reaches the clients when they are started in this folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Started {
    pub folder: String,
    pub readings: Vec<Reading>,
}

/// A file that some clients do not read today, and do once the others are deleted (question 012).
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Hidden {
    pub path: String,
    pub behind: Vec<String>,
    pub clients: Vec<String>,
}

/// A client that may cut what it reads at a size the study did not measure.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct MayCut {
    pub client: String,
    pub folder: String,
    pub bytes: u64,
    pub seen_at: u64,
}

/// The view of questions 008, 009, 011 and 012 of a folder.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Loading {
    pub source: String,
    /// The clients and versions observed, and the condition a reading depends on.
    pub clients: BTreeMap<String, Option<String>>,
    pub folders: Vec<Started>,
    pub hidden: Vec<Hidden>,
    pub may_cut: Vec<MayCut>,
    /// Only when that client reads more than one file from some folder here.
    pub followed: Option<Followed>,
}

fn named(client: &Client) -> String {
    format!("{} {}", client.name, client.version)
}

/// Apply a client's limit to the files it reads, in order: the total is counted from the first, and nothing follows the cut.
fn cut(paths: Vec<String>, files: &Files, limit: Option<u64>) -> Vec<Read> {
    let mut left = limit.unwrap_or(u64::MAX);
    let read = paths.into_iter().map(|path| {
        let bytes = files[&path];
        let bytes_read = bytes.min(left);
        left -= bytes_read;
        Read { path, bytes, bytes_read }
    });
    read.collect()
}

/// Build the view: names and sizes in, no file opened. `only` is `--for`: one agent. `limit` takes the place of the agents' own limit, when settings say so.
pub fn loading_view(walked: &[Walked], only: Option<&str>, limit: Option<u64>) -> Loading {
    let clients: Vec<&Client> = table().clients.iter().filter(|c| only.is_none_or(|id| c.agent == id)).collect();
    let names: BTreeSet<&str> = clients.iter().flat_map(|c| c.files.iter().map(String::as_str)).collect();
    let files: Files = walked.iter().filter(|f| names.contains(split(&f.path).1)).map(|f| (f.path.clone(), f.bytes)).collect();
    let mut starts: BTreeSet<&str> = files.keys().map(|p| split(p).0).collect();
    if !files.is_empty() {
        starts.insert("");
    }
    let (mut folders, mut may_cut) = (Vec::new(), Vec::new());
    for start in starts {
        let mut readings: Vec<Reading> = Vec::new();
        for client in &clients {
            let read = cut(client.reads(&files, start), &files, limit.or(client.bytes));
            let bytes = read.iter().map(|r| r.bytes).sum();
            if let Some(seen_at) = client.cut_seen_at.filter(|seen_at| bytes >= *seen_at) {
                may_cut.push(MayCut { client: named(client), folder: start.to_string(), bytes, seen_at });
            }
            match readings.iter_mut().find(|r| r.files == read) {
                Some(same) => same.clients.push(named(client)),
                None => readings.push(Reading { clients: vec![named(client)], files: read }),
            }
        }
        folders.push(Started { folder: start.to_string(), readings });
    }
    let followed: Followed = serde_json::from_str(FOLLOWED).expect("the embedded question 010 counts are valid JSON");
    let reads_two = folders.iter().flat_map(|f| &f.readings).any(|r| r.files.len() > 1 && r.clients.contains(&followed.client));
    let followed = reads_two.then_some(followed);
    Loading {
        source: format!("question 008 rules of {} (gal-run/gal)", table().observed_on),
        clients: clients.iter().map(|c| (named(c), c.only_if.clone())).collect(),
        folders,
        hidden: hidden(&clients, &files),
        may_cut,
        followed,
    }
}

/// A client reads a file again after deletions exactly when it reads it alone in the folder (question 012). What hides it is what the client takes before it there.
fn hidden(clients: &[&Client], files: &Files) -> Vec<Hidden> {
    let mut found: Vec<Hidden> = Vec::new();
    for (path, bytes) in files {
        let (folder, name) = split(path);
        for client in clients {
            let alone = Files::from([(path.clone(), *bytes)]);
            if client.reads(files, folder).contains(path) || !client.reads(&alone, folder).contains(path) {
                continue;
            }
            let behind: Vec<String> = client.files.iter().take_while(|n| *n != name).map(|n| join(folder, n)).filter(|p| files.contains_key(p)).collect();
            match found.iter_mut().find(|h| h.path == *path && h.behind == behind) {
                Some(same) => same.clients.push(named(client)),
                None => found.push(Hidden { path: path.clone(), behind, clients: vec![named(client)] }),
            }
        }
    }
    found
}

/// The lines of the report, or none when no such file is here. Paths come from the scanned folder, so they are printed escaped.
pub fn render(view: &Loading) -> Vec<String> {
    if view.folders.is_empty() {
        return Vec::new();
    }
    let mut out = vec!["Which instruction files reach the agent? (question 008: six clients were started and observed; Claude Code was not one of them)".to_string()];
    for started in view.folders.iter().take(MAX_SHOWN) {
        out.push(format!("  started in {}", place(&started.folder)));
        for reading in &started.readings {
            let files = reading.files.iter().map(|r| match (r.path.escape_debug(), r.bytes_read) {
                (path, 0) if r.bytes > 0 => format!("{path} (left out: over the client's limit)"),
                (path, read) if read < r.bytes => format!("{path} (only the first {read} of {} bytes)", r.bytes),
                (path, _) => path.to_string(),
            });
            let files = files.collect::<Vec<_>>().join(", then ");
            out.push(format!("    {}: {}", reading.clients.join(", "), if files.is_empty() { "none" } else { &files }));
        }
    }
    if view.folders.len() > MAX_SHOWN {
        out.push(format!("  and {} more folders: --json lists them", view.folders.len() - MAX_SHOWN));
    }
    out.extend(view.clients.iter().filter_map(|(name, only_if)| only_if.as_ref().map(|only_if| format!("  {name} reads them only if {only_if}"))));
    out.extend(view.followed.iter().map(|f| {
        let Count { kept, of } = f.closer_file;
        format!("  when two of its files disagreed, {} followed the closer one in {kept} of {of} replies; the closer one was also the later one (question 010)", f.client)
    }));
    out.extend(view.may_cut.iter().map(|c| format!("  {} may cut the {} bytes it reads from {}: the study saw a cut at {} and did not measure where it starts", c.client, c.bytes, place(&c.folder), c.seen_at)));
    out.extend(view.hidden.iter().map(|h| format!("  {} is not read by {} while {} is there, and is read again without it (question 012)", h.path.escape_debug(), h.clients.join(", "), h.behind.join(" or ").escape_debug())));
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use sha2::{Digest, Sha256};

    const SITES: [&str; 7] = ["AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "src/AGENTS.md", "src/sample/AGENTS.md", "src/sample/AGENTS.override.md", "src/sample/CLAUDE.md"];
    const STARTS: [&str; 4] = ["", "src", "src/sample", "tests"];

    fn layout(mask: usize) -> Files {
        SITES.iter().enumerate().filter(|(i, _)| mask >> i & 1 == 1).map(|(_, p)| (p.to_string(), 60)).collect()
    }

    fn view(files: &[(&str, u64)]) -> Loading {
        loading_view(&files.iter().map(|(path, bytes)| Walked { path: path.to_string(), bytes: *bytes }).collect::<Vec<_>>(), None, None)
    }

    #[test]
    fn the_embedded_tables_are_the_pinned_ones() {
        let hex = |raw: &str| Sha256::digest(raw.as_bytes()).iter().map(|b| format!("{b:02x}")).collect::<String>();
        assert_eq!((hex(RAW).as_str(), hex(FOLLOWED).as_str()), (LOADING_SHA256, FOLLOWED_SHA256));
    }

    #[test]
    fn every_observation_of_the_study_is_what_the_rules_give() {
        #[derive(Deserialize)]
        struct Run {
            mode: String,
            rows: Vec<serde_json::Value>,
        }
        let observed = include_str!("../../../../research/agent-configuration/008-behavioral-conformance/data/observations-20261215.jsonl");
        let modes = [("codex", "openai-codex"), ("pi", "pi"), ("kimi", "kimi-code-cli"), ("vibe", "mistral-vibe"), ("openhands", "openhands"), ("gemini", "gemini-cli")];
        let mut compared = 0;
        for run in observed.lines().map(|l| serde_json::from_str::<Run>(l).unwrap()) {
            let Some((_, agent)) = modes.iter().find(|(mode, _)| *mode == run.mode) else { continue };
            let client = table().clients.iter().find(|c| c.agent == *agent).unwrap();
            for row in run.rows {
                let Some(mask) = row["mask"].as_u64() else { continue };
                let start = STARTS[row["cwd"].as_u64().unwrap() as usize];
                let read = client.reads(&layout(mask as usize), start);
                let tags: String = read.iter().map(|p| SITES.iter().position(|s| s == p).unwrap().to_string()).collect();
                assert_eq!(tags, row["tags"], "{}, layout {mask}, from {start:?}", client.name);
                compared += 1;
            }
        }
        assert_eq!(compared, 6 * 2 * 128 * 4);
    }

    #[test]
    fn question_009_counts_the_cases_that_survive_a_copy() {
        let clients = &table().clients;
        let reads = |c: &Client, mask| STARTS.map(|s| c.reads(&layout(mask), s));
        let same = (0..128).map(|mask| clients.iter().flat_map(|a| clients.iter().map(move |b| (a, b))).filter(|(a, b)| a.agent != b.agent && reads(a, mask) == reads(b, mask)).count());
        assert_eq!(same.sum::<usize>(), 1352);
        // layout 36 of the study: four answers from six clients
        let here = view(&[("CLAUDE.md", 60), ("src/sample/AGENTS.override.md", 60)]);
        assert_eq!(here.folders.iter().find(|f| f.folder == "src/sample").unwrap().readings.len(), 4);
    }

    #[test]
    fn question_010_says_which_file_wins_only_where_two_are_read() {
        let two = [("AGENTS.md", 60), ("src/AGENTS.md", 60)];
        let text = render(&view(&two)).join("\n");
        assert!(text.contains("when two of its files disagreed, Codex CLI 0.177.4 followed the closer one in 171 of 171 replies"), "{text}");
        // the closer file is the one the report lists last
        assert!(text.contains("AGENTS.md, then src/AGENTS.md"), "{text}");
        // one file, or two of which Codex reads one: nothing to disagree with
        assert_eq!(view(&[("AGENTS.md", 60)]).followed, None);
        assert_eq!(view(&[("AGENTS.md", 60), ("CLAUDE.md", 60), ("AGENTS.override.md", 60)]).followed, None);
        let walked: Vec<Walked> = two.iter().map(|(path, bytes)| Walked { path: path.to_string(), bytes: *bytes }).collect();
        assert_eq!(loading_view(&walked, Some("pi"), None).followed, None);
        assert!(loading_view(&walked, Some("openai-codex"), None).followed.is_some());
        // the client of question 010 is the version question 008 started
        let followed: Followed = serde_json::from_str(FOLLOWED).unwrap();
        assert!(table().clients.iter().any(|c| named(c) == followed.client));
    }

    #[test]
    fn question_011_a_chain_can_be_too_long_when_no_file_is() {
        // the chain the study found: 32,968 bytes in three files, 200 over the limit of 32,768
        let here = view(&[("AGENTS.md", 8637), ("a/AGENTS.md", 9249), ("a/b/AGENTS.md", 15082)]);
        let last = &here.folders.iter().find(|f| f.folder == "a/b").unwrap().readings;
        let read = |client: &str| last.iter().find(|r| r.clients.iter().any(|c| c.starts_with(client))).unwrap().files.last().unwrap().bytes_read;
        assert_eq!((read("Codex"), read("Pi")), (14882, 15082));
        assert!(render(&here).join("\n").contains("a/b/AGENTS.md (only the first 14882 of 15082 bytes)"));
        // the study's own probe: nothing is left for a file after 32,768 bytes
        assert!(render(&view(&[("AGENTS.md", 32768), ("a/AGENTS.md", 2000)])).join("\n").contains("a/AGENTS.md (left out: over the client's limit)"));
    }

    #[test]
    fn question_012_a_hidden_file_is_named_with_what_hides_it() {
        // files each client needs over the 128 layouts: now, and after any deletion
        for (agent, now, later) in [("openai-codex", 256, 320), ("pi", 288, 448), ("kimi-code-cli", 192, 192), ("mistral-vibe", 192, 192), ("openhands", 320, 320), ("gemini-cli", 192, 192)] {
            let client = table().clients.iter().find(|c| c.agent == agent).unwrap();
            let (mut read, mut behind) = (0, 0);
            for mask in 0..128 {
                let files = layout(mask);
                read += STARTS.iter().flat_map(|s| client.reads(&files, s)).collect::<BTreeSet<_>>().len();
                behind += hidden(&[client], &files).len();
            }
            assert_eq!((read, read + behind), (now, later), "{agent}");
        }
        let text = render(&view(&[("AGENTS.md", 60), ("AGENTS.override.md", 60), ("CLAUDE.md", 60)])).join("\n");
        assert!(text.contains("AGENTS.md is not read by Codex CLI 0.177.4, Pi 1.10.0 while AGENTS.override.md is there, and is read again without it"), "{text}");
        assert!(text.contains("CLAUDE.md is not read by Pi 1.10.0 while AGENTS.override.md or AGENTS.md is there"), "{text}");
    }

    #[test]
    fn it_says_what_it_does_not_know() {
        let text = render(&view(&[("AGENTS.md", 40000)])).join("\n");
        assert!(text.contains("Claude Code was not one of them"));
        assert!(text.contains("Kimi CLI 1.52.0 may cut the 40000 bytes it reads from the root folder"), "{text}");
        assert!(text.contains("Gemini CLI 0.73.0 reads them only if its settings name AGENTS.md; by default it read none of these files"), "{text}");
        assert!(render(&view(&[("README.md", 60)])).is_empty());
    }

    #[test]
    fn a_name_from_the_folder_cannot_write_to_the_terminal() {
        let folder = "a\x1b[31m\n  Codex CLI";
        let named = |name: &str| format!("{folder}/{name}");
        // the long files make each place that prints a name do so: a start folder, a whole, a cut and a left-out file, a warning, a hidden file
        let files = [("AGENTS.md".to_string(), 60), (named("AGENTS.md"), 40000), (named("AGENTS.override.md"), 40000), (named("b/AGENTS.md"), 60)];
        let lines = render(&view(&files.iter().map(|(path, bytes)| (path.as_str(), *bytes)).collect::<Vec<_>>()));
        let text = lines.join("\n");
        for said in ["started in a", "AGENTS.override.md (only the first", "b/AGENTS.md (left out", "may cut the", "AGENTS.md is not read by"] {
            let line = lines.iter().find(|l| l.contains(said)).unwrap_or_else(|| panic!("{said}: {text}"));
            assert!(line.contains("a\\u{1b}[31m\\n  Codex CLI"), "{line}");
        }
        assert!(lines.iter().all(|l| !l.contains(char::is_control)), "{text}");
    }

    #[test]
    fn one_agent_can_be_asked_for() {
        let files = [Walked { path: "AGENTS.md".into(), bytes: 60 }];
        assert_eq!(loading_view(&files, Some("pi"), None).clients.keys().collect::<Vec<_>>(), ["Pi 1.10.0"]);
        assert!(render(&loading_view(&files, Some("claude-code"), None)).is_empty());
    }
}
