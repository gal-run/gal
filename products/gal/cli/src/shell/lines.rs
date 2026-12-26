//! Which of the names that a command tells come through the ones behind it, as in `find . | grep -vE '\.(env|key)$' | head -20`. `grep` reads its pattern in one of
//! four ways, so each of them is followed here. Where one of its signs isn't known, every name counts as if it came through.

use super::search::{options, GREP, GREP_LONG, RG, RG_LONG};
use super::{is_option, plain, Single, OWN};
use regex::Regex;

/// The options of `grep` and `rg` that leave a line as it is.
const KEEPS: &[&str] = &[
    "", "v", "E", "F", "G", "i", "e", "P", "w", "x", "z", "a", "s", "N", "S", "regexp", "invert-match", "extended-regexp", "basic-regexp", "fixed-strings", "perl-regexp", "ignore-case", "word-regexp", "line-regexp", "null-data", "text", "color", "colour", "smart-case",
    "no-line-number", "line-buffered", "no-messages",
];

/// `sed` takes the `./` away with which `find .` begins each name.
const BARE: &[&str] = &[r"s|^\./||", r"s#^\./##", r"s,^\./,,", r"s/^\.\///", r"s:^\./::", r"s@^\./@@"];

/// What a command does with the names that it gets, one on each line.
#[derive(Debug, Clone)]
pub enum Sieve {
    /// It lets through those that fit, or the others.
    Fits(bool, Regex),
    /// It takes `./` away.
    Bare,
}

/// What stands between the names of a list. To `grep -v a`, all that `find . -print0` says is one line.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub enum Between {
    #[default]
    Lines,
    Zeros,
    Blanks,
}

impl Single {
    /// What it takes for the end of a name.
    pub fn splits(&self) -> Between {
        let zeros = self.head().ends_with("grep") && self.filter().iter().any(|(n, _)| ["z", "null-data"].contains(n)) || self.head() == "rg" && self.words.iter().any(|w| w == "--null-data");
        if zeros { Between::Zeros } else { Between::Lines }
    }

    /// `tr '\n' '\0'` puts something else between them.
    pub fn turns(&self) -> Option<(Between, Between)> {
        const ALL: [(&str, &str, Between, Between); 5] = [
            ("\\n", "\\0", Between::Lines, Between::Zeros), ("\\n", "\\000", Between::Lines, Between::Zeros), ("\\n", " ", Between::Lines, Between::Blanks),
            ("\\0", "\\n", Between::Zeros, Between::Lines), ("\\000", "\\n", Between::Zeros, Between::Lines),
        ];
        let (from, to) = (self.words.get(1)?, self.words.get(2)?);
        ALL.iter().find(|(f, t, ..)| self.head() == "tr" && self.words.len() == 3 && f == from && t == to).map(|(.., from, to)| (*from, *to))
    }

    /// Does it only leave out some of the lines that it gets, as `head -5` and `grep -v a` do?
    pub fn thins(&self) -> bool {
        let number = |w: &str| w.trim_start_matches(['-', '+']).chars().all(|c| c.is_ascii_digit());
        match self.head() {
            "head" | "tail" => self.rest(1).all(|w| number(w) || is_option(w) && !w.contains(['c', 'v'])),
            "sort" | "uniq" => self.rest(1).all(|w| number(w) || is_option(w) && !w.contains(['c', 'D', 'o'])),
            "tr" => self.turns().is_some(),
            "awk" | "gawk" | "mawk" | "sed" => self.asks().is_some() || self.is_bare(),
            "grep" | "egrep" | "fgrep" | "rg" => {
                let all = self.filter();
                let free = all.iter().filter(|(n, _)| n.is_empty()).count();
                all.iter().all(|(n, _)| KEEPS.contains(n)) && free == usize::from(!all.iter().any(|(n, _)| ["e", "regexp"].contains(n)))
            }
            _ => false,
        }
    }

    fn filter(&self) -> Vec<(&str, &str)> {
        if self.head() == "rg" { options(self.rest(1), RG, &[GREP_LONG, RG_LONG].concat()) } else { options(self.rest(1), GREP, GREP_LONG) }
    }

    fn is_bare(&self) -> bool {
        self.head() == "sed" && matches!(&self.words[1..], [one] if BARE.contains(&plain(one).as_str()))
    }

