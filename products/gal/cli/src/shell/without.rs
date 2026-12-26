//! A search beside a closed file goes on without it, as the agent's own search does. `grep` and `rg` have options for that, so the command keeps its meaning.

use super::program::find;
use regex::Regex;
use std::iter::Peekable;
use std::ops::Range;
use std::str::CharIndices;
use std::sync::LazyLock;

static SEARCHES: LazyLock<Regex> = LazyLock::new(|| find(r"(?:^|[\s;|&(`'\x22])((?:\\|/(?:usr/)?(?:local/)?bin/)?(?:[ef]?grep|rg))\s"));
/// `git grep` has other options.
static OF_GIT: LazyLock<Regex> = LazyLock::new(|| find(r"\bgit\b[^;|&()\n]*\z"));

/// Where a word stands in a line that can start such a search, the last one first. In a text it looks the same, so whoever changes one has to look what came of it.
pub fn searches(line: &str) -> Vec<Range<usize>> {
    let mut all: Vec<Range<usize>> = SEARCHES.captures_iter(line).filter_map(|found| Some(found.get(1)?.range())).filter(|at| !OF_GIT.is_match(&line[..at.start])).collect();
    all.reverse();
    all
}

/// The line with these options for the program that stands there.
pub fn put(line: &str, at: &Range<usize>, options: &[String]) -> String {
    let (before, after) = line.split_at(place(line, at));
    format!("{before} {}{after}", options.join(" "))
}

/// The options with which the program that stands there leaves out what a pattern of a rule names: a file, or a folder with all that is in it. They know only the last
/// part of a name. None if they can't say it.
pub fn without(line: &str, at: &Range<usize>, pattern: &str) -> Option<Vec<String>> {
    let (folder, name) = pattern.strip_suffix("/**").or(pattern.strip_suffix("/*")).map_or((false, pattern), |folder| (true, folder));
    let name = name.rsplit('/').next()?;
    if !name.contains(char::is_alphanumeric) || !name.chars().all(|c| c.is_alphanumeric() || "._-+*?".contains(c)) {
        return None;
    }
    // In the text of another command, such as `sh -c '…'`, a quote could be its end. There `\` stays for the shell that reads it.
    let is_inside = quoted(&line[..at.start]).is_some();
    let said = |sign: &str| match name.contains(['*', '?']) || !sign.is_empty() {
        false => name.to_string(),
        true if is_inside => format!("{}{}", sign.replace('!', r"\!"), name.replace('*', r"\*").replace('?', r"\?")),
        true => format!("'{sign}{name}'"),
    };
    let (is_folder, is_file) = (folder || name.ends_with('*'), !folder);
    if line[at.clone()].ends_with("rg") {
        return Some(vec![format!("-g {}", said("!"))]);
    }
    Some(is_file.then(|| format!("--exclude={}", said(""))).into_iter().chain(is_folder.then(|| format!("--exclude-dir={}", said("")))).collect())
}

/// Where the options go: after those of the same kind that the command has itself, because of all that fit a file the last one decides.
fn place(line: &str, at: &Range<usize>) -> usize {
    let own: &[&str] = if line[at.clone()].ends_with("rg") { &["--glob", "--iglob", "-g"] } else { &["--include"] };
    let rest = &line[at.end..];
    let words = words(rest, quoted(&line[..at.start]));
    let ends = words.iter().enumerate().filter_map(|(n, word)| {
        let value = own.iter().find_map(|name| rest[word.clone()].strip_prefix(name).filter(|value| value.is_empty() || value.starts_with('=') || name.len() == 2))?;
        // `-g '*.ts'` has its value in the next word.
        words.get(if value.is_empty() { n + 1 } else { n }).map(|word| word.end)
    });
    at.end + ends.last().unwrap_or(0)
}

/// Where the words of the command stand that goes on here, up to its end. If it stands in quotes, they end it.
fn words(line: &str, quote: Option<char>) -> Vec<Range<usize>> {
    let (mut out, mut open, mut from, mut signs) = (Vec::new(), Vec::new(), None, line.char_indices().peekable());
    while let Some((n, c)) = signs.next() {
        let is_end = "|;&)`\n".contains(c) || quote == Some(c);
        if open.is_empty() && (is_end || c.is_whitespace()) {
            out.extend(from.take().map(|from| from..n));
            if is_end {
                return out;
            }
            continue;
        }
        from = from.or(Some(n));
        go_on(&mut open, c, &mut signs);
    }
    out.extend(from.map(|from| from..line.len()));
    out
}

/// The quote in which this beginning of a line ends. What is in `$(…)` starts anew.
fn quoted(line: &str) -> Option<char> {
    let (mut open, mut signs) = (Vec::new(), line.char_indices().peekable());
    while let Some((_, c)) = signs.next() {
        go_on(&mut open, c, &mut signs);
    }
    open.pop().filter(|c| *c != '(')
}

