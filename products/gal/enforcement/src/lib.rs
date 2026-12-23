//! What question 007 of the configuration research and questions E004 to E006 of the enforcement research found, as code.
//!
//! * [`rules`]: the rule document, and what each rule is (E005).
//! * [`points`]: the one place that can enforce each rule, per agent (E004).
//! * [`gate`]: the decisions before a command and at the end of a turn (E006).
//! * [`claude`]: the settings that make Claude Code call the gate (E006).
//! * [`lock`]: closes a path with one small settings file for each agent (007 and 015).
//! * [`access`]: one rule about a file or folder, held by the agent's own rules and its own sandbox (007).
//!
//! The library prints nothing and has no network code. A gate that cannot decide refuses.

pub mod access;
pub mod claude;
pub mod gate;
pub mod lock;
pub mod points;
pub mod rules;
mod run;
mod state;
