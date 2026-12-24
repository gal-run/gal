//! Where a request may lead that names no file: the parts of the project, the likeliest first (question 031, part 10).
//!
//! No model is asked for this. A text is taken apart where a new block begins, and each part is measured by the words that it shares with the request, as search
//! engines have done since 1994 (BM25). Of 245 faults that were planted in this program and told in a few words, the right part came first 64 times and whole into the
//! question 137 times (`study/find.py` there).

use std::collections::{HashMap, HashSet};
use std::sync::LazyLock;

/// A piece of a file that stands for itself, such as a function.
#[derive(Debug, Clone, PartialEq)]
pub struct Part {
    pub file: String,
    pub name: String,
    pub text: String,
}

/// A part that is longer than this is taken apart once more, one step further in.
const LONG: usize = 3000;
/// Words that say nothing about the place: of English, and of programs.
static COMMON: LazyLock<HashSet<&str>> = LazyLock::new(|| "a an the of is it its to in and or not that this what who which one for on by with as at be are if no do does did can so than then when where \
    self str let mut fn pub some none vec string true false return match ref use impl mod def class function const var new int void null import from export public static async await".split_whitespace().collect());

/// The text of a file in parts.
pub fn parts(file: &str, text: &str) -> Vec<Part> {
    let lines: Vec<&str> = text.lines().collect();
    let mut out = Vec::new();
    for block in blocks(&lines, 0) {
        // The first line that is further in says how far.
        let step = block.iter().map(|l| depth(l)).find(|d| *d > 0).unwrap_or(4);
        let long = block.iter().map(|l| l.len() + 1).sum::<usize>() > LONG;
        let small = if long { blocks(block, step) } else { Vec::new() };
        let all = if small.len() < 3 { vec![block] } else { small };
        out.extend(all.into_iter().filter(|p| says_something(p)).map(|p| Part { file: file.into(), name: name(p), text: p.join("\n").trim_matches('\n').into() }));
    }
    out
}

/// Not only signs, and not only what it takes from elsewhere.
fn says_something(part: &[&str]) -> bool {
    let takes = |l: &str| ["import ", "from ", "use ", "#include", "require(", "package "].iter().any(|w| l.starts_with(w));
    part.iter().any(|l| l.chars().any(char::is_alphanumeric) && !takes(l.trim_start().trim_start_matches("pub ")))
}

fn depth(line: &str) -> usize {
    line.len() - line.trim_start().len()
}