    /// The pattern of `awk '!/a/'`, `awk '/a/ {print}'` and `sed '/a/d'`, and whether the lines that fit come through.
    fn asks(&self) -> Option<(bool, String)> {
        let [one] = &self.words[1..] else { return None };
        let one = plain(one);
        let (takes, pattern) = match self.head() {
            "sed" => (false, one.strip_suffix('d')?),
            _ => {
                let one = one.trim_end_matches("{print $0}").trim_end_matches("{print}").trim_end();
                one.strip_prefix('!').map_or((true, one), |rest| (false, rest.trim_start()))
            }
        };
        let pattern = pattern.strip_prefix('/')?.strip_suffix('/')?;
        (!pattern.replace(r"\/", "").contains('/')).then(|| (takes, pattern.replace(r"\/", "/")))
    }

    /// Which names it lets through. None if its words don't mean the same everywhere.
    pub fn keeps(&self) -> Option<Sieve> {
        if self.is_bare() {
            return Some(Sieve::Bare);
        }
        if let Some((takes, pattern)) = self.asks().filter(|_| !self.words[1].contains('$')) {
            return Some(Sieve::Fits(takes, Regex::new(&expression(&pattern, self.head() != "sed")?).ok()?));
        }
        let all = self.filter();
        let has = |names: &[&str]| all.iter().any(|(n, _)| names.contains(n));
        if !self.head().ends_with("grep") && self.head() != "rg" {
            return None;
        }
        let given = if has(&["e", "regexp"]) { ["e", "regexp"] } else { ["", ""] };
        let mut parts = Vec::new();
        for (_, pattern) in all.iter().filter(|(n, _)| given.contains(n)) {
            // What the shell fills in can be any pattern.
            if pattern.contains(|c| c == '$' || OWN.contains(&c) && c != super::DOLLAR) {
                return None;
            }
            for one in plain(pattern).split('\n') {
                parts.push(match self.head() {
                    _ if self.head() == "fgrep" || has(&["F", "fixed-strings"]) => regex::escape(one),
                    "rg" => one.into(),
                    _ if has(&["P", "perl-regexp"]) => one.into(),
                    head => expression(one, head == "egrep" || has(&["E", "extended-regexp"]))?,
                });
            }
        }
        let small = has(&["i", "ignore-case"]) || has(&["S", "smart-case"]) && !parts.concat().contains(char::is_uppercase);
        let (before, after) = if has(&["x", "line-regexp"]) { (r"\A", r"\z") } else if has(&["w", "word-regexp"]) { (r"(?:\A|\W)", r"(?:\W|\z)") } else { ("", "") };
        let text = format!("{}{before}(?:{}){after}", if small { "(?i)" } else { "" }, parts.iter().map(|p| format!("(?:{p})")).collect::<Vec<_>>().join("|"));
        (!parts.is_empty()).then_some(Sieve::Fits(!has(&["v", "invert-match"]), Regex::new(&text).ok()?))
    }
}

