//! What a line of the shell starts and changes, as far as its text shows it: `cd app && git push` starts two commands, and `echo x > a.txt` changes a file.
//!
//! It is for rules about commands (question 026). Where the text allows two readings, both count, so a rule can refuse too much and rarely too little. What the
//! shell only fills in when it runs stays in a word as `$`, and what isn't understood makes the whole line `lost`. `study/shells.py` of question 026 compares
//! this with what a real shell does. A program can hide what it does, for instance in a script that lay there before. No reader of the line can see that.

mod lines;
mod opens;
mod program;
mod script;
mod search;
mod sed;
mod without;

pub use opens::Opens;
pub use program::{goes, partly, Goes, Through, BLANK};
pub use script::{is_temporary, starred, written_out, Script, NESTED};
pub use search::{Links, Search, Seen};
pub use without::{put, searches, without};
use std::collections::{BTreeMap, BTreeSet};
use std::iter::Peekable;
use std::ops::RangeInclusive;
use std::path::{Path, PathBuf};
use std::str::Chars;

/// One command of a line, in the words that its program gets: without quotes, and without what stands before it, such as `A=1`.
#[derive(Debug, Default, Clone)]
pub struct Single {
    pub words: Vec<String>,
    /// The files that `>` writes to.
    into: Vec<String>,
    /// A `>`, a `<` or `A=(b)` stood in it already.
    beside: bool,
    /// What `A=1` before a command sets.
    values: Vec<String>,
    /// The texts after `<<<`, and the numbers of those after `<<` in `Line::below`.
    texts: Vec<String>,
    told: Vec<String>,
    hears: Vec<usize>,
    /// Its words in a shell that doesn't know `{a,b}`, if they are other ones.
    other: Vec<String>,
    /// The parts of a program in it that name a file which this program may change.
    pub writes: Vec<String>,
    /// The programs in it that go to other computers.
    calls: Vec<String>,
    /// The folders in which another command starts it, as in `env -C app`.
    folders: Vec<String>,
    /// The files that it gets with `<`, or that `xargs` takes its words from.
    pub from: Vec<String>,
    /// The file that it starts as a script, as in `bash a.sh` and `./a.sh`.
    script: Option<String>,
    /// Its output goes to another command.
    feeds: bool,
    /// Its output becomes a word of the line, as in `$(a)`, or goes on from inside another command, as in `sh -c a | b`.
    taken: bool,
    /// Its last words come from another command, as with `xargs`, and later: they came from there.
    fed: bool,
    handed: bool,
    /// A shell that can get its commands from another one, how many texts it has got, and how deep it stands.
    listens: bool,
    /// Nobody knows whether it does, because nobody knows the name of its file, as in `sh "$A"`.
    perhaps: bool,
    heard: usize,
    deep: usize,
    /// How it follows the command before it, and whether it may not run at all, as after `then`.
    join: Join,
    maybe: bool,
    /// The brackets that it stands in. A `cd` counts only inside them. And whether a loop in the same brackets runs it, so that the next round starts where this one ends.
    scope: usize,
    rounds: bool,
    /// Its number in the text. `sudo rm a` is one there, and two here: `sudo rm a` and `rm a`.
    part: usize,
    /// The variables that the line has read by then. `sed` asks: no word shows where a name ends.
    names: BTreeSet<String>,
    /// The names that it tells stand in the words of other commands already. And, for `find -exec`, those that it finds.
    followed: bool,
    hands: bool,
}

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
enum Join {
    #[default]
    Next,
    And,
    Or,
    Pipe,
    /// The one before runs beside it.
    Beside,
}

/// Signs of our own, which no line may hold: a `$` that stands for itself, the signs of `{a,b}` where they aren't in quotes, and the end of a text in lines.
const DOLLAR: char = '\u{F8F0}';
const OPEN: char = '\u{F8F1}';
const COMMA: char = '\u{F8F2}';
const CLOSE: char = '\u{F8F3}';
const LINES: char = '\u{F8F4}';
/// From here to the end of this part of Unicode, each stands for what a loop gives to its name.
const LOOPS: RangeInclusive<char> = '\u{F8F5}'..='\u{F8FF}';
/// Each of these stands for every name that a command finds, as in `cat $(find .)`. How it finds them, `Line::finds` says.
const FINDS: RangeInclusive<char> = '\u{F8E0}'..='\u{F8EE}';
/// What `xargs -I F` puts in the place of `F`.
const GIVEN: char = '\u{F8EF}';
/// All of ours.
const OWN: RangeInclusive<char> = '\u{F8E0}'..='\u{F8FF}';
/// What the shell fills in and nobody knows. It stays unknown when a text is read once more, as in `sh -c`.
pub const UNKNOWN: &str = "$_";

/// These start the command that comes after them, and these end what several commands do together.
const KEYWORDS: &[&str] = &["{", "!", "if", "then", "elif", "else", "while", "until", "do", "coproc"];
const ENDS: &[&str] = &["}", "fi", "done", "esac"];
/// Programs that start the command in their words: the options that take the next word, those that don't, and how many words come before the command. An option
/// that isn't here can do either, and then both count.
const WRAPPERS: &[(&str, &str, &str, usize)] = &[
    ("-", "", "", 0),
    ("sudo", "ughpCDRTUrtc", "AbBEeHiKklnNPSsVv", 0),
    ("doas", "uCa", "nsL", 0),
    ("su", "cgGsTw", "lmpPfh", 1),
    ("env", "uCS", "i0v", 0),
    ("exec", "a", "cl", 0),
    ("command", "", "pvV", 0),
    ("builtin", "", "", 0),
    ("noglob", "", "", 0),
    ("nocorrect", "", "", 0),
    ("time", "of", "pvaq", 0),
    ("nohup", "", "", 0),
    ("nice", "n", "0123456789", 0),
    ("ionice", "cnpPu", "t", 0),
    ("timeout", "sk", "fpv", 1),
    ("repeat", "", "", 1),
    ("xargs", "IEnPLdsaJRS", "0prtxoi123456789", 0),
    ("parallel", "jSNnLaI", "kXmv0", 0),
    ("setsid", "", "cfw", 0),
    ("stdbuf", "ioe", "", 0),
    ("chroot", "", "", 1),
    ("flock", "wEc", "snxueoFv", 1),
    ("watch", "nq", "bcdegtxpr", 0),
    ("script", "cBEIOTm", "aefqr", 1),
    ("strace", "abeEIoOpPsSuUX", "cCdfFhiknqrtTvVwxyYzZ", 0),
    ("unshare", "", "", 0),
    ("nsenter", "", "", 0),
    ("caffeinate", "tw", "dimsu", 0),
    ("busybox", "", "", 0),
    ("toybox", "", "", 0),
];
/// These run a program that can stand in the line, and these words in it say that it changes files.
const PROGRAMS: &[&str] = &["python", "node", "ruby", "perl", "php", "deno", "bun", "lua", "awk", "gawk", "mawk", "osascript"];
const WRITES: &[&str] = &[
    "write", "Write", "unlink", "remove", "rename", "rmtree", "truncate", "move(", "copy", "touch", "mkdir", "symlink", "chmod", "dump(", "save", "to_csv", "to_json", "os.replace", "rmSync", ",'>", ",\">", ",'+", ",\"+", ",'w", ",\"w", ",'a", ",\"a", ",'x", ",\"x", ",'r+", ",\"r+", ",'rb+", ",\"rb+", "('w'", "(\"w\"", "('wb'", "(\"wb\"", "('a'", "(\"a\"", "('x'", "(\"x\"", "('r+", "(\"r+", "mode=",
];
const CALLS: &[&str] = &["urlopen", "requests", "http", "socket", "fetch(", "axios", "connect", "system", "popen", "subprocess", "exec"];
/// What stands in the words of these is a text, or `gal` reads it in another way.
const QUIET: &[&str] = &[
    "echo", "printf", "grep", "egrep", "fgrep", "rg", "ag", "git", "gh", "cat", "head", "tail", "less", "ls", "sed", "jq", "yq", "man", "which", "type", "test", "[", "[[", ":", "true", "false", "export", "read", "local", "declare", "typeset", "readonly", "unset", "set", "cd", "pushd", "popd",
    "mkdir", "touch", "rm", "rmdir", "cp", "mv", "ln", "tee", "wc", "sort", "cut", "tr", "diff", "basename", "dirname", "sleep", "date", "kill", "pkill", "pgrep", "chmod", "find", "trap", "eval", "for", "case",
];
const SHELLS: &[&str] = &["sh", "bash", "zsh", "dash", "ksh", "ash"];
/// Their long options that take nothing. After any other one, nobody knows which word holds the commands.
const SHELL_FLAGS: &[&str] = &["--norc", "--noprofile", "--login", "--posix", "--verbose", "--restricted", "--debugger"];
/// The shell itself gives these another value.
const CHANGING: &[&str] = &[
    "_", "REPLY", "OPTARG", "OPTIND", "OPTERR", "RANDOM", "SRANDOM", "SECONDS", "LINENO", "PWD", "OLDPWD", "IFS", "PIPESTATUS", "MAPFILE", "COPROC", "COLUMNS", "LINES", "EPOCHSECONDS", "EPOCHREALTIME", "BASHPID", "HISTCMD", "FUNCNAME", "DIRSTACK", "GROUPS", "UID", "EUID", "PPID", "SHLVL",
    "PATH", "path", "status", "argv", "match", "MATCH", "pipestatus", "options", "functions", "aliases", "commands",
];
/// These can change any name, and the reader doesn't follow how.
const UNSEEN: &[&str] = &[".", "source", "eval", "trap", "let", "getopts", "fc", "enable", "nameref", "private", "vared", "zmodload", "zparseopts", "zstyle", "autoload"];
/// What stands in a value with such a name is a command: `GIT_PAGER='rm a' git log`, and `git -c core.sshCommand=…`.
const STARTS: &[&str] = &["command", "pager", "editor", "visual", "askpass", "helper", "fsmonitor", "textconv", "program", "driver", "external", "_diff", "git_ssh", "browser", "prompt_command", "bash_env", "ps0", "ps1", "ps4", "lessopen", "lessclose", "uploadpack", "receivepack", "filter", "gitproxy", "hook", ".update", "tocmd", "cccmd", "headercmd", "sendmailcmd", "smtpserver", ".cmd", ".clean", ".smudge", ".process"];
/// These change every file that they name.
const CHANGE_ALL: &[&str] = &["rm", "mv", "ln", "tee", "touch", "truncate", "shred", "unlink", "rmdir", "mkdir", "chmod", "chown", "chgrp", "trash", "sponge", "ex", "ed", "black", "isort", "rustfmt", "dos2unix", "gzip", "gunzip", "xz", "unxz", "bzip2", "bunzip2"];
/// These go through a folder, and change only files of their own kind.
const KINDS: &[(&str, &[&str])] = &[
    ("gofmt", &["go"]), ("goimports", &["go"]), ("rustfmt", &["rs"]), ("black", &["py", "pyi", "ipynb"]), ("isort", &["py", "pyi"]), ("shfmt", &["sh", "bash"]),
    ("prettier", &["js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts", "json", "json5", "jsonc", "css", "scss", "less", "html", "vue", "md", "mdx", "yaml", "yml", "graphql", "gql", "hbs"]),
    ("eslint", &["js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts", "json", "json5", "jsonc", "css", "html", "vue", "svelte", "astro", "md", "mdx"]),
];
/// These change the last one.
const CHANGE_LAST: &[&str] = &["cp", "install", "rsync"];
const GIT_CHANGES: &[&str] = &["checkout", "restore", "rm", "mv", "clean"];
const GIT_FOLDERS: &[&str] = &["clone", "worktree", "submodule", "subtree"];
/// What `gh` does without making a folder or putting files into one. Everything else counts as if it did, also words that aren't known here.
const GH_PLAIN: &[(&str, &[&str])] = &[
    ("api", &[]), ("auth", &[]), ("browse", &[]), ("cache", &[]), ("discussion", &[]), ("issue", &[]), ("label", &[]), ("org", &[]), ("pr", &[]), ("project", &[]), ("ruleset", &[]), ("search", &[]), ("secret", &[]), ("status", &[]),
    ("variable", &[]), ("workflow", &[]), ("gist", &["create", "delete", "edit", "list", "rename", "view"]), ("release", &["create", "delete", "edit", "list", "upload", "view"]), ("repo", &["archive", "delete", "edit", "list", "rename", "view"]),
    ("run", &["cancel", "delete", "list", "rerun", "view", "watch"]), ("skill", &["list", "preview", "publish", "search"]),
];
const GIT_VALUES: &[&str] = &["-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--attr-source", "--super-prefix", "--shallow-file"];
const GIT_FLAGS: &[&str] = &[
    "-p", "-P", "--paginate", "--no-pager", "--bare", "--no-replace-objects", "--no-optional-locks", "--no-lazy-fetch", "--no-advice", "--literal-pathspecs", "--glob-pathspecs", "--noglob-pathspecs", "--icase-pathspecs", "-h", "--help", "-v", "--version",
    "--html-path", "--man-path", "--info-path", "--list-cmds",
];
const CURL_VALUES: &[&str] = &[
    "header", "data", "data-raw", "data-binary", "data-ascii", "data-urlencode", "json", "form", "form-string", "output", "output-dir", "user", "request", "cookie", "cookie-jar", "referer", "max-time", "connect-timeout", "retry", "retry-delay",
    "retry-max-time", "write-out", "upload-file", "cacert", "cert", "key", "range", "limit-rate", "user-agent", "max-redirs", "dump-header", "url", "oauth2-bearer", "ciphers", "interface", "stderr", "trace", "trace-ascii",
];
/// The long ones that take nothing. Any other one can lead to another computer, as `--proxy` does.
const CURL_FLAGS: &[&str] = &[
    "silent", "show-error", "location", "location-trusted", "fail", "fail-with-body", "fail-early", "insecure", "include", "head", "get", "compressed", "verbose", "no-progress-meter", "progress-bar", "remote-name", "remote-name-all", "remote-header-name", "remote-time",
    "create-dirs", "http1.0", "http1.1", "http2", "http3", "ipv4", "ipv6", "globoff", "parallel", "tlsv1.2", "tlsv1.3", "no-buffer", "basic", "digest", "path-as-is", "retry-all-errors", "retry-connrefused", "append", "list-only", "version", "help", "junk-session-cookies", "raw", "disable",
];
const WGET_VALUES: &[&str] = &[
    "header", "post-data", "post-file", "body-data", "method", "user", "password", "output-document", "output-file", "timeout", "tries", "directory-prefix", "user-agent", "level", "accept", "reject",
];
const HTTP_VALUES: &[&str] = &["auth", "print", "output", "timeout"];
/// These go to a place on the web, also when it is written without `https://`, with their options that take the next word.
const CONNECT: &[(&str, &str, &[&str])] = &[
    ("ping", "cWistIlQSTmMpw", &[]),
    ("dig", "bcfkmpqtxy", &[]),
    ("nslookup", "", &[]),
    ("host", "ctNRmWT", &[]),
    ("socat", "", &[]),
    ("mosh", "", &[]),
    ("ftp", "", &[]),
    ("lftp", "eupc", &[]),
    ("curl", "AbcCDdeEFHmoPQrtTuUwXyYzK", CURL_VALUES),
    ("wget", "OPoaeUtTwQBADRIXl", WGET_VALUES),
    ("http", "apAos", HTTP_VALUES),
    ("https", "apAos", HTTP_VALUES),
    ("xh", "apAos", HTTP_VALUES),
    ("aria2c", "dosxjk", &["dir", "out"]),
    ("nc", "wpsiqXIOTVM", &[]),
    ("ncat", "wpsiqXIOTVM", &[]),
    ("telnet", "blne", &[]),
    ("ssh", "bcDEeFIiJLlmOopQRSWwB", &[]),
    ("scp", "cFiloPSXDJ", &[]),
    ("sftp", "bBcFiloPRsSJ", &[]),
    ("rsync", "efTBM", &["rsh", "exclude", "include", "exclude-from", "include-from", "files-from", "filter"]),
];
/// How often a command can stand inside another one, how many readings one word or command can have, and how many commands a line. With more, it isn't understood.
const DEEP: usize = 8;
const MANY: usize = 64;
const MOST: usize = 5_000;

fn name(word: &str) -> &str {
    word.rsplit('/').next().unwrap_or_default().trim_start_matches('=')
}

/// `A=1`, `A+=1` and `A[2]=1`
fn sets(word: &str) -> bool {
    word.split_once('=').is_some_and(|(name, _)| {
        let name = name.split('[').next().unwrap_or_default().trim_end_matches('+');
        !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_')
    })
}

fn is_option(word: &str) -> bool {
    word.len() > 1 && word.starts_with('-')
}

/// What can be joined to short options. In `-qPa` it is `a` when `P` takes a word, and `Pa` when `q` does.
fn joined(short: &str) -> Vec<&str> {
    let letters = short.bytes().take_while(u8::is_ascii_alphanumeric).count();
    if letters > MANY {
        return vec![UNKNOWN];
    }
    (1..=letters).map(|n| short[n..].strip_prefix('=').unwrap_or(&short[n..])).collect()
}

/// Of `-xo` the letter that takes a value, and what stands after it.
fn value<'a>(option: &'a str, letters: &str) -> Option<(char, &'a str)> {
    let (n, c) = option.char_indices().skip(1).find(|(_, c)| letters.contains(*c)).filter(|_| is_option(option) && !option.starts_with("--"))?;
    Some((c, &option[n + c.len_utf8()..]))
}