/// What is open after this sign.
fn go_on(open: &mut Vec<char>, c: char, signs: &mut Peekable<CharIndices>) {
    let last = open.last().copied();
    match c {
        '\\' if last != Some('\'') => drop(signs.next()),
        '\'' | '"' if last == Some(c) => drop(open.pop()),
        _ if last == Some('\'') => {}
        '"' => open.push(c),
        '\'' | '(' if last != Some('"') => open.push(c),
        '$' if signs.peek().is_some_and(|(_, next)| *next == '(') => {
            signs.next();
            open.push('(');
        }
        ')' if last == Some('(') => drop(open.pop()),
        _ => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The line with the options that a pattern needs, at each search in it.
    fn with(line: &str, pattern: &str) -> Option<String> {
        searches(line).into_iter().try_fold(line.to_string(), |new, at| Some(put(&new, &at, &without(line, &at, pattern)?)))
    }

    #[test]
    fn a_search_leaves_out_what_a_pattern_names() {
        for (line, pattern, other) in [
            ("grep -rn x .", ".env", "grep --exclude=.env -rn x ."),
            ("grep -rn x .", "*.env", "grep --exclude='*.env' -rn x ."),
            ("grep -rn x .", "*/.env", "grep --exclude=.env -rn x ."),
            ("egrep -r x .", "secrets/*", "egrep --exclude-dir=secrets -r x ."),
            ("grep -rn x .", "a/b/**", "grep --exclude-dir=b -rn x ."),
            ("grep -rn x .", "~/.ssh/*", "grep --exclude-dir=.ssh -rn x ."),
            ("grep -rn x .", "prod*", "grep --exclude='prod*' --exclude-dir='prod*' -rn x ."),
            ("rg x", ".env", "rg -g '!.env' x"),
            ("rg x", "secrets/*", "rg -g '!secrets' x"),
            // What stands in quotes is read once more.
            ("sh -c 'grep -r x .'", "*.env", r"sh -c 'grep --exclude=\*.env -r x .'"),
            ("sh -c \"rg x\"", ".env", r#"sh -c "rg -g \!.env x""#),
            ("a=\"$(grep -r x . | wc -l)\"; echo 'it' | grep -r y .", "*.env", "a=\"$(grep --exclude='*.env' -r x . | wc -l)\"; echo 'it' | grep --exclude='*.env' -r y ."),
            ("echo \"it's\"; grep -r x .", "*.env", "echo \"it's\"; grep --exclude='*.env' -r x ."),
            ("(cd a && grep -r x .)", "*.env", "(cd a && grep --exclude='*.env' -r x .)"),
            // The last one that fits a file decides.
            ("grep -rn x --include='*' .", "secrets/*", "grep -rn x --include='*' --exclude-dir=secrets ."),
            ("grep -rn x --include=*.{ts,env} -I . 2>/dev/null | grep -v y", ".env", "grep -rn x --include=*.{ts,env} --exclude=.env -I . 2>/dev/null | grep --exclude=.env -v y"),
            ("grep --include '*' --include=\"*.a b\" -r x .; ls", "*.env", "grep --include '*' --include=\"*.a b\" --exclude='*.env' -r x .; ls"),
            ("sh -c 'grep -r x . --include=*' && ls", ".env", "sh -c 'grep -r x . --include=* --exclude=.env' && ls"),
            ("sh -c \"grep -r x . --include=\\\"*\\\"\"; ls --include", ".env", "sh -c \"grep -r x . --include=\\\"*\\\" --exclude=.env\"; ls --include"),
            ("rg x -g '*' -l --iglob=*.TS a", ".env", "rg x -g '*' -l --iglob=*.TS -g '!.env' a"),
            ("rg -g'*' x $(rg -l -g '*.ts' y)", ".env", "rg -g'*' -g '!.env' x $(rg -l -g '*.ts' -g '!.env' y)"),
            ("rg --glob-case-insensitive -l x", ".env", "rg -g '!.env' --glob-case-insensitive -l x"),
        ] {
            assert_eq!(with(line, pattern).as_deref(), Some(other), "{line} {pattern}");
        }
        for pattern in ["*", "a/*/*", "*/", "[ab].env", "a b", "it's"] {
            assert_eq!(with("grep -rn x .", pattern), None, "{pattern}");
        }
    }

    #[test]
    fn where_a_search_can_start() {
        let found = |line: &str| searches(line).into_iter().map(|at| line[at.start..].split('.').next().unwrap().to_string()).collect::<Vec<_>>();
        assert_eq!(found("grep a . | egrep b .; cd x&&rg c ."), ["rg c ", "egrep b ", "grep a "]);
        assert_eq!(found("sh -c 'grep a .'; x=$(grep b .)"), ["grep b ", "grep a "]);
        assert_eq!(found(r"\grep a .; /usr/bin/grep b ."), ["/usr/bin/grep b ", r"\grep a "]);
        for other in ["git grep a", "git -C b grep a", "mygrep a", "./grep a", "a-grep b", "grep"] {
            assert!(found(other).is_empty(), "{other}");
        }
    }
}
