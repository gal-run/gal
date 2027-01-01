//! Exact paths only. Never check out, run filters, or execute candidate code.
use crate::{digest, label, File};
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Stage {
    Manual,
    AgentFinish,
    PreCommit,
    PrePush,
    Ci,
    PullRequest,
    Scheduled,
}

impl Stage {
    pub fn parse(word: &str) -> Option<Self> {
        Some(match word {
            "manual" => Self::Manual,
            "agent-finish" => Self::AgentFinish,
            "pre-commit" => Self::PreCommit,
            "pre-push" => Self::PrePush,
            "ci" => Self::Ci,
            "pull-request" => Self::PullRequest,
            "scheduled" => Self::Scheduled,
            _ => return None,
        })
    }
    fn local(self) -> bool {
        matches!(self, Self::Manual | Self::AgentFinish)
    }
}
pub fn oid(s: &str) -> bool {
    matches!(s.len(), 40 | 64)
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
        && !s.bytes().all(|b| b == b'0')
}
pub fn safe_path(path: &str) -> bool {
    label(path, 256)
        && !path.contains(':')
        && path.split('/').all(|c| {
            !matches!(c, "" | "." | "..")
                && !c.eq_ignore_ascii_case(".git")
                && !c.to_ascii_lowercase().starts_with(".env")
        })
}

fn take(reader: impl Read, limit: usize) -> Option<Vec<u8>> {
    let mut result = vec![];
    reader
        .take(limit as u64 + 1)
        .read_to_end(&mut result)
        .ok()?;
    (result.len() <= limit).then_some(result)
}
fn git(root: &Path, args: &[&str], limit: usize) -> Option<Vec<u8>> {
    let mut cmd = Command::new("git");
    cmd.current_dir(root)
        .env_clear()
        .env("PATH", std::env::var_os("PATH")?)
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env(
            "GIT_CONFIG_GLOBAL",
            if cfg!(windows) { "NUL" } else { "/dev/null" },
        )
        .env("GIT_NO_LAZY_FETCH", "1")
        .env("GIT_TERMINAL_PROMPT", "0");
    for key in [
        "GIT_INDEX_FILE",
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "SystemRoot",
    ] {
        if let Some(value) = std::env::var_os(key) {
            cmd.env(key, value);
        }
    }
    let mut child = cmd
        .args([
            "--literal-pathspecs",
            "--no-replace-objects",
            "-c",
            "core.fsmonitor=false",
        ])
        .args(args)
        .stdin(Stdio::null())
        .stderr(Stdio::null())
        .stdout(Stdio::piped())
        .spawn()
        .ok()?;
    let data = take(child.stdout.take()?, limit);
    if data.is_none() {
        let _ = child.kill();
    }
    child.wait().ok()?.success().then_some(())?;
    data
}
fn git_line(root: &Path, args: &[&str]) -> Option<String> {
    Some(
        String::from_utf8(git(root, args, 300)?)
            .ok()?
            .trim_end()
            .to_owned(),
    )
}
fn blob(root: &Path, tree: &str, path: &str) -> Option<Option<String>> {
    if !safe_path(path) {
        return None;
    }
    let entry = git(root, &["ls-tree", "-z", tree, "--", path], 512)?;
    if entry.is_empty() {
        return Some(None);
    }
    let text = std::str::from_utf8(&entry).ok()?.strip_suffix('\0')?;
    let (meta, actual) = text.split_once('\t')?;
    if actual != path {
        return None;
    }
    let id = meta
        .strip_prefix("100644 blob ")
        .or_else(|| meta.strip_prefix("100755 blob "))?;
    if !oid(id) {
        return None;
    }
    Some(Some(
        String::from_utf8(git(root, &["cat-file", "blob", id], 65536)?).ok()?,
    ))
}
fn saved(root: &Path, path: &str) -> Option<String> {
    if !safe_path(path) {
        return None;
    }
    let mut file = root.to_path_buf();
    for part in path.split('/') {
        file.push(part);
        if file.symlink_metadata().ok()?.is_symlink() {
            return None;
        }
    }
    if !file.is_file() {
        return None;
    }
    String::from_utf8(take(std::fs::File::open(file).ok()?, 65536)?).ok()
}

#[derive(PartialEq, Debug)]
pub struct Snapshot {
    root: PathBuf,
    stage: Stage,
    pub base: String,
    pub head: String,
}
impl Snapshot {
    pub fn open(root: &Path, stage: Stage, base: Option<&str>, head: Option<&str>) -> Option<Self> {
        let root = root.canonicalize().ok()?;
        if !git_line(&root, &["rev-parse", "--show-prefix"])?.is_empty() {
            return None;
        }
        let (base, head) = if stage.local() || stage == Stage::PreCommit {
            if base.is_some() || head.is_some() {
                return None;
            }
            let base = git_line(&root, &["rev-parse", "--verify", "HEAD"])?;
            let head = if stage == Stage::PreCommit {
                git_line(&root, &["write-tree"])?
            } else {
                "saved".into()
            };
            (base, head)
        } else {
            let (b, h) = (base?, head?);
            for rev in [b, h] {
                if !oid(rev) || git_line(&root, &["cat-file", "-t", rev])? != "commit" {
                    return None;
                }
            }
            (b.to_owned(), h.to_owned())
        };
        if !oid(&base) || (!stage.local() && !oid(&head)) {
            return None;
        }
        Some(Self {
            root,
            stage,
            base,
            head,
        })
    }
    pub fn policy(&self, path: &str) -> Option<String> {
        blob(&self.root, &self.base, path)?
    }
    pub fn collect(&self, paths: &[String]) -> Option<(String, Vec<File>)> {
        if !(1..=16).contains(&paths.len()) {
            return None;
        }
        let mut files = vec![];
        for (i, p) in paths.iter().enumerate() {
            if paths[..i].contains(p) || !safe_path(p) {
                return None;
            }
            let before = blob(&self.root, &self.base, p)?;
            let after = if self.stage.local() {
                saved(&self.root, p)?
            } else {
                blob(&self.root, &self.head, p)??
            };
            files.push(File {
                path: p.to_owned(),
                before,
                after,
            });
        }
        let head = if self.stage.local() {
            format!("saved-{}", digest(serde_json::to_vec(&files).ok()?))
        } else {
            self.head.clone()
        };
        Some((head, files))
    }
}
