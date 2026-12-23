//! Where a rule can be enforced (E004, section 3.3; E006, SPEC section 4.3).

use std::collections::{BTreeMap, BTreeSet};
use std::sync::OnceLock;

use serde::{Deserialize, Serialize};

use crate::rules::{Object, Outcome, Rule, Settles};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Point {
    /// Before a tool call, on its arguments.
    Call,
    /// A hook before the call that sees the run.
    CallHook,
    /// A hook after a call.
    After,
    /// The end of the turn, with no limit on how often it refuses.
    End,
    /// An operating-system boundary.
    Process,
    /// The repository's host.
    Host,
}

impl Point {
    pub fn name(self) -> &'static str {
        match self {
            Point::Call => "call",
            Point::CallHook => "call-hook",
            Point::After => "after",
            Point::End => "end",
            Point::Process => "process",
            Point::Host => "host",
        }
    }
}

pub type Points = BTreeSet<Point>;

/// The point that enforces a rule of this kind in an agent with these points, or `None`.
pub fn point_for(object: Object, settles: Settles, points: &Points) -> Option<Point> {
    let first = |wanted: &[Point]| wanted.iter().copied().find(|p| points.contains(p));
    match (object, settles) {
        (Object::None, _) | (_, Settles::None) => None,
        (Object::History, _) => first(&[Point::Host]),
        (Object::Files, Settles::Handover | Settles::Order) => first(&[Point::End, Point::Host]),
        (Object::Reply, Settles::Handover | Settles::Order) => first(&[Point::End]),
        (Object::Commands, Settles::Action) => first(&[Point::Call]),
        (Object::Commands, _) => first(&[Point::CallHook, Point::After]),
        (Object::Access | Object::Files, Settles::Action) => first(&[Point::Process]),
        (Object::Access, _) => first(&[Point::CallHook]),
        (Object::Reply, Settles::Action) => None,
    }
}

/// The point that enforces this rule. Guidance has none: nothing enforces it.
pub fn place(rule: &Rule, points: &Points) -> Option<Point> {
    match rule.outcome() {
        Outcome::Guidance => None,
        _ => point_for(rule.object, rule.settles, points),
    }
}

/// One agent of the study and the points its documentation gives it, with the agent's default settings.
#[derive(Debug, Clone, Deserialize)]
pub struct Agent {
    #[serde(rename = "ref")]
    pub reference: String,
    pub id: String,
    pub name: String,
    pub points: Points,
    /// The setting that lifts the limit on refusals at the end of a turn, if the agent has a limit and documents one.
    pub cap_lifted_by: Option<String>,
}

/// The study's 27 agents, by id. The file is generated from the study's data by `data/points.py`.
pub fn agents() -> &'static BTreeMap<String, Agent> {
    static AGENTS: OnceLock<BTreeMap<String, Agent>> = OnceLock::new();
    AGENTS.get_or_init(|| {
        let list: Vec<Agent> = serde_json::from_str(include_str!("../data/points.json")).expect("points.json is generated");
        list.into_iter().map(|a| (a.id.clone(), a)).collect()
    })
}
