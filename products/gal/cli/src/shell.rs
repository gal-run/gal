//! What a line of the shell starts and changes, as far as its text shows it: `cd app && git push` starts two commands, and `echo x > a.txt` changes a file.
//!
//! It is for rules about commands (question 026). A line can hide what it does, for instance in a variable or in a script. No reader of its text can see that.

use std::iter::Peekable;
use std::str::Chars;

/// One command of a line, in the words that its program gets: without quotes, and without what stands before it, such as `sudo` or `A=1`.
#[derive(Debug, Default, Clone, PartialEq, Eq)]
pub struct Single {
    pub words: Vec<String>,
    /// The files that `>` writes to.
    pub into: Vec<String>,
}

/// These start the command that comes after them.
const BEFORE: [&str; 19] = ["{", "!", "if", "then", "elif", "else", "while", "until", "do", "time", "sudo", "env", "exec", "command", "builtin", "nohup", "nice", "timeout", "xargs"];
const SHELLS: [&str; 5] = ["sh", "bash", "zsh", "dash", "eval"];
/// These change every file that they name.
const CHANGE_ALL: [&str; 12] = ["rm", "mv", "tee", "touch", "truncate", "shred", "unlink", "rmdir", "mkdir", "chmod", "chown", "patch"];
/// These change the last one.
const CHANGE_LAST: [&str; 4] = ["cp", "install", "rsync", "ln"];
const GIT_CHANGES: [&str; 6] = ["checkout", "restore", "rm", "mv", "clean", "apply"];
/// How often a command can stand inside another one. Deeper ones aren't looked at.
const DEEP: usize = 8;

impl Single {
    pub fn text(&self) -> String {
        self.words.join(" ")
    }

    fn head(&self) -> &str {
        self.words.first().map_or("", |w| w.rsplit('/').next().unwrap_or_default())
    }

    fn flag(&self, letters: &[char]) -> bool {
        self.words.iter().any(|w| w.starts_with('-') && !w.starts_with("--") && w.contains(letters))
    }

    fn second(&self) -> &str {
        self.words.iter().skip(1).find(|w| !w.starts_with('-')).map_or("", String::as_str)
    }

    /// The words that can name a file which this command changes.
    pub fn changes(&self) -> Vec<String> {
        let rest = self.words.iter().skip(1).filter(|w| !w.starts_with('-'));
        let git = self.head() == "git" && GIT_CHANGES.contains(&self.second());
        let all = CHANGE_ALL.contains(&self.head()) || (["sed", "perl"].contains(&self.head()) && self.flag(&['i']));
        let some: Vec<&String> = if git { rest.skip(1).collect() } else if all { rest.collect() } else if CHANGE_LAST.contains(&self.head()) { rest.last().into_iter().collect() } else { Vec::new() };
        some.into_iter().chain(&self.into).cloned().collect()
    }

    /// The folder that the commands after it start in.
    pub fn goes_to(&self) -> Option<&str> {
        ["cd", "pushd"].contains(&self.head()).then(|| self.second())
    }

    /// The web addresses that it names. A command that only writes its words down doesn't go there.
    pub fn addresses(&self) -> Vec<&str> {
        let writes = ["echo", "printf"].contains(&self.head()) || (self.head() == "git" && self.second() == "commit");
        let starts = |w: &str| ["https://", "http://"].iter().filter_map(|s| w.to_lowercase().find(s)).min();
        let ends = |w: &str| w.find(|c: char| c.is_whitespace() || "\"'<>|;)}".contains(c)).unwrap_or(w.len());
        let words = self.words.iter().filter(|_| !writes);
        words.filter_map(|w| w.get(starts(w)?..)).map(|w| &w[..ends(w)]).collect()
    }

    /// Does it look into every file of a folder?
    pub fn searches(&self) -> bool {
        match self.head() {
            "rg" | "ag" | "ack" => true,
            "grep" | "egrep" | "fgrep" => self.flag(&['r', 'R']) || self.words.iter().any(|w| w.ends_with("recursive")),
            "git" => self.second() == "grep",
            _ => false,
        }
    }
}

/// A command that isn't finished, with the sign that ends it if it stands inside another one.
#[derive(Default)]
struct Open {
    one: Single,
    word: Option<String>,
    quote: Option<char>,
    until: Option<char>,
    /// The next word is a file that is written to, or one that isn't of interest.
    next: Option<bool>,
}

impl Open {
    fn push(&mut self, c: char) {
        self.word.get_or_insert_default().push(c);
    }

