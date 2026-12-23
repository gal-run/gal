//! `gal scan`: which agent configuration files a folder holds, and the half of each that question 001 gives it.
//!
//! Question 001 (`../../../research/agent-configuration/001-what-is-it-called`) proposes "agent configuration" in two halves: guidance, which the model
//! reads and can ignore, and controls, which the harness enforces. Its registry names, for 27 coding agents, the file each one's documentation
//! says it reads. This crate lists a folder's files against that registry and nothing more.
//!
//! - [`walk`]: a bounded, read-only walk of a folder. It reads names and sizes. It never opens a file.
//! - [`recognize`]: the files this scanner knows as an agent's configuration.
//! - [`registry`]: the study's registry (pinned by hash), the half it gives each file, and the report.
//!
//! A half comes only from the registry. A file the registry does not name has no half and is reported as "not coded in 001". A file listed here
//! is a file an agent's documentation names; it does not show that the agent loaded or followed it, and no rule reads it.

pub mod attempt;
pub mod compose;
pub mod loading;
pub mod lock;
pub mod parts;
pub mod portable;
pub mod reach;
pub mod recognize;
pub mod registry;
pub mod report;
pub mod scan;
pub mod send;
pub mod standards;
pub mod table;
pub mod walk;
