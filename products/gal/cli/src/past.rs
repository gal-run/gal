//! `gal try --past`: what your rules would have done in your own last days.
//!
//! When what a rule forbids is rare, most of what it refuses can be fine, however careful it is (Theorem 18 of the paper on enforcement). Nobody sees that in the
//! rule. The work that is already done shows it: Claude Code and Codex keep a list of each session on this computer. gal reads what they did here, asks the rules about
//! each action, one after the other, and shows where they would have stepped in.
//!
//! It starts nothing of what it reads, asks no model, keeps nothing and sends nothing.

use crate::agent::Agent;
use crate::apply::{self, count, label, Plan};
use crate::follow;
use crate::form::{self, Event, Item};
use crate::record::Record;
use crate::table::{clean, colour, paint};
use crate::watch;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};

/// So many actions are asked about, the newest ones.
pub const MOST: usize = 3_000;
/// So much is shown of the actions that a rule would have stopped.
const SHOWN: usize = 3;
const WIDE: usize = 110;
/// The threads that ask at the same time.
const AT_ONCE: usize = 8;

/// One thing that an agent did, as it would tell it to `gal follow`.
pub struct Did {
    pub at: i64,
    pub call: Value,
}

/// Where a rule would have stepped in.
pub struct Stopped {
    pub agent: Agent,
    pub at: i64,
    /// What the agent did there, in one line.
    pub what: String,
}

#[derive(Default)]
pub struct Past {
    pub did: usize,
    pub sessions: usize,
    /// For each rule that would have stepped in, by its number, the newest one first.
    pub stopped: BTreeMap<usize, Vec<Stopped>>,
    /// So many rules can't be asked: a program or another agent decides them, or they are about the end of the work.
    pub left: usize,
    /// So many more were done before these, too many to ask about.
    pub more: usize,
}

/// Can gal ask this one about something that is over?
fn can_ask(item: &Item) -> bool {
    let by_a_program = item.then.values().chain(item.when.values()).any(form::names_a_program) || item.when.contains_key("program") || item.is_by_a_program();
    !by_a_program && !item.is_at_the_end() && item.is_judged().is_none()
}

/// What an action was, for a person: a command, or a tool and what it was about. A file is named as seen from the project's folder. Of a long command, a person sees
/// the part that a rule is about, and behind a command that doesn't name the file, which one it is.
fn told(root: &Path, call: &Value, about: Option<&Event>) -> String {
    let text = |key: &str| call["tool_input"][key].as_str();
    let what = match call["tool_name"].as_str().unwrap_or_default() {
        "Bash" => text("command").unwrap_or_default().to_string(),
        tool => {
            let about = ["file_path", "notebook_path", "path", "url", "pattern"].iter().find_map(|key| text(key)).unwrap_or_default();
            format!("{tool} {}", Path::new(about).strip_prefix(root).map_or(about.into(), |inside| inside.to_string_lossy()))
        }
    };
    let short = |text: &str, wide: usize| if text.chars().count() > wide { text.chars().take(wide - 1).chain(['…']).collect() } else { text.to_string() };
    let one_line = |text: &str| clean(&text.split_whitespace().collect::<Vec<_>>().join(" "));
    let line = one_line(&what);
    let part = about.and_then(|e| Some((e.effect.as_deref()?, one_line(e.target.as_deref()?))));
    match part {
        Some(("run", part)) if short(&line, WIDE) != line => format!("… {}", short(&part, WIDE - 2)),
        Some((effect, part)) if effect != "run" && !short(&line, WIDE).contains(&part) => format!("{}  ({part})", short(&line, WIDE.saturating_sub(part.chars().count() + 4).max(WIDE / 2))),
        _ => short(&line, WIDE),
    }
}

