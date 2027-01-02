//! `gal`: what a project wrote for its coding agents, whether it arrives at them, and one file that arrives at all of them.
//!
//! - [`scan`], [`report`]: `gal scan`. It reads names and sizes with [`walk`], knows the files of 27 agents from the study's [`registry`] (question 001), and says
//!   what each agent gets. A file that the registry doesn't name has no half and is reported as "not coded in 001".
//! - [`form`]: GAL, one format for everything that configures an agent (questions 024 and 025).
//! - [`apply`], [`follow`], [`record`]: `gal apply` gives the agents what that file says, each in its own way.
//! - [`suggest`]: `gal suggest` turns lines that people wrote into rules that hold (question E007).
//! - [`ask`]: `gal ask` works out the question for one request, and an agent carries it out (question 031).
//! - [`watch`]: whether gal was asked whenever an agent worked here.
//! - [`check`]: `gal check` asks the same rules about a change, where it is merged.
//! - [`memory`]: what a group remembers, in a repository of its own (question H003), and `gal remember`.
//! - [`send`]: `gal send` shows the report to a team.

#![forbid(unsafe_code)]

pub mod agent;
pub mod apply;
pub mod ask;
pub mod check;
pub mod company;
pub mod compose;
mod cursor;
pub mod evaluation;
pub mod export;
pub mod find;
pub mod finish;
pub mod follow;
pub mod form;
pub mod loading;
mod everything;
mod gone;
mod guide;
mod managed;
pub mod memory;
pub mod numbers;
pub mod parts;
mod past;
pub mod portable;
mod raptor;
pub mod reach;
pub mod recognize;
pub mod record;
pub mod register;
pub mod registry;
pub mod report;
mod risk;
pub mod scan;
mod second;
pub mod send;
mod servers;
mod shell;
pub mod spelling;
pub mod standards;
pub mod standin;
pub mod suggest;
pub mod table;
pub mod time;
pub mod trial;
pub mod walk;
pub mod watch;
mod worth;
