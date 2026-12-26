//! `gal numbers`: does each number in your texts still say what its source says?
//!
//! A number that is copied by hand goes stale when the calculation runs again, and agents copy numbers by hand too. So a number can name where it comes from, in a
//! comment right after it, which the page that is shown doesn't show:
//!
//! ```markdown
//! Checking took 1.0<!--from time.json#/checking--> of 5.7<!--from time.json#/active--> hours.
//! ```
//!
//! As a check at the end of the work, no agent finishes while a number and its source differ.

use crate::finish;
use crate::follow::real;
use regex::Regex;
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::LazyLock;

const USAGE: &str = "usage: gal numbers [FILE or FOLDER ...]

Compares the numbers in your Markdown, HTML and text files with where they come from, as a comment right after a number says:

    Checking took 1.0<!--from results/time.json#/checking--> of 5.7<!--from results/time.json#/active--> hours.

The source is a file of the project, seen from the folder of the text: JSON with the way to the field, or a file that holds only the
number. A number counts as it is written, so 5.7 says 5.66. With <!--from r.json#/share as %-->, 0.175 in the source is 17.5% in
the text. Ends with 1 if a number differs, and with 2 if a source can't be read.

As a check at the end of the work: gal suggest --usual";

/// The files that can hold a comment.
const TEXTS: [&str; 6] = ["md", "markdown", "mdx", "html", "htm", "txt"];

/// The number that a text can say before a comment: -1,234.5e-6 or 17.5%.
static NUMBER: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?%?").expect("a pattern"));

/// A number that names its source.
#[derive(Debug, PartialEq)]
struct Noted {
    line: usize,
    /// As it is written, if a number stands before the comment at all.
    number: Option<String>,
    source: String,
    /// The source holds a share, and the text writes it in percent.
    percent: bool,
}

pub(crate) fn is_a_text(file: &str) -> bool {
    Path::new(file).extension().and_then(|e| e.to_str()).is_some_and(|e| TEXTS.iter().any(|t| e.eq_ignore_ascii_case(t)))
}

/// Each number with a source, outside of code: there a comment is only text.
fn noted(text: &str) -> Vec<Noted> {
    let (mut found, mut fence) = (Vec::new(), None);
    for (at, line) in text.lines().enumerate() {
        let start = line.trim_start();
        match fence {
            Some(open) => {
                fence = (!start.starts_with(open)).then_some(open);
                continue;
            }
            None => fence = ["```", "~~~"].into_iter().find(|open| start.starts_with(open)),
        }
        // After an uneven number of marks of inline code, a comment is code. A line with a single stray mark has none.
        let ticks = |part: &str| part.matches('`').count();
        let mut from = 0;
        for (open, _) in line.match_indices("<!--") {
            if open < from || (ticks(line) % 2 == 0 && ticks(&line[..open]) % 2 == 1) {
                continue;
            }
            let Some(end) = line[open..].find("-->").map(|n| open + n) else { break };
            if let Some(source) = line[open + 4..end].trim().strip_prefix("from ") {
                let (source, percent) = source.trim().strip_suffix(" as %").map_or((source.trim(), false), |s| (s.trim_end(), true));
                let number = NUMBER.find_iter(&line[from..open]).last().map(|m| {
                    // In 5-7 the line between them is no minus.
                    let joined = line[..from + m.start()].ends_with(char::is_alphanumeric);
                    m.as_str().trim_start_matches(|c| joined && (c == '-' || c == '−')).to_string()
                });
                found.push(Noted { line: at + 1, number, source: source.to_string(), percent });
            }
            from = end + 3;
        }
    }
    found
}

/// The first line of a text that names a source.
pub(crate) fn first(text: &str) -> Option<usize> {
    noted(text).first().map(|n| n.line)
}

/// Does the number, as it is written, say this value? It counts to its last digit: 5.7 says 5.66, and 5.70 doesn't.
fn says(written: &str, value: f64) -> bool {
    let plain = written.trim_end_matches('%').replace(',', "").replace('−', "-");
    let (digits, power) = plain.split_once(['e', 'E']).map_or((plain.as_str(), 0), |(d, p)| (d, p.parse().unwrap_or(0)));
    let decimals = digits.split_once('.').map_or(0, |(_, d)| d.len() as i32);
    let step = 10f64.powi(power - decimals);
    plain.parse::<f64>().is_ok_and(|n| (n - value).abs() <= step * 0.500_001 + value.abs() * 1e-12)
}

