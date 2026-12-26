//! What `gal apply` put into the files of each agent. With it, the next run takes out what is ours and leaves everything else as it was, and the scan can say
//! whether the agents have what the project says now (question 019: whoever keeps what was meant and what was there before can answer both).

use crate::agent::Agent;
use crate::form::Decision;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

pub const RECORD: &str = ".agents/applied.json";

#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
pub struct Record {
    /// A short sum of the file that was applied.
    of: String,
    agents: BTreeMap<String, Wrote>,
}

/// What one agent got.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Wrote {
    /// The items that `gal follow` carries, counted from 0 in the order of the file.
    #[serde(skip_serializing_if = "BTreeSet::is_empty")]
    pub follows: BTreeSet<usize>,
    /// The items that the agent's own settings hold, and `gal follow` too: those settings miss some ways to write a command.
    #[serde(skip_serializing_if = "BTreeSet::is_empty")]
    pub helps: BTreeSet<usize>,
    /// All that `gal follow` carries only says why the agent's own settings refuse or ask. So nobody is stopped where `gal` is missing.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub tells: bool,
    /// One of them is about the end of the work, so the agent has to ask then too.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub ends: bool,
    /// One of them looks at what a person asks for, so the agent has to say each request. `true` if a control does, which a missed request would let through.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub requests: Option<bool>,
    /// Permission rules, under allow, ask and deny.
    #[serde(skip_serializing_if = "BTreeMap::is_empty")]
    pub rules: BTreeMap<String, Vec<String>>,
    /// Settings with their names, such as `features.omit_skill_descriptions`.
    #[serde(skip_serializing_if = "BTreeMap::is_empty")]
    pub settings: BTreeMap<String, Value>,
    /// Files that are ours as a whole.
    #[serde(skip_serializing_if = "BTreeSet::is_empty")]
    pub files: BTreeSet<String>,
}

impl Wrote {
    pub fn rule(&mut self, decision: Decision, rule: String) {
        let word = match decision {
            Decision::Allow => "allow",
            Decision::Ask => "ask",
            Decision::Deny => "deny",
        };
        let list = self.rules.entry(word.into()).or_default();
        if !list.contains(&rule) {
            list.push(rule);
        }
    }
}

impl Record {
    pub fn new(text: &str, agents: BTreeMap<String, Wrote>) -> Self {
        Record { of: sum(text), agents }
    }

    /// The record of a project. Without one, nothing was applied. A damaged one is an error: what it named would stay in the agents' files for ever.
    pub fn read(root: &Path) -> Result<Self, String> {
        let wrong = |why: String| format!("{RECORD} can't be read: {why}. Bring back an older version of it, and then run gal apply");
        match std::fs::read_to_string(root.join(RECORD)) {
            Ok(text) => serde_json::from_str(&text).map_err(|e| wrong(format!("line {} is damaged", e.line()))),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(Record::default()),
            Err(e) => Err(wrong(e.kind().to_string())),
        }
    }

    pub fn wrote(&self, agent: Agent) -> Wrote {
        self.agents.get(agent.id()).cloned().unwrap_or_default()
    }

    pub fn has(&self, agent: Agent) -> bool {
        self.agents.contains_key(agent.id())
    }

    /// Is the file still the one that was applied for this agent?
    pub fn is_of(&self, agent: Agent, text: &str) -> bool {
        self.of == sum(text) && self.has(agent)
    }
}

/// FNV-1a. It only has to notice a change, and not a forgery.
pub fn sum(text: &str) -> String {
    format!("{:016x}", text.bytes().fold(0xcbf2_9ce4_8422_2325_u64, |sum, b| (sum ^ u64::from(b)).wrapping_mul(0x0100_0000_01b3)))
}
