//! The report on a terminal: a table and a list, in a window of 80 by 24.

use crate::report::{Agent, Answer, Report, Row};
use std::io::IsTerminal;

/// What fits beside the names, and what fits above the end of the window.
const AGENTS: usize = 3;
const ROWS: usize = 6;
const FIXES: usize = 3;
const NAME: usize = 34;
const CELL: usize = 15;

/// Colours only on a terminal, and not when the person turned them off.
pub fn colour() -> bool {
    std::io::stdout().is_terminal() && std::env::var_os("NO_COLOR").is_none_or(|v| v.is_empty())
}

pub fn paint(text: &str, code: &str, colour: bool) -> String {
    if colour { format!("\x1b[{code}m{text}\x1b[0m") } else { text.to_string() }
}

/// An answer, with a dot in its colour before it. The words keep the colour that the terminal's own text has: the plain colours of eight terminals are too
/// light or too dark to read in all eight of them (study 017).
fn mark(answer: &str, shade: &str, colour: bool) -> String {
    match (colour, shade) {
        (false, _) => answer.to_string(),
        (true, "") => format!("  {answer}"),
        (true, _) => format!("{} {answer}", paint("\u{25cf}", shade, true)),
    }
}

/// Text from the folder, without what could steer the terminal.
pub fn clean(text: &str) -> String {
    text.chars().flat_map(|c| if c.is_control() || ('\u{202a}'..='\u{202e}').contains(&c) || ('\u{2066}'..='\u{2069}').contains(&c) { c.escape_unicode().collect() } else { vec![c] }).collect()
}

/// Clean text, cut to a width.
fn cut(text: &str, width: usize) -> String {
    let text = clean(text);
    if text.chars().count() <= width { text } else { text.chars().take(width - 1).collect::<String>() + "\u{2026}" }
}

fn shade(answer: Answer) -> &'static str {
    match answer {
        Answer::Yes => "32",
        Answer::No => "31",
        Answer::Partly => "33",
        Answer::Unknown => "",
    }
}

/// What you wrote, one line each, and the answer of each agent.
pub fn table(title: &str, rows: &[Row], agents: &[Agent], most: usize, colour: bool) -> String {
    // Room for the dot, so that the agent's name stands over the word.
    let dot = if colour { 2 } else { 0 };
    let names: String = agents.iter().map(|a| format!("{:<CELL$}", " ".repeat(dot) + &cut(&a.name, CELL - 1 - dot))).collect();
    let mut out = format!("{}{}\n", paint(&format!("{:<NAME$}", title), "1", colour), names.trim_end());
    for row in rows.iter().take(most) {
        let name = if row.files > 1 { format!("{} ({})", row.name, row.files) } else { row.name.clone() };
        let answers = agents.iter().map(|a| row.agents[&a.id].answer);
        let cells: String = answers.map(|a| mark(a.word(), shade(a), colour) + &" ".repeat(CELL - dot - a.word().len())).collect();
        out += &format!("  {:<width$}{}\n", cut(&name, NAME - 3), cells.trim_end(), width = NAME - 2);
    }
    if rows.len() > most {
        out += &format!("  and {} more\n", rows.len() - most);
    }
    out
}

/// `all` prints every row and every fix, however long that is.
pub fn render(report: &Report, all: bool, colour: bool) -> String {
    let (rows, fixes) = if all { (usize::MAX, usize::MAX) } else { (ROWS, FIXES) };
    let width = if all { usize::MAX } else { 76 };
    let mut out = paint(&cut(&report.project, 78), "1", colour) + "\n\n";
    if report.arrives.is_empty() && report.fixes.is_empty() {
        return out + "Nothing is written for a coding agent here yet.\n\nStart with a file named AGENTS.md: how to build and test, what to leave alone.\nThen: gal scan\n";
    }
    let agents: Vec<Agent> = report.agents.iter().take(AGENTS).cloned().collect();
    if !report.arrives.is_empty() {
        out += &(table("Does it arrive?", &report.arrives, &agents, rows, colour) + "\n");
    }
    // Why an answer isn't a plain yes or no.
    let why = |row: &Row, a: &Agent| row.agents[&a.id].why.as_ref().filter(|_| row.agents[&a.id].answer == Answer::Partly).map(|w| format!("  {}, {}: {}\n", a.name, clean(&row.name), clean(w)));
    let named = if all { &report.agents } else { &agents };
    let notes: Vec<String> = report.arrives.iter().flat_map(|row| named.iter().filter_map(move |a| why(row, a))).collect();
    if all && !notes.is_empty() {
        out += &format!("Why partly\n{}\n", notes.concat());
    }
    // The rest of the window belongs to what to do.
    if report.fixes.is_empty() {
        out += &format!("{}\n", mark("Nothing to fix.", "32", colour));
    } else {
        out += &format!("{}\n", paint(&format!("{} to fix", report.fixes.len()), "1", colour));
        for fix in report.fixes.iter().take(fixes) {
            // A command that is cut can't be typed.
            let todo = if fix.is_command { paint(&clean(&fix.todo), "1", colour) } else { cut(&fix.todo, width - 2) };
            out += &format!("  {}\n    {todo}\n", cut(&fix.what, width));
        }
        if report.fixes.len() > fixes {
            out += &format!("  and {} more: gal scan --all\n", report.fixes.len() - fixes);
        }
    }
    if !report.gone.is_empty() {
        out += &format!("{}\n", paint("Is this still right?", "1", colour));
        for one in report.gone.iter().take(fixes) {
            let now = one.now.as_ref().map_or("deleted on".into(), |new| format!("{} since", clean(new)));
            out += &format!("  {}\n    {now} {} ({})\n", cut(&format!("{}, line {}, names {}", one.files.join(" and "), one.line, one.name), width), one.day, one.commit);
        }
        if report.gone.len() > fixes {
            out += &format!("  and {} more: gal scan --all\n", report.gone.len() - fixes);
        }
    }
    // A limit that nobody can change here still has a reason.
    match notes.as_slice() {
        [one] if !all => out += &format!("Why partly\n{one}"),
        [_, ..] if !all => out += "Why partly: gal scan --all\n",
        _ => {}
    }
    if report.agents.len() > AGENTS {
        let rest: Vec<&str> = report.agents[AGENTS..].iter().map(|a| a.name.as_str()).collect();
        out += &format!("Also here: {}\n", cut(&rest.join(", "), 68));
    }
    if !report.agents_found {
        out += "No agent was found here, so these are two that many people use.\n";
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::report::Cell;

    /// Study 017, needs C1 and C2: a colour is only ever on a dot, and without colours the same words are there.
    #[test]
    fn words_keep_the_colour_of_the_terminal() {
        for answer in [Answer::Yes, Answer::No, Answer::Partly, Answer::Unknown] {
            let agents = [Agent { id: "a".into(), name: "A".into() }];
            let rows = [Row { name: "Rules".into(), files: 1, agents: [("a".to_string(), Cell { answer, why: None })].into() }];
            let line = |colour| table("", &rows, &agents, 1, colour).lines().nth(1).unwrap().to_string();
            let seen = line(true);
            let bare = ["32", "31", "33"].iter().fold(seen.clone(), |text, code| text.replace(&format!("\x1b[{code}m\u{25cf}\x1b[0m"), "\u{25cf}"));
            assert!(!bare.contains('\x1b'), "a word has a colour of its own: {seen:?}");
            assert!(line(false).contains(answer.word()) && seen.contains(answer.word()), "{} is missing without its colour", answer.word());
        }
    }
}