/// A block begins at a line that is so far in, after an empty one. A line that only closes something begins nothing.
fn blocks<'a>(lines: &'a [&'a str], from: usize) -> Vec<&'a [&'a str]> {
    let begins = |n: &usize| {
        let line = lines[*n];
        !line.trim().is_empty() && depth(line) == from && !line.trim_start().starts_with([')', ']', '}']) && lines[n - 1].trim().is_empty()
    };
    let mut starts: Vec<usize> = vec![0];
    starts.extend((1..lines.len()).filter(begins));
    starts.iter().enumerate().map(|(i, start)| &lines[*start..starts.get(i + 1).copied().unwrap_or(lines.len())]).filter(|b| !b.is_empty()).collect()
}

/// What a part is called: the first thing in it that has a name, or its first line.
fn name(part: &[&str]) -> String {
    const NAMES: [&str; 19] = ["fn", "func", "function", "def", "class", "struct", "enum", "trait", "interface", "impl", "type", "const", "static", "mod", "module", "namespace", "macro_rules!", "let", "var"];
    let called = |line: &&str| {
        let words: Vec<&str> = line.split_whitespace().take(6).collect();
        let at = words.iter().position(|w| NAMES.contains(w))?;
        let rest = words.get(at + 1)?.trim_start_matches(['(', '*', '&']);
        Some(rest.split(['(', '{', ':', ';', '=', '<', ',']).next()?.to_string()).filter(|n| !n.is_empty())
    };
    let said = |l: &&&str| !["//", "#", "/*", "*", "--", "\"\"\""].iter().any(|c| l.trim_start().starts_with(c));
    part.iter().filter(said).find_map(called).unwrap_or_else(|| part.iter().find(|l| !l.trim().is_empty()).map(|l| l.trim().chars().take(50).collect()).unwrap_or_default())
}

/// The first sentence of the comment above a part.
fn about(part: &str) -> String {
    let comment = part.lines().map_while(|l| ["///", "//!", "//", "/**", "/*", "\"\"\"", "#", "*", "--"].iter().find_map(|c| l.trim_start().strip_prefix(c)).filter(|l| !l.starts_with('[')));
    let text = comment.collect::<Vec<_>>().join(" ");
    text.split_inclusive(". ").next().unwrap_or_default().trim().chars().take(130).collect()
}

/// The words of a text, also those inside a name such as `readFile`, without the end that differs from form to form.
fn stems(text: &str) -> Vec<String> {
    let (mut words, mut word, mut small) = (Vec::new(), String::new(), false);
    for c in text.chars().chain([' ']) {
        if !c.is_alphabetic() || (small && c.is_uppercase()) {
            words.push(std::mem::take(&mut word));
        }
        if c.is_alphabetic() {
            word.extend(c.to_lowercase());
        }
        small = c.is_lowercase();
    }
    let stem = |w: String| ["ing", "ed", "es", "s"].iter().find_map(|end| w.strip_suffix(end).filter(|s| s.chars().count() > 2).map(String::from)).unwrap_or(w);
    words.into_iter().filter(|w| w.chars().count() > 1 && !COMMON.contains(w.as_str())).map(stem).collect()
}

/// The parts that share a word with the request, the likeliest first, each with its weight.
pub fn ranked(parts: Vec<Part>, request: &str) -> Vec<(f64, Part)> {
    // How soon a word that comes again adds nothing, and how much a long part is held back. A long function is no worse a place than a short one.
    const K: f64 = 1.2;
    const B: f64 = 0.2;
    let words: HashSet<String> = stems(request).into_iter().collect();
    // The name of a part says most about it, and what somebody wrote above it comes next.
    let counted: Vec<(HashMap<&String, f64>, f64)> = parts.iter().map(|part| {
        let (mut found, mut all): (HashMap<&String, f64>, f64) = (HashMap::new(), 0.0);
        let file = part.file.rsplit('/').next().unwrap_or_default().split('.').next().unwrap_or_default();
        for (text, weight) in [(part.name.as_str(), 4.0), (file, 4.0), (&about(&part.text), 3.0), (&part.text, 1.0)] {
            for word in stems(text) {
                all += weight;
                if let Some(word) = words.get(&word) {
                    *found.entry(word).or_default() += weight;
                }
            }
        }
        (found, all)
    }).collect();
    let (many, mean) = (parts.len() as f64, counted.iter().map(|(_, all)| all).sum::<f64>() / parts.len().max(1) as f64);
    let worth = |word: &String| {
        let among = counted.iter().filter(|(found, _)| found.contains_key(word)).count() as f64;
        (1.0 + (many - among + 0.5) / (among + 0.5)).ln()
    };
    let worth: HashMap<&String, f64> = words.iter().map(|w| (w, worth(w))).collect();
    let score = |(part, (found, all)): (&Part, &(HashMap<&String, f64>, f64))| {
        let sum: f64 = found.iter().map(|(w, n)| worth[w] * n * (K + 1.0) / (n + K * (1.0 - B + B * all / mean))).sum();
        if part.is_a_test() { sum / 2.0 } else { sum }
    };
    let scores: Vec<f64> = parts.iter().zip(&counted).map(score).collect();
    let mut order: Vec<(f64, Part)> = scores.into_iter().zip(parts).filter(|(score, _)| *score > 0.0).collect();
    order.sort_by(|a, b| b.0.total_cmp(&a.0));
    order
}

impl Part {
    /// A test tells less about the place than the place itself.
    fn is_a_test(&self) -> bool {
        self.text.contains("#[test]") || self.file.split(['/', '.', '_', '-']).any(|w| matches!(w, "test" | "tests" | "spec" | "__tests__"))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const JS: &str = "import x from 'x'\n\n// Takes the discount off a price. It rounds.\nexport function reduced(rows) {\n  const a = 1\n\n  return a\n}\n\nexport const LIMIT = 3\n";

    #[test]
    fn a_text_is_taken_apart_where_a_block_begins() {
        let all = parts("src/price.js", JS);
        assert_eq!(all.iter().map(|p| p.name.as_str()).collect::<Vec<_>>(), ["reduced", "LIMIT"]);
        assert!(all[0].text.starts_with("// Takes") && all[0].text.ends_with('}'));
        assert_eq!(about(&all[0].text), "Takes the discount off a price.");
        // Nothing is lost, however it is indented.
        let long = format!("impl A {{\n{}}}\n", (0..40).map(|n| format!("    fn part{n}(&self) {{\n        {}\n    }}\n\n", "x".repeat(90))).collect::<String>());
        let all = parts("a.rs", &long);
        assert!(all.len() == 40 && all[7].name == "part7", "{:?}", all.iter().map(|p| &p.name).collect::<Vec<_>>());
        assert_eq!(all.iter().map(|p| p.text.matches('x').count()).sum::<usize>(), 3600);
        assert!(parts("a", "").is_empty() && parts("a", "\n\n}\n").is_empty());
    }

    #[test]
    fn the_words_of_a_request_lead_to_the_place() {
        assert_eq!(stems("readFile, HTTPServer and the reduced_rows"), ["read", "file", "httpserver", "reduc", "row"]);
        let all: Vec<Part> = [("src/price.js", JS), ("src/mail.js", "// Sends a mail.\nexport function send(to) {\n  return to\n}\n"), ("README.md", "# Shop\n\nIt sells things at a price.\n")].iter().flat_map(|(f, t)| parts(f, t)).collect();
        let first = |request: &str| ranked(all.clone(), request).first().map(|(_, p)| p.name.clone());
        assert_eq!(first("Discounts are rounded in the wrong way").as_deref(), Some("reduced"));
        assert_eq!(first("Nobody gets our mails").as_deref(), Some("send"));
        // Without a word in common, nothing is guessed.
        assert_eq!(first("Hello, who are you?"), None);
        assert!(ranked(Vec::new(), "mail").is_empty());
    }
}
