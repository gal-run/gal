//! `gal suggest --conflicts`: lines that can't both be followed (question 010, measure M45).
//!
//! An agent that meets two of them follows one. In the study it took the more local one in all 85 pairs, also when that one was out of date. Whether two sentences
//! contradict each other is a matter of meaning, so a model reads them. gal shows only lines that really stand there.

use super::{for_all, place, read_lines, Line, Project, LATE};
use crate::agent::Agent;
use crate::apply::count;
use crate::second::{self, Asked};
use crate::table::{clean, paint};
use crate::worth::{list, read};
use serde::Deserialize;
use serde_json::json;
use std::collections::BTreeMap;
use std::path::Path;

/// The files that an agent also reads in a folder of their own, for that folder.
const NESTED: [&str; 3] = ["AGENTS.md", "CLAUDE.md", "GEMINI.md"];
/// So many letters go into the question. It is one question, because two lines in two questions couldn't be seen to contradict each other.
const MOST: usize = 100_000;

const WORDS: &str = r#"People wrote lines for coding agents. Below they stand, file by file, each with its number. A file in a folder counts only in that folder, on top of the files above it. A file of rules may count only for the files that its head names.

Find every pair of lines that an agent can't both follow: in ordinary work here, doing what one of them asks breaks the other.

These are not such pairs: the same wish in other words; a general line and one that says that it is an exception to it; lines about different tools, folders, files or moments; a line that only adds to another one.

Give each pair once, and say in a few plain words what can't both be done. If there is none, give none."#;

#[derive(Deserialize)]
struct Pair {
    a_file: String,
    a_line: usize,
    b_file: String,
    b_line: usize,
    why: String,
}

pub(super) fn find(root: &Path, with: Option<Agent>, model: Option<&str>, colour: bool) -> Result<String, String> {
    let mut project = Project::read(root)?;
    // Not under .claude: the root file there is read anyway, and worktrees there are copies of the project.
    let nested: Vec<&String> = project.files.iter().filter(|f| f.rsplit_once('/').is_some_and(|(folder, name)| NESTED.contains(&name) && !folder.split('/').any(|part| part == ".claude"))).collect();
    project.lines = read_lines(root, for_all(&project.files).chain(nested.iter().map(|f| f.to_string())));
    let letters: usize = project.lines.iter().map(|line| line.text.len() + 8).sum();
    if letters > MOST {
        return Err(format!("the lines for agents here have {letters} letters, and one question takes {MOST}"));
    }
    let mut question = String::new();
    for (n, line) in project.lines.iter().enumerate() {
        if n == 0 || project.lines[n - 1].file != line.file {
            let folder = nested.iter().find(|f| ***f == line.file).and_then(|f| f.rsplit_once('/'));
            question.push_str(&folder.map_or_else(|| format!("\n{}\n", line.file), |(folder, _)| format!("\n{} (only in {folder})\n", line.file)));
        }
        question.push_str(&format!("{}: {}\n", line.number, line.text));
    }
    let agent = project.reader(with, None)?;
    let text = json!({ "type": "string" });
    let number = json!({ "type": "integer" });
    let shape = list("conflicts", json!({ "a_file": text, "a_line": number, "b_file": text, "b_line": number, "why": text }));
    let (said, cost) = second::answer(agent, &Asked { words: WORDS, shape: &shape, model, most: LATE }, &question)?;
    // Only pairs of two lines that stand there, each pair once, in the order of the files.
    let at = |file: &str, number: usize| project.lines.iter().position(|line| line.file == file && line.number == number);
    let mut pairs = BTreeMap::new();
    for one in read::<Pair>(&said, "conflicts")? {
        if let (Some(a), Some(b)) = (at(&one.a_file, one.a_line), at(&one.b_file, one.b_line)) {
            if a != b {
                pairs.entry((a.min(b), a.max(b))).or_insert_with(|| one.why.chars().take(200).collect::<String>());
            }
        }
    }
    let asked = format!("Asked {}{}.\n", agent.name(), cost.map_or(String::new(), |c| format!(", ${c:.2} at list prices")));
    Ok(show(&project.lines, &pairs, &crate::scan::project(root), colour) + &paint(&asked, "2", colour))
}

fn show(lines: &[Line], pairs: &BTreeMap<(usize, usize), String>, name: &str, colour: bool) -> String {
    let mut out = format!("{}\n", paint(&clean(name), "1", colour));
    if pairs.is_empty() {
        out.push_str("No two lines contradict each other, as far as a model can tell.\n\n");
        return out;
    }
    out.push_str(&format!("{} of lines can't both be followed.\n\n", count(pairs.len(), "pair")));
    for (n, ((a, b), why)) in pairs.iter().enumerate() {
        out.push_str(&format!("{:>2}  {}\n    {}\n    {}\n\n", n + 1, place(&lines[*a]), place(&lines[*b]), paint(&clean(why), "2", colour)));
    }
    out.push_str("Keep what you mean and change the other. A model reads them, so it can be wrong.\n");
    out
}