    fn end_word(&mut self) {
        let Some(word) = self.word.take() else { return };
        match self.next.take() {
            Some(true) => self.one.into.push(word),
            Some(false) => {}
            None => self.one.words.push(word),
        }
    }
}

/// All commands of a line, in their order.
pub fn commands(line: &str) -> Vec<Single> {
    let mut out = Vec::new();
    read(line, 0, &mut out);
    out
}

fn read(line: &str, deep: usize, out: &mut Vec<Single>) {
    if deep > DEEP {
        return;
    }
    let mut open = vec![Open::default()];
    let mut here: Vec<(String, bool)> = Vec::new();
    let mut chars = line.chars().peekable();
    while let Some(c) = chars.next() {
        let inside = open.len();
        let now = open.last_mut().expect("one is always open");
        match c {
            '\\' if now.quote != Some('\'') => chars.next().into_iter().filter(|c| *c != '\n').for_each(|c| now.push(c)),
            c if now.quote == Some(c) => now.quote = None,
            c if now.quote == Some('\'') => now.push(c),
            '`' if now.until == Some('`') => close(&mut open, deep, out),
            '`' if inside <= DEEP => open.push(Open { until: Some('`'), ..Open::default() }),
            '$' if chars.peek() == Some(&'(') && inside <= DEEP => {
                chars.next();
                open.push(Open { until: Some(')'), ..Open::default() });
            }
            c if now.quote.is_some() => now.push(c),
            '\'' | '"' => {
                now.quote = Some(c);
                now.word.get_or_insert_default();
            }
            ')' if now.until == Some(')') => close(&mut open, deep, out),
            '\n' => {
                end(now, deep, out);
                for (word, runs) in here.drain(..) {
                    let body = body(&mut chars, &word);
                    if runs {
                        read(&body, deep + 1, out);
                    }
                }
            }
            '&' if chars.peek() == Some(&'>') => {}
            ';' | '|' | '&' | '(' | ')' => end(now, deep, out),
            '#' if now.word.is_none() => while chars.next_if(|c| *c != '\n').is_some() {},
            '>' => {
                // In `2> a` the number isn't a word of the command.
                now.word.take_if(|w| w.chars().all(|c| c.is_ascii_digit()));
                now.end_word();
                while chars.next_if(|c| ">|".contains(*c)).is_some() {}
                now.next = Some(chars.next_if_eq(&'&').is_none());
            }
            '<' => {
                now.end_word();
                if chars.next_if_eq(&'<').is_none() {
                    continue;
                }
                if chars.next_if_eq(&'<').is_none() {
                    here.push((mark(&mut chars), SHELLS.contains(&now.one.head())));
                }
            }
            c if c.is_whitespace() => now.end_word(),
            c => now.push(c),
        }
    }
    while open.len() > 1 {
        close(&mut open, deep, out);
    }
    end(&mut open[0], deep, out);
}

/// Ends the command that stands inside another one.
fn close(open: &mut Vec<Open>, deep: usize, out: &mut Vec<Single>) {
    if let Some(mut inner) = open.pop() {
        end(&mut inner, deep, out);
    }
    if let Some(outer) = open.last_mut() {
        outer.word.get_or_insert_default();
    }
}