/// Can it stand in a name?
fn is_letter(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

/// In how many places can this name get a value? Everywhere else it has to stand as `$A` or `${A}`.
fn places_of(line: &str, name: &str) -> usize {
    let part = |c: Option<char>| c.is_some_and(is_letter);
    let places = line.match_indices(name).filter(|(n, _)| {
        let (before, after) = (&line[..*n], line[n + name.len()..].chars().next());
        let used = before.ends_with('$') || (before.ends_with("${") && !matches!(after, Some(':' | '=')));
        !part(before.chars().last()) && !part(after) && !used
    });
    places.count()
}

/// A line without its quotes and line breaks that a `\` ends.
fn unquoted(line: &str) -> String {
    line.replace("\\\n", "").replace(['\'', '"', '\\'], "")
}

/// How often `for A in k; do` stands in the line. In quotes, or without its `do`, it is no loop, and `$A` has the value from outside.
fn loops_of(line: &str, name: &str) -> usize {
    let line = line.replace("\\\n", " ");
    let head = format!("for {name} in");
    let is_loop = |n: usize| {
        let first = line[..n].chars().next_back().is_none_or(|c| c.is_whitespace() || ";({&|!".contains(c));
        let list = line[n + head.len()..].split_once([';', '\n']).filter(|(list, _)| list.starts_with(char::is_whitespace));
        first && list.and_then(|(_, rest)| rest.trim_start().strip_prefix("do")).is_some_and(|rest| rest.starts_with(char::is_whitespace))
    };
    line.match_indices(&head).filter(|(n, _)| is_loop(*n)).count()
}

/// How often `A` stands in the line as an option, as in `[ -f "$f" ]` and `find -type f`.
fn options_of(line: &str, name: &str) -> usize {
    let ends = |rest: &str| rest.chars().next().is_none_or(char::is_whitespace);
    [format!(" -{name}"), format!(" -type {name}")].iter().map(|option| line.match_indices(option.as_str()).filter(|(n, _)| ends(&line[n + option.len()..])).count()).sum()
}

/// In one shell `((a b))` calculates, and in another one it starts `a`. Only in a calculation, a sign stands between two words.
fn is_sum(text: &str) -> bool {
    let part = |c: Option<char>| c.is_some_and(|c| c.is_alphanumeric() || "_$)(".contains(c));
    // `-f` and `../a` begin a new word of a command. A calculation has `- 1`, and hardly ever `a -f`.
    let begins = |w: &str| part(w.chars().next()) || w.starts_with('.') || w.starts_with(['-', '/']) && w[1..].starts_with(char::is_alphabetic);
    let words: Vec<&str> = text.split_whitespace().collect();
    // In `((A=1 && $B))`, nobody knows whether `$B` is a number or a command.
    let alone = text.split([';', '&', '|', ',', '\n']).map(|p| p.trim_matches([' ', '"', '\'', '!', '(', ')'])).any(|p| p.starts_with('$') && p[1..].chars().all(|c| part(Some(c)) || "{}".contains(c)));
    !alone && !words.windows(2).any(|w| part(w[0].chars().last()) && begins(w[1])) && text.contains(|c: char| "+-*/%<>=!&|^~?:".contains(c))
}

/// The parts of a program that name a file which it may change: all if it changes any, but not those that only read.
fn written(program: &str) -> Vec<String> {
    let has = |text: &str, all: &[&str]| all.iter().any(|w| text.contains(w));
    let tight: String = program.chars().filter(|c| *c != ' ').collect();
    if !has(&tight, WRITES) {
        return Vec::new();
    }
    let reads = |part: &str| has(part, &["read", "load", "open("]) && !has(&part.replace(' ', ""), WRITES);
    program.split(['\n', ';']).filter(|part| !reads(part)).map(String::from).collect()
}

/// The address of a computer, or an empty one if nobody knows which it is.
fn address(host: &str) -> String {
    if shown(host).contains('$') { String::new() } else { format!("http://{host}") }
}

/// Of `GIT_PAGER=less` and `core.pager=less` the command.
fn started(setting: &str) -> Option<String> {
    let (name, value) = setting.split_once('=')?;
    let more = name.ends_with('+');
    let name = name.trim_end_matches('+').to_ascii_lowercase();
    // With `+=`, nobody knows what stands before it. `GIT_CONFIG_VALUE_0` is the value of any setting.
    if name == "git_allow_protocol" || name.starts_with("git_config_") && ["parameters", "key_", "value_"].iter().any(|s| name["git_config_".len()..].starts_with(s)) {
        return Some(UNKNOWN.into());
    }
    // `A[2]` is a place in `A`, but in `difftool.a[.cmd` the sign is a part of the name.
    let starts = |name: &str| name == "env" || STARTS.iter().any(|s| name.ends_with(s));
    (starts(&name) || name.split('[').next().is_some_and(starts)).then(|| if more { UNKNOWN.into() } else { value.trim_start_matches(['!', '|']).to_string() })
}

/// Can this file be what comes from the command before, as in `sh /dev/stdin`, or a connection?
fn is_device(file: &str) -> bool {
    ["dev/", "proc/", "fd/"].iter().any(|d| file.contains(d)) || name(file) == "stdin" || name(file).chars().all(|c| c.is_ascii_digit())
}

/// Is this a command whose name we know, and that can do something a rule is about?
fn is_known(name: &str) -> bool {
    SHELLS.contains(&name) || CHANGE_ALL.contains(&name) || ["cp", "rsync", "git"].contains(&name) || CONNECT.iter().any(|c| c.0 == name) || WRAPPERS.iter().any(|c| c.0 == name && name != "-")
}

/// What nobody knows in a line before it runs, as it is written there: the word that a rule about one of these commands stumbles on, or else the first one.
pub fn unknown(line: &str, patterns: &BTreeSet<&str>) -> Option<String> {
    let mut read = read(line);
    let open = |one: &Single| one.words.iter().chain(&one.into).map(|w| shown(w)).find(|w| w.contains('$'));
    let stumbles = read.commands.iter().filter(|one| one.head().contains('$') || patterns.iter().any(|p| one.may_be(p)));
    let word = stumbles.chain(&read.commands).find_map(open)?;
    if !word.contains(UNKNOWN) {
        return Some(format!("`{}`", plain(&word)));
    }
    // The reader forgets the name of what the line itself fills in, so the first such name is taken from the line.
    let names = line.match_indices('$').map(|(n, _)| line[n + 1..].trim_start_matches('{')).map(|rest| rest.split(|c| !is_letter(c)).next().unwrap_or_default());
    let name = names.filter(|n| n.starts_with(|c: char| is_letter(c) && !c.is_ascii_digit())).find(|n| read.places_of(n) > 0 && read.value(n, 0, true).is_none());
    Some(name.map_or("a part of it".into(), |n| format!("`${n}`")))
}

/// Can a command in this line be one that the pattern is about?
pub fn stumbles(line: &str, pattern: &str) -> bool {
    let read = read(line);
    read.lost || read.commands.iter().any(|one| one.may_be(pattern))
}

/// The signs in `:h:t` that begin here, if zsh takes them for signs. In `$HOST:health` there are none.
fn modifiers(chars: &std::iter::Peekable<std::str::Chars>) -> Vec<char> {
    let (mut ahead, mut out) = (chars.clone(), Vec::new());
    while ahead.next() == Some(':') {
        match ahead.next().filter(|c| "htreaAPlu".contains(*c)) {
            Some(sign) if !ahead.peek().is_some_and(|c| is_letter(*c)) => out.push(sign),
            _ => break,
        }
    }
    out
}

/// `a/b.c` after `:h` is `a`, after `:t` `b.c`, after `:r` `a/b`, and after `:e` `c`. The other signs name the same file.
fn modified(value: &str, sign: char) -> String {
    let (folder, last) = value.rsplit_once('/').unwrap_or((".", value));
    let (stem, end) = last.rsplit_once('.').unwrap_or((last, ""));
    match sign {
        'h' => if folder.is_empty() { "/" } else { folder }.into(),
        't' => last.into(),
        'r' => value[..value.len() - (last.len() - stem.len())].into(),
        'e' => end.into(),
        'l' => value.to_lowercase(),
        'u' => value.to_uppercase(),
        _ => value.into(),
    }
}

/// What stands behind a folder that everybody knows, as in `$PWD/a`
fn known(word: &str) -> Option<&str> {
    ["$PWD", "${PWD}", "$HOME", "${HOME}"].iter().find_map(|name| word.strip_prefix(name)).filter(|rest| rest.is_empty() || rest.starts_with('/'))
}

/// Does nobody know a part of this name before the command runs?
fn hides_a_part(word: &str) -> bool {
    known(word).unwrap_or(word).contains('$')
}

/// Is this the same place from everywhere?
fn is_whole_path(word: &str) -> bool {
    word.starts_with(['/', '~']) || word.starts_with("$HOME") || word.starts_with("${HOME}")
}

/// Can this word be anything? A name from outside, as in `$A/a`, is taken for a folder.
fn is_open(word: &str) -> bool {
    word.starts_with(UNKNOWN) || (word.starts_with('$') && !word.contains('/') && known(word).is_none())
}

/// A word as the shell gives it to a program.
pub fn plain(word: &str) -> String {
    word.replace(DOLLAR, "$")
}

/// Does a word hold names that a command finds?
pub fn has_sign(word: &str) -> bool {
    word.contains(|c| FINDS.contains(&c))
}

/// A word for whom it doesn't matter which files are there: what a command finds is unknown.
pub fn shown(word: &str) -> String {
    word.replace(|c| FINDS.contains(&c) || c == GIVEN, UNKNOWN)
}

impl Single {
    #[cfg(test)]
    fn text(&self) -> String {
        self.words.join(" ")
    }

    fn all(&mut self) -> impl Iterator<Item = &mut String> {
        [&mut self.words, &mut self.into, &mut self.values, &mut self.texts, &mut self.other, &mut self.from, &mut self.folders].into_iter().flatten()
    }

    fn holds(&self, sign: char) -> bool {
        self.clone().all().any(|w| w.contains(sign))
    }

    /// With a value for this sign. `~/a` is a place only at the beginning of a word.
    fn with(&self, sign: char, value: &str) -> Self {
        let mut one = self.clone();
        one.all().for_each(|w| *w = if value.starts_with('~') && w.find(sign).is_some_and(|n| n > 0) { w.replace(sign, UNKNOWN) } else { w.replace(sign, value) });
        one
    }

    /// Its text in the ways that a rule can mean it: `/usr/bin/git -C app push` is `git push` too.
    pub fn texts(&self) -> Vec<String> {
        let (mut from, mut options) = (vec![1], 0);
        for n in 1..self.words.len() {
            if is_option(&self.words[n]) {
                options += 1;
            } else if options > 0 && from.len() <= options + 1 {
                from.push(n);
            } else {
                break;
            }
        }
        from.extend(self.git());
        let of = |head: &str, n: usize| shown(&std::iter::once(head).chain(self.words.iter().skip(n).map(String::as_str)).collect::<Vec<_>>().join(" "));
        let heads = [self.words.first().map_or("", String::as_str), self.head()];
        let all: BTreeSet<String> = heads.iter().flat_map(|h| from.iter().map(|n| of(h, *n))).filter(|t| !t.is_empty()).collect();
        all.into_iter().collect()
    }

    /// Does it start the command in its words, as `sudo` does?
    pub fn starts_another(&self) -> bool {
        WRAPPERS.iter().any(|w| w.0 == self.head())
    }

    /// Does it say what it says to the next command alone, and get nothing but what the one before says?
    fn stands_alone(&self) -> bool {
        self.into.iter().all(|f| f == "/dev/null") && [&self.from, &self.values, &self.told].iter().all(|all| all.is_empty()) && self.hears.is_empty() && self.starts_in().is_empty()
    }

    /// Does it only read or write text? Then what stands in its words is no command.
    fn is_quiet(&self) -> bool {
        QUIET.contains(&self.head()) || PROGRAMS.contains(&self.program())
    }

    /// `python3.12` as `python`
    pub fn program(&self) -> &str {
        self.head().trim_end_matches(|c: char| c.is_ascii_digit() || c == '.')
    }

    /// What a program that nobody knows may start, as in `with-keys run -- npm publish`.
    pub fn inside(&self) -> Vec<String> {
        let all = if self.is_quiet() { 0 } else { self.words.len().min(MANY) };
        (1..all).map(|n| shown(&self.words[n..].join(" "))).collect()
    }

    /// The names of computers in its words that hold this one: `a.example.org` for `example.org`.
    pub fn mentions(&self, host: &str) -> Vec<String> {
        let quiet = self.is_quiet() && (self.head() != "git" || ["commit", "log", "grep", "tag"].contains(&self.git_does()));
        let part = |c: &char| c.is_alphanumeric() || "-.".contains(*c);
        let mut out = Vec::new();
        for text in self.words.iter().filter(|_| !quiet).chain(&self.calls).map(|w| w.to_ascii_lowercase()) {
            for (n, _) in text.match_indices(host) {
                let before = text[..n].chars().rev().take_while(part).map(char::len_utf8).sum::<usize>();
                let after = text[n..].chars().take_while(part).map(char::len_utf8).sum::<usize>();
                out.push(text[n - before..n + after].trim_matches(['.', '-']).to_string());
            }
        }
        out
    }

    /// Could this be a command that the pattern is about, if one knew what the shell fills in?
    pub fn may_be(&self, pattern: &str) -> bool {
        let fixed = &pattern[..pattern.find(['*', '?', '[']).unwrap_or(pattern.len())];
        let more = !pattern[fixed.len()..].trim_matches('*').is_empty();
        // What comes after an option is mostly a text, as in `git commit -m "$TEXT"`.
        let open = || (1..self.words.len()).any(|n| is_open(&shown(&self.words[n])) && !is_option(&self.words[n - 1]));
        // Where the first part begins that nobody knows. `$HOME/a` is a place, and no other word.
        let first = |t: &str| {
            let words = t.split(' ').scan(0, |at, w| Some((std::mem::replace(at, *at + w.len() + 1), w)));
            words.filter(|(_, w)| !w.starts_with('$') || is_open(w)).find_map(|(at, w)| Some(at + w.find('$')?))
        };
        self.texts().iter().any(|t| first(t).is_some_and(|n| fixed.starts_with(&t[..n])) || (more && t.starts_with(fixed) && open()))
    }

    /// The name of the program: `/usr/bin/git` as `git`
    pub fn head(&self) -> &str {
        self.words.first().map_or("", |w| name(w))
    }

    fn is_empty(&self) -> bool {
        self.words.is_empty() && self.into.is_empty() && self.from.is_empty() && self.values.is_empty()
    }

    fn flag(&self, letters: &[char], long: &[&str]) -> bool {
        // Many programs also take the beginning of a long option.
        let is = |l: &str| long.iter().any(|n| l.starts_with(n) || (l.len() > 2 && n.starts_with(l.split('=').next().unwrap_or(l))));
        // In `cp -t../app a` only `t` is an option.
        let takes: &[char] = if ["cp", "mv", "ln", "install"].contains(&self.head()) { &['t', 'S', 'm', 'o', 'g'] } else { &[] };
        let own = |w: &str| w.starts_with('-') && w[..w.find(takes).map_or(w.len(), |n| n + 1)].contains(letters);
        self.has_odd_option() || self.words.iter().any(|w| w.strip_prefix("--").map_or(own(w), is))
    }

    /// In `sed -$(echo i) a` nobody knows the option, so it can be any.
    fn has_odd_option(&self) -> bool {
        self.words.iter().skip(1).any(|w| w.starts_with('-') && w.split('=').next().is_some_and(|n| n.contains('$')))
    }

    /// Whether one of its words can be an option that nobody sees, as in `find a $B` and `cp $B a`.
    fn has_unknown(&self) -> bool {
        self.has_odd_option() || self.words.iter().skip(1).any(|w| is_open(w))
    }

    /// In `sed $A s/x/y/ a` the first word can be an option too.
    fn may_have_option(&self) -> bool {
        let first = self.words.iter().position(|w| w.starts_with('$')).unwrap_or(self.words.len());
        // With `-e s/x/y/`, each word after it is a file already.
        let given = usize::from(!self.words.iter().any(|w| ["-e", "-f"].contains(&w.as_str()) || w.starts_with("--expr") || w.starts_with("--file")));
        self.has_odd_option() || self.words.iter().skip(first + 1).filter(|w| !is_option(w)).count() > given
    }

    fn free(&self) -> impl Iterator<Item = &str> {
        self.words.iter().skip(1).filter(|w| !w.starts_with('-')).map(String::as_str)
    }

    /// The word after each of these.
    fn after(&self, is: impl Fn(&str) -> bool) -> Vec<&str> {
        self.words.windows(2).filter(|w| is(&w[0])).map(|w| w[1].as_str()).collect()
    }

    /// Where the word lies that says what `git` does.
    fn git(&self) -> Option<usize> {
        let mut n = 1;
        while self.head() == "git" && self.words.get(n)?.starts_with('-') {
            n += if GIT_VALUES.contains(&self.words[n].as_str()) { 2 } else { 1 };
        }
        (self.head() == "git" && n < self.words.len()).then_some(n)
    }

    /// Where it has an option before its command that we don't know. Then nobody knows which word its command is.
    fn git_odd(&self) -> Option<usize> {
        let own = self.words.get(1..self.git().unwrap_or(self.words.len())).filter(|_| self.head() == "git")?;
        let mut value = false;
        own.iter().position(|w| {
            if std::mem::take(&mut value) {
                return false;
            }
            value = GIT_VALUES.contains(&w.as_str());
            let name = w.split('=').next().unwrap_or_default();
            !value && !GIT_FLAGS.contains(&name) && !(w.starts_with("--") && GIT_VALUES.contains(&name))
        }).map(|n| n + 1)
    }

    pub fn git_does(&self) -> &str {
        self.git().map_or("", |n| &self.words[n])
    }

    /// Can it make a folder, or put files into one? Only when it is written out that it does something else, it can't.
    fn gh_makes(&self) -> bool {
        let word = |n: usize| self.words.get(n).map_or("", String::as_str);
        self.head() == "gh" && !GH_PLAIN.iter().any(|(first, then)| word(1) == *first && (then.is_empty() || then.contains(&word(2))))
    }

    /// Does it throw away what was changed in any file?
    fn git_drops(&self) -> bool {
        let force = self.flag(&['f'], &["force", "hard", "discard-changes"]);
        match self.git_does() {
            "reset" | "checkout" | "switch" => force,
            "stash" => !self.words.get(self.git().unwrap_or_default() + 1).is_some_and(|w| ["list", "show", "drop", "clear", "create", "store"].contains(&w.as_str())),
            _ => false,
        }
    }

    /// The words of `sed` and `perl` that name files, and not what to do with them.
    fn edited(&self) -> Vec<String> {
        // What stands after the `i` in `-i.bak` belongs to it.
        let (ends, stops) = if self.head() == "perl" { ("eE", "iFIMm") } else { ("ef", "i") };
        let script = |w: &str| match w.strip_prefix("--") {
            Some(long) => long.split('=').next().filter(|l| !l.is_empty() && ["expression", "file"].iter().any(|n| n.starts_with(l))).map(|l| l.len() == long.len()),
            None => value(w, &format!("{ends}{stops}")).filter(|(c, _)| ends.contains(*c)).map(|(_, rest)| rest.is_empty()),
        };
        let given = self.words.iter().any(|w| script(w).is_some());
        let files = self.words.windows(2).filter(|w| !w[1].is_empty() && !is_option(&w[1]) && script(&w[0]) != Some(true)).map(|w| w[1].clone());
        let mut files: Vec<String> = files.collect();
        // In `sed -i $A a`, the first word can be several, and then the others are files.
        let first = (!given && !files.is_empty()).then(|| files.remove(0));
        files.extend(first.filter(|w| w.starts_with('$')).map(|_| UNKNOWN.into()));
        files
    }

    /// Does it leave alone what is in a folder that it names? `mkdir -p a` changes nothing in `a`.
    pub fn stays_outside(&self) -> bool {
        ["mkdir", "touch", "rmdir"].contains(&self.head()) || (["chmod", "chown", "chgrp"].contains(&self.head()) && !self.flag(&['R'], &["recursive"]))
    }

    /// The folders that it makes, as `mkdir a` and `git clone b a` do.
    fn makes(&self) -> Vec<String> {
        match self.head() {
            "mkdir" => self.free().map(String::from).collect(),
            _ if ["clone", "worktree", "init"].contains(&self.git_does()) => self.changes(),
            _ => Vec::new(),
        }
    }

    /// The words that name what it changes with all that is in it, as `rm -r a` does.
    pub fn changes_whole(&self) -> Vec<String> {
        let all: Vec<String> = self.free().map(String::from).collect();
        match self.head() {
            "rm" | "shred" | "trash" | "chmod" | "chown" | "chgrp" => all,
            // With an option that nobody knows, the last one can go away too.
            "mv" => if self.has_odd_option() { all } else { self.sources() },
            _ if ["rm", "mv"].contains(&self.git_does()) => self.words[self.git().unwrap_or_default() + 1..].iter().filter(|w| !w.starts_with('-')).cloned().collect(),
            _ => Vec::new(),
        }
    }

    /// Does it only add what it names to a folder? `cp a b` changes nothing in `b` but `b/a`, and what `cp -r a b` puts there `copies` says.
    pub fn adds(&self) -> bool {
        ["mv", "ln", "cp", "install", "rsync"].contains(&self.head()) && !self.has_unknown() && !self.flag(&[], &["delete", "delete-after", "delete-before", "delete-excluded"])
    }

    /// Is this source of `rsync` on another machine, such as `host:`? Then nobody knows what it brings.
    pub fn is_remote(&self, source: &str) -> bool {
        self.head() == "rsync" && source.split('/').next().is_some_and(|first| first.contains(':'))
    }

    /// Can a copy or a move give what it puts other names than those at the end of the words it takes from?
    pub fn renames(&self) -> bool {
        match self.head() {
            "rsync" => self.flag(&['R'], &["relative", "files-from"]),
            _ => self.flag(&['T'], &["no-target-directory", "parents"]),
        }
    }

    /// Where `cp -r` and `rsync` put what is in a folder: `cp -r a b` into `b/a` if `b` is there and into `b` if it isn't, and `rsync a/ b` into `b`.
    pub fn copies(&self) -> Vec<(String, String)> {
        let deep = self.head() == "rsync" || self.head() == "cp" && self.flag(&['r', 'R', 'a'], &["recursive", "archive"]);
        let (into, mut from) = self.into_and_from();
        // With an option that nobody knows, the first one can be the place too, as in `cp -t a b`.
        let first = from.first().filter(|_| self.has_odd_option()).cloned();
        let to: BTreeSet<String> = into.or_else(|| from.pop()).into_iter().chain(first).collect();
        let inside = |from: &str| if self.head() == "rsync" { from.ends_with('/') } else { from == "." || from.ends_with("/.") };
        let both = |from: &String, to: &String| {
            let own = format!("{to}/{}", name(from.trim_end_matches('/')));
            if inside(from) { vec![to.clone()] } else { vec![own, to.clone()] }
        };
        // `a.org:b` is on another computer.
        let here = to.iter().filter(|to| deep && !to.contains(':'));
        here.flat_map(|to| from.iter().flat_map(move |f| both(f, to).into_iter().map(|to| (f.clone(), to)))).collect()
    }

    /// Does it say that the place which it puts something into is a folder, as `cp -t b a` does?
    pub fn names_a_folder(&self) -> bool {
        (CHANGE_LAST.contains(&self.head()) || ["mv", "ln"].contains(&self.head())) && self.into_and_from().0.is_some()
    }

    /// Which files of a folder it changes, if it is a program that tidies code.
    pub fn kinds(&self) -> Option<Search> {
        KINDS.iter().find(|k| k.0 == self.head()).map(|k| Search::only(k.1))
    }

    /// Can it put something into a place? All that change files can, except those that only make empty folders, take away, or say who may open them.
    pub fn puts(&self) -> bool {
        !["mkdir", "rm", "rmdir", "unlink", "shred", "trash", "touch", "chmod", "chown", "chgrp"].contains(&self.head())
    }

    /// `unzip` with `-l`, `-p` and the like lists, tests or shows, and writes no file. Its options stand before the archive: what follows names files, as in `unzip a.zip b -v`.
    fn only_shows(&self) -> bool {
        let (mut words, mut shows) = (self.words.iter().skip(1), false);
        while let Some(option) = words.next().and_then(|w| w.strip_prefix('-')) {
            // A second `-` takes an option back, as `-t --t` does.
            if option.contains('-') {
                return false;
            }
            for (at, letter) in option.char_indices() {
                shows |= "clptvzZ".contains(letter);
                // What follows these isn't a letter, as the password in `-Psecret`. Alone at the end, the next word is it.
                if "dxPIO".contains(letter) {
                    if letter != 'x' && at + 1 == option.len() {
                        words.next();
                    }
                    break;
                }
            }
        }
        shows
    }

    /// The words that can name a file or a folder which this command changes.
    pub fn changes(&self) -> Vec<String> {
        let mut out = self.into.clone();
        let free: Vec<String> = self.free().map(String::from).collect();
        let last = CHANGE_LAST.contains(&self.head());
        let into = last || ["mv", "ln"].contains(&self.head());
        let (to, from) = if into { self.into_and_from() } else { (None, Vec::new()) };
        match self.head() {
            // What stands in a patch, nobody reads here.
            "patch" => out.push(UNKNOWN.into()),
            _ if ["apply", "am"].contains(&self.git_does()) => out.push(UNKNOWN.into()),
            _ if GIT_CHANGES.contains(&self.git_does()) || self.git_drops() => {
                out.extend(self.words[self.git().unwrap_or_default() + 1..].iter().filter(|w| !w.starts_with('-')).cloned());
                out.extend((self.git_does() == "clean" || self.git_drops()).then(|| ".".into()));
            }
            // They make a folder with files in it, called as somebody says or as the repository. Any word may be the one, also one that is joined to its option,
            // as in `--prefix=a`, `--pref=a`, `-Pa` and `-qP=a`: which options there are, and which of them take a word, git and gh know.
            _ if GIT_FOLDERS.contains(&self.git_does()) || self.gh_makes() => {
                for word in self.words[1..].iter().flat_map(|w| match w.strip_prefix("--") {
                    Some(long) => long.split_once('=').map(|(_, name)| name).into_iter().collect(),
                    None => w.strip_prefix('-').map_or(vec![w.as_str()], joined),
                }) {
                    let from = word.trim_end_matches('/').trim_end_matches("/.git");
                    out.extend([word.to_string(), from.rsplit(['/', ':']).next().unwrap_or(from).trim_end_matches(".git").to_string()]);
                }
            }
            "dd" => out.extend(free.iter().filter_map(|w| w.strip_prefix("of=").or(w.split('=').next().filter(|n| n.contains('$')).map(|_| UNKNOWN))).map(String::from)),
            "uniq" | "xxd" if free.len() > 1 => out.extend(free.last().cloned()),
            "split" => out.extend(free.get(1).map(|w| format!("{w}*"))),
            "find" => {
                out.extend(self.after(|w| w.starts_with("-fprint") || w == "-fls").into_iter().map(String::from));
                // `find a $A` can be `find a -delete`. What a `-delete` takes away that stands there, `deletes` says.
                out.extend(if self.has_unknown() { self.places() } else { Vec::new() });
            }
            "sed" | "perl" if self.flag(&['i'], &["i"]) || self.may_have_option() => out.extend(if self.may_have_option() { free.clone() } else { self.edited() }),
            // `sed $A` can be `sed -i s/a/b/ c`. In `sed "$A" c`, the first word is mostly what to do, and only `c` can be a file.
            "sed" | "perl" if self.words.get(1).is_some_and(|w| is_open(w)) => out.extend(free.iter().skip(usize::from(free.len() > 1)).cloned()),
            "sort" if self.may_have_option() => out.extend(free.iter().cloned()),
            "tar" | "unzip" if self.has_unknown() => out.push(UNKNOWN.into()),
            "tar" if self.flag(&['x'], &["extract", "get"]) || self.words.get(1).is_some_and(|w| !w.starts_with('-') && w.contains('x')) => out.push(".".into()),
            "tar" => out.extend(self.after(|w| w == "--file" || (!w.starts_with("--") && w.ends_with('f'))).into_iter().take(1).map(String::from)),
            "zip" => out.extend(free.first().cloned()),
            "unzip" if self.only_shows() => {}
            "unzip" => out.push(self.after(|w| w == "-d").first().unwrap_or(&".").to_string()),
            // `prettier --write a` and `gofmt -w a`
            head if CHANGE_ALL.contains(&head) || (!self.is_quiet() && self.flag(&[], &["write", "fix", "in-place", "inplace"])) || (["gofmt", "goimports", "shfmt", "prettier"].contains(&head) && (self.has_unknown() || self.flag(&['w'], &[]))) || (["yq", "clang-format", "autopep8", "gsed", "ruby"].contains(&head) && (self.has_unknown() || self.flag(&['i'], &[]))) || (head == "ruff" && self.words.iter().any(|w| w == "format")) => out.extend(free.iter().cloned()),
            _ if last && self.has_odd_option() => out.extend(free.iter().cloned()),
            _ if last && to.is_none() => out.extend(free.last().cloned()),
            _ => {}
        }
        if into {
            // Into a folder, each file keeps its name.
            let any = free.iter().filter(|_| self.may_have_option());
            let folders = to.iter().chain(from.last().filter(|_| to.is_none())).chain(any).take(MANY);
            out.extend(folders.flat_map(|to| from.iter().map(move |from| format!("{to}/{}", name(from.trim_end_matches('/'))))).collect::<Vec<_>>());
            out.extend(self.has_unknown().then(|| UNKNOWN.into()));
            out.extend(to);
        }
        // `-o a`, `-so a`, `-oa` and `--output=a`
        let letters = match self.head() {
            "curl" => "oDc",
            "wget" => "oOa",
            "sort" => "o",
            _ => "",
        };
        let long = |w: &str| w.strip_prefix("--").filter(|l| l.len() > 3).is_some_and(|l| ["output", "output-document", "output-file", "dump-header", "cookie-jar", "trace", "trace-ascii", "stderr", "outfile", "out-file", "log-file"].iter().any(|n| n.starts_with(l)));
        out.extend(self.after(|w| long(w) || value(w, letters).is_some_and(|(_, rest)| rest.is_empty()) || ["-o", "-O", "-out"].contains(&w) || (!self.is_quiet() && is_option(w) && !w.starts_with("--") && w.ends_with(['o', 'O']))).into_iter().map(String::from));
        out.extend(self.words.iter().filter_map(|w| value(w, letters)).filter(|(_, rest)| !rest.is_empty()).map(|(_, rest)| rest.into()));
        out.extend(self.words.iter().filter_map(|w| w.split_once('=')).filter(|(name, _)| long(name)).map(|(_, file)| file.into()));
        let remote = |sign: char| self.words.iter().any(|w| value(w, "AbcCDdeEFHmoPQrtTuUwXyYzKOJ").is_some_and(|(c, rest)| c == sign || ("OJ".contains(c) && rest.contains(sign))));
        if self.head() == "curl" && (remote('O') || self.flag(&[], &["remote-name"])) {
            // Its name comes from the other computer.
            out.extend((remote('J') || self.flag(&[], &["remote-header-name", "output-dir"])).then(|| UNKNOWN.into()));
            out.extend(free.iter().map(|w| name(w).split(['?', '#']).next().unwrap_or_default().to_string()));
        }
        out.extend((!letters.is_empty() && self.has_unknown()).then(|| UNKNOWN.into()));
        if self.head() == "sed" {
            out.extend(self.sed().0.into_iter().flat_map(|script| script.writes).map(String::from));
        }
        out.retain(|w| !w.is_empty());
        out
    }

    /// The folder that the commands after it start in.
    fn goes_to(&self) -> Option<String> {
        let to = match self.head() {
            "popd" => "-",
            "cd" | "pushd" => match self.words[1..].iter().map(String::as_str).filter(|w| *w == "-" || !is_option(w) || w[1..].starts_with(|c: char| c.is_ascii_digit())).collect::<Vec<_>>()[..] {
                [] => ["-", "~/"][usize::from(self.head() == "cd")],
                [to] if to == "-" || !to.starts_with(['-', '+']) => to,
                // `cd -2` and `cd a b` mean something else in each shell.
                _ => UNKNOWN,
            },
            _ => return None,
        };
        Some(shown(if ["$OLDPWD", "${OLDPWD}"].contains(&to) { "-" } else { to }))
    }

    /// Does it start a program that stands in a file, as `python3 a.py` does?
    fn starts_a_file(&self) -> bool {
        let is_told = |w: &String| ["-", "-c", "-e", "-m", "-p", "--eval", "--print"].contains(&w.as_str());
        let program = self.program();
        PROGRAMS.contains(&program) && !program.ends_with("awk") && !self.words.iter().any(is_told) && self.words.iter().skip(1).any(|w| !w.starts_with('-'))
    }

    /// The folders that it goes to by itself, one after the other, as in `git -C app`.
    fn starts_in(&self) -> Vec<String> {
        let mut out: Vec<String> = self.folders.iter().map(|w| shown(w)).collect();
        if !["git", "make", "tar"].contains(&self.head()) {
            return out;
        }
        let same = |w: &'_ str| ["-C", "--directory", "--work-tree"].contains(&w);
        let joined = self.words.iter().filter_map(|w| ["--directory=", "--work-tree=", "-C"].iter().find_map(|s| w.strip_prefix(s)).filter(|w| !w.is_empty()));
        out.extend(self.after(same).into_iter().chain(joined).map(shown));
        out
    }

    /// The web addresses that it names, with an empty one if it goes somewhere and nobody knows where. A command that only writes its words down doesn't go there.
    pub fn addresses(&self) -> Vec<String> {
        let mut out = Vec::new();
        // `echo a > /dev/tcp/example.org/80` goes there, and nobody knows whether `> $(a)` does.
        for word in self.into.iter().chain(&self.from).chain(&self.words) {
            if let Some((_, to)) = word.split_once("/dev/tcp/").or_else(|| word.split_once("/dev/udp/")).filter(|(before, _)| before.is_empty() || !self.is_quiet()) {
                let host = to.split('/').next().unwrap_or_default();
                out.push(address(host));
            }
        }
        out.extend(self.into.iter().chain(&self.from).filter(|w| w.starts_with(UNKNOWN) || (w.starts_with("/dev/") && w.contains('$'))).map(|_| String::new()));
        // `https_proxy=example.org curl …`
        out.extend(self.values.iter().chain(&self.words).filter(|w| sets(w) && w.split('=').next().is_some_and(|n| n.to_ascii_lowercase().ends_with("_proxy"))).map(|_| String::new()));
        if ["echo", "printf"].contains(&self.head()) || self.git_does() == "commit" {
            return out;
        }
        for word in self.words.iter().chain(&self.values) {
            let (small, mut from) = (word.to_ascii_lowercase(), 0);
            while let Some(n) = ["https://", "http://"].iter().filter_map(|s| small[from..].find(s)).min() {
                let one = &word[from + n..];
                let one = &one[..one.find(|c: char| c.is_whitespace() || "\"'<>|;)},".contains(c)).unwrap_or(one.len())];
                from += n + one.len().max(7);
                out.push(one.to_string());
            }
        }
        let Some((program, letters, long)) = CONNECT.iter().find(|c| c.0 == self.head()) else { return out };
        let belongs = |w: &str| w.strip_prefix("--").map_or(value(w, letters).is_some_and(|(_, rest)| rest.is_empty()), |l| long.contains(&l));
        let mut to: Vec<&str> = (1..self.words.len()).filter(|n| !is_option(&self.words[*n]) && !(*n > 1 && belongs(&self.words[n - 1]))).map(|n| self.words[n].as_str()).collect();
        match *program {
            "ssh" => to.truncate(1),
            "nc" | "ncat" | "telnet" => to.retain(|w| !w.chars().all(|c| c.is_ascii_digit() || c == '-')),
            "http" | "https" | "xh" => {
                to.retain(|w| !w.chars().all(|c| c.is_ascii_uppercase()));
                to.truncate(1);
            }
            "scp" | "rsync" => {
                to.retain(|w| w.contains('$') || w.split_once(':').is_some_and(|(host, _)| !host.contains('/')));
                to.iter_mut().filter(|w| !w.contains("://")).for_each(|w| *w = w.split(':').next().unwrap_or(w));
            }
            _ => {}
        }
        // From a list, or by way of another place.
        let short = |w: &str, letters: &str| is_option(w) && !w.starts_with("--") && w.contains(|c| letters.contains(c));
        let other = |w: &str| ["proxy", "hostname"].iter().any(|n| w.to_ascii_lowercase().contains(n));
        let listed = self.words.iter().any(|w| match *program {
            "curl" => w.strip_prefix("--").is_some_and(|l| !CURL_FLAGS.contains(&l) && !CURL_VALUES.contains(&l) && !l.starts_with("url=")) || value(w, letters).is_some_and(|(c, _)| c == 'K') || value(w, &format!("{letters}x")).is_some_and(|(c, _)| c == 'x'),
            "wget" | "aria2c" => w.starts_with("--input-file") || short(w, "i") || other(w),
            "ssh" | "scp" | "sftp" => value(w, letters).is_some_and(|(c, _)| "JF".contains(c)) || other(w),
            "rsync" | "mosh" | "lftp" => short(w, "e") || w.starts_with("--rsh") || w.starts_with("--ssh") || other(w),
            _ => false,
        });
        if listed || (out.is_empty() && to.is_empty() && !["scp", "rsync"].contains(program)) {
            out.push(String::new());
        }
        // The host in `ssh me@a.org`, `scp x a.org:y` and `curl a.org/x`
        for word in to.into_iter().filter(|w| !["http://", "https://"].iter().any(|s| w.to_ascii_lowercase().starts_with(s))) {
            let host = word.split_once("://").map_or(word, |(_, after)| after);
            let host = host[..host.find('/').unwrap_or(host.len())].rsplit('@').next().unwrap_or_default();
            out.push(address(host));
        }
        out
    }
}

/// What a line holds. If it is `lost`, a part of it wasn't understood.
#[derive(Debug, Default)]
pub struct Line {
    pub commands: Vec<Single>,
    /// The scripts that it makes and starts, by the number of the command that makes each.
    pub scripts: BTreeMap<usize, Script>,
    /// How a command of the line finds what it tells, for each of the signs that stand for it, and which command that is.
    finds: Vec<(Search, usize)>,
    pub lost: bool,
    /// Its commands can run more than once, or in another order than they stand there, as in a loop. And whether they can do so from any place in it, as a function.
    pub again: bool,
    anywhere: bool,
    /// For each pair of brackets, the pair around it.
    around: Vec<usize>,
    /// The texts after `<<`, by their number.
    below: BTreeMap<usize, String>,
    marks: usize,
    /// What one command can say to another, and whether several can say something together, as in `{ a; b; } | sh`.
    said: Vec<String>,
    together: bool,
    unsure: bool,
    /// What `A=1` gave a name, and whether that holds only as long as `&&` follows. And how many `if` and loops are open.
    named: BTreeMap<String, (String, bool)>,
    blocks: usize,
    loops: Vec<Loop>,
    /// The brackets in which each open loop stands.
    rounds: Vec<usize>,
    /// The names whose value was taken from the line, those where it couldn't be, and those that a command such as `read` gives another one.
    used: BTreeSet<String>,
    missed: BTreeSet<String>,
    given: BTreeSet<String>,
    /// How many commands were read. For each that tells names to the next one, the signs for them. And for `while read f`, which command those of `f` come from.
    parts: usize,
    told: BTreeMap<usize, Vec<String>>,
    reads: BTreeMap<String, usize>,
    /// Something in the line can change a name, and the reader doesn't follow it, as a function or `. b`. Then it reads the line again, and is `wary`: it takes no value from it.
    doubt: bool,
    wary: bool,
    text: String,
    /// The same without quotes: `read "A"B` gives a value to `AB`.
    bare: String,
    /// The line as the agent wrote it, before `gal` wrote folders into it.
    typed: String,
    /// The variables that it reads.
    names: BTreeSet<String>,
}

/// A loop such as `for A in k l`, as long as it is open: the sign that stands for `$A` in its commands, and how many blocks were open with it.
#[derive(Debug)]
struct Loop {
    name: String,
    values: Vec<String>,
    sign: char,
    blocks: usize,
}

/// Where the commands in one pair of brackets run: now, if the last `cd` didn't work, and if it didn't run. If `unknown`, maybe somewhere else, and `was_unknown` says the same for
/// the time before that `cd`.
#[derive(Default)]
struct Where {
    now: BTreeSet<PathBuf>,
    failed: BTreeSet<PathBuf>,
    skipped: BTreeSet<PathBuf>,
    unknown: bool,
    was_unknown: bool,
}

/// What the next word is after `>`, `>&` and `<<<`.
enum Next {
    File,
    FileOrNumber,
    From,
    Text,
}

/// A command that isn't finished, or a part of a line inside it, with the sign that ends this part.
#[derive(Default)]
struct Open {
    one: Single,
    word: Option<String>,
    quote: Option<char>,
    until: Option<char>,
    /// It is no command, but `${A:-b}` or `$((1<<2))`, and stands in quotes.
    text: bool,
    quoted: bool,
    /// For `$(echo a)`, how many commands came before it. What it says takes its place.
    gives: Option<usize>,
    /// Where its word first held a quote or a `$A`. `"for"` begins no loop, and `A"="k` gives no value.
    mark: Option<usize>,
    next: Option<Next>,
    /// How many round brackets are open, and how many of them stand in `[[ ]]`.
    round: usize,
    tests: usize,
    /// For each of the round brackets and for what is around them
    scopes: Vec<Scope>,
    join: Join,
}

/// The folders that count here, how many `case` are open, and whether it is `A=(a b)`.
#[derive(Default, Clone, Copy)]
struct Scope {
    folders: usize,
    cases: usize,
    array: bool,
}

impl Open {
    fn part(until: char, folders: usize) -> Self {
        Open { until: Some(until), scopes: vec![Scope { folders, ..Scope::default() }], ..Open::default() }
    }

    fn push(&mut self, c: char) {
        self.word.get_or_insert_default().push(c);
    }

    fn unknown(&mut self) {
        self.word.get_or_insert_default().push_str(UNKNOWN);
    }

    /// What `$(echo a b)` says. Without quotes, it is several words. False as for `end_word`.
    fn put(&mut self, said: Option<Vec<String>>) -> bool {
        let Some(words) = said else {
            self.unknown();
            return true;
        };
        self.marks();
        let last = words.len() - 1;
        words.iter().enumerate().all(|(n, word)| {
            self.word.get_or_insert_default().push_str(word);
            match (n < last, self.quote) {
                (true, None) => self.end_word(),
                (true, _) => {
                    self.push(' ');
                    true
                }
                _ => true,
            }
        })
    }

    fn marks(&mut self) {
        self.mark.get_or_insert(self.word.as_ref().map_or(0, String::len));
    }

    /// False if the word stands for too many, or isn't what it seems. A shell takes `fi` for a program if it is in quotes or from `$A`, or after `A=k` or `> a`.
    fn end_word(&mut self) -> bool {
        let mark = self.mark.take();
        let Some(mut word) = self.word.take() else { return true };
        let first = self.next.is_none() && !self.scope().array && self.one.words.iter().all(|w| KEYWORDS.contains(&w.as_str()) || sets(w));
        if first {
            // `{fi,a}` is the program `fi`, and `{A=k,a}` gives no value.
            let made = word.contains(OPEN).then(|| braces(&word)).flatten().and_then(|all| all.into_iter().find(|w| !w.is_empty())).filter(|w| *w != signs(&word));
            let special = [KEYWORDS, ENDS, &["for", "select", "case", "function", "[["]].concat().contains(&made.as_ref().unwrap_or(&word).as_str());
            let beside = self.one.beside || made.is_some() || self.one.words.iter().any(|w| sets(w));
            if (special && beside) || made.is_some_and(|w| sets(&w)) || mark.is_some_and(|n| special || (sets(&word) && !word[..n].contains('='))) {
                return false;
            }
        }
        // `while a { b }` in zsh
        if self.next.is_none() && word.chars().eq([OPEN]) && self.one.words.iter().any(|w| !KEYWORDS.contains(&w.as_str())) && self.one.words[0] != "function" {
            return false;
        }
        // `~+` and `~me` are folders that `gal` doesn't look up.
        if word.starts_with('~') && !word[1..].is_empty() && !word[1..].starts_with('/') {
            word = UNKNOWN.to_string() + &word[word.find('/').unwrap_or(word.len())..];
        }
        let Some(mut all) = braces(&word) else { return false };
        // `sh` leaves them as they are.
        let as_it_is = signs(&word);
        let same = all == [as_it_is.as_str()];
        if self.next.is_some() && !same {
            all.push(as_it_is.clone());
        } else if self.next.is_none() && (!same || !self.one.other.is_empty()) {
            if self.one.other.is_empty() {
                self.one.other = self.one.words.clone();
            }
            self.one.other.push(as_it_is);
        }
        self.one.beside |= self.next.is_some();
        match self.next.take() {
            Some(Next::FileOrNumber) if word.chars().all(|c| c.is_ascii_digit() || c == '-') => {}
            Some(Next::Text) => self.one.texts.extend(all),
            Some(Next::From) => self.one.from.extend(all),
            Some(_) => self.one.into.extend(all),
            None => self.one.words.extend(all),
        }
        true
    }

    /// Is this its first word, after `then` and the like?
    fn is(&self, head: &str) -> bool {
        self.one.words.iter().find(|w| !KEYWORDS.contains(&w.as_str())).is_some_and(|w| w == head)
    }

    fn scope(&mut self) -> &mut Scope {
        if self.scopes.is_empty() {
            self.scopes.push(Scope::default());
        }
        self.scopes.last_mut().expect("there is one")
    }
}

/// All commands of a line.
pub fn read(line: &str) -> Line {
    read_written(line, line)
}

/// The same for a line into which `gal` wrote folders. `typed` is the line as the agent wrote it.
pub fn read_written(line: &str, typed: &str) -> Line {
    read_in(line, typed, 0)
}

/// `deep` says how many scripts are around it.
fn read_in(line: &str, typed: &str, deep: usize) -> Line {
    let mut out = once(line, typed, false, BTreeSet::new());
    if out.uses_a_doubtful_name() {
        out = once(line, typed, true, out.given);
    }
    out.scripts = out.find_scripts(deep);
    out
}

fn once(line: &str, typed: &str, wary: bool, given: BTreeSet<String>) -> Line {
    let bare = unquoted(line);
    // `${!A}` is the value of the name in `A`, and `$((A$B=1))` gives one to a name that doesn't stand there.
    let glued = bare.contains("((") && bare.chars().zip(bare.chars().skip(1)).any(|(a, b)| (is_letter(a) && b == '$') || (a == '}' && is_letter(b)));
    let doubt = glued || ["${!", "${(", "${|", "${ ", "${\t", "${\n"].iter().any(|s| bare.contains(s));
    let mut out = Line { text: line.into(), bare, typed: typed.into(), wary, given, doubt, ..Line::default() };
    if line.contains(|c| OWN.contains(&c)) {
        out.lost = true;
        return out;
    }
    out.read(line, 0, 0, None);
    out.pass_on();
    // What `xargs -I F` starts was read once more, with the names in the place of `F`.
    let lost = out.lost;
    out.commands.retain(|one| lost || one.starts_another() || !one.holds(GIVEN));
    out.commands.iter_mut().filter(|one| one.holds(GIVEN)).for_each(|one| *one = one.with(GIVEN, UNKNOWN));
    // Where the value of `f` isn't known in one place, all that comes in at `read f` counts.
    let unread: Vec<usize> = out.reads.iter().filter(|(name, _)| out.missed.contains(*name)).map(|(_, part)| *part).collect();
    out.commands.iter_mut().filter(|one| unread.contains(&one.part)).for_each(|one| one.followed = false);
    let Line { commands, said, .. } = &mut out;
    for one in commands.iter_mut().filter(|o| PROGRAMS.contains(&o.program())) {
        let texts: Vec<&String> = one.words.iter().skip(1).chain(said.iter()).collect();
        // `awk '{ print > "a" }'`
        let all = one.program().ends_with("awk") && texts.iter().any(|p| p.contains(['>', '|']));
        let writes = texts.iter().flat_map(|p| if all { vec![p.to_string()] } else { written(p) }).collect();
        let calls = texts.iter().filter(|p| CALLS.iter().any(|w| p.contains(w))).map(|p| p.to_string()).collect();
        (one.writes, one.calls) = (writes, calls);
    }
    // The two that everybody knows, unless the line gives them another meaning.
    let words = || out.commands.iter().flat_map(|o| o.words.iter().chain(&o.values));
    out.lost |= words().any(|w| ["CDPATH=", "cdpath="].iter().any(|n| w.starts_with(n)));
    out.lost |= ["HOME", "PWD"].iter().any(|n| words().any(|w| w == n || w.starts_with(&format!("{n}="))) && words().any(|w| w.contains(&format!("${n}")) || w.contains(&format!("${{{n}}}")) || w.starts_with('~')));
    out
}

impl Line {
    /// Can a command take what this program says or writes for a command, or for the name of a file? As in `python3 a.py | xargs cat`, and in `python3 a.py; sh b.sh` if
    /// `a.py` speaks of `b.sh`. `n` is the command that holds the text of the program: it runs it, or puts it into a file.
    pub fn takes(&self, text: &str, n: usize) -> bool {
        let name = |file: &str| shown(file).rsplit('/').next().unwrap_or_default().to_string();
        let made: Vec<String> = self.commands.get(n).filter(|one| one.puts()).map(|one| one.changes().iter().map(|file| name(file)).collect()).unwrap_or_default();
        !self.reads.is_empty() || self.commands.iter().enumerate().any(|(m, one)| {
            let file = one.starts_file().map(name);
            let runs_it = m == n || file.as_ref().is_some_and(|file| made.contains(file));
            let is_fed = one.listens && ![".", "source"].contains(&one.head()) || one.handed;
            // A script with a name that nobody knows can be the one.
            is_fed || if runs_it { one.taken } else { file.map_or(one.script.is_some() || one.starts_a_file(), |file| text.contains(&file)) }
        })
    }

    /// The folders that each command may run in, and whether it may be another one. `go` says which ones a word names, seen from a folder, and whether each of them
    /// is there.
    pub fn folders(&self, start: PathBuf, go: impl Fn(&Path, &str) -> Vec<(PathBuf, bool)>) -> Vec<(BTreeSet<PathBuf>, bool)> {
        let mut all = BTreeMap::from([(0, Where { now: BTreeSet::from([start]), ..Where::default() })]);
        let (mut seen, mut made, mut ever_unknown) = (BTreeSet::new(), Vec::new(), false);
        let to = |from: &BTreeSet<PathBuf>, word: &str| from.iter().flat_map(|f| go(f, word)).collect::<BTreeMap<_, _>>();
        let mut out = Vec::new();
        for (n, one) in self.commands.iter().enumerate() {
            let mut up = one.scope;
            while !all.contains_key(&up) {
                up = self.around[up];
            }
            let (now, unknown) = (all[&up].now.clone(), all[&up].unknown);
            let here = all.entry(one.scope).or_insert(Where { now, unknown, ..Where::default() });
            if one.join == Join::Or && self.leaves(n) {
                here.skipped.clear();
            } else if [Join::Or, Join::Beside].contains(&one.join) {
                here.now.extend(here.failed.iter().cloned());
                here.unknown |= here.was_unknown;
            }
            if ![Join::And, Join::Pipe].contains(&one.join) {
                here.now.append(&mut here.skipped);
            }
            let own = one.starts_in();
            let unknown = own.iter().fold(here.unknown, |unknown, word| hides_a_part(word) || unknown && !is_whole_path(word));
            let own = own.iter().fold(here.now.clone(), |from, word| to(&from, word).into_keys().collect());
            out.push((if own.is_empty() { here.now.clone() } else { own }, unknown));
            seen.extend(here.now.iter().cloned());
            made.extend(one.makes().iter().flat_map(|word| to(&here.now, word)).map(|(folder, _)| folder));
            let Some(word) = one.goes_to() else { continue };
            (here.was_unknown, ever_unknown) = (here.unknown, ever_unknown || hides_a_part(&word));
            here.unknown |= hides_a_part(&word) || word == "-" && ever_unknown;
            let new = if word == "-" { seen.iter().map(|f| (f.clone(), true)).collect() } else { to(&here.now, &word) };
            if new.is_empty() {
                continue;
            }
            // What isn't there yet, the line can have made. If it didn't, the shell stays where it was, and what comes after `&&` isn't done.
            let stays = one.maybe && !self.runs_surely(n) || new.iter().any(|(folder, there)| !there && !made.iter().any(|one: &PathBuf| one.starts_with(folder)));
            let mut new: BTreeSet<PathBuf> = new.into_keys().collect();
            let many = new.len() > MANY;
            if many {
                (new, here.unknown) = (new.into_iter().take(MANY).collect(), true);
            }
            if one.feeds || one.join == Join::Pipe {
                here.skipped.extend(new);
            } else {
                // `/a` is the same place from everywhere.
                here.unknown &= stays || many || hides_a_part(&word) || !is_whole_path(&word);
                here.failed = std::mem::replace(&mut here.now, new);
                here.skipped.extend(here.failed.iter().filter(|_| stays).cloned());
            }
        }
        // A round of a loop starts where the one before it ended, so only a `cd` in it changes something.
        if self.anywhere || self.commands.iter().any(|one| one.rounds && one.goes_to().is_some()) {
            let every: BTreeSet<_> = out.iter().map(|(f, _)| f).chain(all.values().map(|w| &w.now)).flatten().cloned().collect();
            let unknown = all.values().any(|w| w.unknown);
            out.iter_mut().for_each(|o| *o = (every.clone(), o.1 || unknown));
        }
        out
    }

    /// Does this command run, although it stands behind `&&`? In `mkdir -p a && cd a` it does, because what comes before it hardly ever fails.
    fn runs_surely(&self, n: usize) -> bool {
        let mut one = &self.commands[n];
        for before in self.commands[..n].iter().rev().filter(|before| before.scope == self.commands[n].scope) {
            if one.join != Join::And || !["mkdir", "cd", "echo", "printf", "export", "set"].contains(&before.head()) {
                break;
            }
            one = before;
        }
        !one.maybe
    }

    /// Does the shell end here if what came before `||` didn't work, as in `cd a || exit 1` and `cd a || { echo no; exit 1; }`?
    fn leaves(&self, n: usize) -> bool {
        let here = self.commands[n..].iter().enumerate().take_while(|(k, one)| one.scope == self.commands[n].scope && (*k == 0 || one.join == Join::Next));
        here.map(|(_, one)| one.head()).find(|head| !["echo", "printf"].contains(head)).is_some_and(|head| ["exit", "return", "break", "continue"].contains(&head))
    }

    /// How `$A` stands in a word if nobody knows it. A name from outside, as in `$HOME/a`, is taken for a folder.
    fn unknown(&self, name: &str) -> String {
        if self.wary || self.places_of(name) > 0 || self.given.contains(name) { UNKNOWN.into() } else { format!("${name}") }
    }

    fn places_of(&self, name: &str) -> usize {
        // What `gal` wrote into a line stands where a `$(…)` or `$PWD` stood and gives no name a value, so the lower count holds.
        let of = |line: &str, bare: &str| places_of(line, name).max(places_of(bare, name));
        of(&self.text, &self.bare).min(of(&self.typed, &unquoted(&self.typed)))
    }

    /// What `$A` is here, if the line says so. If it isn't in quotes, a shell can make several words of it.
    fn value(&mut self, name: &str, deep: usize, quoted: bool) -> Option<String> {
        let value = if self.wary { None } else { self.in_loop(name, deep, quoted).or_else(|| self.set_to(name, deep, quoted)) };
        if value.is_some() { &mut self.used } else { &mut self.missed }.insert(name.into());
        value
    }

    /// Does the value of this name stand everywhere where the line uses it? A name that is known outside goes to the programs too.
    fn follows(&self, name: &str) -> bool {
        self.used.contains(name) && !self.missed.contains(name) && !self.given.contains(name) && !self.doubt && !self.wary && std::env::var_os(name).is_none()
    }

    /// The sign for all that this command finds with a search. None if nobody knows where it looks, or if there are no more signs.
    fn sign(&mut self, search: Search, part: usize) -> Option<String> {
        let sign = FINDS.into_iter().nth(self.finds.len()).filter(|_| !search.anywhere && !search.places.iter().any(|p| p.contains(|c| OWN.contains(&c))))?;
        self.finds.push((search, part));
        Some(sign.into())
    }

    /// The search behind the first sign in this word, the command that does it, and where in the word the sign stands.
    fn behind(&self, word: &str) -> Option<(&(Search, usize), usize, char)> {
        let (at, sign) = word.char_indices().find(|(_, c)| FINDS.contains(c))?;
        Some((self.finds.get(FINDS.into_iter().position(|s| s == sign)?)?, at, sign))
    }

    /// Of a word with such a sign, how those names are found, which commands of the line do it, and what stands before and after each name. None if there are several
    /// signs in it.
    pub fn found<'a>(&'a self, word: &'a str) -> Option<(&'a Search, Vec<usize>, &'a str, &'a str)> {
        let ((search, part), at, sign) = self.behind(word)?;
        let after = &word[at + sign.len_utf8()..];
        let by = || (0..self.commands.len()).filter(|n| self.commands[*n].part == *part).collect();
        (!has_sign(after)).then(|| (search, by(), &word[..at], after))
    }

    /// What stands for the names that come in at a command, if nothing else does: `find . | grep -v a | xargs rm`. `upto` says how many commands come before it.
    fn names_for(&mut self, one: &Single, upto: usize) -> Option<Vec<String>> {
        if self.together || one.join != Join::Pipe || !one.from.is_empty() {
            return None;
        }
        let (mut chain, mut filters) = (vec![one.part], Vec::new());
        let found = loop {
            let here = |c: &&Single| c.scope == one.scope;
            let part = self.commands[..upto].iter().rev().filter(here).find(|c| !chain.contains(&c.part))?.part;
            if let Some(known) = self.told.get(&part).filter(|_| chain.len() == 1) {
                return Some(known.clone());
            }
            chain.push(part);
            // In a loop, one command can be several.
            let all: Vec<&Single> = self.commands[..upto].iter().filter(here).filter(|c| c.part == part && !c.starts_another()).collect();
            if all.is_empty() || !all.iter().all(|c| (c.feeds || c.taken) && c.stands_alone()) {
                return None;
            }
            if all.iter().all(|c| c.thins()) {
                filters.extend(all.first().filter(|_| all.len() == 1).map(|c| (*c).clone()));
            } else if !all.iter().all(|c| c.fed && c.tells().is_some_and(|s| s.places.is_empty())) {
                let tells = |c: &&Single| c.tells().map(|s| s.is_about().and_then(|sign| self.behind(sign)).map_or((s.clone(), part), |(known, ..)| known.clone()));
                break all.iter().map(tells).collect::<Option<Vec<(Search, usize)>>>()?;
            }
            // `xargs grep -l a` tells some of the names that it gets.
            if all.iter().any(|c| c.join != Join::Pipe) {
                return None;
            }
        };
        let mut signs = Vec::new();
        for (mut search, part) in found {
            filters.iter().rev().for_each(|f| search.through(f));
            signs.push(self.sign(search, part)?);
        }
        self.commands[..upto].iter_mut().filter(|c| c.scope == one.scope && chain[1..].contains(&c.part)).for_each(|c| c.followed = true);
        self.told.insert(chain[1], signs.clone());
        Some(signs)
    }

    /// `find . | while read -r f` gives one name after the other to `f`.
    fn is_told(&mut self, one: &Single, deep: usize) -> bool {
        let all = search::options(one.words.iter().skip(1).map(String::as_str), "dnNptu", &[]);
        let names: Vec<&str> = all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| *w).collect();
        let [name] = names[..] else { return false };
        let only = all.iter().all(|(n, _)| ["", "r", "d"].contains(n)) && !name.is_empty() && name.chars().all(is_letter) && !CHANGING.contains(&name);
        if !only || self.wary || deep > 0 || self.places_of(name) != 1 + options_of(&self.text, name) {
            return false;
        }
        let Some([sign]) = self.names_for(one, self.commands.len()).and_then(|signs| <[String; 1]>::try_from(signs).ok()) else { return false };
        self.named.insert(name.into(), (sign, false));
        self.reads.extend(self.commands.iter().rev().find(|c| c.scope == one.scope && c.followed).map(|c| (name.to_string(), c.part)));
        true
    }

    fn set_to(&self, name: &str, deep: usize, quoted: bool) -> Option<String> {
        let (value, _) = self.named.get(name).filter(|_| deep == 0)?;
        (quoted || !(value.contains([' ', '\t', '\n', '*', '?', '[']) || self.text.contains("IFS"))).then(|| value.clone())
    }

    /// What the commands from this one on say, if it is one `echo` with plain words, or if they tell what one of them finds.
    fn says(&mut self, from: usize) -> Option<Vec<String>> {
        let (scope, first) = self.commands.get(from).map(|one| (one.scope, one.part))?;
        if self.commands[from..].iter().all(|c| c.scope == scope && (c.part == first || c.join == Join::Pipe)) {
            let after = Single { join: Join::Pipe, scope, part: usize::MAX, ..Single::default() };
            if let Some(signs) = self.names_for(&after, self.commands.len()) {
                return Some(signs);
            }
        }
        let [one] = &self.commands[from..] else { return None };
        let (first, words) = one.words.split_first().filter(|(first, words)| *first == "echo" && words.first().is_some_and(|w| !w.starts_with('-')))?;
        let alone = one.into.is_empty() && one.from.is_empty() && one.values.is_empty() && one.texts.is_empty() && !one.fed && !first.is_empty();
        let plain = |w: &String| !w.is_empty() && !w.contains(|c: char| c.is_whitespace() || c.is_control() || ['$', '*', '?', '[', '\\', '~', DOLLAR].contains(&c));
        (alone && words.iter().all(plain)).then(|| words.to_vec())
    }

    /// Does the line use a name that something in it can change unseen?
    fn uses_a_doubtful_name(&mut self) -> bool {
        let (doubt, given) = (self.doubt, std::mem::take(&mut self.given));
        let left = |w: &String| w.match_indices('$').any(|(n, _)| {
            let name: String = w[n + 1..].chars().take_while(|c| is_letter(*c)).collect();
            !name.is_empty() && name != "_" && (doubt || given.contains(&name))
        });
        let uses = (doubt && !self.used.is_empty()) || !self.used.is_disjoint(&given) || self.commands.iter_mut().any(|o| o.all().any(|w| left(w)));
        self.given = given;
        uses
    }

    /// Notes the names that a command such as `read` gives a value to. The text of the line doesn't show all of them: `read {A,B}C`.
    fn gives(&mut self, words: &[String]) {
        for word in words {
            let (name, value) = word.split_once('=').map_or((word.as_str(), None), |(name, value)| (name, Some(value)));
            if !name.is_empty() && name != "IFS" && name.chars().all(is_letter) {
                // What `export A=k` gives is known already.
                if self.named.get(name).is_none_or(|(known, _)| value != Some(known)) {
                    self.given.insert(name.into());
                }
            } else if !["-r", "-x", "-a", "-A", "-t", "-g"].contains(&word.as_str()) {
                self.doubt = true;
            }
        }
    }

    /// The sign for `$A` in a loop that gives it values.
    fn in_loop(&self, name: &str, deep: usize, quoted: bool) -> Option<String> {
        let here = self.loops.iter().find(|l| l.name == name).filter(|_| deep == 0)?;
        (quoted || !(here.values.iter().any(|v| v.contains(char::is_whitespace)) || self.text.contains("IFS"))).then(|| here.sign.into())
    }

    /// `for A in k l` gives values to a name, if nothing else in the line does.
    fn opens(&mut self, one: &Single, other: &[String]) {
        let [_, name, _, values @ ..] = &one.words[..] else { return };
        let others = other.get(3..).unwrap_or_default();
        self.loops.retain(|l| l.name != *name);
        let sign = LOOPS.into_iter().find(|s| self.loops.iter().all(|l| l.sign != *s));
        if let Some(sign) = sign.filter(|_| one.words[2] == "in" && !CHANGING.contains(&name.as_str()) && self.places_of(name) == loops_of(&self.text, name) + options_of(&self.text, name)) {
            let mut values: Vec<String> = values.iter().chain(others).map(|v| if v.is_empty() { UNKNOWN.into() } else { v.clone() }).collect();
            if values.is_empty() {
                values.push(UNKNOWN.into());
            }
            self.loops.push(Loop { name: name.clone(), values, sign, blocks: self.blocks });
        }
    }

    /// A command in a loop, once with each value. Where one of them goes to another folder, the next round starts there, and nobody knows it.
    fn rounds(&mut self, one: Single) -> Vec<Single> {
        let (unknown, mut missed) = ([UNKNOWN.to_string()], BTreeSet::new());
        let mut with = |few: bool| {
            self.loops.iter().filter(|l| one.holds(l.sign)).fold(vec![one.clone()], |all, l| {
                let few = few && all.len() * l.values.len() <= MANY;
                missed.extend((!few).then(|| l.name.clone()));
                let values = if few { &l.values[..] } else { &unknown };
                all.iter().flat_map(|one| values.iter().map(|v| one.with(l.sign, v))).collect()
            })
        };
        let mut all = with(true);
        if all.len() > 1 && all.iter().any(|one| one.goes_to().is_some()) {
            all = with(false);
        }
        self.missed.append(&mut missed);
        all
    }

    /// New brackets inside others.
    fn scope(&mut self, around: usize) -> usize {
        if self.around.is_empty() {
            self.around.push(0);
        }
        self.around.push(around);
        self.around.len() - 1
    }

    /// What goes from one command to the next: `echo 'rm a' | sh` and `echo a | xargs rm`.
    fn pass_on(&mut self) {
        let (mut given, mut said) = (0, 0);
        for _ in 0..DEEP {
            let mut n = 0;
            while n < self.commands.len() {
                let (one, all) = (&mut self.commands[n], self.said.len());
                if one.listens && one.heard < all {
                    let (from, deep, scope, perhaps, taken) = (std::mem::replace(&mut one.heard, all), one.deep + 1, one.scope, one.perhaps, one.taken || one.feeds);
                    let scope = self.scope(scope);
                    let after = self.commands.split_off(n + 1);
                    let lost = self.lost;
                    self.said[from..].to_vec().iter().for_each(|text| self.read(text, deep, scope, None));
                    self.take(n + 1, deep, taken, false);
                    // Most texts are no commands. If nobody knows whether a shell reads this one, only what is understood in it counts.
                    if perhaps {
                        self.lost = lost;
                    }
                    self.commands.extend(after);
                }
                n += 1;
                if self.lost || self.commands.len() > MOST {
                    self.lost = true;
                    return;
                }
            }
            // Only of `echo` one knows what it says.
            let says = |o: &Single| ["echo", "printf"].contains(&o.head()) || (o.head() == "cat" && o.words.len() == 1 && o.from.is_empty());
            let all_say = self.commands.iter().filter(|o| o.feeds).all(says);
            // Several texts can be one command: `{ echo -n 'rm '; echo a; } | sh`. And in `echo 'a mr' | rev | sh` it is another one.
            self.lost |= (!all_say || self.unsure || self.together && self.said.len() > 1) && self.commands.iter().any(|o| o.listens && !o.perhaps);
            let fed = self.commands.iter().filter(|o| o.fed).count();
            if fed == 0 {
                // Of several that got their words, one can miss what another one said later.
                self.lost |= given > 1 && self.said.len() > said;
                return;
            }
            let signs: Vec<Option<Vec<String>>> = (0..self.commands.len()).map(|n| Some(self.commands[n].clone()).filter(|o| o.fed).and_then(|o| self.names_for(&o, n))).collect();
            let fed = fed - signs.iter().flatten().count();
            // Of several texts one doesn't know in which order they come, and `xargs a < b` gets none of them.
            let given_here = self.commands.iter().zip(&signs).filter(|(o, s)| o.fed && s.is_none()).all(|(o, _)| o.join == Join::Pipe && o.from.is_empty());
            let known = !self.together && all_say && given_here && !self.said.iter().any(|t| t.contains(['%', '\\', '$']));
            let mut texts: Vec<Vec<String>> = self.said.iter().map(|t| t.split_whitespace().map(|w| w.replace(['\'', '"'], "")).collect()).collect();
            if self.together {
                // `(echo -i; echo a) | xargs sed` gets all their words at once.
                texts.push(texts.concat());
            }
            if !known || texts.is_empty() {
                texts.push(vec![UNKNOWN.into()]);
            }
            if fed * texts.iter().map(Vec::len).sum::<usize>() > MOST {
                self.lost = true;
                return;
            }
            (given, said) = (given + fed, self.said.len());
            for (mut one, signs) in std::mem::take(&mut self.commands).into_iter().zip(signs) {
                if std::mem::take(&mut one.fed) {
                    let from = self.commands.len();
                    let given: Vec<(Single, &[String])> = match &signs {
                        Some(signs) if one.holds(GIVEN) => signs.iter().map(|sign| (one.with(GIVEN, sign), &[][..])).collect(),
                        Some(signs) => signs.iter().map(|sign| (one.clone(), std::slice::from_ref(sign))).collect(),
                        None => texts.iter().map(|words| (one.with(GIVEN, UNKNOWN), &words[..])).collect(),
                    };
                    for (one, more) in given {
                        self.start(Single { words: one.words.iter().chain(more).cloned().collect(), handed: true, ..one.clone() }, one.deep + 1);
                    }
                    self.take(from, one.deep + 1, one.taken, one.feeds);
                } else {
                    self.commands.push(one);
                }
            }
        }
        self.lost = true;
    }

    /// `quote` is LINES for a text that isn't a command itself, and can hold some, as in `$(date)`.
    fn read(&mut self, line: &str, deep: usize, scope: usize, quote: Option<char>) {
        if deep > DEEP || self.commands.len() > MOST {
            self.lost = true;
            return;
        }
        let line = plain(line);
        let mut open = vec![Open { quote, until: None, ..Open::part(' ', scope) }];
        // The texts that begin in the next line: the word that ends them, whether they stay as they are, whether tabs go, how deep they began, and their number.
        let mut here: Vec<(String, bool, bool, usize, usize)> = Vec::new();
        let mut chars = line.chars().peekable();
        while let Some(c) = chars.next() {
            let inside = open.len();
            if inside > DEEP {
                self.lost = true;
                return;
            }
            // In a text or a calculation, what a command says doesn't become a word.
            let stays = quote.is_none() && !open.iter().any(|o| o.text);
            let now = open.last_mut().expect("one is always open");
            let folders = now.scope().folders;
            match c {
                // In `$'\x61'` it is a letter.
                '\\' if now.quote == Some('$') => {
                    chars.next();
                    now.unknown();
                }
                '\'' if now.quote == Some('$') => now.quote = None,
                c if now.quote == Some(c) && c != '$' => now.quote = None,
                c if matches!(now.quote, Some('\'' | '$')) => now.push(if c == '$' { DOLLAR } else { c }),
                '\\' if now.quote.is_some() && !chars.peek().is_some_and(|c| "$`\"\\\n".contains(*c)) => now.push(c),
                '\\' => match chars.next() {
                    Some('\n') => {}
                    c => {
                        now.marks();
                        now.push(if c == Some('$') { DOLLAR } else { c.unwrap_or('\\') });
                    }
                },
                '`' => {
                    let (quoted, mut text) = (now.quote.is_some(), String::new());
                    loop {
                        match chars.next() {
                            Some('`') => break,
                            Some('\\') if chars.peek().is_some_and(|c| "$`\\".contains(*c) || (quoted && *c == '"')) => text.extend(chars.next()),
                            Some(c) => text.push(c),
                            None => {
                                self.lost = true;
                                return;
                            }
                        }
                    }
                    let (scope, from) = (self.scope(folders), self.commands.len());
                    self.read(&text, deep + 1, scope, None);
                    self.commands[from..].iter_mut().for_each(|one| one.taken = true);
                    let said = if stays { self.says(from) } else { None };
                    self.lost |= !open.last_mut().expect("one is always open").put(said);
                }
                '$' => match chars.peek().copied() {
                    Some('(') => {
                        chars.next();
                        let sum = chars.next_if_eq(&'(').is_some();
                        open.push(Open { text: sum, gives: Some(self.commands.len()), ..Open::part(')', self.scope(folders)) });
                    }
                    Some('{') => {
                        chars.next();
                        let quoted = now.quote.is_some() || now.quoted;
                        open.push(Open { text: true, quoted, ..Open::part('}', folders) });
                    }
                    // An old way to calculate
                    Some('[') => self.lost = true,
                    Some('\'') if now.quote.is_none() => {
                        chars.next();
                        now.marks();
                        now.unknown();
                        now.quote = Some('$');
                        now.word.get_or_insert_default();
                    }
                    Some('"') if now.quote.is_none() => {}
                    Some(c) if c.is_ascii_alphanumeric() || c == '_' => {
                        let mut name = String::new();
                        while let Some(c) = chars.next_if(|c| c.is_ascii_alphanumeric() || *c == '_') {
                            name.push(c);
                        }
                        self.names.insert(name.clone());
                        let known = self.value(&name, deep, now.quote.is_some());
                        now.marks();
                        // In zsh `$A:h` is the folder of `$A`. Other shells write `:h` after it. So both count.
                        let signs = modifiers(&chars);
                        let value = match known {
                            Some(value) if !signs.is_empty() => {
                                chars.by_ref().take(2 * signs.len()).for_each(drop);
                                let as_it_is: String = signs.iter().flat_map(|s| [':', *s]).collect();
                                let one = |v: String, s: &char| if v.contains(|c| OWN.contains(&c)) { UNKNOWN.into() } else { modified(&v, *s) };
                                format!("{OPEN}{value}{as_it_is}{COMMA}{}{CLOSE}", signs.iter().fold(value.clone(), one))
                            }
                            Some(value) => value,
                            None => self.unknown(&name),
                        };
                        now.word.get_or_insert_default().push_str(&value);
                    }
                    Some(c) if "@*#?$!-".contains(c) => {
                        chars.next();
                        now.unknown();
                    }
                    _ => now.push(DOLLAR),
                },
                // In `"${A:-it's}"` it depends on the sign before it what a quote is.
                '\'' if now.quoted && now.quote.is_none() => self.lost = true,
                c if now.quote.is_some() => now.push(c),
                '\'' | '"' => {
                    now.marks();
                    now.quote = Some(c);
                    now.word.get_or_insert_default();
                }
                '}' if now.until == Some('}') => {
                    let text = open.pop().and_then(|o| o.word).unwrap_or_default();
                    let known = !text.is_empty() && text.chars().all(|c| c.is_ascii_alphanumeric() || c == '_');
                    if known {
                        self.names.insert(text.clone());
                    }
                    let around = open.last_mut().expect("one is always open");
                    let value = self.value(&text, deep, around.quote.is_some());
                    // `${A%.b}` is a part of `$A`.
                    self.missed.extend(value.is_none().then(|| text.trim_start_matches(['#', '!']).chars().take_while(|c| is_letter(*c)).collect::<String>()));
                    around.word.get_or_insert_default().push_str(&value.unwrap_or_else(|| if known { self.unknown(&text) } else { UNKNOWN.into() }));
                }
                ')' if now.text && now.until == Some(')') && now.round == 0 => {
                    // Without a second one it was no calculation, and what stands in it are commands.
                    self.lost |= chars.next_if_eq(&')').is_none();
                    let text = open.pop().and_then(|o| o.word).unwrap_or_default();
                    let around = open.last_mut().expect("one is always open");
                    if around.word.as_deref() == Some("((") {
                        self.lost |= !is_sum(&text);
                        // In a shell that doesn't calculate, `((a>b))` starts `a` and writes to `b`. So both count.
                        if !around.one.words.iter().any(|w| w == "for") {
                            let (lost, scope) = (self.lost, self.scope(folders));
                            self.read(&text, deep + 1, scope, None);
                            self.lost = lost;
                        }
                    } else {
                        around.unknown();
                    }
                }
                c if now.text => {
                    now.round = if now.until == Some(')') { (now.round + usize::from(c == '(')).saturating_sub(usize::from(c == ')')) } else { 0 };
                    now.push(c);
                }
                '<' | '>' if chars.peek() == Some(&'(') => {
                    chars.next();
                    now.word.get_or_insert_default().push_str("/dev/fd/");
                    open.push(Open::part(')', self.scope(folders)));
                }
                '(' if now.is("[[") => {
                    now.tests += 1;
                    now.push(c);
                }
                ')' if now.tests > 0 => {
                    now.tests -= 1;
                    now.push(c);
                }
                '(' => {
                    let array = now.word.as_deref().is_some_and(|w| w.ends_with('=') && sets(w));
                    let function = chars.peek() == Some(&')');
                    let first = now.word.is_none() && now.one.words.iter().all(|w| KEYWORDS.contains(&w.as_str()) || ["for", "time"].contains(&w.as_str()));
                    let case = now.word.is_none() && now.is("case") && now.one.words.last().is_some_and(|w| w == "in");
                    self.again |= function;
                    self.anywhere |= function;
                    self.doubt |= function;
                    // Anywhere else it is a pattern for files in one shell, and wrong in others.
                    self.lost |= !(array || function || first || case);
                    if first && chars.next_if_eq(&'(').is_some() {
                        now.word = Some("((".into());
                        open.push(Open { text: true, ..Open::part(')', folders) });
                        continue;
                    }
                    now.round += 1;
                    self.end(now, deep, None);
                    now.scopes.push(Scope { folders: self.scope(folders), cases: 0, array });
                }
                ')' => {
                    self.lost |= !now.end_word();
                    if now.is("case") || now.is("esac") {
                        self.end(now, deep, Some(Join::Next));
                    }
                    if now.scope().cases > 0 {
                        // The end of a pattern, as in `case $A in a) ls;; esac`
                        self.end(now, deep, Some(Join::Next));
                    } else if now.round > 0 {
                        self.end(now, deep, Some(Join::Next));
                        now.round -= 1;
                        now.one.beside = now.scopes.pop().is_some_and(|s| s.array);
                    } else if now.until == Some(')') {
                        self.end(now, deep, Some(Join::Pipe));
                        // A text in lines that begins in here has to end in here.
                        self.lost |= here.iter().any(|h| h.3 == inside);
                        let said = open.pop().and_then(|o| o.gives).filter(|_| stays).and_then(|from| self.says(from));
                        self.lost |= !open.last_mut().expect("one is always open").put(said);
                    } else {
                        self.lost = true;
                    }
                }
                '\n' => {
                    self.end(now, deep, Some(Join::Next));
                    for (word, as_it_is, tabs, _, number) in here.drain(..) {
                        let (text, ended) = body(&mut chars, &word, as_it_is, tabs);
                        self.lost |= !ended;
                        let there = if as_it_is { text.clone() } else { ["$", "`", "\\"].iter().fold(text.clone(), |text, sign| text.replace(&format!("\\{sign}"), sign)) };
                        self.below.insert(number, there);
                        if !as_it_is {
                            self.read(&text, deep + 1, folders, Some(LINES));
                        }
                        self.say(text);
                    }
                }
                '&' if chars.peek() == Some(&'>') => {}
                '|' => {
                    let or = chars.next_if_eq(&'|').is_some();
                    chars.next_if_eq(&'&');
                    self.lost |= !now.end_word();
                    self.together |= !or && now.one.words.first().is_none_or(|w| ENDS.contains(&w.as_str()));
                    self.end(now, deep, Some(if or { Join::Or } else { Join::Pipe }));
                }
                '&' => {
                    let and = chars.next_if_eq(&'&').is_some();
                    self.again |= !and;
                    self.anywhere |= !and;
                    self.end(now, deep, Some(if and { Join::And } else { Join::Beside }));
                }
                ';' => self.end(now, deep, Some(Join::Next)),
                '#' if now.word.is_none() => while chars.next_if(|c| *c != '\n').is_some() {},
                '>' => {
                    // In `2> a` the number isn't a word of the command.
                    now.word.take_if(|w| w.chars().all(|c| c.is_ascii_digit()));
                    self.lost |= !now.end_word();
                    while chars.next_if(|c| ">|!".contains(*c)).is_some() {}
                    now.next = Some(if chars.next_if_eq(&'&').is_some() { Next::FileOrNumber } else { Next::File });
                }
                '<' => {
                    // `A[1<<2]=3` calculates.
                    let index = now.word.as_deref().is_some_and(|w| w.contains('['));
                    now.word.take_if(|w| w.chars().all(|c| c.is_ascii_digit()));
                    self.lost |= !now.end_word();
                    if chars.next_if_eq(&'<').is_none() {
                        chars.next_if_eq(&'&');
                        now.next = Some(Next::From);
                    } else if chars.next_if_eq(&'<').is_some() {
                        now.next = Some(Next::Text);
                    } else {
                        self.lost |= index;
                        let (word, as_it_is, tabs) = mark(&mut chars);
                        self.marks += 1;
                        now.one.hears.push(self.marks);
                        here.push((word, as_it_is, tabs, inside, self.marks));
                        now.one.beside = true;
                    }
                }
                ' ' | '\t' => self.lost |= !now.end_word(),
                '{' => now.push(OPEN),
                ',' => now.push(COMMA),
                '}' => now.push(CLOSE),
                c => now.push(c),
            }
        }
        // What has no end isn't what it seems.
        self.lost |= open.len() > 1 || open[0].quote != quote || open[0].round > 0 || !here.is_empty();
        if quote.is_none() {
            self.end(&mut open[0], deep, Some(Join::Next));
        }
    }

    /// Keeps what a shell or `xargs` can get from another command.
    fn say(&mut self, text: String) {
        let text = text.replace(|c| LOOPS.contains(&c) || c == GIVEN, UNKNOWN);
        if !text.trim().is_empty() && !self.said.contains(&text) {
            self.said.push(text);
        }
    }

    /// Ends a command. `next` says how the one after it follows, if this can be known here.
    fn end(&mut self, open: &mut Open, deep: usize, next: Option<Join>) {
        self.lost |= !open.end_word();
        open.next = None;
        let mut one = std::mem::take(&mut open.one);
        let mut other = std::mem::take(&mut one.other);
        while other.first().is_some_and(|w| KEYWORDS.contains(&w.as_str()) || sets(w)) {
            other.remove(0);
        }
        let join = if one.is_empty() { open.join } else { std::mem::replace(&mut open.join, next.unwrap_or_default()) };
        let outside = open.until.is_none();
        let scope = open.scope();
        if scope.array {
            one.values.append(&mut one.words);
        }
        let mut maybe = [Join::And, Join::Or].contains(&join);
        while let Some(first) = one.words.first() {
            if first == "function" {
                (self.again, self.anywhere, self.doubt) = (true, true, true);
                one.words.drain(..one.words.len().min(2));
            } else if KEYWORDS.contains(&first.as_str()) {
                maybe |= ["then", "else", "elif", "do"].contains(&first.as_str());
                self.again |= ["do", "coproc"].contains(&first.as_str());
                self.anywhere |= first == "coproc";
                self.blocks += usize::from(["if", "while", "until"].contains(&first.as_str()));
                self.rounds.extend(["while", "until"].contains(&first.as_str()).then_some(scope.folders));
                self.doubt |= first == "coproc";
                one.words.remove(0);
            } else if sets(first) {
                one.values.push(one.words.remove(0));
            } else {
                break;
            }
        }
        match one.head() {
            // The words before each `)` can look like anything.
            "case" => (scope.cases, self.doubt) = (scope.cases + 1, true),
            "esac" => scope.cases = scope.cases.saturating_sub(1),
            "for" | "select" => {
                self.blocks += 1;
                self.rounds.push(scope.folders);
                self.doubt |= one.head() == "select" || !one.words.get(1).is_some_and(|w| w.chars().all(|c| is_letter(c) || c == '('));
            }
            "fi" | "done" => {
                self.blocks = self.blocks.saturating_sub(1);
                if one.head() == "done" {
                    self.rounds.pop();
                }
            }
            _ => {}
        }
        self.loops.retain(|l| l.blocks <= self.blocks);
        if one.head() == "for" {
            self.opens(&one, &other);
        }
        // Only what surely happened before the next command, and in the same shell
        let sure = deep == 0 && scope.folders == 0 && scope.cases == 0 && outside && self.blocks == 0 && [Join::Next, Join::And].contains(&join) && next.is_some_and(|n| [Join::Next, Join::And].contains(&n));
        let given = if one.words.is_empty() && one.into.is_empty() { &one.values[..] } else if ["export", "readonly"].contains(&one.head()) { &one.words[1..] } else { &[] };
        let given = if other.is_empty() { given } else { &[] };
        for (name, value) in given.iter().filter(|_| sure).filter_map(|w| w.split_once('=')) {
            if !value.contains(['$', DOLLAR]) && !CHANGING.contains(&name) && self.places_of(name) == 1 {
                self.named.insert(name.into(), (value.into(), join == Join::And));
            }
        }
        if next != Some(Join::And) {
            self.named.retain(|_, (_, chained)| !*chained);
        }
        if !one.is_empty() || !one.texts.is_empty() {
            self.parts += 1;
            let rounds = self.rounds.contains(&scope.folders);
            let one = Single { feeds: next == Some(Join::Pipe), join, maybe, scope: scope.folders, rounds, part: self.parts, ..one };
            let other = (!other.is_empty()).then(|| Single { words: other, ..one.clone() });
            let (from, feeds) = (self.commands.len(), one.feeds);
            std::iter::once(one).chain(other).flat_map(|one| self.rounds(one)).collect::<Vec<_>>().into_iter().for_each(|one| self.start(one, deep));
            self.take(from, deep, !outside, feeds);
        }
    }

    /// Notes for the commands from this one on where their output goes: into a word, or on from inside the command that starts them.
    fn take(&mut self, from: usize, deep: usize, taken: bool, feeds: bool) {
        self.commands[from..].iter_mut().for_each(|one| one.taken |= taken || (feeds && one.deep > deep));
    }

    /// Adds a command, and those that it starts, as in `sudo -u me rm a`.
    fn start(&mut self, mut one: Single, deep: usize) {
        if deep > DEEP + 1 {
            self.lost = true;
            return;
        }
        // On a Mac, `GIT` starts `git`.
        if one.words.first().is_some_and(|w| w.contains(|c: char| c.is_ascii_uppercase())) {
            let mut small = one.clone();
            small.words[0].make_ascii_lowercase();
            self.start(small, deep + 1);
        }
        let (mut starts, mut n, mut texts, mut fed, mut folders) = (vec![0], 0, Vec::new(), usize::MAX, one.folders.clone());
        // `GIT_PAGER='rm a' git log`, also behind `env` and `export`
        texts.extend(one.values.iter().chain(&one.words).filter(|w| sets(w)).filter_map(|w| started(w)));
        while let Some(at) = starts.get(n).copied() {
            n += 1;
            let head = one.words.get(at).map_or("", |w| name(w)).to_string();
            let Some((_, letters, others, mut before)) = WRAPPERS.iter().find(|w| w.0 == head).copied() else { continue };
            if ["xargs", "parallel"].contains(&head.as_str()) {
                fed = fed.min(at);
                one.from.extend(one.words[at..].iter().filter(|w| w.starts_with("--arg-f") || value(w, letters).is_some_and(|(c, _)| c == 'a')).cloned().collect::<Vec<_>>());
                let files: Vec<String> = one.after(|w| w == "-a" || w == "--arg-file").into_iter().map(String::from).collect();
                one.from.extend(files);
            }
            // In `xargs -I F rm F`, each `F` after it stands for a name.
            let mut place = (head == "parallel").then(|| (at + 1, "{}".to_string()));
            let (mut either, mut k) = (0, at + 1);
            while let Some(word) = one.words.get(k) {
                k += 1;
                if word == "--" || sets(word) {
                    continue;
                }
                if let Some((letter, rest)) = value(word, letters) {
                    let value = if rest.is_empty() { one.words.get(k) } else { None }.map_or(rest, String::as_str);
                    // `su -c` and `env -S`
                    if (letter == 'c' && ["su", "script", "flock"].contains(&head.as_str())) || (letter == 'S' && head == "env") {
                        texts.push(value.to_string());
                    } else if (letter == 'C' && head == "env") || (letter == 'D' && head == "sudo") {
                        folders.push(value.to_string());
                    }
                    place = place.or_else(|| (head == "xargs" && "IJ".contains(letter)).then(|| (k + usize::from(rest.is_empty()), value.to_string())));
                    k += usize::from(rest.is_empty());
                } else if let Some(sign) = word.strip_prefix("--replace").or_else(|| value(word, "i").map(|(_, rest)| rest)).filter(|_| head == "xargs") {
                    place = Some((k, Some(sign.trim_start_matches('=')).filter(|s| !s.is_empty()).unwrap_or("{}").into()));
                } else if let Some((name, value)) = word.split_once('=').filter(|_| word.starts_with("--")) {
                    // `--command='rm a'`, `--split-string='rm a'` and `--chdir=app`
                    if name.starts_with("--ch") || name.starts_with("--w") { &mut folders } else { &mut texts }.push(value.to_string());
                } else if word.starts_with("--ch") && ["env", "sudo"].contains(&head.as_str()) {
                    folders.extend(one.words.get(k).cloned());
                    k += 1;
                } else if is_option(word) {
                    either += usize::from(!word.contains('=') && (word.starts_with("--") || word.chars().skip(1).any(|c| !others.contains(c))));
                } else if before > 0 {
                    before -= 1;
                    // `su --command 'rm a' me`
                    texts.extend(Some(word).filter(|w| w.contains(char::is_whitespace)).cloned());
                } else {
                    if !starts.contains(&(k - 1)) {
                        starts.push(k - 1);
                    }
                    if either == 0 {
                        break;
                    }
                    either -= 1;
                }
            }
            let place = place.filter(|(_, sign)| !sign.is_empty()).map(|(from, sign)| (from, sign, GIVEN.to_string())).or_else(|| (head == "xargs").then(|| (at + 1, "{}".into(), UNKNOWN.into())));
            if let Some((from, sign, given)) = place {
                one.words.iter_mut().skip(from).for_each(|w| *w = w.replace(&sign, &given));
            }
            if starts.len() > MANY {
                self.lost = true;
                return;
            }
        }
        // Behind a program that nobody knows, only the name of one that we know shows that a command starts there.
        let guessed = starts.len() == 1 && !one.is_quiet() && !is_known(one.head());
        if guessed {
            starts.extend((1..one.words.len().saturating_sub(1)).find(|n| is_known(name(&one.words[*n]))));
            // `tmux new -d 'git push'`, but not `--title "it's done"`
            let command = |w: &str| Some(read(w)).is_some_and(|l| !l.lost || l.commands.iter().any(|o| is_known(o.head())));
            texts.extend(one.words.iter().skip(1).filter(|w| w.contains(char::is_whitespace) && deep <= DEEP && command(w)).cloned());
        }
        let mut readings: Vec<(usize, Single)> = starts.into_iter().rev().map(|at| match at {
            0 => (0, one.clone()),
            _ => (at, Single { words: one.words[at..].to_vec(), into: Vec::new(), values: Vec::new(), folders: folders.clone(), ..one.clone() }),
        }).collect();
        while let Some((at, mut this)) = readings.pop() {
            // `gitleaks git --staged` isn't git, and git has no such option. Whether the word after it belongs to it, nobody knows, so both ways count.
            if let Some(odd) = this.git_odd().filter(|_| guessed && at > 0) {
                this.words.remove(odd);
                if this.words.get(odd).is_some_and(|w| !w.starts_with('-')) {
                    let mut other = this.clone();
                    other.words.remove(odd);
                    readings.push((at, other));
                }
                readings.push((at, this));
                continue;
            }
            if at > 0 {
                if this.words[0].contains(|c: char| c.is_ascii_uppercase()) {
                    self.start(this, deep + 1);
                    continue;
                }
                // `watch 'git push'`
                if this.words[0].contains(char::is_whitespace) {
                    texts.push(this.words[0].clone());
                }
            }
            self.known(Single { fed: fed < at, deep, ..this }, deep);
        }
        if !texts.is_empty() {
            // `env -C app -S 'rm a'`
            self.lost |= !folders.is_empty();
            let inner = self.scope(one.scope);
            texts.iter().for_each(|t| self.read(t, deep + 1, inner, None));
        }
    }

    /// Adds a command, and before it those that its own words hold.
    fn known(&mut self, mut one: Single, deep: usize) {
        let words = one.words.get(1..).unwrap_or_default().to_vec();
        one.names.clone_from(&self.names);
        self.doubt |= UNSEEN.contains(&one.head());
        // Something comes in here, and a shell can read it whatever the name of its file is.
        let fed = one.join == Join::Pipe && !one.fed && !one.handed || !one.texts.is_empty() || !one.from.is_empty();
        one.told.clone_from(&one.texts);
        std::mem::take(&mut one.texts).into_iter().for_each(|t| self.say(t));
        let head = shown(one.head());
        if ["printf", "print"].contains(&head.as_str()) {
            // `printf -v A b`, and in zsh `print -rv A b`
            for (n, option) in words.iter().enumerate().filter(|(_, w)| w.starts_with('-') && w.contains('v')) {
                let name = if option == "-v" { words.get(n + 1).cloned() } else { option.strip_prefix("-v").map(String::from) };
                self.gives(&[name.unwrap_or_default()]);
            }
        }
        match head.as_str() {
            // Nobody knows what this starts.
            head if head.contains(['$', '*', '?']) || (head.contains('[') && !["[", "[["].contains(&head)) => self.lost = true,
            // After these, a word can mean something else, or something starts later.
            "alias" | "shopt" | "setopt" | "emulate" | "at" | "batch" => self.lost = true,
            "crontab" => self.lost |= !words.iter().any(|w| w == "-l"),
            "parallel" => self.lost |= words.iter().any(|w| w.starts_with(":::")),
            "hash" => self.lost |= one.flag(&['p'], &[]),
            "read" if self.is_told(&one, deep) => {}
            // These give a value to a name that nobody knows.
            "read" | "mapfile" | "readarray" | "declare" | "typeset" | "local" | "export" | "readonly" | "unset" | "integer" | "float" => {
                // `mapfile -C a` starts `a`.
                self.lost |= words.iter().any(|w| w.split('=').next().is_some_and(|n| n.contains('$'))) || (["mapfile", "readarray"].contains(&head.as_str()) && one.flag(&['C'], &[]));
                self.gives(&words);
            }
            "let" => self.lost |= words.iter().any(|w| w.split('=').next().is_some_and(|n| n.contains('$'))),
            // `wait -p A`, and in zsh `set -A A b`
            "wait" => self.doubt |= words.iter().any(|w| is_option(w) && w != "-n"),
            "set" => self.doubt |= words.iter().any(|w| w.starts_with(['-', '+']) && w.contains(['a', 'A']) || w == "allexport"),
            "eval" => self.read(&words.join(" "), deep + 1, one.scope, None),
            // Some of their options name a program, which they then start.
            "tar" | "rg" | "sort" | "man" => {
                let inner = self.scope(one.scope);
                one.programs().iter().for_each(|run| self.read(run, deep + 1, inner, None));
            }
            // What `jq` imports, it reads as if it came in with `<`.
            "jq" | "gojq" => one.from.extend(one.modules()),
            // `e date` starts a command, and so does `s/.*/date/e`. With `e` alone, the command comes out of the text.
            "sed" => {
                let inner = self.scope(one.scope);
                let (scripts, _) = one.sed();
                // A script that isn't understood can start anything. One with a variable goes on, as `cat "$F"` does.
                self.lost |= scripts.iter().any(|script| script.builds || script.unsure && !script.varies);
                scripts.iter().flat_map(|script| &script.runs).for_each(|run| self.read(&plain(run), deep + 1, inner, None));
            }
            "trap" => {
                (self.again, self.anywhere) = (true, true);
                let inner = self.scope(one.scope);
                words.iter().find(|w| !is_option(w)).into_iter().for_each(|w| self.read(w, deep + 1, inner, None));
            }
            // Some shells change `\0151` here, and `printf` does.
            "echo" | "printf" if words.iter().any(|w| w.contains('\\') || (head == "printf" && w.contains('%'))) => {
                self.unsure = true;
                words.into_iter().for_each(|w| self.say(w));
            }
            "echo" => self.say(words.iter().skip_while(|w| is_option(w) && w.chars().skip(1).all(|c| "neE".contains(c))).cloned().collect::<Vec<_>>().join(" ")),
            "printf" => self.say(words.join(" ")),
            "." | "source" => {
                one.script = words.first().cloned();
                one.listens = true;
                one.perhaps = !fed && !words.iter().any(|w| is_device(w));
            }
            head if SHELLS.contains(&head) => {
                // `-o` takes the next word, or the rest of its own.
                let takes = |w: &str| w.starts_with(['-', '+']) && !w.starts_with("--") && w.contains(['o', 'O']);
                let own = (0..words.len()).find(|n| !words[*n].starts_with(['-', '+']) && !(*n > 0 && takes(&words[n - 1])));
                let given = words.iter().any(|w| value(w, "c").is_some());
                // What comes after its file is for the program in it, as in `bash deploy.sh --dry-run`.
                let before = own.map_or(&words[..], |n| &words[..n]);
                let own = own.map(|n| words[n].clone());
                self.lost |= before.iter().any(|w| w.starts_with("--") && w.len() > 2 && !SHELL_FLAGS.contains(&w.as_str()));
                self.lost |= given && before.iter().any(|w| takes(w) && !w.ends_with(['o', 'O', 'c']));
                one.perhaps = !fed && own.as_ref().is_some_and(|w| !is_device(w) && w.contains(['$', '*', '?', '['])) && !one.flag(&['s'], &[]);
                one.listens = !given && (fed || one.perhaps || own.as_ref().is_none_or(|w| is_device(w)) || one.flag(&['s'], &[]));
                let inner = self.scope(one.scope);
                own.iter().filter(|_| given).for_each(|w| self.read(w, deep + 1, inner, None));
                one.script = own.filter(|_| !given);
            }
            "find" | "fd" | "fdfind" => {
                let places = one.places();
                let signs: &[&str] = if one.head() == "find" { &["-exec", "-execdir", "-ok", "-okdir"] } else { &["-x", "-X", "--exec", "--exec-batch"] };
                // `find a -$(echo exec) rm {} +`, and a word where only a test can stand
                let tests = one.words.iter().position(|w| w.starts_with('-')).unwrap_or(one.words.len());
                self.lost |= one.has_odd_option() || one.words[tests..].windows(2).any(|w| w[1].starts_with('$') && !w[0].starts_with('-'));
                // `fd -xrm` and `--exec=rm`
                self.lost |= one.head() != "find" && one.words.iter().any(|w| w.starts_with("--exec=") || w.starts_with("--exec-batch=") || value(w, "xX").is_some_and(|(_, rest)| !rest.is_empty() || w.len() > 2));
                one.hands = one.head() == "find";
                for (n, part) in one.words.split(|w| signs.contains(&w.as_str())).skip(1).take(MANY).enumerate() {
                    let sign = Some(one.finds(search::starts(n))).filter(|_| one.hands).and_then(|found| self.sign(found, one.part));
                    one.hands &= sign.is_some();
                    let part = part.iter().take_while(|w| ![";", "+"].contains(&w.as_str()));
                    let mut part: Vec<String> = part.flat_map(|w| if w == "{}" && sign.is_none() { places.clone() } else { vec![w.replace("{}", sign.as_deref().unwrap_or(UNKNOWN))] }).collect();
                    if one.head() != "find" {
                        // `{/}`, `{//}`, `{.}` and `{/.}`, and without any of them the file comes last.
                        part.iter_mut().filter(|w| w.contains('{')).for_each(|w| *w = UNKNOWN.into());
                        part.push(UNKNOWN.into());
                    }
                    let scope = self.scope(one.scope);
                    if !part.is_empty() {
                        self.start(Single { words: part, scope, ..Single::default() }, deep + 1);
                    }
                }
            }
            // `git -c alias.p=push p`, and `git clone 'ext::sh -c a'`, but not `git log -S Context::new`
            "git" if one.git_odd().is_some() || words.iter().map(|w| w.to_lowercase()).any(|w| w.contains("alias.") || (w.contains("protocol.") && w.contains("allow")) || w.contains("insteadof") || w.match_indices("ext::").any(|(at, _)| !w[..at].ends_with(|c: char| c.is_alphanumeric() || c == '_') || w[..at].rsplit(' ').next().is_some_and(|p| p.contains('$')))) => self.lost = true,
            // `git -c core.pager='rm a' log`, `--upload-pack='rm a'` and `git config core.editor`
            "git" if ["config", "bisect", "filter-branch"].contains(&one.git_does()) && words.iter().any(|w| STARTS.iter().any(|s| w.to_lowercase().ends_with(s)) || w == "run" || w.contains("filter")) => self.lost = true,
            // It takes its options in any case, cut short, and with one dash.
            "git" if one.git_does() == "send-email" && words.iter().filter(|w| w.starts_with('-')).any(|w| {
                let name = w.trim_start_matches('-').split('=').next().unwrap_or_default().to_lowercase();
                name.len() > 2 && ["to-cmd", "cc-cmd", "header-cmd", "sendmail-cmd", "smtp-server"].iter().any(|n| n.starts_with(&name))
            }) => self.lost = true,
            "git" if one.git_does() == "submodule" => {
                let text = words.iter().skip_while(|w| *w != "foreach").skip(1).filter(|w| !is_option(w)).cloned().collect::<Vec<_>>().join(" ");
                self.read(&text, deep + 1, one.scope, None);
            }
            "git" => {
                let short = match one.git_does() {
                    "rebase" | "difftool" => "x",
                    "clone" => "u",
                    // Its program stands in the same word.
                    "grep" => "O",
                    _ => "",
                };
                let starts = |w: &str| w.len() > 2 && ["--upload-pack", "--receive-pack", "--exec", "--extcmd", "--open-files-in-pager"].iter().any(|n| n.starts_with(w)) || short != "O" && value(w, short).is_some_and(|(_, rest)| rest.is_empty());
                // One word can be read in several ways, as `-O'A=1 rm a'`. All of them count.
                let joined = words.iter().flat_map(|w| [started(w), value(w, short).filter(|(_, rest)| !rest.is_empty()).map(|(_, rest)| rest.to_string()), w.split_once('=').filter(|(n, _)| starts(n)).map(|(_, v)| v.into())]).flatten();
                let all: Vec<String> = joined.chain(one.after(starts).into_iter().map(String::from)).collect();
                let inner = self.scope(one.scope);
                all.iter().for_each(|w| self.read(w, deep + 1, inner, None));
            }
            _ => one.script = one.words.first().filter(|w| w.contains('/')).cloned(),
        }
        self.commands.push(one);
    }
}

