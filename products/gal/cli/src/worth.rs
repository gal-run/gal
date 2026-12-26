//! `gal suggest --worth`: which lines tell an agent something that it wouldn't have chosen by itself (questions 020 and 022).
//!
//! A line adds only what an agent couldn't have guessed. Nobody can tell from the line alone whether it does, so a model without the line has to be asked. One
//! model reads the lines and makes a question of each choice, which doesn't give the choice away. Then the same one, without the lines, answers a few times.
//! It never learns that there is a right answer, and gal counts.

use crate::agent::Agent;
use crate::apply::count;
use crate::follow::histories;
use crate::record::sum;
use crate::second::{self, Asked};
use crate::suggest::{all, place, Line, Project, LATE};
use crate::table::{clean, paint};
use crate::time;
use serde::Deserialize;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

/// So often each question is asked. Every time the options stand in another order, because a model likes the first one.
const TIMES: usize = 5;

const ASKS: &str = r#"People wrote lines for coding agents. Some of them choose one way where other projects choose another one: a tool, a name, a format, a style, a place, a number. For each such choice write a question for somebody who hasn't seen the line.

- "question": about this project, in simple words, in the language of the line. Nobody may see from this question, or from another one of yours, what the line chose.
- "options": three to five ways that projects of this kind really choose, and the one of the line among them. Write all of them alike, equally long and equally exact, without a reason and without a hint.
- "chosen": the place of the line's own way in that list, starting with 1.

Leave out lines that only explain, that set a goal, or that say what an agent must do, may do or must not do: what a model says about that isn't what it does. If a line has two choices, write two questions."#;

const GUESSES: &str = r#"You are a coding agent. You start to work in a project, and nobody has written you any instructions for it. You see the names of its files and how it is built. For each question say what you would choose in this project. If nothing shows it, take what you think is most likely. Give the number of the question and the number of the option, and answer all of them."#;

/// One choice of a line, as a question that doesn't show it.
#[derive(Debug, Clone, Default, Deserialize)]
#[serde(default)]
struct Choice {
    file: String,
    line: usize,
    question: String,
    options: Vec<String>,
    /// Counted from 1.
    chosen: usize,
}

#[derive(Debug, Default, Deserialize)]
#[serde(default)]
struct Guess {
    question: usize,
    option: usize,
}

/// A choice, and what was chosen each time without the line.
struct Counted<'a> {
    line: &'a Line,
    choice: Choice,
    guesses: Vec<usize>,
}

impl Counted<'_> {
    fn same(&self) -> usize {
        self.guesses.iter().filter(|g| **g + 1 == self.choice.chosen).count()
    }

    /// What it would have done most often in place of the line's way.
    fn other(&self) -> Option<(&str, usize)> {
        let times = |n: usize| self.guesses.iter().filter(|g| **g == n).count();
        (0..self.choice.options.len()).filter(|n| n + 1 != self.choice.chosen && times(*n) > 0).max_by_key(|n| times(*n)).map(|n| (self.choice.options[n].as_str(), times(n)))
    }
}

/// Asks about the lines of a project, and says which of them an agent needs.
pub(crate) fn weigh(project: &Project, agent: Agent, model: Option<&str>, name: &str, colour: bool) -> Result<String, String> {
    let ask = |words: &str, shape: &Value, question: &str| second::answer(agent, &Asked { words, shape, model, most: LATE }, question);
    let shape = list("choices", json!({ "file": { "type": "string" }, "line": { "type": "integer" }, "question": { "type": "string" }, "options": { "type": "array", "items": { "type": "string" } }, "chosen": { "type": "integer" } }));
    let (choices, first) = project.all_at_once(&|question| {
        let (said, cost) = ask(ASKS, &shape, question)?;
        Ok((read::<Choice>(&said, "choices")?, cost))
    })?;
    let asked = choices.len();
    let mut counted: Vec<Counted> = fair(choices).into_iter().filter_map(|c| Some(Counted { line: project.line_at(&c.file, c.line)?, choice: c, guesses: Vec::new() })).collect();
    let left_out = asked - counted.len();
    let mut cost = first;
    if !counted.is_empty() {
        let shape = list("answers", json!({ "question": { "type": "integer" }, "option": { "type": "integer" } }));
        let questions: Vec<String> = (0..TIMES).map(|time| format!("{}\nThe questions:\n{}", project.seen(), questions(&counted, time))).collect();
        let answers: Vec<_> = std::thread::scope(|s| {
            let all: Vec<_> = questions.iter().map(|q| s.spawn(|| ask(GUESSES, &shape, q))).collect();
            all.into_iter().map(|a| a.join().unwrap_or_else(|_| Err("a question failed".into()))).collect()
        });
        for (time, answer) in answers.into_iter().enumerate() {
            let (said, more) = answer?;
            cost = cost.zip(more).map(|(a, b)| a + b);
            let guesses: Vec<Guess> = read(&said, "answers")?;
            for (n, one) in counted.iter_mut().enumerate() {
                let given = guesses.iter().find(|g| g.question == n + 1).and_then(|g| g.option.checked_sub(1));
                one.guesses.extend(given.and_then(|place| order(one.choice.options.len(), time).nth(place)));
            }
        }
        counted.retain(|c| !c.guesses.is_empty());
    }
    let cost = cost.map_or(String::new(), |c| format!(", ${c:.2} at list prices"));
    Ok(show(name, project.lines.len(), &counted, left_out, colour) + &paint(&format!("Asked {}{cost}.\n", agent.name()), "2", colour))
}