/// A pattern of `grep`, or with `more` of `grep -E`, as an expression that fits the same lines. None if a sign in it isn't known.
fn expression(pattern: &str, more: bool) -> Option<String> {
    let (mut out, mut open, mut rest) = (String::new(), 0, pattern.chars().peekable());
    // Is there something before this that can come more than once?
    let mut one = false;
    while let Some(c) = rest.next() {
        let begins = out.is_empty() || out.ends_with("(?:") || (out.ends_with('|') && !out.ends_with(r"\|"));
        // `\(` is a bracket to `grep`, and `(` is one to `grep -E`.
        let sign = match c {
            '\\' => match rest.next()? {
                n if "(){}|+?".contains(n) && !more => n,
                n if n.is_ascii_punctuation() && !"<>`'".contains(n) => {
                    out += &regex::escape(n.encode_utf8(&mut [0; 4]));
                    one = true;
                    continue;
                }
                n if "wWsSbB".contains(n) => {
                    out.extend(['\\', n]);
                    one = !"bB".contains(n);
                    continue;
                }
                _ => return None,
            },
            c if "(){}|+?".contains(c) && !more => {
                out += &regex::escape(c.encode_utf8(&mut [0; 4]));
                one = true;
                continue;
            }
            c => c,
        };
        match sign {
            '(' => {
                out += "(?:";
                (open, one) = (open + 1, false);
            }
            ')' if open > 0 => {
                out.push(')');
                (open, one) = (open - 1, true);
            }
            '|' => {
                out.push('|');
                one = false;
            }
            '*' if !one && !more && (begins || out == "^") => {
                out += r"\*";
                one = true;
            }
            '*' | '+' | '?' if one => {
                out.push(sign);
                one = false;
            }
            '{' if one => {
                let end = if more { "}" } else { r"\}" };
                let text: String = rest.clone().take_while(|c| c.is_ascii_digit() || *c == ',').collect();
                let after: String = rest.clone().skip(text.len()).take(end.len()).collect();
                if after != end || !text.starts_with(|c: char| c.is_ascii_digit()) || text.matches(',').count() > 1 {
                    return None;
                }
                rest.nth(text.len() + end.len() - 1);
                out += &format!("{{{text}}}");
                one = false;
            }
            '[' => {
                out += &class(&mut rest)?;
                one = true;
            }
            '.' => {
                out.push('.');
                one = true;
            }
            '^' if more || begins => {
                out.push('^');
                one = false;
            }
            '$' if more || rest.peek().is_none() || { let mut next = rest.clone(); next.next() == Some('\\') && matches!(next.next(), Some(')' | '|')) } => {
                out.push('$');
                one = false;
            }
            ')' | '*' | '+' | '?' | '{' => return None,
            c => {
                out += &regex::escape(c.encode_utf8(&mut [0; 4]));
                one = true;
            }
        }
    }
    (open == 0).then_some(out)
}

/// `[^/]`, `[a-z0-9_]` and `[[:space:]]`. A `\` in it is one of the signs.
fn class(rest: &mut std::iter::Peekable<std::str::Chars>) -> Option<String> {
    let mut out = String::from(if rest.next_if_eq(&'^').is_some() { "[^" } else { "[" });
    let mut first = true;
    loop {
        let c = rest.next()?;
        if c == ']' && !first {
            out.push(']');
            return Some(out);
        }
        first = false;
        if c == '[' && rest.next_if_eq(&':').is_some() {
            let name: String = std::iter::from_fn(|| rest.next_if(char::is_ascii_lowercase)).collect();
            if rest.next()? != ':' || rest.next()? != ']' || !["alnum", "alpha", "digit", "lower", "upper", "space", "blank", "punct"].contains(&name.as_str()) {
                return None;
            }
            out += &format!("[:{name}:]");
            continue;
        }
        // `[=a=]` and `[.a.]` are about the language of the user.
        if c == '[' && rest.peek().is_some_and(|c| "=.".contains(*c)) {
            return None;
        }
        let mut next = rest.clone();
        if next.next() == Some('-') && next.peek().is_some_and(|to| *to != ']') {
            // Of other ranges, each `grep` has its own idea.
            let to = next.next()?;
            let same = |is: fn(&char) -> bool| is(&c) && is(&to);
            if !(same(char::is_ascii_digit) || same(char::is_ascii_lowercase) || same(char::is_ascii_uppercase)) || c > to {
                return None;
            }
            out.extend([c, '-', to]);
            *rest = next;
            continue;
        }
        if c.is_ascii_punctuation() {
            out.push('\\');
        }
        out.push(c);
    }
}

#[cfg(test)]
mod tests {
    use super::super::read;
    use super::*;

