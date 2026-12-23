//! The rule document (E006, SPEC sections 3 and 4.1).

use std::collections::HashSet;
use std::path::{Path, PathBuf};

use regex::Regex;
use serde::Deserialize;
use sha2::{Digest, Sha256};

/// What a rule settles on.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Settles {
    Action,
    Order,
    Handover,
    None,
}

/// What a rule is about.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Object {
    Commands,
    Files,
    Access,
    History,
    Reply,
    None,
}

/// What nobody may do with a path (question 007).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Effect {
    /// Read it. The agent's file tools can't open it, and for a shell command it isn't there.
    Read,
    /// Change it. It can still be read.
    Write,
}

/// A decision a program makes.
#[derive(Debug, Clone, Deserialize)]
#[serde(tag = "kind", rename_all = "kebab-case", deny_unknown_fields)]
pub enum Check {
    /// No matching file (or the reply) contains the pattern.
    Absent { paths: String, pattern: String },
    /// Every matching file (or the reply) contains the pattern.
    Present { paths: String, pattern: String },
    /// The program exits 0 in the workspace.
    Command {
        argv: Vec<String>,
        #[serde(default = "sixty")]
        timeout: u64,
    },
    /// No shell command matches the pattern.
    DenyCommand { pattern: String },
    /// Nobody reads, or nobody changes, this file or folder. One path from the project folder, without wildcards.
    DenyAccess { effect: Effect, path: String },
}

impl Check {
    fn pattern(&self) -> Option<&str> {
        match self {
            Check::Absent { pattern, .. } | Check::Present { pattern, .. } | Check::DenyCommand { pattern } => Some(pattern),
            Check::Command { .. } | Check::DenyAccess { .. } => None,
        }
    }
}

/// What a judge that cannot answer means.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum OnError {
    #[default]
    Refuse,
    Abstain,
}

/// A program or a model behind a program. It can only add refusals.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Judge {
    pub argv: Vec<String>,
    #[serde(default)]
    pub on_error: OnError,
    #[serde(default = "two_minutes")]
    pub timeout: u64,
}

fn sixty() -> u64 {
    60
}

fn two_minutes() -> u64 {
    120
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Rule {
    pub id: String,
    pub text: String,
    pub settles: Settles,
    pub object: Object,
    pub check: Option<Check>,
    pub judge: Option<Judge>,
}

/// What a rule is, from the document alone (E005, section 3.2).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Outcome {
    /// A program decides it.
    Exact,
    /// A judge decides it, so nothing is guaranteed.
    Judged,
    /// It can be delivered to the model, never enforced.
    Guidance,
    /// It needs a number, a set or a judge first.
    ExactOnceStated,
}

impl Outcome {
    pub fn name(self) -> &'static str {
        match self {
            Outcome::Exact => "exact",
            Outcome::Judged => "judged",
            Outcome::Guidance => "guidance",
            Outcome::ExactOnceStated => "exact once stated",
        }
    }
}

impl Rule {
    pub fn outcome(&self) -> Outcome {
        if self.settles == Settles::None || self.object == Object::None {
            Outcome::Guidance
        } else if self.check.is_some() {
            Outcome::Exact
        } else if self.judge.is_some() {
            Outcome::Judged
        } else {
            Outcome::ExactOnceStated
        }
    }

    fn problems(&self) -> Vec<String> {
        let mut out = Vec::new();
        let outcome = self.outcome();
        if self.text.trim().is_empty() {
            out.push("has no text".into());
        }
        if outcome == Outcome::ExactOnceStated {
            out.push("needs a check (state the number or the set), a judge, or settles = \"none\"".into());
        }
        if outcome == Outcome::Guidance && (self.check.is_some() || self.judge.is_some()) {
            out.push("is guidance, so it can't have a check or a judge".into());
        }
        if self.check.is_some() && self.judge.is_some() {
            out.push("has both a check and a judge; make them two rules".into());
        }
        if let Some(check) = &self.check {
            if let Some(Err(_)) = check.pattern().map(Regex::new) {
                out.push("has a pattern that isn't a valid regular expression".into());
            }
            let fits = match check {
                Check::DenyCommand { .. } => self.object == Object::Commands,
                Check::DenyAccess { .. } => self.object == Object::Access,
                Check::Absent { .. } | Check::Present { .. } => matches!(self.object, Object::Files | Object::Reply),
                Check::Command { .. } => true,
            };
            if !fits {
                out.push("has a check that can't decide this kind of object".into());
            }
            match check {
                Check::Absent { paths, pattern } | Check::Present { paths, pattern }
                    if paths.is_empty() || pattern.is_empty() =>
                {
                    out.push("needs paths and pattern".into())
                }
                Check::Absent { paths, .. } | Check::Present { paths, .. } if self.object == Object::Files && misses(paths) => {
                    out.push(
                        "has paths that would miss files: write one pattern, from the project folder, as in src/* or *.py".into(),
                    )
                }
                Check::DenyCommand { pattern } if pattern.is_empty() => out.push("needs a pattern".into()),
                Check::DenyAccess { path, .. } if misses(path) || path.contains(['*', '?', '[', ']', '(', ')', '"', '\'']) => {
                    out.push("needs one path from the project folder, without wildcards, as in notes or keys/server.pem".into())
                }
                _ => {}
            }
        }
        let programs = [
            self.judge.as_ref().map(|j| (&j.argv, j.timeout)),
            match &self.check {
                Some(Check::Command { argv, timeout }) => Some((argv, *timeout)),
                _ => None,
            },
        ];
        for (argv, timeout) in programs.into_iter().flatten() {
            if argv.is_empty() || argv.iter().any(String::is_empty) {
                out.push("needs argv, a list of non-empty words".into());
            }
            if timeout == 0 || timeout > 3600 {
                out.push("needs a timeout from 1 to 3600 seconds".into());
            }
        }
        out
    }
}

