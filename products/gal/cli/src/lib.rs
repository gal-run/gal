//! `gal`: what a project wrote for its coding agents, whether it arrives at them, and one file that arrives at all of them.
//!
//! - [`scan`], [`report`]: `gal scan`. It reads names and sizes with [`walk`], knows the files of 27 agents from the study's [`registry`] (question 001), and says
//!   what each agent gets. A file that the registry doesn't name has no half and is reported as "not coded in 001".
//! - [`form`]: GAL, one format for everything that configures an agent (questions 024 and 025).
//! - [`apply`], [`follow`], [`record`]: `gal apply` gives the agents what that file says, each in its own way.
//! - [`send`]: `gal send` shows the report to a team.

#![forbid(unsafe_code)]

pub mod apply;
pub mod compose;
pub mod follow;
pub mod form;
pub mod loading;
mod managed;
pub mod parts;
pub mod portable;
pub mod reach;
pub mod recognize;
pub mod record;
pub mod registry;
pub mod report;
pub mod scan;
pub mod send;
mod servers;
mod shell;
pub mod spelling;
pub mod standards;
pub mod table;
pub mod walk;