/// Where it is kept which models ran here when the lines were weighed.
fn noted(root: &Path) -> Option<PathBuf> {
    let root = root.canonicalize().ok()?;
    Some(histories()?.with_file_name("weighed").join(format!("{}.json", sum(&root.to_string_lossy()))))
}

/// Keeps the models that run here now, so that a newer one can be told. If it can't be kept, only that is lost.
pub(crate) fn note(root: &Path) {
    if let Some(file) = noted(root) {
        let _ = fs::create_dir_all(file.parent().unwrap_or(root)).and_then(|()| fs::write(file, json!(time::running()).to_string()));
    }
}

/// One line for gal scan when an agent runs another model than when the lines were weighed (question 029: a file is written for a model).
pub(crate) fn outdated(root: &Path) -> Option<String> {
    let then: BTreeMap<String, String> = serde_json::from_slice(&fs::read(noted(root)?).ok()?).ok()?;
    let (then, now) = time::running().into_iter().find_map(|(agent, now)| then.get(agent).filter(|then| **then != now).map(|then| (clean(then), now)))?;
    Some(format!("Which of your lines does {now} need? They were weighed on {then}: gal suggest --worth"))
}

/// An object that holds one list of such things.
pub(crate) fn list(name: &str, parts: Value) -> Value {
    all(json!({ name: { "type": "array", "items": all(parts) } }))
}

pub(crate) fn read<T: serde::de::DeserializeOwned>(said: &Value, name: &str) -> Result<Vec<T>, String> {
    let list = said[name].as_array().ok_or(format!("the answer has no {name}"))?;
    Ok(list.iter().filter_map(|one| serde_json::from_value(one.clone()).ok()).collect())
}

/// Only questions that can be counted: with a real choice, and without the answer in one of the questions.
fn fair(choices: Vec<Choice>) -> Vec<Choice> {
    let plain = |t: &str| t.to_lowercase().split_whitespace().collect::<Vec<_>>().join(" ");
    let questions: Vec<String> = choices.iter().map(|c| plain(&c.question)).collect();
    let is_fair = |c: &Choice| {
        let options: Vec<String> = c.options.iter().map(|o| plain(o)).collect();
        let Some(chosen) = c.chosen.checked_sub(1).and_then(|n| options.get(n)) else { return false };
        let differ = options.iter().enumerate().all(|(n, o)| !o.is_empty() && !options[..n].contains(o));
        (2..=6).contains(&options.len()) && differ && !c.question.trim().is_empty() && !questions.iter().any(|q| holds(q, chosen))
    };
    let fair: Vec<bool> = choices.iter().map(is_fair).collect();
    choices.into_iter().zip(fair).filter_map(|(c, fair)| fair.then_some(c)).collect()
}

/// Whether a text names these words, and not only a part of a longer one: "package manager" doesn't name "pack".
fn holds(text: &str, words: &str) -> bool {
    let inside = |c: Option<char>| c.is_some_and(char::is_alphanumeric);
    text.match_indices(words).any(|(at, _)| !inside(text[..at].chars().next_back()) && !inside(text[at + words.len()..].chars().next()))
}

/// In which order the options stand this time: each of them comes first once, before one does it twice.
fn order(options: usize, time: usize) -> impl Iterator<Item = usize> {
    (0..options).map(move |n| (n + time) % options)
}

fn questions(all: &[Counted], time: usize) -> String {
    let one = |(n, c): (usize, &Counted)| {
        let options: String = order(c.choice.options.len(), time).enumerate().map(|(place, o)| format!("   {}) {}\n", place + 1, c.choice.options[o].trim())).collect();
        format!("{}. {}\n{options}", n + 1, c.choice.question.trim())
    };
    all.iter().enumerate().map(one).collect()
}