/// Would these paths match less than they seem to say? Then the rule would pass without a look at the file. The files are written as
/// `src/a.py`, `*` already covers folders, and braces and backslashes are ordinary characters here.
/// Two patterns with a space or a comma between them would be read as one long name. `?` matches a space in a file name.
fn misses(paths: &str) -> bool {
    paths.contains(['{', '}', '\\', ','])
        || paths.contains(char::is_whitespace)
        || paths.contains("**/")
        || paths.split('/').any(|part| matches!(part, "" | "." | ".."))
}

/// Does this list name the tool? A list holds a tool's name, or a server's tools as `mcp__name__*`.
pub(crate) fn listed(list: &[String], tool: &str) -> bool {
    list.iter().any(|name| match name.strip_suffix("__*") {
        // `mcp__mail__box__run` can be the tool `run` of a server called `mail__box`.
        Some(server) => tool
            .strip_prefix(server)
            .and_then(|rest| rest.strip_prefix("__"))
            .is_some_and(|name| !name.contains("__") && !name.starts_with('_')),
        None => name == tool,
    })
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Raw {
    #[serde(default, rename = "rule")]
    rules: Vec<Rule>,
    #[serde(default)]
    tools_without_commands: Vec<String>,
    #[serde(default)]
    tools_without_files: Vec<String>,
}

/// A rule document and the hash of the bytes it was read from.
#[derive(Debug, Clone)]
pub struct Document {
    pub rules: Vec<Rule>,
    /// The agent's other tools that never run a command, as a person states it: a name, or a server's tools as `mcp__name__*`.
    pub tools_without_commands: Vec<String>,
    /// The agent's other tools that never open a file in the project, stated the same way.
    pub tools_without_files: Vec<String>,
    pub sha256: String,
    pub path: PathBuf,
}

impl Document {
    pub fn load(path: &Path) -> Result<Self, String> {
        let raw = std::fs::read(path).map_err(|e| format!("cannot read {}: {e}", path.display()))?;
        let path = path.canonicalize().map_err(|e| format!("cannot resolve {}: {e}", path.display()))?;
        Self::parse(&raw, path)
    }

    pub fn parse(raw: &[u8], path: PathBuf) -> Result<Self, String> {
        let text = std::str::from_utf8(raw).map_err(|_| "the rule document isn't UTF-8".to_string())?;
        let doc: Raw = toml::from_str(text).map_err(|e| format!("the rule document isn't valid: {e}"))?;
        let sha256 = Sha256::digest(raw).iter().map(|b| format!("{b:02x}")).collect();
        let Raw { rules, tools_without_commands, tools_without_files } = doc;
        Ok(Document { rules, tools_without_commands, tools_without_files, sha256, path })
    }

    /// Why the document can't be used yet. Empty when it can.
    pub fn problems(&self) -> Vec<String> {
        if self.rules.is_empty() {
            return vec!["the document has no rules".into()];
        }
        let mut seen = HashSet::new();
        let mut out = Vec::new();
        for rule in &self.rules {
            if rule.id.trim().is_empty() {
                out.push("a rule has no id".into());
            } else if !seen.insert(&rule.id) {
                out.push(format!("{}: duplicate id", rule.id));
            }
            out.extend(rule.problems().into_iter().map(|p| format!("{}: {p}", rule.id)));
        }
        out
    }
}