    /// What GNU grep 3.11 and ripgrep 14.1 let through of these names, by their numbers.
    #[test]
    fn a_filter_lets_through_what_the_program_does() {
        let names = ["./.env", "./a.env", "./a/.env.local", "./secrets/bank.json", "./build/a.js", "./src/a.ts", "./src/a+b.tsx", "./src/(a)|b.md"];
        for (filter, through) in [
            (r"grep '\.ts'", "67"),
            (r"grep '\.ts$'", "6"),
            (r"grep -v '\.env'", "45678"),
            (r"grep -v '\.env$'", "345678"),
            (r"grep -v .env", "45678"),
            (r"grep -vE '(^|/)(secrets|build)/'", "123678"),
            (r"grep -vE '^\./(secrets|build)/|\.env'", "678"),
            (r"grep -v '^\./\(secrets\|build\)/'", "123678"),
            (r"grep -v 'secrets\|\.env'", "5678"),
            (r"grep -E '\.(ts|tsx|js)$'", "567"),
            (r"grep -E '\.tsx?$'", "67"),
            (r"grep '\.tsx\?$'", "67"),
            (r"grep '\.tsx?$'", ""),
            (r"grep -E '\.[jt]sx?$'", "567"),
            (r"grep '\.[jt]s'", "4567"),
            (r"grep -E '\.[jt]s$|\.md$'", "568"),
            (r"grep -v '/\.'", "245678"),
            (r"grep -vE '/\.[^/]*$'", "245678"),
            (r"grep -vE '/\.[^/]+'", "245678"),
            (r"grep 'a+b'", "7"),
            (r"grep -E 'a\+b'", "7"),
            (r"grep -E 'a+b'", ""),
            (r"grep '(a)|b'", "8"),
            (r"grep -F '(a)|b'", "8"),
            (r"grep -E '\(a\)\|b'", "8"),
            (r"grep -vF .env", "45678"),
            (r"fgrep -v .env", "45678"),
            (r"egrep -v '\.(env|json)'", "5678"),
            (r"grep -v -e secrets -e '\.env'", "5678"),
            (r"grep -ve secrets -e build", "123678"),
            ("grep -v 'secrets\nbuild'", "123678"),
            (r"grep -iv '\.ENV'", "45678"),
            (r"grep -vw env", "45678"),
            (r"grep -w a", "235678"),
            (r"grep -vx './.env'", "2345678"),
            (r"grep -x '\./src/.*'", "678"),
            (r"grep -vP '\.env(\.\w+)?$'", "45678"),
            (r"grep -E '^\./[a-z]+/a\.[a-z]{2}$'", "56"),
            (r"grep '^\./[a-z]\{3\}/'", "678"),
            (r"grep '^*'", ""),
            (r"grep -E '[[:upper:]]'", ""),
            (r"grep -E '[[:punct:]]a'", "235678"),
            (r"grep -v '[.]env'", "45678"),
            (r"grep 'a.b'", "7"),
            (r"grep 's$'", "56"),
            (r"grep -zv '\.env'", "45678"),
            (r"rg -v '\.env'", "45678"),
            (r"rg '\.(ts|tsx)$'", "67"),
            (r"rg -vF .env", "45678"),
            (r"rg -Sv '\.ENV'", "12345678"),
            (r"rg -Sv 'secrets|env'", "5678"),
            (r"rg --no-line-number -v secrets", "1235678"),
            (r"awk '!/\.env/'", "45678"),
            (r"awk '/\.tsx?$/ {print}'", "67"),
            (r"awk '!/^\.\/(secrets|build)\//'", "123678"),
            (r"sed '/\.env/d'", "45678"),
            (r"sed '/secrets\|build/d'", "123678"),
        ] {
            let line = read(filter);
            let Some(Sieve::Fits(fits, exact)) = line.commands[0].keeps() else { panic!("{filter}") };
            assert!(line.commands[0].thins(), "{filter}");
            let got: String = (1..).zip(names).filter(|(_, name)| exact.is_match(name) == fits).map(|(n, _)| n.to_string()).collect();
            assert_eq!(got, through, "{filter}");
        }
        for unknown in [r"grep -v '\(a\)\1'", r"grep -vE 'a{,3}'", r"grep -v '[[=a=]]'", r"grep -v '[+-9]'", r"grep -E '*a'", r"grep -vP '(?<!a)b'", "grep -v \"$A\"", "grep \"$A.ts\"", r"grep -v '\<a'", r"grep -E 'a)'", r"grep '\(a'", r"grep -v '[a'", r"grep -E '\d'"] {
            assert!(read(unknown).commands[0].keeps().is_none(), "{unknown}");
        }
        for other in ["grep -n a", "grep -o a", "grep -c a", "grep a b", "grep -vf a", "rg -l a", "rg -n a", "grep -m1 a", "sed -n p", "grep", "awk '{print $1}'", "awk '/a/ {print $2}'", "awk '!/a/ && /b/'", "sed 's/a/b/'", "sed '/a/d;/b/d'"] {
            assert!(!read(other).commands[0].thins(), "{other}");
        }
    }
}
