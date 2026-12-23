//! The report on a terminal: two tables and a list, in a window of 80 by 24.

use crate::report::{Agent, Answer, Report, Row};
use std::io::IsTerminal;

/// What fits beside the names, and what fits above the end of the window: fewer rows when there are two tables.
const AGENTS: usize = 3;
const ROWS: usize = 6;
const ROWS_OF_TWO: (usize, usize) = (4, 2);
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
pub fn mark(answer: &str, shade: &str, colour: bool) -> String {
    match (colour, shade) {
        (false, _) => answer.to_string(),
        (true, "") => format!("  {answer}"),
        (true, _) => format!("{} {answer}", paint("\u{25cf}", shade, true)),
    }
}

/// A command to type.
pub fn command(text: &str, colour: bool) -> String {
    paint(text, "1", colour)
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

/// The first line of a table: the question, and the agents.
pub fn head(title: &str, agents: &[&str], colour: bool) -> String {
    let start = if colour { "  " } else { "" };
    let names: String = agents.iter().map(|a| format!("{:<CELL$}", format!("{start}{}", cut(a, CELL - 1 - start.len())))).collect();
    format!("{}{}\n", paint(&format!("{title:<NAME$}"), "1", colour), names.trim_end())
}

/// One line of a table: a name, and a word with the colour of its dot for each agent.
pub fn row(name: &str, cells: impl Iterator<Item = (String, &'static str)>, colour: bool) -> String {
    let cells: String = cells.map(|(word, shade)| mark(&word, shade, colour) + &" ".repeat(CELL.saturating_sub(word.len() + if colour { 2 } else { 0 }))).collect();
    format!("  {:<width$}{}\n", cut(name, NAME - 3), cells.trim_end(), width = NAME - 2)
}

fn table(title: &str, rows: &[Row], agents: &[Agent], most: usize, colour: bool) -> String {
    let mut out = head(title, &agents.iter().map(|a| a.name.as_str()).collect::<Vec<_>>(), colour);
    for line in rows.iter().take(most) {
        let name = if line.files > 1 { format!("{} ({})", line.name, line.files) } else { line.name.clone() };
        let answers = agents.iter().map(|a| line.agents[&a.id].answer);
        out += &row(&name, answers.map(|a| (a.word().to_string(), shade(a))), colour);
    }
    if rows.len() > most {
        out += &format!("  and {} more\n", rows.len() - most);
    }
    out
}

/// `all` prints every row and every fix, however long that is.
pub fn render(report: &Report, all: bool, colour: bool) -> String {
    let two = !report.arrives.is_empty() && !report.holds.is_empty();
    let (rows, locks) = if all { (usize::MAX, usize::MAX) } else if two { ROWS_OF_TWO } else { (ROWS, ROWS) };
    let fixes = if all { usize::MAX } else { FIXES };
    let width = if all { usize::MAX } else { 76 };
    let mut out = paint(&cut(&report.project, 78), "1", colour) + "\n\n";
    if report.arrives.is_empty() && report.holds.is_empty() && report.fixes.is_empty() {
        return out + "Nothing is written for a coding agent here yet.\n\nStart with a file named AGENTS.md: how to build and test, what to leave alone.\nThen: gal scan\n";
    }
    let agents: Vec<Agent> = report.agents.iter().take(AGENTS).cloned().collect();
    if !report.arrives.is_empty() {
        out += &(table("Does it arrive?", &report.arrives, &agents, rows, colour) + "\n");
    }
    if !report.holds.is_empty() {
        out += &(table("Does it hold?", &report.holds, &agents, locks, colour) + "\n");
    }
    if all {
        // Why an answer isn't a plain yes or no.
        let why = |row: &Row, a: &Agent| row.agents[&a.id].why.as_ref().filter(|_| row.agents[&a.id].answer == Answer::Partly).map(|w| format!("  {}, {}: {}\n", a.name, clean(&row.name), clean(w)));
        let notes: String = report.arrives.iter().chain(&report.holds).flat_map(|row| report.agents.iter().filter_map(move |a| why(row, a))).collect();
        if !notes.is_empty() {
            out += &format!("Why partly\n{notes}\n");
        }
    }
    // The rest of the window belongs to what to do.
    if report.fixes.is_empty() {
        out += &format!("{}\n", mark("Nothing to fix.", "32", colour));
        // A limit that nobody can change here still has a reason.
        if !all && report.arrives.iter().any(|row| agents.iter().any(|a| row.agents[&a.id].answer == Answer::Partly)) {
            out += "Why partly: gal scan --all\n";
        }
    } else {
        out += &format!("{}\n", paint(&format!("{} to fix", report.fixes.len()), "1", colour));
        for fix in report.fixes.iter().take(fixes) {
            // A command that is cut can't be typed.
            let todo = if fix.is_command { command(&clean(&fix.todo), colour) } else { cut(&fix.todo, width - 2) };
            out += &format!("  {}\n    {todo}\n", cut(&fix.what, width));
        }
        if report.fixes.len() > fixes {
            out += &format!("  and {} more: gal scan --all\n", report.fixes.len() - fixes);
        }
    }
    if report.agents.len() > AGENTS {
        let rest: Vec<&str> = report.agents[AGENTS..].iter().map(|a| a.name.as_str()).collect();
        out += &format!("Also here: {}\n", cut(&rest.join(", "), 68));
    }
    if !report.agents_found {
        out += "No agent was found here, so these are the two that gal can lock.\n";
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Study 017, needs C1 and C2: a colour is only ever on a dot, and without colours the same words are there.
    #[test]
    fn words_keep_the_colour_of_the_terminal() {
        for (word, answer) in [("yes", Answer::Yes), ("no", Answer::No), ("partly", Answer::Partly), ("unknown", Answer::Unknown)] {
            let cell = |colour| row("Rules", [(word.to_string(), shade(answer))].into_iter(), colour);
            let seen = cell(true);
            let dots = ["32", "31", "33"].map(|code| format!("\x1b[{code}m\u{25cf}\x1b[0m"));
            let bare = dots.iter().fold(seen.clone(), |text, dot| text.replace(dot.as_str(), "\u{25cf}"));
            assert!(!bare.contains('\x1b'), "a word has a colour of its own: {seen:?}");
            assert!(cell(false).contains(word) && seen.contains(word), "{word} is missing without its colour");
        }
        assert_eq!(command("gal scan", true), "\x1b[1mgal scan\x1b[0m");
    }
}