/// Does this with each of them, several at the same time, and gives the answers in the same order.
fn at_once<A: Sync, B: Send>(all: &[A], one: impl Fn(&A) -> B + Sync) -> Vec<B> {
    let next = AtomicUsize::new(0);
    let step = || {
        let n = next.fetch_add(1, Ordering::Relaxed);
        Some((n, one(all.get(n)?)))
    };
    let work = || std::iter::from_fn(step).collect::<Vec<_>>();
    let mut out: Vec<(usize, B)> = std::thread::scope(|scope| {
        let threads: Vec<_> = (0..AT_ONCE.min(all.len())).map(|_| scope.spawn(work)).collect();
        threads.into_iter().flat_map(|thread| thread.join().expect("a thread of ours")).collect()
    });
    out.sort_by_key(|(n, _)| *n);
    out.into_iter().map(|(_, b)| b).collect()
}

/// Asks these rules about what the agents did in this project in the last days, about the newest `most` actions if there are more.
pub fn seen(root: &Path, items: &[Item], agents: &[Agent], days: u64, most: usize) -> Result<Past, String> {
    let since = watch::now() - (days * 86_400) as i64;
    let mut out = Past { left: items.iter().filter(|i| i.then.contains_key("decide") && !can_ask(i)).count(), ..Past::default() };
    // The number of each rule in the file stays with it. One whose first day hasn't come is asked too: this shows what it would stop then.
    let (numbers, rules): (Vec<usize>, Vec<Item>) = items.iter().enumerate().filter(|(_, item)| item.then.contains_key("decide") && can_ask(item)).map(|(n, item)| (n, Item { from: None, ..item.clone() })).unzip();
    let lists: Vec<(Agent, PathBuf)> = agents.iter().flat_map(|agent| watch::lists(*agent, root, since).into_iter().map(|(_, list)| (*agent, list))).collect();
    let read = at_once(&lists, |(agent, list)| watch::session(*agent, list, root, since));
    let mut all: Vec<(Agent, Vec<Did>)> = lists.iter().map(|(agent, _)| *agent).zip(read).collect();
    // Of too many, the oldest ones aren't asked about.
    let mut times: Vec<i64> = all.iter().flat_map(|(_, did)| did.iter().map(|one| one.at)).collect();
    times.sort_unstable_by(|a, b| b.cmp(a));
    if let Some(from) = times.get(most) {
        all.iter_mut().for_each(|(_, did)| did.retain(|one| one.at > *from));
    }
    all.retain(|(_, did)| !did.is_empty());
    (out.sessions, out.did) = (all.len(), all.iter().map(|(_, did)| did.len()).sum());
    out.more = times.len() - out.did;
    if rules.is_empty() || all.is_empty() {
        return Ok(out);
    }
    // An agent whose own settings hold a rule lets pass what nobody can see. Then gal does the same.
    let record = Record::read(root)?;
    let helps = agents.iter().map(|agent| Ok((*agent, Plan::new(root, &rules, *agent, &record)?.helps().clone()))).collect::<Result<BTreeMap<Agent, BTreeSet<usize>>, String>>()?;
    let asks = |agent: &Agent| follow::Past { root, agent: *agent, items: &rules, helps: &helps[agent] };
    let looks_back = rules.iter().any(Item::looks_back);
    let mut each: Vec<(Agent, &Did, Vec<form::State>)> = Vec::new();
    for (agent, did) in &all {
        let it = asks(agent);
        let events = if looks_back { at_once(did, |one| it.events(&one.call)) } else { vec![Vec::new(); did.len()] };
        each.extend(did.iter().zip(it.states(&events)).map(|(one, states)| (*agent, one, states)));
    }
    let against = at_once(&each, |(agent, one, states)| asks(agent).against(&one.call, states));
    for ((agent, one, _), by) in each.iter().zip(against) {
        for (n, about) in by {
            out.stopped.entry(numbers[n]).or_default().push(Stopped { agent: *agent, at: one.at, what: told(root, &one.call, about.as_ref()) });
        }
    }
    out.stopped.values_mut().for_each(|all| all.sort_by_key(|one| std::cmp::Reverse(one.at)));
    Ok(out)
}