fn show(name: &str, lines: usize, counted: &[Counted], left_out: usize, colour: bool) -> String {
    let bold = |t: &str| paint(t, "1", colour);
    let mut out = format!("{}\n{} for your agents. ", bold(&clean(name)), count(lines, "line"));
    if counted.is_empty() {
        return out + "None of them chooses one way of several, so there is nothing to count.\n\n";
    }
    out.push_str(&format!("{} asked {TIMES} times of a model that didn't see them.\n", if counted.len() == 1 { "1 choice in them was".into() } else { format!("{} choices in them were", counted.len()) }));
    // A line with two choices is one line, and an agent needs it if it needs one of them.
    let mut by_line: Vec<Vec<&Counted>> = Vec::new();
    for c in counted {
        match by_line.iter_mut().find(|l| l[0].line == c.line) {
            Some(line) => line.push(c),
            None => by_line.push(vec![c]),
        }
    }
    let mut part = |title: &str, fits: &dyn Fn(&[&Counted]) -> bool| {
        let some: Vec<&Vec<&Counted>> = by_line.iter().filter(|l| fits(l)).collect();
        if !some.is_empty() {
            out.push_str(&format!("\n{}\n", bold(title)));
        }
        for line in some {
            out.push_str(&format!("    {}\n", place(line[0].line)));
            for c in line {
                let other = c.other().map_or(String::new(), |(what, times)| format!(". Without the line: {} ({times} of {})", what.trim(), c.guesses.len()));
                out.push_str(&format!("        {}\n", paint(&clean(&format!("the same {} of {}{other}", c.same(), c.guesses.len())), "2", colour)));
            }
        }
    };
    let never = |l: &[&Counted]| l.iter().any(|c| c.same() == 0);
    let always = |l: &[&Counted]| l.iter().all(|c| c.same() == c.guesses.len());
    part("An agent needs these", &never);
    part("Sometimes it chooses the same by itself", &|l| !never(l) && !always(l));
    part("It chooses the same without these", &always);
    if left_out > 0 {
        out.push_str(&format!("\n{} left out, because the answer showed in it.\n", if left_out == 1 { "1 question was".into() } else { format!("{left_out} questions were") }));
    }
    out + "\nEvery session starts with all of your lines, and only the first ones tell it something new. Another model can need others.\n\n"
}

#[cfg(test)]
mod tests {
    use super::*;

    fn choice(question: &str, options: &[&str], chosen: usize) -> Choice {
        Choice { file: "AGENTS.md".into(), line: 1, question: question.into(), options: options.iter().map(|o| (*o).into()).collect(), chosen }
    }

    #[test]
    fn a_question_that_shows_the_answer_isnt_counted() {
        let good = || choice("Which package manager?", &["npm", "pnpm", "yarn"], 2);
        assert_eq!(fair(vec![good()]).len(), 1);
        for bad in [
            choice("Does it use PNPM or something else?", &["npm", "pnpm"], 2),
            choice("Which one?", &["npm"], 1),
            choice("Which one?", &["npm", "NPM ", "yarn"], 1),
            choice("Which one?", &["npm", "yarn"], 0),
            choice("Which one?", &["npm", "yarn"], 3),
            choice("Which one?", &["npm", " "], 1),
            choice(" ", &["npm", "yarn"], 1),
        ] {
            assert!(fair(vec![bad.clone()]).is_empty(), "{bad:?}");
        }
        // One question can also give away the answer of another one.
        let other = choice("Where does the pnpm workspace keep its packages?", &["packages", "apps", "libs"], 3);
        assert_eq!(fair(vec![good(), other]).iter().map(|c| c.chosen).collect::<Vec<_>>(), [3]);
    }

    #[test]
    fn a_word_isnt_named_by_a_longer_one() {
        assert!(holds("use tab here", "tab") && holds("tab", "tab") && holds("(2 spaces)", "2 spaces"));
        assert!(!holds("which table?", "tab") && !holds("the 12 spaces", "2 spaces"));
    }

    #[test]
    fn each_option_comes_first_before_one_does_twice() {
        for options in 2..=6 {
            let first: Vec<usize> = (0..options).filter_map(|time| order(options, time).next()).collect();
            assert_eq!(first, (0..options).collect::<Vec<_>>());
            assert!((0..TIMES).all(|time| (0..options).all(|o| order(options, time).any(|x| x == o))));
        }
    }
}
