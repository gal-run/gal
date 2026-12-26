//! What a script of `sed` does beside changing the text that goes through it: `r` reads a file, `w` writes one, and `e` starts a command.

use super::search::options;
use super::{value, Single, DOLLAR};
use std::collections::HashSet;

/// What a script names, and whether all of it was understood.
#[derive(Debug, Default)]
pub struct Sed<'a> {
    pub reads: Vec<&'a str>,
    pub writes: Vec<&'a str>,
    /// Lines that it starts, as `e date` does and `s/.*/date/e`.
    pub runs: Vec<&'a str>,
    /// What it starts can come out of the text, as with `e` alone.
    pub builds: bool,
    pub unsure: bool,
    /// It holds a variable that nobody may know, as `${N}p` does.
    pub varies: bool,
}

pub fn sed(script: &str) -> Sed<'_> {
    // A `$` that stands for itself isn't written as one.
    let mut out = Sed { varies: script.contains('$'), ..Sed::default() };
    out.unsure = understand(script, &mut out).is_none();
    if out.varies {
        after_variables(script, &mut out);
    }
    out
}

/// A variable can hold an address or a command, and what follows it still counts, as in `$A;w b`. Its letters are no commands: `$cmd` isn't `c md`.
fn after_variables<'a>(script: &'a str, out: &mut Sed<'a>) {
    for (at, _) in script.match_indices('$') {
        let after = &script[at + 1..];
        let name = after.len() - after.trim_start_matches(|c: char| c.is_ascii_alphanumeric() || c == '_').len();
        if name == 0 {
            continue;
        }
        _ = understand(&after[name..], out);
        // The braces of `${A}w b` are gone by now, so the last letter of the name can be a command, if what follows it fits one.
        let last = &after[name - 1..];
        let mut signs = last.chars();
        let fits = match (signs.next(), signs.next()) {
            (Some('r' | 'R' | 'w' | 'W' | 'e'), Some(next)) => next.is_whitespace(),
            (Some('s' | 'y'), Some(next)) => next.is_ascii_punctuation(),
            _ => false,
        };
        if name > 1 && fits {
            _ = understand(last, out);
        }
    }
    // The same place is often reached twice.
    for found in [&mut out.reads, &mut out.writes, &mut out.runs] {
        let mut seen = HashSet::new();
        found.retain(|one| seen.insert(*one));
    }
}

/// Nothing, if there is something in it that isn't understood. What was found up to there stays.
fn understand<'a>(mut left: &'a str, out: &mut Sed<'a>) -> Option<()> {
    let line = |text: &'a str| text.split_once('\n').unwrap_or((text, ""));
    loop {
        left = left.trim_start_matches([' ', '\t', '\r', '\n', ';', '{', '}']);
        if left.is_empty() {
            return Some(());
        }
        left = address(left)?.trim_start_matches([' ', '\t', '!']);
        let command = left.chars().next()?;
        left = &left[command.len_utf8()..];
        match command {
            '{' | '}' | '=' | 'd' | 'D' | 'g' | 'G' | 'h' | 'H' | 'n' | 'N' | 'p' | 'P' | 'x' | 'z' | 'F' => {}
            'q' | 'Q' | 'l' | 'L' => left = left.trim_start_matches([' ', '\t']).trim_start_matches(|c: char| c.is_ascii_digit()),
            '#' => left = line(left).1,
            // A label ends at a blank too: `:a r .env` reads the file.
            ':' | 'b' | 't' | 'T' | 'v' => left = left.trim_start_matches([' ', '\t']).trim_start_matches(|c: char| c != ';' && !c.is_whitespace()),
            // Their text goes to the end of the line, and over the next one with `\`.
            'a' | 'i' | 'c' => {
                let mut more = true;
                while more {
                    let (text, rest) = line(left);
                    (more, left) = (text.ends_with('\\') && !rest.is_empty(), rest);
                }
            }
            'r' | 'R' | 'w' | 'W' | 'e' => {
                let (name, rest) = line(left);
                match (command, name.trim()) {
                    ('e', "") => out.builds = true,
                    ('e', run) => out.runs.push(run),
                    ('r' | 'R', file) => out.reads.push(file),
                    (_, file) => out.writes.push(file),
                }
                left = rest;
            }
            's' | 'y' => {
                let end = left.chars().next().filter(|c| !['\\', '\n'].contains(c))?;
                let (_, rest) = part(&left[end.len_utf8()..], end, command == 's')?;
                let (with, rest) = part(rest, end, false)?;
                left = rest.trim_start_matches(|c: char| c.is_ascii_digit() || "gpiImMe".contains(c));
                // With `e`, what it puts in is started, and it can hold some of the text.
                if rest[..rest.len() - left.len()].contains('e') {
                    out.builds = true;
                    out.runs.push(with);
                }
                if let Some(rest) = left.strip_prefix('w') {
                    let (file, rest) = line(rest);
                    out.writes.push(file.trim());
                    left = rest;
                }
            }
            _ => return None,
        }
    }
}