/// The newest ones that differ. What came again is shown once.
pub fn newest(all: &[Stopped], most: usize) -> Vec<&Stopped> {
    let mut out: Vec<&Stopped> = Vec::new();
    for one in all {
        if out.len() < most && !out.iter().any(|other| other.what == one.what) {
            out.push(one);
        }
    }
    out
}

impl Past {
    pub fn times(&self) -> usize {
        self.stopped.values().map(Vec::len).sum()
    }

    /// In one sentence: how much was done, and how often the rules would have stepped in.
    pub fn in_short(&self, days: u64) -> String {
        let days = count(days as usize, "day");
        let done = match self.more {
            0 => format!("In the last {days} your agents did {} here, in {}.", count(self.did, "thing"), count(self.sessions, "session")),
            more => format!("In the last {days} your agents did {} here. gal asked about the newest {}, in {}.", count(self.did + more, "thing"), self.did, count(self.sessions, "session")),
        };
        match self.times() {
            0 => format!("{done} None of these rules would have stepped in."),
            n => format!("{done} These rules would have stepped in {}.", times(n)),
        }
    }

    fn list(&self, items: &[Item]) -> String {
        let mut all: Vec<_> = self.stopped.iter().collect();
        all.sort_by_key(|(n, stopped)| (std::cmp::Reverse(stopped.len()), **n));
        let mut out = String::new();
        for (n, stopped) in all {
            out += &format!("\n{}  {}\n", clean(&label(&items[*n])), paint(&times(stopped.len()), "2", colour()));
            let shown = newest(stopped, SHOWN);
            let who = |one: &Stopped| format!("{}, {}", one.agent.name(), watch::told(one.at));
            let wide = shown.iter().map(|one| who(one).chars().count()).max().unwrap_or_default();
            shown.iter().for_each(|one| out += &format!("    {:wide$}   {}\n", who(one), one.what));
            let more = stopped.iter().filter(|one| !shown.iter().any(|other| other.what == one.what)).count();
            if more > 0 {
                out += &format!("    and {more} more\n");
            }
        }
        out
    }
}

pub fn times(n: usize) -> String {
    match n {
        1 => "once".into(),
        2 => "twice".into(),
        n => format!("{n} times"),
    }
}

/// `gal try --past`
pub fn tells(folder: &Path, asked: &[Agent], days: u64) -> Result<(String, i32), String> {
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let (_, items) = apply::items(&root).ok_or(format!("there is no {} here. Write one first, or start with gal suggest", form::FILE))?.map_err(|why| format!("{}: {why}", form::FILE))?;
    let agents: Vec<Agent> = [Agent::Claude, Agent::Codex].into_iter().filter(|a| asked.is_empty() || asked.contains(a)).collect();
    if agents.is_empty() {
        return Err("only Claude Code and Codex keep a list of what they did that gal can read".into());
    }
    let past = seen(&root, &items, &agents, days, MOST)?;
    let mut out = format!("{}\n", paint(&clean(&crate::scan::project(&root)), "1", colour()));
    if past.did == 0 {
        let names: Vec<&str> = agents.iter().map(|a| a.name()).collect();
        return Ok((out + &format!("{} did nothing here in the last {}, or not on this computer.\n", names.join(" and "), count(days as usize, "day")), 0));
    }
    out += &format!("{}\n{}", past.in_short(days), past.list(&items));
    if past.times() > 0 {
        out += &format!("\nWas that right? A rule that stops good work is soon switched off. Change it in {}, and ask again.\n", form::FILE);
    }
    if items.iter().any(|i| i.is_control() && i.looks_at_requests()) {
        out += "\nWhat you asked for isn't replayed, so a rule about your requests isn't seen to step in here.\n";
    }
    if past.left > 0 {
        out += &format!("\n{} asked: a program or another agent decides, or it is about the end of the work.\n", if past.left == 1 { "1 rule wasn't".into() } else { format!("{} rules weren't", past.left) });
    }
    Ok((out, 0))
}