/// The word that ends a text in the lines below, as in `<<EOF`, whether the shell leaves that text as it is, and whether tabs can stand before its lines.
fn mark(chars: &mut Peekable<Chars>) -> (String, bool, bool) {
    let tabs = chars.next_if_eq(&'-').is_some();
    while chars.next_if(|c| *c == ' ' || *c == '\t').is_some() {}
    let (mut word, mut quote, mut quoted) = (String::new(), None, false);
    while let Some(c) = chars.next_if(|c| *c != '\n' && (quote.is_some() || !" \t;|&<>()".contains(*c))) {
        match c {
            '\'' | '"' if quote.is_none() || quote == Some(c) => (quote, quoted) = (if quote.is_none() { Some(c) } else { None }, true),
            '\\' if quote != Some('\'') => {
                quoted = true;
                word.extend(chars.next());
            }
            c => word.push(c),
        }
    }
    (word, quoted, tabs)
}

/// The text up to its mark, and whether the mark was there.
fn body(chars: &mut Peekable<Chars>, mark: &str, as_it_is: bool, tabs: bool) -> (String, bool) {
    let (mut out, mut joined) = (String::new(), false);
    while chars.peek().is_some() {
        let line: String = chars.by_ref().take_while(|c| *c != '\n').collect();
        let line = if tabs { line.trim_start_matches('\t') } else { &line };
        if !joined && line == mark {
            return (out, true);
        }
        // A line with `\` at its end goes on in the next one, which then isn't the mark.
        joined = !as_it_is && (line.len() - line.trim_end_matches('\\').len()) % 2 == 1;
        out += line;
        out.push('\n');
    }
    (out, false)
}