/// What follows the address of a command, or the two of them.
fn address(text: &str) -> Option<&str> {
    fn one(text: &str) -> Option<&str> {
        Some(match text.chars().next() {
            Some('/') => part(&text[1..], '/', true)?.1.trim_start_matches(['I', 'M']),
            Some('\\') => {
                let end = text[1..].chars().next()?;
                part(&text[1 + end.len_utf8()..], end, true)?.1.trim_start_matches(['I', 'M'])
            }
            // `12`, `$`, `0~4`, after a `,` also `+3` and `~8`, and `$_` for a number that a variable holds
            _ => text.trim_start_matches(|c: char| c.is_ascii_digit() || "$_~+".contains(c) || c == DOLLAR),
        })
    }
    let rest = one(text)?;
    match rest.trim_start_matches([' ', '\t']).strip_prefix(',') {
        Some(second) => one(second.trim_start_matches([' ', '\t'])),
        None => Some(rest),
    }
}

/// What stands up to `end`, and what follows it. `\` takes the next sign with it, and in an expression `[…]` holds `end` too.
fn part(text: &str, end: char, expression: bool) -> Option<(&str, &str)> {
    let mut signs = text.char_indices().peekable();
    // Is a `[` open, and in it a `[:`, `[.` or `[=`?
    let (mut set, mut inner) = (false, None);
    while let Some((at, c)) = signs.next() {
        if set {
            match inner {
                Some(kind) if c == kind && signs.next_if(|(_, c)| *c == ']').is_some() => inner = None,
                Some(_) => {}
                None if c == '[' => inner = signs.next_if(|(_, c)| [':', '.', '='].contains(c)).map(|(_, c)| c),
                None => set = c != ']',
            }
        } else if c == end {
            return Some((&text[..at], &text[at + c.len_utf8()..]));
        } else if c == '\\' {
            signs.next();
        } else if c == '[' && expression {
            set = true;
            // `]` stands for itself at its start.
            signs.next_if(|(_, c)| *c == '^');
            signs.next_if(|(_, c)| *c == ']');
        }
    }
    None
}

impl Single {
    /// The scripts of this `sed` that stand in the line, and the files that have more of its script.
    pub fn sed(&self) -> (Vec<Sed<'_>>, Vec<&str>) {
        // What stands after the `i` in `-i.bak` belongs to it.
        let words = self.rest(1).map(|w| {
            let suffix = value(w, "efil").filter(|(letter, _)| *letter == 'i');
            suffix.map_or(w, |(_, suffix)| &w[..w.len() - suffix.len()])
        });
        // Any start of a long option stands for it, as `--e` does. The short ones are listed for that.
        let all = options(words, "efl", &["expression", "file", "line-length", "e", "ex", "f", "fi", "l", "li"]);
        let of = |name: &str| all.iter().filter(|(n, _)| !n.is_empty() && name.starts_with(n)).map(|(_, v)| *v).collect::<Vec<_>>();
        let (mut scripts, files) = (of("expression"), of("file"));
        if scripts.is_empty() && files.is_empty() {
            scripts.extend(all.iter().find(|(n, _)| n.is_empty()).map(|(_, w)| *w));
        }
        (scripts.into_iter().map(sed).collect(), files)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn what_a_script_reads_writes_and_starts_is_found() {
        for (script, reads, writes, runs) in [
            ("p;r.env", ".env", "", ""),
            ("1r .env", ".env", "", ""),
            ("$R a b", "a b", "", ""),
            ("/x/,/y/{r.env\n}", ".env", "", ""),
            ("\\%a/b%r .env", ".env", "", ""),
            ("s/[/]/x/;r .env", ".env", "", ""),
            ("s#a#b#g\nr .env", ".env", "", ""),
            ("s/a/b/w out", "", "out", ""),
            ("w.env", "", ".env", ""),
            ("1e cat .env", "", "", "cat .env"),
            ("s/.*/cat .env/e", "", "", "cat .env"),
            ("2q;s/x/y/ge", "", "", "y"),
            // `$` as the line reader writes it, and a number that a variable holds
            ("\u{F8F0}r .env", ".env", "", ""),
            ("\u{F8F0}!w yarn.lock", "", "yarn.lock", ""),
            ("$_,$_e date", "", "", "date"),
            ("v 4.2;r .env", ".env", "", ""),
            (":a r .env", ".env", "", ""),
        ] {
            let got = sed(script);
            assert_eq!((got.reads.join(","), got.writes.join(","), got.runs.join(","), got.unsure), (reads.into(), writes.into(), runs.into(), false), "{script}");
        }
    }

    /// Nothing but the text that goes through it
    #[test]
    fn a_script_that_only_changes_text_names_nothing() {
        for script in [
            "s/.env/x/g", "/.env/d", "1,5p", "s|read .env|r .env|", "y/abc/xyz/", "a\\\nr .env", "i r .env", "c\\\nw .env\\\nmore", ":again;N;s/\\n/ /;t again", "# r .env\np", "$!N;P;D", "0~4!p", "/a/,+2p", "s/[[:space:]]r$//", "s/[]/]r/x/I",
            "5{p;q}", "=;l 80", "s/a\\/r .env/b/",
        ] {
            let got = sed(script);
            assert!(got.reads.is_empty() && got.writes.is_empty() && got.runs.is_empty() && !got.builds && !got.unsure, "{script}: {got:?}");
        }
    }

    #[test]
    fn what_isnt_understood_is_said() {
        for script in ["s/a/b", "k", "/a p", "$SCRIPT{", "y/a"] {
            assert!(sed(script).unsure, "{script}");
        }
        assert!(sed("e").builds && !sed("p").builds);
    }
}