/// The value that a source holds. Only a file of the project is read, and only a number is ever told.
fn value(root: &Path, folder: &Path, source: &str) -> Result<f64, String> {
    let (file, field) = source.split_once('#').map_or((source, None), |(file, field)| (file, Some(field)));
    let path = folder.join(file);
    if !real(&path).starts_with(root) {
        return Err(format!("{file} lies outside of this folder"));
    }
    let text = fs::read_to_string(&path).map_err(|e| format!("{file} can't be read: {}", e.kind()))?;
    let found = match field {
        None => text.trim().parse().ok(),
        Some(field) => {
            let json: Value = serde_json::from_str(&text).map_err(|_| format!("{file} isn't JSON"))?;
            let at = json.pointer(field).ok_or_else(|| format!("{file} has nothing at {field}"))?;
            at.as_f64().or_else(|| at.as_str()?.trim().parse().ok())
        }
    };
    found.ok_or_else(|| format!("{source} isn't a number"))
}

/// A value without the noise of the last bits: 17.599999999999998 is 17.6.
fn round(value: f64) -> String {
    format!("{value:.11e}").parse::<f64>().unwrap_or(value).to_string()
}

/// All texts that were named, against their sources.
fn check(root: &Path, named: &[PathBuf]) -> Result<(String, i32), String> {
    let mut texts = Vec::new();
    for one in named.iter().map(|one| root.join(one)) {
        if one.is_dir() {
            // What lies with the rules is left out: an example there can hold a wrong number on purpose.
            texts.extend(finish::files(&one)?.into_iter().filter(|f| is_a_text(f) && !f.split('/').any(|part| part == ".agents")).map(|f| (one.join(f), false)));
        } else {
            texts.push((one, true));
        }
    }
    let (mut out, mut all, mut differ, mut unread) = (String::new(), 0, 0, 0);
    for (path, asked) in texts {
        let shown = path.strip_prefix(root).unwrap_or(&path).display().to_string();
        let text = match fs::read_to_string(&path) {
            Ok(text) => text,
            Err(e) if asked => return Err(format!("{shown} can't be read: {}", e.kind())),
            // In a folder, what isn't a text is left alone.
            Err(_) => continue,
        };
        for one in noted(&text) {
            all += 1;
            let problem = match (&one.number, value(root, path.parent().unwrap_or(root), &one.source)) {
                (None, _) => {
                    differ += 1;
                    format!("no number stands before the source {}", one.source)
                }
                (_, Err(why)) => {
                    unread += 1;
                    why
                }
                (Some(written), Ok(value)) => {
                    let scaled = if one.percent { value * 100.0 } else { value };
                    if says(written, scaled) {
                        continue;
                    }
                    differ += 1;
                    let percent = if one.percent { "%" } else { "" };
                    // Otherwise somebody "repairs" 17.5% into 0.175%.
                    let hint = if !one.percent && written.ends_with('%') && says(written, value * 100.0) { ". It is a share: write as % in the comment" } else { "" };
                    format!("the text says {written}, and {} says {}{percent}{hint}", one.source, round(scaled))
                }
            };
            out += &format!("{shown}:{}  {problem}\n", one.line);
        }
    }
    let numbers = |n: usize| crate::apply::count(n, "number");
    out += &match (all, differ, unread) {
        (0, ..) => "No number here names its source. Write <!--from FILE#/field--> right after one.\n".into(),
        (_, 0, 0) => format!("Checked {}: each says what its source says.\n", numbers(all)),
        _ => format!("Checked {}: {differ} with another value, {unread} without a source that can be read.\n", numbers(all)),
    };
    Ok((out, if unread > 0 { 2 } else { i32::from(differ > 0) }))
}

