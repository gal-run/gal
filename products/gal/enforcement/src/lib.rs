//! What questions E004 to E006 of the enforcement research found, as code.
//!
//! * [`rules`]: the rule document, and what each rule is (E005).
//! * [`points`]: the one place that can enforce each rule, per agent (E004).
//! * [`gate`]: the decisions before a command and at the end of a turn (E006).
//! * [`claude`]: the settings that make Claude Code call the gate (E006).
//!
//! The library prints nothing and has no network code. A gate that cannot decide refuses.

pub mod claude;
pub mod gate;
pub mod points;
pub mod rules;
mod run;
mod state;