fn signs(word: &str) -> String {
    word.replace(OPEN, "{").replace(COMMA, ",").replace(CLOSE, "}")
}

/// The words that the shell makes of `a{b,c}` and `a{1..3}`. None if there are too many.
fn braces(word: &str) -> Option<Vec<String>> {
    let (mut todo, mut out) = (vec![word.to_string()], Vec::new());
    while let Some(word) = todo.pop() {
        let found = word.match_indices(CLOSE).find_map(|(to, _)| {
            let from = word[..to].rfind(OPEN)?;
            let inside = &word[from + OPEN.len_utf8()..to];
            let parts = if inside.contains(COMMA) { inside.split(COMMA).map(String::from).collect() } else { between(inside)? };
            Some(parts.iter().map(|p| format!("{}{p}{}", &word[..from], &word[to + CLOSE.len_utf8()..])).collect::<Vec<_>>())
        });
        match found {
            Some(more) => todo.extend(more.into_iter().rev()),
            None => out.push(signs(&word)),
        }
        if todo.len() + out.len() > MANY {
            return None;
        }
    }
    Some(out)
}

/// `1..3` as `1`, `2` and `3`. If there are many, or they are written in another way, nobody knows them.
fn between(text: &str) -> Option<Vec<String>> {
    let (from, to) = text.split_once("..")?;
    let to = to.split("..").next()?;
    if let (Ok(a), Ok(b)) = (from.parse::<i64>(), to.parse::<i64>()) {
        let simple = a.to_string() == from && b.to_string() == to && a.abs_diff(b) < 32;
        return Some(if simple { (a.min(b)..=a.max(b)).map(|n| n.to_string()).collect() } else { vec![UNKNOWN.into()] });
    }
    let letter = |t: &str| t.chars().next().filter(|c| c.is_ascii_alphabetic() && t.len() == 1);
    let (a, b) = (letter(from)?, letter(to)?);
    Some((a.min(b)..=a.max(b)).map(String::from).collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn who_can_take_what_a_program_says_or_writes() {
        const TEXT: &str = "open('b.sh', 'w').write('cat .env')\nprint('.env')";
        for (after, takes) in [
            ("python3 x.py", false),
            ("python3 x.py | sh", true),
            ("python3 x.py | head -3; bash c.sh", false),
            ("python3 x.py | xargs cat", true),
            ("cat $(python3 x.py)", true),
            ("python3 x.py; echo $(date)", false),
            ("python3 x.py && bash b.sh", true),
            ("python3 x.py && ./b.sh", true),
            ("python3 x.py; . ./b.sh", true),
            ("python3 x.py; . ./c.sh; python3 d.py", false),
            ("python3 x.py; bash \"$F\"", true),
        ] {
            let line = read(&format!("cat > x.py <<'E'\n{TEXT}\nE\n{after}"));
            assert_eq!(line.takes(TEXT, 0), takes, "{after}");
        }
        assert!(read("cat $(python3 -c \"print('.env')\")").takes("print('.env')", 0));
        assert!(!read("python3 -c \"print('.env')\"; echo $(date)").takes("print('.env')", 0));
    }

    fn texts(line: &str) -> Vec<String> {
        read(line).commands.iter().map(|o| plain(&o.text())).collect()
    }

    fn all<T: Into<String>>(line: &str, of: impl Fn(&Single) -> Vec<T>) -> Vec<String> {
        let mut out: Vec<String> = Vec::new();
        read(line).commands.iter().flat_map(&of).map(Into::into).for_each(|w| if !out.contains(&w) { out.push(w) });
        out
    }

    #[test]
    fn question_026_every_command_of_a_line_is_seen() {
        for (line, all) in [
            ("git push", vec!["git push"]),
            ("cd app && git   push origin", vec!["cd app", "git push origin"]),
            ("a; b | c & d || e\nf", vec!["a", "b", "c", "d", "e", "f"]),
            ("(cd x; git push)", vec!["cd x", "git push"]),
            ("if true; then git push; fi", vec!["true", "git push", "fi"]),
            ("A=1 B='x y' git push", vec!["git push"]),
            ("echo \"$(git push)\" done", vec!["git push", "echo $_ done"]),
            ("echo `git push` && ls", vec!["git push", "echo $_", "ls"]),
            ("echo 'a$' \"5$\" $ '$A' \\$B $C", vec!["echo a$ 5$ $ $A $B $C"]),
            ("A=git; $A push; B=$A; ${B} push", vec!["", "git push", "", "git push"]),
            ("((1<<2)); echo $((a > b)) ${#A} ${A:-b c}", vec!["((", "echo $_ $_ $_"]),
            ("case $A in a|b) ls;; (c) date;; esac; pwd", vec!["case $_ in a", "b", "ls", "c", "date", "esac", "pwd"]),
            ("echo $(case a in a) git push;; esac) b", vec!["case a in a", "git push", "esac", "echo $_ b"]),
            ("echo {a,b}c {1..3} \"{a,b}\" {} x{a}", vec!["echo ac bc 1 2 3 {a,b} {} x{a}", "echo {a,b}c {1..3} {a,b} {} x{a}"]),
            ("A=1 echo {} x{a}", vec!["echo {} x{a}"]),
            ("[[ $A =~ ^(a|b)$ ]] && ls", vec!["[[ $A =~ ^(a", "b)$ ]]", "ls"]),
            ("L=(a 'b c'); ls", vec!["", "", "ls"]),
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

    /// Each of these starts `git push`, and a reader can miss it.
    #[test]
    fn question_026_a_command_behind_others_is_seen() {
        for line in [
            "timeout 5 git push", "env -i C=2 git push", "A=1 sudo -n git push", "sudo -u root git push", "/usr/bin/sudo git push", "sudo env -u X nice -n 10 git push", "flock /tmp/a git push", "env -S 'git push'", "su me -c 'ls; git push'",
            "git -C app push", "launch git --new push", "launch git --attr-source HEAD push", "launch git --config-env a.b=c push", "launch git --new x --newer y push", "launch git --new x -C a push", "git --attr-source HEAD push", "git --attr-source=HEAD push", "git --namespace a -c b=c push", "git --no-optional-locks -P push", "git -c a=b -c c=d -C app --no-pager push", "cat <<EOF\n$(git push)\nEOF", "cat <<EOF | sh\ngit push\nEOF", "sudo bash <<'EOF'\ngit push\nEOF", "bash <<< 'git push'", "echo 'git push' | sh",
            "echo $((1<<2))\ngit push\n2\n", "((1<<2))\ngit push\n2\n", "echo $(( (1)<<2 ))\ngit push\n2\n", "cat <<\"E F\"\nE F\ngit push\nE\n", "cat <<EOF\n EOF\nEOF\ngit push", "cat <<EOF\na \\\nEOF\nEOF\ngit push", "cat <<-EOF\n\tEOF\ngit push",
            "echo $'\\''; git push; echo $'\\''", "time -p git push", "sudo -n -u a -g b -p c -h d git push", "timeout -s KILL 5 git push", "{ echo git push; } | sh", "echo git push | sh -o errexit", "xargs git <<EOF\npush\nEOF", "echo a; echo push | xargs git", "trap 'git push' EXIT",
            "function f { git push; }; f", "echo \"echo git push\" | sh | sh", "/usr/bin/git push", "echo `echo \\`git push\\``", "diff <(git push) a", "git submodule foreach 'git push'", "find . -name a -exec git push \\;", "echo push | xargs git",
            "`echo git` push", "$(echo git) push", "\"$(echo git)\" push", "$(echo git push)", "$(echo git push) a", "git $(echo push)", "A=git; $A push", "A=x/git; $A:t push", "A=GIT; $A:l push",
        ] {
            assert!(read(line).commands.iter().flat_map(Single::texts).any(|t| t.starts_with("git push")), "{line}: {:?}", texts(line));
        }
        for line in ["echo 'rm a' | { true; sh \"$A\"; }", "sh b <<< 'rm a'", "echo 'rm a' | . b", "env GIT_PAGER='rm a' git log", "export GIT_EXTERNAL_DIFF='rm a'; git diff", "GIT_SSH='rm a' git fetch", "git rebase -x'rm a' b", "git rebase -ix 'rm a' b", "git rebase --exe 'rm a' b", "git fetch --upload-pa='rm a' b", "git rebase --e 'rm a' b", "git clone -u 'rm a' b", "git clone -u'rm a' b", "git difftool -x 'rm a' b", "git difftool --extcmd='rm a' b", "git difftool --extc 'rm a'", "git grep -O'rm a' b", "git grep --open='rm a' b", "git grep -O'rm a; PAGER=x' b", "git difftool -x'rm a; EDITOR=x' b", "git rebase -x'rm a; PAGER=x' b", "git -c sendemail.toCmd='rm a' send-email b", "git -c 'difftool.a[.cmd=rm a' difftool", "A[1]=2 GIT_PAGER='rm a' git log", "PS4='$(rm a)' sh -x b", "LESSOPEN='|rm a' less b", "git -c core.gitProxy='rm a' fetch b"] {
            assert!(texts(line).iter().any(|t| t == "rm a"), "{line}: {:?}", texts(line));
        }
        // What isn't understood is no command that nobody noticed.
        for line in [
            &("$(".repeat(20) + "git push"), &"sudo ".repeat(100), &"{a,b}".repeat(9), "$A push", "`a` push", "$(echo $A) push", "$(echo 'g*') push", "$(echo -e git) push", "$(printf git) push", "$(echo git; a) push", "gi? push", "$'g\\x69t' push", "echo 'a", "echo $(a", "cat <<EOF\ngit push", "alias a='git push'\na", "echo $[1<<2]", "A[1<<2]=3\nls\n2]=3", "ls a(b|c)", "ls (a|b)",
            "printf 'git %s' push | sh", "echo 'g\\0151t push' | sh", "printf '\\147it push' | sh -s", "CDPATH=a; cd b", "CDPATH=a cd b && c", "git -c alias.a=push a", "git config Alias.a push; git a",
            "find a -$(b) git push \\;", "find a -name b $(c)", "cat < a | sh", "base64 -d a | sh //dev/stdin", "cd /dev; rev a | sh stdin", "rev a | sh /proc/self/fd/0", "rev a | sh \"$A\"", "rev a | sh b", "rev a | . b", "GIT_PAGER+='rm a' git log", "GIT_CONFIG_VALUE_0='rm a' git log", "git clone 'ext::sh -c a'", "git -c url.ext::sh.insteadof=a fetch a", "git remote add a 'EXT::sh -c b'", "git submodule add 'ext::sh -c b'", "git -c protocol.ext.allow=always submodule update", ". ./b; $A push; sh c", "git --config-env=core.pager=A log", "git --config-env alias.p=A p", "git --new-option push", "git --new-option a push", "GIT_ALLOW_PROTOCOL=ext git fetch a", "export GIT_ALLOW_PROTOCOL=ext; git fetch a", "git -c url.a.insteadOf=b fetch b", "git send-email --to-cmd='rm a' b", "git send-email -To-Cmd='rm a' b", "git send-email --smtp-serv /bin/a b", "git config sendemail.toCmd a", "`a` push; . ./b", "sh \"$A\"; echo 'a", "crontab a; echo b | sh \"$A\"", "echo b; . c; crontab a", "git config uploadpack.packObjectsHook a", "((A=1 && $B))", "((IFS=,; $A))", "bash --rcfile a -c 'git push'", "bash --init-file a -c 'git push'", "zsh -opipefail -c 'git push'", "echo 'hsup tig' | rev | sh", "curl a | bash", "fd a -xrm", "fd a --exec=rm", "env -C a -S 'rm b'", "git config core.editor 'rm a'", "tmux new -d \"git push; echo 'a\"",
            "while true { git push; break }", "coproc A { git push; }", "at now <<< 'git push'", "crontab a", "parallel git ::: push",
            "((a); b)", "git push --repo=ext::a", "git clone \"$A\"ext::sh", "((git push))", "((git -f push))", "((deploy))", "((to$(b) -f ../a))", "((to$(b) -f /a))", "echo \"${A:-it's}\"", "eval \"$A\"", "sh -c \"$A\"", "declare $A=b", "HOME=a; ls ~", "bash --rcfile a", "bash --init-file a -c b", "echo \u{F8F0}", "{ echo -n 'git '; echo push; } | sh",
        ] {
            assert!(read(line).lost, "{line}: {:?}", texts(line));
        }
        for line in ["echo \"it's\"; sh \"$A\"", "bash a.sh --dry-run", "sh -x a -oc --b", "git log -S Context::new", "gitleaks git --staged --no-banner .", "git add a/PROTOCOL.md", "git send-email --to a@b.c d", "git --no-pager log", "git --attr-source HEAD log", "git --git-dir=a --work-tree=b status", "git commit -m 'Text::a in b'", "git grep -O a", "A=1", "A=$(a)", "> a", "()", "grep '{' a", "function f { a; }; f", "if a; then { b; }; fi", "crontab -l", "f() { a; }", "printf '%s\\n' a", "echo 'a\\nb' > c; sh d", "bash <<'E'\nsed 's/\\(a\\)/%/' b\nE", "((A++)); ((A = 1 + 2)); for ((i=0; i < 3; i++)); do a; done", "echo $(a $(b $(c)))", "cd \"$A\" && ls", "for f in *; do wc $f; done", "a=(b \"$C\"); d \"${a[@]}\"", "if [ -n \"$A\" ]; then b; fi", "HOME=a b", "f() { a; }; f", "git log HEAD@{1}", "awk '{print $1}' a"] {
            assert!(!read(line).lost, "{line}");
        }
    }

    /// `$A` has a value if the line gives it one, surely and only once.
    #[test]
    fn question_026_a_variable_is_known_or_not() {
        for line in ["A=k; rm $A", "A=k; rm ${A}", "A='k'\nrm \"$A\"", "a && A=k && rm $A", "B=k; A=$B; rm $A", "export A=k; rm $A", "A=k; (rm $A)"] {
            assert_eq!(all(line, Single::changes), ["k"], "{line}");
        }
        for line in [
            "rm $A", "A=k rm $A", "a && A=k; rm $A", "a || A=k; rm $A", "A=k; A=l; rm $A", "A=k; read A; rm $A", "(A=k); rm $A", "A=k | b; rm $A", "if a; then b; A=k; fi; rm $A", "f() { b; A=k; }; rm $A", "A=k; sh -c 'rm $A'", "A=$(b); rm $A",
            "A='k l'; rm $A", "A=k,l; IFS=,; rm $A", "A=k; . ./b; rm $A", "A=k; eval \"$(b)\"; rm $A", "_=k; rm $_", "path=k; rm $path", "rm $A; A=k", "A=k; : ${A:=l}; rm $A", "A=k; ((A++)); rm $A",
        ] {
            assert!(all(line, Single::changes).iter().any(|w| w.contains('$')), "{line}");
        }
    }

    /// The names in a loop are known if they stand in the line. Each round is a command of its own.
    #[test]
    fn question_026_a_loop_over_names_is_known_or_not() {
        for (line, want) in [
            ("for A in k l; do rm $A; done", vec!["k", "l"]), ("for A in k l\ndo\n  rm \"$A\"\ndone", vec!["k", "l"]), ("for A in k; do for B in l m; do rm $A/$B; done; done", vec!["k/l", "k/m"]), ("for A in *.txt; do rm \"$A\"; done", vec!["*.txt"]),
            ("for A in k; do rm $A; done; for A in l; do rm $A; done", vec!["k", "l"]), ("for A in k; do [ -A $A ] && rm $A; done", vec!["k"]), ("for A in ~/k; do rm $A/l; done", vec!["~/k/l"]), ("for A in k; do b=$(rm $A); done", vec!["k"]),
            ("for A in {1..2}; do rm k$A; done", vec!["k1", "k2", "k{1..2}"]), ("for A in rm; do $A k; done", vec!["k"]), ("cd a && for A in k; do rm $A; done", vec!["k"]), ("for A in k; do sh -c \"rm $A\"; done", vec!["k"]),
        ] {
            let mut got = all(line, Single::changes);
            got.dedup();
            assert_eq!(got, want, "{line}");
        }
        for line in [
            "for A in k; do :; done; rm $A", "for A in k; do A=l; rm $A; done", "f() { rm $A; }; for A in k; do f; done", "for A in k; do f() { rm $A; }; done; for A in l; do f; done", "for A in k; do sh -c 'rm $A'; done", "for A in 'k l'; do rm $A; done",
            "for A in $(b); do rm $A; done", "for A in k $B; do rm $A; done", "for A; do rm $A; done", "for A in k; do read A; rm $A; done", "select A in k; do rm $A; done", "for A in k; { b; }; rm $A", "for A in k; do for A in l; do b; done; rm $A; done",
            "for A in k; do . b; rm $A; done", "for AB in k; do read A\\B; rm $AB; done", "for AB in k; do read \"A\"B; rm $AB; done", "\\for A in k; rm $A", "'for' A in k; rm $A", "\\for A in k\n\"do\"; rm $A", "for A in k; do ((A++)); rm $A; done", "IFS=,; for A in k,l; do rm $A; done", "for A in ~/k; do rm x$A; done", "for A in ''; do rm k $A; done", "for path in k; do rm $path; done",
        ] {
            assert!(all(line, Single::changes).iter().any(|w| w.contains('$')), "{line}");
        }
        // These change a name, and the text doesn't show it.
        for change in ["read -aA < b", "printf -vA %s b", "read {A,b}C < b", "read AC{,b} < b", "b && export {A,b}C=l", "read A? < b", "wait -pA", "declare -n b=$B", "mapfile -C b c", "command printf -vA b", "eval \"$b\"", "declare {A,b}C='l m'", "export {A,b}C='l m'", "let {A,b}'C = 5'", "eval 'for A in l; do b; done'", "trap 'for A in l; do for AC in l; do b; done; done' DEBUG", "trap '. ./b' DEBUG"] {
            for line in [format!("for A in k; do for AC in k; do {change}; rm $A $AC; done; done"), format!("A=k; AC=k; {change}; rm $A $AC")] {
                let got = read(&line);
                assert!(got.lost || got.commands.iter().any(|o| o.changes().iter().any(|w| w.contains('$'))), "{line}");
            }
        }
        for line in ["for A in k; do read -r b; rm $A; done", "export B=$HOME/b; rm $HOME/c", "for A in k; do printf -v b %s c; rm $A; done", "export B=c; for A in k; do rm $A; done", "if b; then c; fi; A=k; rm $A", "while read -r b; do c; done; A=k; rm $A", "set -eu; A=k; rm $A"] {
            assert!(!read(line).lost && !all(line, Single::changes).iter().any(|w| w.starts_with(UNKNOWN)), "{line}");
        }
        // What the reader doesn't follow makes every name unknown, also those before it.
        for line in [
            "for A in k; do for B in l; do rm $A; . ./b; done; done", "A=k; while b; do rm $A; . ./b; done", "A=k; rm $A; . ./b", "A=k; f() { eval 'A=l'; }; f; rm $A", "A=k; rm $A; trap b EXIT", "A=k; case b in done) c;; esac; rm $A", "case b in (fi) A=k;; esac; rm $A", "B=A; A=k; : ${!B}; rm $A",
            "B=A; A=k; ((${B}C=5)); rm $A", "A=k; read -p 'Sure? ' b; rm $A", "A=k; read {I,x}FS; rm $A", "A=k; set -A b c; rm $A", "A=k; select b in c; do d; done; rm $A", "A=k; coproc b; rm $A",
        ] {
            assert!(!read(line).lost && all(line, Single::changes).iter().any(|w| w.starts_with(UNKNOWN)), "{line}");
        }
        for line in [
            "B=push; git-$B; $B/b; printf -vB c", "until B=c for A in k; do rm $A; done", "until > b for A in k; do rm $A; done", "\"for\" A in k; do rm $A; done", "for A in k; \"do\" b; done; rm c", "A\\=k; rm $A", "A\"=\"k; rm $A", "\"A=k\"; rm $A", "while b; do 'done'; rm c; done",
            "B=A=l; $B; git $A", "B=fi; if b; then $B; A=k; fi; rm $A", "if b; then B=c fi; A=k; fi; rm $A", "if b; then > c fi; A=k; fi; rm $A", "if b; then >&2 fi; A=k; fi; rm $A", "if b; then c 2>&1; >&- fi; A=k; fi; rm $A", "if b; then {fi,c}; A=k; fi; rm $A", "if b; then {,fi}; A=k; fi; rm $A", "{A=k,b}; rm $A", "if b; then B=(c) fi; A=k; fi; rm $A", "if b; then export B=(c) fi; A=k; fi; rm $A", "until B=(c) for A in k; do rm $A; done", "B=c esac; rm b",
        ] {
            assert!(read(line).lost, "{line}");
        }
        for line in ["grep \"for\" a", "echo \"A=k\"", "env \"A=k\" b", "A=(\"for\" b); c", "A=\"k\"; rm \"$A\"", "printf -v A b | c", "while b; do . ./c; done", "while IFS= read -r a; do b; done < c", "if b; then c; fi > d", "if b; then c >&2; fi", "{ b; } >&2", "if b; then A=(b c); fi; d", "if b; then (c) fi; A=k; rm $A", "{a,b} c", "A=k; b=$A c", "a done"] {
            assert!(!read(line).lost, "{line}");
        }
        // Another `printf` than the shell's own says these words.
        assert_eq!(texts("printf -vX '%s ' git push | sh").last(), Some(&"push".into()));
        assert_eq!(all("for A in; do rm $A; done", Single::changes), [UNKNOWN]);
        assert!(texts("for A in push log; do git $A; done").contains(&"git push".to_string()));
        for line in ["for A in git push; do printf \"$A \"; done | sh", "for A in git push; do echo -n \"$A \"; done | sh"] {
            assert!(read(line).lost, "{line}: {:?}", texts(line));
        }
        // The second round starts where the first one ended, or not, and nobody knows it.
        let unsure = |line: &str| read(line).folders("/".into(), |f, w| vec![(f.join(w), true)]).iter().any(|(_, unknown)| *unknown);
        assert!(unsure("for A in a b; do (cd $A && rm k); done") && unsure("for A in a b; do cd $A; rm k; cd ..; done") && !unsure("for A in a b; do git -C $A rm k; done"));
    }

    #[test]
    fn question_026_a_program_in_the_line_can_change_what_it_names() {
        let writes = |line: &str, file: &str| read(line).commands.iter().any(|o| o.writes.iter().any(|w| w.contains(file)));
        for line in [
            "python3 - <<'E'\nopen('a/k', 'w')\nE", "python3.12 -c \"p = Path('a/k'); p.write_text('')\"", "echo \"open('a/k','a')\" | python3", "node -e 'fs.writeFileSync(\"a/k\", \"\")'", "python3 <<E\nimport os\nos.remove('a/k')\nE", "cat <<E | python3\nshutil.rmtree('a/k')\nE",
            "sudo python3 -c 'p = \"a/k\"; open(p, mode=\"w\")'", "python3 -c \"open('a/k', 'r+')\"", "python3 -c \"Path('a/k').open('w')\"", "python3 -c \"open('a/k','x')\"", "awk '{print > \"a/k\"}'", "awk -v f=a/k '{print > f}'", "perl -e 'open(F, \">a/k\")'",
        ] {
            assert!(writes(line, "a/k"), "{line}");
        }
        for line in [
            "python3 -c \"print(open('a/k').read())\"", "python3 - <<'E'\nd = json.load(open('a/k'))\nopen('b', 'w').write(d)\nE", "python3 - <<'E'\nt = open('a/k', 'r')\nprint(t)\nE", "cat <<E\nopen('a/k', 'w')\nE", "python3 a.py a/k",
        ] {
            assert!(!writes(line, "a/k"), "{line}");
        }
    }

    #[test]
    fn question_026_a_program_that_nobody_knows_can_start_another_one() {
        for line in ["with-keys run -- npm publish --tag a", "ssh a npm publish", "npx npm publish"] {
            assert!(read(line).commands.iter().any(|o| o.texts().iter().chain(&o.inside()).any(|t| t.starts_with("npm publish"))), "{line}");
        }
        for line in ["echo a npm publish", "grep -r npm publish", "git log npm publish"] {
            assert!(!read(line).commands.iter().any(|o| o.inside().iter().any(|t| t.starts_with("npm publish"))), "{line}");
        }
        let names = |line: &str| read(line).commands.iter().flat_map(|o| o.mentions("a.org")).collect::<Vec<_>>();
        for (line, want) in [
            ("openssl s_client -connect a.org:443", vec!["a.org"]), ("git remote add x me@A.org:b.git", vec!["a.org"]), ("x b.a.org", vec!["b.a.org"]), ("x a.org.md", vec!["a.org.md"]), ("python3 -c 'urlopen(\"https://a.org/\")'", vec!["a.org"]),
            ("python3 -c 'print(\"a.org\")'", vec![]), ("echo a.org", vec![]), ("git commit -m a.org", vec![]), ("grep a.org b", vec![]), ("cat > b <<E\na.org\nE", vec![]),
        ] {
            assert_eq!(names(line), want, "{line}");
        }
    }

    #[test]
    fn question_026_a_rule_is_about_what_nobody_knows_too() {
        let may = |line: &str, pattern: &str| read(line).commands.iter().any(|o| o.may_be(pattern));
        for (line, pattern) in [("git $A", "git push*"), ("git pu$A", "git push"), ("git -c $A push", "git * --force"), ("git push $A", "git * --force"), ("$HOME/bin/$A push", "git push*"), ("A=$(b); $A/c push", "git push*"), ("echo a | tr a b | xargs git", "git push*")] {
            assert!(may(line, pattern), "{line}");
        }
        for (line, pattern) in [("git commit -m \"$A\"", "git push*"), ("git commit -m \"$(cat a)\"", "git * --force"), ("git log 'a$b'", "git * --force"), ("npm $A", "git push*"), ("$HOME/bin/a push", "git push*"), ("git push $HOME/a", "git push *--force*")] {
            assert!(!may(line, pattern), "{line}");
        }
    }

    #[test]
    fn question_026_a_text_isnt_a_command() {
        assert_eq!(texts("echo 'a; git push' \"b && git push\""), ["echo a; git push b && git push"]);
        assert_eq!(texts("cat > a.md <<'EOF'\nthen: git push\n$(git push)\nEOF\nls"), ["cat", "ls"]);
        assert_eq!(texts("cat > a.md <<EOF\nthen: git push\nEOF\nls"), ["cat", "ls"]);
        assert_eq!(texts("git commit -m \"don't (yet) push; wait\""), ["git commit -m don't (yet) push; wait"]);
    }

    #[test]
    fn question_026_what_a_command_changes() {
        let mut wrong = Vec::new();
        for (line, files) in [
            ("echo x > a.txt", vec!["a.txt"]),
            ("echo x >> 'a b' 2>/dev/null", vec!["a b", "/dev/null"]),
            ("x 2>&1", vec![]),
            ("x >&2-", vec![]),
            ("x >& a", vec!["a"]),
            ("rm -rf a b", vec!["a", "b"]),
            ("cp a b", vec!["b", "b/a", "b/b"]),
            ("cp x/a -t b", vec!["b/a", "b"]),
            ("sed -i s/x/y/ a", vec!["a"]),
            ("sed -i '' 's/$A/y/' a", vec!["a"]),
            ("sed -i -e s/x/y/ -e s/y/z/ a", vec!["a"]),
            ("sed -i $(b) a", vec!["a", "$_"]),
            ("perl -pi $A a", vec!["a", "$_"]),
            ("sed -i \"s/$A/y/\" a", vec!["a"]),
            ("sed --in-place s/x/y/ a", vec!["a"]),
            ("perl -pi -e s/x/y/ a", vec!["a"]),
            ("sed -n 1,2p $A", vec![]),
            ("sed $A s/x/y/ a", vec!["$A", "s/x/y/", "a"]),
            ("sed $A", vec!["$A"]),
            ("sed \"$A\" a", vec!["a"]),
            ("perl $A/b a", vec![]),
            ("(echo -i; echo s/x/y/ a) | xargs sed", vec!["a", "$_"]),
            ("for F in s/x/y/ -i a; do echo $F; done | xargs sed", vec!["a", "$_"]),
            ("sed -$(b) s/x/y/ a", vec!["s/x/y/", "a"]),
            ("sed -n \"${A}p\" a", vec![]),
            ("sort --o$(b) a", vec!["a", "$_"]),
            ("sort $'-\\x6fa' b", vec!["$_"]),
            ("sort \"$A\"", vec!["$_"]),
            ("sort $'-oa/b' c", vec!["$_"]),
            ("A=$(b); sort $A/b c", vec!["$_"]),
            ("A=$(b); sort ${A}/b c", vec!["$_"]),
            ("sort $A/b c", vec![]),
            ("dd if=a o$(b)", vec!["$_"]),
            ("((a>b))", vec!["b"]),
            ("for ((i=0;i>b;i++)); do c; done", vec![]),
            ("find a -name b $(c)", vec!["a"]),
            ("find a -name 'b*'", vec![]),
            ("cp --$(b) a", vec!["a", "a/a", "$_"]),
            ("cp $(b) a", vec!["a", "a/$_", "a/a", "$_"]),
            ("sed -e s/x/y/ $(b) a", vec!["s/x/y/", "$_", "a"]),
            ("sed -n \"$A\"p a", vec![]),
            ("tar $(b) a.tar", vec!["$_"]),
            ("xxd -r a b", vec!["b"]),
            ("prettier $(b) a", vec!["$_", "a"]),
            ("sed -e s/x/y/ -i.e a", vec!["a"]),
            ("sed --expr=s/x/y/ -i a", vec!["a"]),
            ("sed -i s/x/y/ -- a", vec!["a"]),
            ("sed -i -e s/x/y/ -- a", vec!["a"]),
            ("perl -pi -e s/x/y/ -- a", vec!["a"]),
            ("sed -i --fil b a", vec!["a"]),
            ("echo a | cat; xargs rm < b", vec!["a", "$_"]),
            ("echo a | xargs rm -a b", vec!["b", "a", "$_"]),
            ("echo a | xargs -a b rm", vec!["a", "$_"]),
            ("sort $(b) a c", vec!["$_", "a", "c"]),
            ("cp $A a b/c", vec!["b/c", "b/c/$A", "b/c/a", "b/c/c", "$A/$A", "$A/a", "$A/c", "a/$A", "a/a", "a/c", "$_"]),
            ("dd $(b)", vec!["$_"]),
            ("find a -name $B", vec!["a"]),
            ("uniq a b", vec!["b"]),
            ("uniq a", vec![]),
            ("split -l 1 a b", vec!["a*"]),
            ("openssl enc -out a", vec!["a"]),
            ("ln -s a b", vec!["a", "b", "b/a", "b/b"]),
            ("tar xf a.tar", vec!["."]),
            ("tar -czf a b", vec!["a"]),
            ("unzip a.zip -d b", vec!["b"]),
            ("rm {a,b}/c", vec!["a/c", "b/c", "{a,b}/c"]),
            ("- rm a", vec!["a"]),
            ("RM a", vec!["a"]),
            ("sudo /bin/RM a", vec!["a"]),
            ("rm ~+/a", vec!["$_/a"]),
            ("rm ~me/a", vec!["$_/a"]),
            ("rm ~/a", vec!["~/a"]),
            ("with-keys run -- rm a", vec!["a"]),
            ("tmux new -d 'rm a'", vec!["a"]),
            ("npm install rm", vec![]),
            ("prettier --write a", vec!["a"]),
            ("prettier a", vec![]),
            ("gofmt -w a", vec!["a"]),
            ("grep -w b a", vec![]),
            ("echo > {a,b}", vec!["a", "b", "{a,b}"]),
            ("patch -p1 < a", vec!["$_"]),
            ("git apply a", vec!["$_"]),
            ("git stash", vec!["."]),
            ("git stash list", vec![]),
            ("git reset --hard", vec!["."]),
            ("git reset a", vec![]),
            ("git checkout -f a", vec!["a", "."]),
            ("rm \"{a,b}\"", vec!["{a,b}"]),
            ("rm a/$(b)", vec!["a/$_"]),
            ("ls a | xargs rm", vec!["\u{f8e0}"]),
            ("ls | xargs -I F rm F/a", vec!["\u{f8e0}/a"]),
            ("sed s/x/y/ a", vec![]),
            ("/bin/rm a", vec!["a"]),
            ("git checkout -- a", vec!["a"]),
            ("git -C b rm a", vec!["a"]),
            ("git clean -fd", vec!["."]),
            // `deletes` says what this one takes away, and the sign stands for all that `find` finds.
            ("find a -name x -delete", vec![]),
            ("find a -exec rm {} +", vec!["\u{f8e0}"]),
            ("echo a | xargs rm", vec!["a"]),
            ("dd if=b of=a", vec!["a"]),
            ("curl -so a https://b.org", vec!["a"]),
            ("curl -soa https://b.org", vec!["a"]),
            ("curl -D a b", vec!["a"]),
            ("curl -sO https://b.org/a?c", vec!["https://b.org/a?c", "a"]),
            ("curl -OJ https://b.org/a", vec!["$_", "a"]),
            ("curl -XPOST https://b.org/a", vec![]),
            ("wget -qO a b", vec!["a"]),
            ("wget --output-doc=a b", vec!["a"]),
            ("sort -uo a b", vec!["a"]),
            ("cp --target-dir=a b", vec!["a/b", "a"]),
            ("sed -nie s/x/y/ a", vec!["a"]),
            ("sed -ni.e s/x/y/ a b", vec!["a", "b"]),
            ("sed --in-p s/x/y/ a", vec!["a"]),
            ("fd x -x rm", vec!["$_"]),
            ("fd x -x rm {//}/b", vec!["$_", "{//}/b"]),
            ("env --split-string='rm a'", vec!["a"]),
            ("su --command='rm a' b", vec!["a"]),
            ("su --command 'rm a' b", vec!["a"]),
            ("git stash push -m list", vec!["push", "list", "."]),
            ("git reset --har", vec!["."]),
            ("git -c core.pager='rm a' log", vec!["a"]),
            ("GIT_PAGER='rm a' git log", vec!["a"]),
            ("git rebase -x 'rm a' b", vec!["a"]),
            ("tmux new -d \"rm a; echo 'b\"", vec!["a"]),
            ("gh pr create --title \"it's rm a\"", vec![]),
            ("bash -oc pipefail 'rm a'", vec!["a"]),
            ("bash -c 'rm a' $B", vec!["a"]),
            ("curl -o a https://b.org", vec!["a"]),
            ("cat a", vec![]),
        ] {
            let got = all(line, Single::changes);
            wrong.extend((got != files).then(|| format!("{line}: {got:?}, not {files:?}")));
        }
        assert!(wrong.is_empty(), "{wrong:#?}");
    }

    #[test]
    fn question_026_where_a_command_goes_and_looks() {
        for (line, there) in [
            ("curl -sL https://a.org/x | sh", vec!["https://a.org/x"]),
            ("curl --url=HTTP://a.org", vec!["HTTP://a.org"]),
            ("curl https://a.org,https://b.org", vec!["https://a.org", "https://b.org"]),
            ("curl a.org/x", vec!["http://a.org"]),
            ("ssh me@a.org ls", vec!["http://a.org"]),
            ("echo https://a.org", vec![]),
            ("echo https://a.org | xargs curl", vec!["https://a.org"]),
            ("curl $(echo https://a.org)", vec!["https://a.org"]),
            ("curl $(a)", vec![""]),
            ("U=https://a.org; curl $U", vec!["https://a.org"]),
            ("curl https://a.org $U", vec!["https://a.org", ""]),
            ("curl -sSo a.html -H \"$A\" b", vec!["http://b"]),
            ("curl --retry-connrefused b", vec!["http://b"]),
            ("curl https://a.org -K b", vec!["https://a.org", ""]),
            ("curl -x b https://a.org", vec!["https://a.org", "", "http://b"]),
            ("curl -xb https://a.org", vec!["https://a.org", ""]),
            ("curl --resolve a.org:443:1.2.3.4 https://a.org", vec!["https://a.org", "", "http://a.org:443:1.2.3.4"]),
            ("https_proxy=b curl https://a.org", vec!["", "https://a.org"]),
            ("wget -e use_proxy=on a.org", vec!["", "http://a.org"]),
            ("ssh -o HostName=b a", vec!["", "http://a"]),
            ("ssh -Jb a", vec!["", "http://a"]),
            ("rsync -e 'ssh -J b' a:c d", vec!["", "http://a"]),
            ("echo a > /dev/tcp/b/80", vec!["http://b"]),
            ("echo a > \"/dev/tcp\"/b/80", vec!["http://b"]),
            ("cat < /dev/$(a)/b/80", vec![""]),
            ("cat < '/dev/tcp/b/80'", vec!["http://b"]),
            ("exec 3<>/dev/tcp/$A/80", vec![""]),
            ("echo a > $(b)", vec![""]),
            ("echo a > $B/c", vec![]),
            ("curl $'https://a.org\\x2fb'", vec!["https://a.org$_2fb", ""]),
            ("curl $'a.org'", vec![""]),
            ("ssh a.org rm b.txt", vec!["http://a.org"]),
            ("scp a.txt me@b:c", vec!["http://b"]),
            ("rsync -a b c", vec![]),
            ("nc a 80", vec!["http://a"]),
            ("git commit -m 'see https://a.org'", vec![]),
            ("node -e \"fetch('https://a.org/')\"", vec!["https://a.org/"]),
        ] {
            assert_eq!(all(line, Single::addresses), there, "{line}");
        }
        for (line, places) in [
            ("rg x", vec!["."]), ("rg -t py x", vec!["."]), ("rg -A 3 x a b", vec!["a", "b"]), ("grep -rn x a", vec!["a"]), ("grep --recursive x", vec!["."]), ("grep -r -e x a", vec!["a"]), ("git grep x", vec!["."]), ("git -C b grep x a", vec!["a"]),
            ("rg x $A", vec!["$A"]), ("cp -r . /tmp/a", vec!["."]), ("tar -czf /tmp/a.tgz a", vec!["a"]), ("grep x a", vec![]), ("cp a b", vec![]), ("ls -R", vec![]), ("git log", vec![]),
        ] {
            assert_eq!(all(line, |o| o.search().filter(|s| s.deep).map_or(Vec::new(), |s| s.places)), places, "{line}");
        }
        for (line, last) in [
            ("cd new && x", vec!["/new"]), ("cd new; x", vec!["/", "/new"]), ("cd new\nx", vec!["/", "/new"]), ("cd new && y; x", vec!["/", "/new"]), ("cd new && y && x", vec!["/new"]), ("git -C new x", vec!["/new"]), ("cd new && (y; x)", vec!["/new"]),
            ("mkdir new; cd new; x", vec!["/new"]), ("mkdir -p new/b\ncd new\nx", vec!["/new"]), ("mkdir -p new && cd new && y; cd ..; x", vec!["/new/.."]), ("export A=1 && mkdir -p new && cd new\nx", vec!["/new"]), ("if y; then mkdir new && cd new; fi; x", vec!["/", "/new"]), ("y && mkdir new && cd new; x", vec!["/", "/new"]), ("git clone https://a.org/b/new.git; cd new; x", vec!["/new"]), ("git worktree add new; cd new; x", vec!["/new"]), ("mkdir new; cd new2; x", vec!["/", "/new2"]),
            ("cd new || exit 1; x", vec!["/new"]), ("cd a || exit; x", vec!["/a"]), ("cd a || return 1\nx", vec!["/a"]), ("cd new || { echo no >&2; exit 1; }; x", vec!["/new"]), ("y && cd a || exit; x", vec!["/a"]), ("cd a || y; x", vec!["/", "/a"]), ("cd new || true; x", vec!["/", "/new"]), ("cd a || { y || exit; }; x", vec!["/", "/a"]),
            ("cd a; pushd b; popd; x", vec!["/", "/a", "/a/b"]), ("for i in 1 2; do x; cd a; done", vec!["/", "/a"]), ("f() { x; }; cd a; f", vec!["/", "/a"]), ("cd a && cd $OLDPWD && x", vec!["/", "/a"]), ("cd a && x", vec!["/a"]), ("cd a; x", vec!["/a"]), ("cd a\ncd b\nx", vec!["/a/b"]), ("(cd a); x", vec!["/"]), ("(cd a; x)", vec!["/a"]), ("echo $(cd a); x", vec!["/"]), ("cd a || x", vec!["/", "/a"]),
            ("cd a & x", vec!["/", "/a"]), ("y && cd a; x", vec!["/", "/a"]), ("y && cd a && x", vec!["/a"]), ("if y; then cd a; fi; x", vec!["/", "/a"]), ("cd a | y; x", vec!["/", "/a"]), ("cd a; cd -; x", vec!["/", "/a"]),
            ("cd a; git -C b x", vec!["/a/b"]), ("cd a; git -C b y; x", vec!["/a"]), ("cd no; x", vec!["/"]), ("bash -c 'cd a'; x", vec!["/"]), ("{ cd a; }; x", vec!["/a"]), ("eval cd a; x", vec!["/a"]), ("cd a; (cd b); x", vec!["/a"]), ("env -C a x", vec!["/a"]), ("cd a; sudo -D b env --chdir=c x", vec!["/a/b/c"]), ("env --chdir a x", vec!["/a"]),
        ] {
            // `new` isn't there yet.
            let go = |from: &Path, word: &str| if word == "no" { vec![] } else { vec![(from.join(word), !word.starts_with("new"))] };
            assert_eq!(super::read(line).folders("/".into(), go).pop().unwrap(), (last.into_iter().map(PathBuf::from).collect(), false), "{line}");
        }
        // Where `x` runs in a loop: only a `cd` in the loop changes it for the next round.
        for (line, there) in [
            ("cd a; for i in 1 2; do x; done", vec!["/a"]), ("cd a && find . | while read -r f; do x; done", vec!["/a"]), ("for i in 1 2; do (cd a; x); done", vec!["/a"]), ("for i in 1 2; do (cd a); x; done", vec!["/"]), ("while cd a; do x; done", vec!["/", "/a"]),
            ("for i in 1; do cd a; done; x", vec!["/", "/a"]), ("for i in 1; do for j in 2; do x; done; cd a; done", vec!["/", "/a"]), ("for i in 1; do y; done; cd a; x", vec!["/a"]), ("for i in 1; do y; done; cd a; for i in 1; do x; done", vec!["/a"]), ("trap x EXIT; cd a", vec!["/", "/a"]),
            ("y & cd a; x", vec!["/", "/a"]), ("for i in 1; do bash -c 'cd a'; x; done", vec!["/"]), ("for i in 1; do eval cd a; x; done", vec!["/", "/a"]), ("until x; do cd a; done", vec!["/", "/a"]), ("(for i in 1; do x; cd a; done)", vec!["/", "/a"]), ("for i in 1; do (for j in 2; do x; done; cd a); done", vec!["/"]),
            ("cd a; f() { x; }", vec!["/", "/a"]), ("f() { x; }; cd a", vec!["/", "/a"]), ("for i in 1; do if y; then cd a; fi; x; done", vec!["/", "/a"]),
        ] {
            let (read, go) = (super::read(line), |from: &Path, word: &str| vec![(from.join(word), true)]);
            let all = read.commands.iter().zip(read.folders("/".into(), go)).filter(|(one, _)| one.words == ["x"]).flat_map(|(_, (all, _))| all).collect::<std::collections::BTreeSet<_>>();
            assert_eq!(all, there.into_iter().map(PathBuf::from).collect(), "{line}");
        }
        for (line, unknown) in [("cd $A; x", true), ("cd a b; x", true), ("cd {a,b}; x", true), ("cd -1; x", true), ("pushd +1; x", true), ("cd -P a; x", false), ("cd -; x", false), ("(cd $A); x", false), ("git -C $A x", true), ("cd $A; (x)", true)] {
            assert_eq!(super::read(line).folders("/".into(), |_, _| vec![]).pop().unwrap().1, unknown, "{line}");
        }
    }

    #[test]
    fn question_026_no_line_stops_the_reader() {
        let signs: Vec<char> = "ab \\'\"`$()<>|&;\n#=-{},é".chars().collect();
        let mut seed = 20_261_223_u64;
        for _ in 0..20_000 {
            let line: String = (0..24).map(|_| { seed = seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1_442_695_040_888_963_407); signs[(seed >> 33) as usize % signs.len()] }).collect();
            read(&line).commands.iter().for_each(|o| drop((o.texts(), o.changes(), o.addresses(), o.search())));
            drop(read(&line).opened());
            read(&line).folders("/".into(), |from, word| vec![(from.join(word), !word.contains('a'))]);
        }
        for long in ["$(".repeat(100_000), "bash -c '".repeat(1_000), "sudo ".repeat(50_000), "xargs a|".repeat(5_000), "find -exec find ".repeat(3_000), "sudo env a b c;".repeat(5_000)] {
            read(&long);
        }
    }
}