pub fn run(args: Vec<String>) -> i32 {
    let mut named = Vec::new();
    for arg in args {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            option if option.starts_with('-') => {
                eprintln!("gal numbers: there is no option {option}\n\n{USAGE}");
                return 2;
            }
            _ => named.push(PathBuf::from(arg)),
        }
    }
    if named.is_empty() {
        named.push(".".into());
    }
    let done = std::env::current_dir().and_then(|d| d.canonicalize()).map_err(|e| format!("can't read this folder: {}", e.kind())).and_then(|root| check(&root, &named));
    match done {
        Ok((text, code)) => {
            print!("{text}");
            code
        }
        Err(why) => {
            eprintln!("gal numbers: {why}");
            2
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_number_is_the_last_one_before_its_comment() {
        let text = "Took 1.0<!--from t.json#/a/0--> of 5.7<!-- from t.json#/b --> hours, 5-7<!--from c--> in all.\n\
                    `9<!--from x-->` and\n```\n3<!--from y-->\n```\nnone<!--from z--> and -2<!--from n as %-->\n`42`<!--from w-->, a ` alone: 8<!--from v-->";
        let is = |line, number: Option<&str>, source: &str, percent| Noted { line, number: number.map(String::from), source: source.into(), percent };
        assert_eq!(noted(text), [is(1, Some("1.0"), "t.json#/a/0", false), is(1, Some("5.7"), "t.json#/b", false), is(1, Some("7"), "c", false), is(6, None, "z", false), is(6, Some("-2"), "n", true), is(7, Some("42"), "w", false), is(7, Some("8"), "v", false)]);
    }

    #[test]
    fn a_number_counts_as_it_is_written() {
        for (written, value) in [("5.7", 5.66), ("5.7", 5.74), ("6", 5.66), ("1,234", 1234.0), ("17.5%", 17.45), ("-3", -3.2), ("−3", -3.0), ("1.5e-6", 0.000_001_52), ("108", 108.0)] {
            assert!(says(written, value), "{written} {value}");
        }
        for (written, value) in [("5.7", 5.76), ("5.70", 5.66), ("1,234", 1235.0), ("3", -3.0), ("1.5e-6", 0.000_015), ("0", 0.6)] {
            assert!(!says(written, value), "{written} {value}");
        }
    }

    #[test]
    fn a_changed_digit_or_source_names_the_line() {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path().canonicalize().unwrap();
        fs::create_dir(root.join("results")).unwrap();
        let source = |active: &str| fs::write(root.join("results/t.json"), format!(r#"{{"active": {active}, "share": 0.175}}"#)).unwrap();
        let text = |words: &str| fs::write(root.join("paper.md"), format!("# Time\n\n{words}\n")).unwrap();
        let told = || check(&root, &[".".into()]).unwrap();
        source("5.66");
        text("It took 5.7<!--from results/t.json#/active--> hours, 17.5%<!--from results/t.json#/share as %--> of them checking.");
        assert_eq!(told(), ("Checked 2 numbers: each says what its source says.\n".into(), 0));
        text("It took 5.8<!--from results/t.json#/active--> hours.");
        assert_eq!(told(), ("paper.md:3  the text says 5.8, and results/t.json#/active says 5.66\nChecked 1 number: 1 with another value, 0 without a source that can be read.\n".into(), 1));
        text("It took 5.7<!--from results/t.json#/active--> hours.");
        source("6.2");
        assert!(told().0.starts_with("paper.md:3  the text says 5.7"), "{}", told().0);
        text("17.5%<!--from results/t.json#/share-->");
        assert!(told().0.contains("It is a share: write as % in the comment"), "{}", told().0);
        for (words, why) in [("1<!--from results/t.json#/gone-->", "has nothing at /gone"), ("1<!--from none.json#/a-->", "can't be read"), ("1<!--from ../../etc/hostname-->", "lies outside of this folder")] {
            text(words);
            let (said, code) = told();
            assert!(code == 2 && said.contains(why), "{said}");
        }
        fs::write(root.join("results/n.txt"), "41\n").unwrap();
        text("41<!--from results/n.txt--> runs");
        assert_eq!(told().1, 0);
        text("Nothing to check.");
        assert!(told().0.starts_with("No number here names its source"));
        fs::create_dir_all(root.join(".agents/programs/numbers.examples/refused")).unwrap();
        fs::write(root.join(".agents/programs/numbers.examples/refused/a.md"), "2<!--from ../../../../results/n.txt-->\n").unwrap();
        assert_eq!(told().1, 0, "an example with a wrong number counted");
        assert_eq!(check(&root, &[".agents/programs/numbers.examples/refused/a.md".into()]).unwrap().1, 1);
    }
}