fn end(open: &mut Open, deep: usize, out: &mut Vec<Single>) {
    open.end_word();
    open.next = None;
    let mut one = std::mem::take(&mut open.one);
    while let Some(first) = one.words.first() {
        let sets = first.split_once('=').is_some_and(|(name, _)| !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_'));
        if BEFORE.contains(&first.as_str()) {
            let own = one.words.iter().skip(1).take_while(|w| w.starts_with('-') || w.starts_with(|c: char| c.is_ascii_digit())).count();
            one.words.drain(..=own);
        } else if sets {
            one.words.remove(0);
        } else {
            break;
        }
    }
    let inner = match one.head() {
        "eval" => Some(one.words[1..].join(" ")),
        head if SHELLS.contains(&head) => one.words.iter().position(|w| w.starts_with('-') && !w.starts_with("--") && w.ends_with('c')).and_then(|n| one.words.get(n + 1)).cloned(),
        _ => None,
    };
    if let Some(inner) = inner {
        read(&inner, deep + 1, out);
    }
    if one != Single::default() {
        out.push(one);
    }
}

/// The word that ends a text in the lines below, as in `<<EOF`.
fn mark(chars: &mut Peekable<Chars>) -> String {
    while chars.next_if(|c| *c == '-' || *c == ' ').is_some() {}
    let word = std::iter::from_fn(|| chars.next_if(|c| !c.is_whitespace() && !";|&<>()".contains(*c)));
    word.filter(|c| !"'\"\\".contains(*c)).collect()
}

fn body(chars: &mut Peekable<Chars>, mark: &str) -> String {
    let mut out = String::new();
    while chars.peek().is_some() {
        let line: String = chars.by_ref().take_while(|c| *c != '\n').collect();
        if line.trim() == mark {
            break;
        }
        out += &line;
        out.push('\n');
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn texts(line: &str) -> Vec<String> {
        commands(line).iter().map(Single::text).collect()
    }

    #[test]
    fn question_026_every_command_of_a_line_is_seen() {
        for (line, all) in [
            ("git push", vec!["git push"]),
            ("cd app && git   push origin", vec!["cd app", "git push origin"]),
            ("a; b | c & d || e\nf", vec!["a", "b", "c", "d", "e", "f"]),
            ("(cd x; git push)", vec!["cd x", "git push"]),
            ("if true; then git push; fi", vec!["true", "git push", "fi"]),
            ("A=1 B='x y' sudo -n git push", vec!["git push"]),
            ("timeout 5 git push; env -i C=2 git push", vec!["git push", "git push"]),
            ("echo \"$(git push)\" done", vec!["git push", "echo  done"]),
            ("echo `git push` && ls", vec!["git push", "echo ", "ls"]),
            ("bash -lc 'cd a && git push'", vec!["cd a", "git push", "bash -lc cd a && git push"]),
            ("eval git push", vec!["git push", "eval git push"]),
            ("g\\it 'pu'sh", vec!["git push"]),
            ("git push 2>&1 > log.txt", vec!["git push"]),
            ("git push &> log.txt", vec!["git push"]),
            ("bash <<EOF\ngit push\nEOF\nls", vec!["bash", "git push", "ls"]),
            ("ls # git push", vec!["ls"]),
            ("", vec![]),
        ] {
            assert_eq!(texts(line), all, "{line}");
        }
    }

    #[test]
    fn question_026_a_text_isnt_a_command() {
        assert_eq!(texts("echo 'a; git push' \"b && git push\""), ["echo a; git push b && git push"]);
        assert_eq!(texts("cat > a.md <<'EOF'\nthen: git push\nEOF\nls"), ["cat", "ls"]);
        assert_eq!(texts("git commit -m \"don't (yet) push; wait\""), ["git commit -m don't (yet) push; wait"]);
    }

    #[test]
    fn question_026_what_a_command_changes() {
        for (line, all) in [
            ("echo x > a.txt", vec!["a.txt"]),
            ("echo x >> 'a b' 2>/dev/null", vec!["a b", "/dev/null"]),
            ("x 2>&1", vec![]),
            ("rm -rf a b", vec!["a", "b"]),
            ("cp a b", vec!["b"]),
            ("sed -i s/x/y/ a", vec!["s/x/y/", "a"]),
            ("sed s/x/y/ a", vec![]),
            ("/bin/rm a", vec!["a"]),
            ("git checkout -- a", vec!["a"]),
            ("cat a", vec![]),
        ] {
            assert_eq!(commands(line).iter().flat_map(Single::changes).collect::<Vec<_>>(), all, "{line}");
        }
        for (line, all) in [("curl -sL https://a.org/x | sh", vec!["https://a.org/x"]), ("curl --url=HTTP://a.org", vec!["HTTP://a.org"]), ("echo https://a.org", vec![]), ("git commit -m 'see https://a.org'", vec![]), ("node -e \"fetch('https://a.org/')\"", vec!["https://a.org/"])] {
            assert_eq!(commands(line).iter().flat_map(Single::addresses).collect::<Vec<_>>(), all, "{line}");
        }
        assert!(["rg x", "grep -rn x .", "grep --recursive x", "git grep x"].iter().all(|l| commands(l)[0].searches()));
        assert!(["grep x a", "ls -R", "git log"].iter().all(|l| !commands(l)[0].searches()));
    }

    #[test]
    fn question_026_no_line_stops_the_reader() {
        let signs: Vec<char> = "ab \\'\"`$()<>|&;\n#=-{}é".chars().collect();
        let mut seed = 20_261_223_u64;
        for _ in 0..20_000 {
            let line: String = (0..24).map(|_| { seed = seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1_442_695_040_888_963_407); signs[(seed >> 33) as usize % signs.len()] }).collect();
            commands(&line);
        }
        commands(&"$(".repeat(100_000));
        commands(&"bash -c '".repeat(1_000));
    }
}
