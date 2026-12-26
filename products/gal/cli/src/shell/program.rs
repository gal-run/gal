//! What a program that stands in a line opens in the folders that it goes through, as in `python3 -c "for f in Path('src').rglob('*.py'): print(f.read_text())"`.
//!
//! A call lists names. From there they go through the program: a loop gives one after the other to a variable, `all = …` keeps them, `load(f)` hands them to a function,
//! and `if f.endswith('.py'):` lets only some of them through. This follows them to all that opens a file. It knows the usual ways to write that in Python and in
//! JavaScript. What it can't follow counts as if the program opened all that it lists.

use super::search::{Links, Search, Wish};
use super::{DOLLAR, UNKNOWN};
use regex::{NoExpand, Regex};
use std::cell::{OnceCell, RefCell};
use std::collections::{BTreeMap, BTreeSet};
use std::ops::Range;
use std::rc::Rc;
use std::sync::LazyLock;

/// An expression that is made only once.
macro_rules! once {
    ($what:expr) => {{
        static ONE: LazyLock<Regex> = LazyLock::new(|| find($what));
        &*ONE
    }};
}
pub(super) use once;

/// A call that lists what is in a folder: of a path, of a module, or of its own. The first ones take a pattern.
const LISTS: &str = r#"(?:\bPath\(\s*(?:["'](?P<path>[^"'\n]*)["'])?\s*\)\s*\.\s*|\b(?P<of>[A-Za-z_]\w*(?:\.\w+)*)\s*\.\s*|\b)(?:(?P<glob>r?glob(?:Sync|by)?|iglob|Glob|fg|fastGlob)|(?P<name>walk(?:Sync|Dir)?|Walk(?:Dir)?|listdir|scandir|iterdir|readdir(?:Sync)?|ReadDir|read_dir|opendir(?:Sync)?|listFiles|each_child))(?:\.(?:sync|stream|iterate|async))?\s*\(|\bDir(?P<ruby>\[|\.(?:entries|children)\()"#;
/// A command that lists names, in quotes.
const ASKS: &str = r#"["'`](?:find|ls|git["', ]+ls-files)["'` ]"#;
/// The modules of such calls. Before another name, nobody knows in which folder a pattern begins.
const MODULES: &[&str] = &["glob", "fs", "fsp", "fs.promises", "promises", "Dir", "filepath", "doublestar"];
/// These open all that is in a folder too: calls, and commands in quotes.
const COPIES: &str = r"copytree|make_archive|\bcp_r\b|cpSync|\bfs\.cp\(";
const TAKES: &str = r#"\b(?:cp|scp|zip|grep|rsync)["', ]+-[a-zA-Z]*[aAdrRT]|["' ]tar["' ]|["'`]rg["' ]"#;
/// A call that starts another program, or tells one what to do.
const STARTS: &str = r"(?:\b(?:\w+_)?(?:[Rr]un|[Cc]all|[Ee]xec|[Ss]pawn|[Pp]open|[Ss]ystem|[Ss]hell|[Cc]md|[Cc]ommand|[Bb]ash|sh|fork|getoutput|getstatusoutput|check_output|communicate|sendline)(?:_?[A-Za-z]\w*)?|[a-z](?:Run|Exec|Spawn|Shell|Command)\w*|\bstdin\s*\.\s*\w+|\$)\s*[(`]?";
/// Without one of these, none of the calls above stands in a text.
const FOLDER: &[&str] = &["alk", "lob", "dir", "Dir", "listFiles", "each_child", "find", "ls", "copytree", "make_archive", "cp", "zip", "grep", "rsync", "tar", "rg"];
/// A call that opens a file, or starts another program that can.
const OPENS: &str = r"(?:\bf?|_)(?:[Oo]pen|[Rr]ead|[Ll]oad|[Cc]opy|[Ee]xec|[Ss]pawn|[Ss]lurp|[Uu]pload)\w*|[a-z](?:Open|Read|Load|Copy|Exec|Spawn|Upload)\w*|\b(?:[Pp]open|system|subprocess|check_output|ZipFile|archiver|foreach|file_get\w*|getlines|fileinput|lines|sendFile|import|sh|filecmp|Bun\.file)\s*[.(]|\brequire\(\s*[^\x22'`\s]";
/// How a program compares a name with texts.
static WAYS: LazyLock<[(How, Regex); 4]> = LazyLock::new(|| {
    let find = |what: String| find(&what);
    [
        (How::Ends, find(format!(r"\bends?_?[Ww]ith\??\s*\(\s*(?:tuple\()?[(\[{{]?\s*{TEXTS}[)\]}}]?|\bHasSuffix\([^(),]*,\s*{TEXTS}|\bfnmatch(?:case|\.filter|\.fnmatch)?\([^(),]*,\s*{TEXTS}"))),
        (How::Begins, find(format!(r"\bstarts?_?[Ww]ith\??\s*\(\s*(?:tuple\()?[(\[{{]?\s*{TEXTS}[)\]}}]?"))),
        (How::Is, find(format!(r"[!=]==?\s*{TEXTS}|\bin\s*[(\[{{]\s*{TEXTS}[)\]}}]|\[\s*{TEXTS}\]\s*\.(?:includes|has|some)\("))),
        (How::Holds, find(format!(r"{TEXTS}(?:not\s+)?\bin\s|\.(?:includes|has|indexOf)\(\s*\(?{TEXTS}\)"))),
    ]
});
/// `ENDS = {'.ts', '.js'}`
static SETS: LazyLock<Regex> = LazyLock::new(|| find(&format!(r"\b(\w+)\s*=\s*(?:new\s+Set\s*\(\s*|set\s*\(\s*|frozenset\s*\(\s*)?[\[({{]\s*{TEXTS}[\])}}]")));
/// With one of these it can put a file into an archive, and this does it.
const ARCHIVES: &[&str] = &["ZipFile", "tarfile", "archiver", "AdmZip", "JSZip"];
const PACKS: &str = r"\.\s*(?:write|add|file|directory|addLocal\w+)\s*\(";
/// `for f in all:` and `for (const f of all)`
static LOOP: LazyLock<Regex> = LazyLock::new(|| find(r"^\s*(?:async\s+)?(for)(?:each)?\b\s*(?:await\b\s*)?\(?\s*(?:(?:const|let|var)\s+)?([^;=]*?)\s+(?:in|of)\s"));
/// In these a statement stands behind a colon, on the same line.
static HEAD: LazyLock<Regex> = LazyLock::new(|| find(r"^\s*(?:async\s+)?(?:if|elif|else|for|while|with|try|except|finally|def|class)\b"));
/// What gives a list one more name: `all.append(f)`
static KEEPS: LazyLock<Regex> = LazyLock::new(|| find(r"\.\s*(?:append|push|add|extend|update|insert|unshift|concat|put|set)\s*\("));
static GIVES: LazyLock<Regex> = LazyLock::new(|| find(r"\b(?:return|yield)\b"));
static AS: LazyLock<Regex> = LazyLock::new(|| find(r"\bas\s+(\w+)|\b(\w+)\s*:="));
/// `f => …`, `function (f) {…}` and `lambda f: …`
static GETS: LazyLock<Regex> = LazyLock::new(|| find(r"\(([^()]*)\)\s*=>|([A-Za-z_$][\w$]*)\s*=>|\bfunction\*?\s*\w*\s*\(([^()]*)\)|\blambda\b\s*([^:]*):"));
static MAKES: LazyLock<Regex> = LazyLock::new(|| {
    find(r"(?:\b(?:def|function\*?)\s+(\w+)\s*\(((?:[^()]|\([^()]*\))*)\)|\b(\w+)\s*=\s*(?:async\b\s*)?(?:function\*?\s*\w*\s*\(([^()]*)\)|\(([^()]*)\)\s*=>|([\w$]+)\s*=>|lambda\b\s*([^:]*):)|(?m:^|[;{}])\s*(?:async\s+)?(\w+)\s*\(([\w\s,{}]*)\)\s*\{)")
});
static NAME: LazyLock<Regex> = LazyLock::new(|| find(r"[A-Za-z_][\w]*"));
/// The last part of a name, without the folder
static LAST: LazyLock<Regex> = LazyLock::new(|| find(r"\bbasename\s*\(|\.name\b"));
/// With one of these a folder can stand before a name.
static JOINS: LazyLock<Regex> = LazyLock::new(|| find(r"\bjoin\b|\bPath\b|\bresolve\b|[+/%]|\.format\b"));
/// These take a part of a name away.
static CUTS: LazyLock<Regex> = LazyLock::new(|| find(r#"\bstem\b|\bsplitext\b|\bparse\s*\(|\bremove(?:suffix|prefix)\b|\breplace\w*\s*\(|\bslice\s*\(|\bsubstr\w*\s*\(|\bpartition\s*\(|:\s*-|\bsplit\s*\(\s*["'][^"'\\]"#));
/// With these the names of a comparison are the end of a name, as `.py` is.
static END: LazyLock<Regex> = LazyLock::new(|| find(r"\bext(?:name|ension)?\b|\bsuffix\b|\bsplitext\b.*\[\s*-?1\s*\]|\w+_ext\b|\w+Ext\b"));
/// These are about the folder of a name, or about its beginning.
static ABOUT: LazyLock<Regex> = LazyLock::new(|| find(r"\b(?:parents?|parts|dirname|root|stem|relative|relative_to|relpath)\b|\[\s*0\s*\]"));
/// What comes after one of these isn't done.
static LEAVES: LazyLock<Regex> = LazyLock::new(|| find(r"^(?:continue|break|return|raise|throw|sys\.exit|process\.exit|exit|quit)\b"));
/// So many steps are followed.
const STEPS: usize = 400;
/// One text or more, with commas between them.
const TEXTS: &str = r#"((?:[rbu]?["'`][^"'`\n]*["'`]\s*,?\s*)+)"#;
/// What a program does with folders.
#[derive(Debug)]
pub enum Goes {
    /// Its words don't say that it lists one.
    Not,
    /// It goes through these, and opens what each search takes.
    Through(Vec<(Through, Search)>),
}

/// A folder that a program goes through.
#[derive(Debug, Clone, PartialEq)]
pub enum Through {
    Named(String),
    /// It speaks of the folder in which it runs.
    Here,
    /// It speaks of what it was given: the folders in the command, and without one the folder in which it runs, as with `argv[1] if argv[1:] else '.'`.
    Given,
    /// It can be any that the program names.
    Unknown,
}

/// What this program does with folders, and its text without what is no name of a file in it. `says` is true if something in the line can take what it writes for a command
/// or for the name of a file.
pub fn goes(text: &str, says: bool) -> (Goes, String) {
    let has = |words: &[&str]| words.iter().any(|w| text.contains(w));
    // One word is no program.
    if !text.contains(|c: char| c.is_whitespace() || c == '(') {
        return (Goes::Not, text.into());
    }
    let program = Program::new(text);
    (if has(FOLDER) { program.goes() } else { Goes::Not }, program.names(says))
}

/// The names in a program with a part that nobody knows before it runs, and `$_` for that part: `f"{d}/.env"`, `d + "/.env"` and `"%s/.env" % d`.
pub fn partly(text: &str) -> BTreeSet<String> {
    let mut out: BTreeSet<String> = once!(r#"\+\s*[rbuf]?["'`]([^"'`]+)["'`]"#).captures_iter(text).map(|one| format!("{UNKNOWN}{}", &one[1])).collect();
    // `join("secrets", name)`, `join(folder, ".env")`, `Path("secrets") / name` and `folder / ".env"`
    let said = |one: &str| once!(r#"^\s*[rbu]?["'`]([^"'`]*)["'`]\s*$"#).captures(one).map(|said| said[1].trim_matches('/').to_string());
    for call in once!(r"\b(?:join|resolve|Path|joinpath)\(((?:[^()]|\([^()]*\))*)\)").captures_iter(text) {
        let parts: Vec<String> = call[1].split(',').filter(|one| !one.trim().is_empty()).map(|one| said(one).unwrap_or(UNKNOWN.into())).collect();
        out.extend((parts.len() > 1).then(|| parts.join("/")));
    }
    out.extend(once!(r#"["'`]([^"'`]+)["'`]\s*\)\s*(?:/|\.\s*joinpath\()\s*[A-Za-z_]"#).captures_iter(text).map(|one| format!("{}/{UNKNOWN}", one[1].trim_end_matches('/'))));
    out.extend(once!(r#"(?:[\w\]]|\w\([^"'`()]*\))\s*/\s*["'`]([^"'`]+)["'`]"#).captures_iter(text).map(|one| format!("{UNKNOWN}/{}", &one[1])));
    for one in text.split(QUOTES).filter(|one| one.contains(['{', '}', '%', '$'])) {
        let one = once!(r"[$#]?\{[^{}]*\}|%(?:\(\w+\))?[sd]|\$\w+").replace_all(one, NoExpand(UNKNOWN));
        // In `f"{d['a']}/.env"` a quote stands in between.
        let one = one.rsplit_once('}').map_or(one.to_string(), |(_, rest)| format!("{UNKNOWN}{rest}"));
        out.insert(one.split_once('{').map_or(one.clone(), |(known, _)| format!("{known}{UNKNOWN}")));
    }
    out.retain(|one| one.len() < 256 && one.contains(UNKNOWN) && one.contains(char::is_alphanumeric) && !one.contains(|c: char| c.is_whitespace() || c == BLANK || "()<>;,=".contains(c)));
    out
}

const QUOTES: [char; 3] = ['\'', '"', '`'];
/// Their calls take apart what they get. Other things take apart themselves.
const PARTERS: [&str; 13] = ["re", "regex", "shlex", "json", "JSON", "ast", "yaml", "toml", "csv", "io", "path", "os.path", "url"];
/// Stands for a blank in the name of a file. `see a.txt` in a program can be one name, and it isn't two.
pub const BLANK: char = '\u{e0a0}';

#[derive(Clone, Copy, PartialEq)]
enum Language {
    Python,
    Script,
    Other,
}

/// How a program compares a name with a text: with its end, its beginning, as a whole, or with any part of it.
#[derive(Clone, Copy, PartialEq)]
enum How {
    Ends,
    Begins,
    Is,
    Holds,
}

/// Where a program compares something with texts, and which ones. Can anything else in it use them as well?
#[derive(Clone)]
struct Compared {
    at: Range<usize>,
    texts: Range<usize>,
    how: How,
    only: bool,
}

enum Says {
    Texts(How, Vec<String>),
    /// An expression, if it is about the end of a name. With `re.match` it is about the beginning too.
    Fits(Option<Regex>, bool),
}

/// A comparison with all that belongs to it. `not` says whether it is true for the others, as `f != '.env'` is.
struct Test {
    at: Range<usize>,
    not: bool,
    says: Says,
}

/// A condition, and where it is true for sure, or untrue. `gives` is the list that lets only such names out, as in `[f for f in all if f.endswith('.ts')]`.
struct Condition {
    at: Range<usize>,
    holds: bool,
    over: Vec<Range<usize>>,
    gives: Option<Range<usize>>,
}

/// A function that the program makes: its name, where it is made, what it gets and what it does.
struct Function {
    name: String,
    at: Range<usize>,
    gets: String,
    body: Range<usize>,
}

/// A variable that gets names in a statement: where, from what, and where it can be used then.
struct Target {
    name: String,
    at: usize,
    from: Range<usize>,
    scope: Range<usize>,
    /// Do others get something from there too?
    several: bool,
}

/// What a variable holds of a name: all of it, perhaps with its folder, or perhaps only a part.
#[derive(Clone, Copy, Debug, Default, PartialEq, PartialOrd, Eq, Ord)]
enum Kept {
    #[default]
    Name,
    Path,
    Part,
}

/// The variables that hold names.
type Names = BTreeMap<String, Kept>;

/// What stands in quotes, or a note.
struct Said {
    inside: Range<usize>,
    note: bool,
}

/// A bracket: where it begins and ends, and which one is around it, by its number.
struct Bracket {
    open: usize,
    close: Option<usize>,
    around: Option<usize>,
}

struct Program {
    text: String,
    /// The same, with blanks for what stands in quotes and in notes.
    code: String,
    brackets: Vec<Bracket>,
    said: Vec<Said>,
    language: Language,
    /// Are `A` and `a` the same to it?
    folds: bool,
    /// Also those in a function that another statement hands on. The innermost one begins last.
    statements: Vec<Range<usize>>,
    makes: Vec<Function>,
    /// Where it opens something.
    opens: Vec<Range<usize>>,
    /// Where a variable gets something else than before
    sets: Vec<(String, Range<usize>)>,
    conditions: Vec<Condition>,
    compared: Vec<Compared>,
    tests: Vec<Test>,
    /// Where the words of other programs stand, the loops, and what gets something in each statement, once somebody asked.
    commands: OnceCell<Vec<Range<usize>>>,
    loops: OnceCell<Vec<Range<usize>>>,
    targets: RefCell<BTreeMap<(usize, usize), Rc<[Target]>>>,
    /// The expressions for its conditions
    made: RefCell<BTreeMap<String, Regex>>,
}

pub(super) fn find(what: &str) -> Regex {
    Regex::new(what).expect("a pattern of ours")
}

fn keep(names: &mut Names, name: &str, kept: Kept) {
    let one = names.entry(name.into()).or_default();
    *one = kept.max(*one);
}

fn is_part(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// The words of a text that can be names of variables.
fn words(text: &str) -> impl Iterator<Item = &str> {
    NAME.find_iter(text).map(|word| word.as_str()).filter(|word| !["self", "this", "const", "let", "var", "export", "async", "await", "global", "nonlocal", "_"].contains(word))
}

/// Where this name stands as a word of its own.
fn places<'a>(code: &'a str, name: &'a str) -> impl Iterator<Item = usize> + 'a {
    code.match_indices(name).map(|(n, _)| n).filter(move |n| !code[..*n].ends_with(is_part) && !code[n + name.len()..].starts_with(is_part))
}

/// Which language it is, by what stands in no quotes.
fn language(code: &str) -> Language {
    if once!(r"<\?php|\bforeach\b|\$\w+\s*=[^=]|:=\s*range\b|\bfunc\s|\bputs\b|\bmy\s+[$@%]|\bdo\s*\||\bgetline\b|\bBEGIN\b|\$\d|(?:;|\n)\s*(?:do\s+[^\s{]|then\b)").is_match(code) {
        Language::Other
    } else if once!(r"(?m)^\s*(?:async\s+)?(?:for|if|elif|else|def|with|while|try|class|except|finally)\b[^\n{}]*:\s*$|(?:^|;)\s*import\s+[\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*\s*(?:$|;)|^\s*from\s+[\w.]+\s+import\s").is_match(code) {
        Language::Python
    } else if once!(r"=>|\b(?:const|let|var|function|require)\b|[!=]==|&&|\|\|").is_match(code) {
        Language::Script
    } else if once!(r"\b(?:console|process|JSON)\.\w+|\bfs\.\w+Sync\b").is_match(code) {
        Language::Script
    } else if once!(r"(?m)^\s*(?:import|from|def|for|if|with|while|print|try)\b|\bfor\s+[\w\s,()]+?\s+in\s|\b(?:subprocess|os|sys|shutil|pathlib)\.\w+|\.(?:read|write)_(?:text|bytes)\(|\bopen\([^()]*\)\.(?:read|write)\w*\(").is_match(code) {
        Language::Python
    } else {
        Language::Other
    }
}

impl Program {
    fn new(text: &str) -> Self {
        let text = text.replace(DOLLAR, "$");
        // `#x = '.env'` is a note in Python and none in JavaScript, and `// 2` the other way round. So with the notes of its own language it has to look the same.
        let first = code(&text, &["#", "//"]).map_or(Language::Other, |(code, _)| language(&code));
        let own: &[&str] = match first {
            Language::Python => &["#"],
            Language::Script => &["//"],
            Language::Other => &["#", "//"],
        };
        let (code, said, language) = match code(&text, own) {
            Some((code, said)) if first != Language::Other && language(&code) == first => (Some(code), said, first),
            Some((code, said)) => (Some(code), said, Language::Other),
            None => (None, Vec::new(), Language::Other),
        };
        let code = code.unwrap_or_else(|| text.clone());
        let (statements, brackets) = (statements(&code), brackets(&code));
        let packs = ARCHIVES.iter().any(|word| code.contains(word)).then(|| once!(PACKS).find_iter(&code)).into_iter().flatten();
        let mut opens: Vec<_> = once!(OPENS).find_iter(&code).chain(packs).map(|found| found.range()).collect();
        opens.sort_by_key(|open| open.start);
        let mut program = Program { folds: once!(r"\b(?:lower|upper|casefold|toLowerCase|toUpperCase)\s*\(").is_match(&code), opens, text, code, brackets, said, language, statements, makes: Vec::new(), sets: Vec::new(), conditions: Vec::new(), compared: Vec::new(), tests: Vec::new(), commands: OnceCell::new(), loops: OnceCell::new(), targets: RefCell::default(), made: RefCell::default() };
        program.compared = program.compared();
        program.tests = program.tests();
        if language != Language::Other {
            program.makes = program.functions();
            // What `load(f)` opens stands in it.
            let (code, makes) = (&program.code, &program.makes);
            program.opens.retain(|open| !makes.iter().any(|made| made.name == code[open.clone()].trim_end_matches(['(', '.', ' '])));
            program.conditions = program.conditions();
            let all = program.statements.iter().flat_map(|one| program.gets(one).into_iter().filter(|(.., whole)| *whole).flat_map(|(names, ..)| words(&program.code[names]).map(|name| (name.to_string(), one.clone())).collect::<Vec<_>>()));
            program.sets = all.collect();
        }
        program
    }

    fn goes(&self) -> Goes {
        let here = once!(r#"getcwd|cwd\(|curdir|\bpwd\b|__dirname|__file__|import\.meta|argv|environ|process\.env|\$PWD|show-toplevel|(?:resolve|abspath|realpath)\(\s*(?:''|"")?\s*\)|(?:["'`]|^|\s)\./?(?:["'`\s]|$)"#);
        let is_given = |at: usize| once!(r"\bargv\b|\badd_argument\b").is_match(&self.text[self.line(at)]);
        let speaks: Vec<bool> = here.find_iter(&self.text).filter(|found| !self.is_between(&found.range())).map(|found| is_given(found.start())).collect();
        let here = if speaks.contains(&false) { Some(Through::Here) } else { speaks.first().map(|_| Through::Given) };
        let (mut lists, mut out) = (false, Vec::new());
        let mut put = |place: Option<String>, here: Option<Through>, how: Search| {
            out.extend(here.filter(|_| place.is_none()).map(|here| (here, how.clone())));
            out.push((place.map_or(Through::Unknown, Through::Named), how));
        };
        let copies = match self.language {
            Language::Other => once!(COPIES).is_match(&self.text) || once!(TAKES).is_match(&self.text),
            _ => once!(COPIES).is_match(&self.code) || once!(TAKES).find_iter(&self.text).any(|found| self.is_a_command(found.start())),
        };
        if copies {
            lists = true;
            // These need no name for the folder that they run in.
            let own = once!(r#"make_archive|["'`\s]rg["'`\s]|\bgrep\b"#).is_match(&self.text);
            put(None, if own { Some(Through::Here) } else { here.clone() }, Search::all(Vec::new()));
        }
        // After `os.chdir(d)` a folder can be in any that the program names.
        let moves = self.code.contains("chdir");
        for found in once!(LISTS).captures_iter(&self.code) {
            let whole = found.get(0).expect("it fits");
            let (at, part) = (whole.range(), |name: &str| found.name(name).map(|part| &self.text[part.range()]));
            let (name, own) = (part("glob").or(part("name")).unwrap_or_default(), whole.as_str().starts_with("Path("));
            let begins = part("of").is_none() && !own && !self.code[..at.start].trim_end().ends_with('.');
            // `def walk(d):` makes one of its own, and lists the folder with another call.
            if begins && self.makes.iter().any(|made| made.name == name) || self.makes.iter().any(|made| made.at.contains(&at.start) && !made.body.contains(&at.start)) {
                continue;
            }
            lists = true;
            let given = self.given(at.end);
            let is_module = begins || part("of").is_some_and(|of| MODULES.contains(&of));
            let is_glob = part("glob").is_some();
            // Only up to the first sign, as in `src/*/a.ts`, or to what the program fills in, as in `f'src/{a}'` and `'src/' + a`
            let fixed = |text: &str, plain: bool| {
                let parts: Vec<&str> = text.split('/').collect();
                let known = parts.iter().take_while(|part| !part.contains(['*', '?', '[', '{', '$', '%'])).count();
                parts[..if plain { known } else { known.min(parts.len() - 1) }].join("/")
            };
            let filled = given.is_some_and(|(_, plain)| !plain);
            let (place, pattern) = if is_glob || part("ruby") == Some("[") {
                let base = if own { part("path").or(Some("")) } else { is_module.then_some("") };
                let (pattern, plain) = given.unwrap_or(("", own));
                let (folder, last) = pattern.rsplit_once('/').unwrap_or(("", pattern));
                let fixed = fixed(folder, true);
                let whole = |base: &str| [base, &fixed].into_iter().filter(|part| !part.is_empty()).collect::<Vec<_>>().join("/");
                // `f'{a}.ts'` can be all that ends like this.
                let last = if filled { last.rsplit_once('}').map_or(last.into(), |(_, end)| format!("*{end}")) } else { last.to_string() };
                (base.filter(|base| plain || pattern.starts_with('*') || !fixed.is_empty() || !base.is_empty()).map(whole), Some(last).filter(|last| plain || !last.contains(['{', '$', '%'])))
            } else {
                let empty = own || ["listdir", "scandir"].contains(&name) && self.code[at.end..].trim_start().starts_with(')');
                (given.map(|(text, plain)| if plain { text.to_string() } else { fixed(text, false) }).filter(|place| !filled || !place.is_empty()).or(part("path").filter(|_| !filled).map(String::from)).or(empty.then(String::new)), None)
            };
            let call = &self.text[at.start..self.bracket(at.end - 1).unwrap_or(at.end)];
            let deep = filled || name.to_lowercase().contains("walk") || name.starts_with('r') && name.contains("glob") || ["recursive", "**"].iter().any(|word| call.contains(word)) || self.language == Language::Other;
            let path = deep && !name.to_lowercase().contains("walk") || part("glob").is_some() || name == "iterdir" || name == "scandir";
            if let Some(wish) = self.opened(&at, pattern.as_deref().and_then(named), path) {
                let mut how = Search::wished(wish);
                // `*` leaves out what begins with a dot, but not in the paths of Python.
                how.dots = !(is_module && is_glob && given.is_some_and(|(_, plain)| plain)) || ["include_hidden", "dot"].iter().any(|word| call.contains(word)) || pattern.is_some_and(|last| last.starts_with('.'));
                how.flat = !deep && place.is_some();
                // `os.walk('.')` gives `./a`, and most others `a`.
                how.is_bare(self.language != Language::Python || is_glob || own || name == "iterdir");
                if is_module && is_glob && call.contains("**") || once!(r"(?i)follow_?(?:sym(?:bolic)?_?)?links|recurse_symlinks").is_match(call) {
                    how.links = Links::Followed;
                }
                put(place.filter(|_| !moves).map(|p| if p.is_empty() { ".".into() } else { p }), if moves { Some(Through::Here) } else { here.clone() }, how);
            }
        }
        for found in once!(ASKS).find_iter(&self.text).filter(|found| self.is_a_command(found.start())) {
            lists = true;
            // `subprocess.run(['find', 'a']).stdout.read()` starts nothing that opens a file.
            let start = found.start() - once!(r"[\w.]+\s*\(\s*\[?\s*$").find(&self.code[..found.start()]).map_or(0, |call| call.len());
            let end = self.code[start..found.start()].find('(').and_then(|n| self.bracket(start + n)).unwrap_or(found.end());
            let end = end + once!(r"^(?:\s*\.\s*(?:read|stdout|decode|strip|splitlines|split|toString|trim)\b(?:\([^()]*\))?)*").find(&self.code[end..]).map_or(0, |chain| chain.len());
            let asked = &self.text[found.start()..end];
            let ends: Vec<String> = once!(r#"\*(\.[\w.]+)["'` ]"#).captures_iter(asked).map(|end| regex::escape(&end[1])).collect();
            let fits = (!ends.is_empty() && !asked.contains('!') && !asked.contains("-not")).then(|| find(&format!(r"(?:{})\z", ends.join("|"))));
            if let Some(wish) = self.opened(&(start..end), fits, true) {
                let git = found.as_str().contains("git") && !once!(r#"["' ]-\w*o|--others"#).is_match(asked);
                let mut how = Search::wished(wish);
                how.new = !git;
                how.is_bare(git);
                put(None, Some(Through::Here), how);
            }
        }
        if lists { Goes::Through(out) } else { Goes::Not }
    }

    /// Are the quotes around this place the words of another program? They are if they stand in what a call gets that starts one, or in what comes into that, as in
    /// `cmd = ['find', '.']` and then `run(cmd)`. A program that only writes such a text into a file starts nothing.
    fn is_a_command(&self, at: usize) -> bool {
        self.language == Language::Other || self.commands.get_or_init(|| self.commands()).iter().any(|given| given.contains(&at))
    }

    fn commands(&self) -> Vec<Range<usize>> {
        // What stands in the brackets behind a call, or around one that is only named, as in `pool.map(getoutput, all)`
        let gets = |at: Range<usize>| match self.code[..at.end].chars().last() {
            Some('`') => Some(at.end - 1..self.code[at.end..].find('`').map_or(self.code.len(), |n| at.end + n + 1)),
            Some('(') => Some(at.end - 1..self.bracket(at.end - 1).unwrap_or(self.code.len())),
            _ => self.around(at.start).pop().map(|open| open..self.bracket(open).unwrap_or(self.code.len())),
        };
        let starts = |at: &Range<usize>| once!(STARTS).is_match(&self.code[at.clone()]);
        let all = self.all_targets();
        // `sh = lambda c: check_output(c, shell=True)` starts one too.
        let own = self.makes.iter().filter(|made| starts(&made.body)).map(|made| made.name.as_str()).chain(all.iter().flat_map(|some| some.iter()).filter(|target| starts(&target.from)).map(|target| target.name.as_str()));
        // `from subprocess import run as ask` and `const { execSync: ask } = require('child_process')`
        let brought = self.statements.iter().filter(|one| starts(one) && once!(r"\bimport\b|\brequire\b").is_match(&self.code[(*one).clone()])).flat_map(|one| words(&self.code[one.clone()]));
        let called = self.calls(own.chain(brought).collect());
        self.comes_from(once!(STARTS).find_iter(&self.code).map(|found| found.range()).chain(called).filter_map(gets).collect())
    }

    /// Where functions with these names are called, up to the bracket.
    fn calls<'s>(&'s self, names: BTreeSet<&'s str>) -> impl Iterator<Item = Range<usize>> + 's {
        names.into_iter().flat_map(|name| places(&self.code, name).map(move |n| n..n + name.len())).filter(|at| self.code[at.end..].starts_with('(')).map(|at| at.start..at.end + 1)
    }

    fn all_targets(&self) -> Vec<Rc<[Target]>> {
        self.statements.iter().map(|one| self.targets(one)).collect()
    }

    /// These places, and those from which something comes into them by way of a variable.
    fn comes_from(&self, mut todo: Vec<Range<usize>>) -> Vec<Range<usize>> {
        let (mut out, mut names, all) = (Vec::new(), BTreeSet::new(), self.all_targets());
        while let Some(given) = todo.pop() {
            for name in words(&self.code[given.clone()]) {
                if names.insert(name) {
                    todo.extend(all.iter().flat_map(|some| some.iter()).filter(|target| target.name == name).map(|target| target.from.clone()));
                }
            }
            out.push(given);
        }
        out
    }

    /// The first text that a call gets, and whether nothing is filled into it.
    fn given(&self, at: usize) -> Option<(&str, bool)> {
        let found = once!(r#"^\s*\[?\s*([rRbBuUfF]{0,2})["'`]([^"'`\n]*)["'`]"#).captures(&self.text[at..])?;
        let (kind, text) = (found.get(1)?.as_str(), found.get(2)?.as_str());
        // `'src/' + a` and `'src/%s' % a`
        let goes_on = self.text[at + found.get(0)?.end()..].trim_start().starts_with(['+', '%', '.']);
        Some((text, !goes_on && !text.contains("${") && !(kind.contains(['f', 'F']) && text.contains('{'))))
    }

    /// Which of the names that this call lists the program opens. None if it opens none. `path` says whether a folder can stand before them.
    fn opened(&self, list: &Range<usize>, name: Option<Regex>, path: bool) -> Option<Wish> {
        let path = if path { Kept::Path } else { Kept::Name };
        let of = |wish: Wish| Some(name.clone().map_or(wish.clone(), |name| Wish::all(vec![Wish::Fits(name), wish])));
        if self.language == Language::Other {
            return self.opens.iter().any(|open| !list.contains(&open.start) && !open.contains(&list.start)).then(|| of(Wish::Any)).flatten();
        }
        let Some((names, ways)) = self.flow(list, path, &[], &Names::new()) else { return of(Wish::Any) };
        if ways.is_empty() {
            return None;
        }
        // Only what says something about the names
        let about: Vec<(&Condition, Wish)> = self.conditions.iter().filter(|c| !c.over.iter().any(|over| over.contains(&list.start))).map(|c| (c, self.can(c.at.clone(), c.holds, &names))).filter(|(_, wish)| !matches!(wish, Wish::Any)).collect();
        if about.is_empty() {
            return of(Wish::Any);
        }
        let Some((_, ways)) = self.flow(list, path, &about.iter().map(|(c, _)| *c).collect::<Vec<_>>(), &names) else { return of(Wish::Any) };
        of(Wish::one(ways.into_iter().map(|way| Wish::all(way.into_iter().map(|n| about[n].1.clone()).collect())).collect()))
    }

    /// Follows the names that a call lists. It says which variables get them, and on which ways they come to something that opens them: for each one, which of these
    /// conditions are true there. None if that is too much.
    fn flow(&self, list: &Range<usize>, path: Kept, about: &[&Condition], known: &Names) -> Option<(Names, Vec<BTreeSet<usize>>)> {
        let (mut names, mut ways) = (Names::new(), Vec::new());
        let mut seen: Vec<(Range<usize>, BTreeSet<usize>, Kept)> = Vec::new();
        let mut todo = vec![(self.statement(list.start), BTreeSet::new(), path)];
        while let Some((one, way, path)) = todo.pop() {
            if seen.iter().any(|(at, other, folder)| *at == one && *folder == path && other.is_subset(&way)) {
                continue;
            }
            if seen.len() > STEPS {
                return None;
            }
            seen.push((one.clone(), way.clone(), path));
            let on = |place: usize| -> BTreeSet<usize> { way.iter().copied().chain((0..about.len()).filter(|n| about[*n].over.iter().any(|over| over.contains(&place)))).collect() };
            let is_own = |open: &Range<usize>| list.contains(&open.start) || open.contains(&list.start);
            ways.extend(self.opens.iter().filter(|open| self.statement(open.start) == one && !is_own(open) && !self.is_said_there(open)).map(|open| on(open.start)));
            self.inner(&one, list, &mut names, path);
            for target in self.targets(&one).iter() {
                let mut next = on(target.at);
                // `[f for f in all if f.endswith('.ts')]` lets out only such names, unless others come from beside it.
                let mine = self.variables_of(&one);
                let given = |gives: &Range<usize>| {
                    let beside = |at: usize| target.from.contains(&at) && !gives.contains(&at);
                    target.from.contains(&gives.start) && !beside(list.start) && !known.keys().filter(|name| !mine.contains(*name) && !self.only_gets(name, list)).any(|name| places(&self.code[target.from.clone()], name).any(|n| beside(target.from.start + n)))
                };
                next.extend((0..about.len()).filter(|n| about[*n].gives.as_ref().is_some_and(&given)));
                let path = self.kept(&one, target, path);
                keep(&mut names, &target.name, path);
                todo.extend(self.uses(target).into_iter().map(|at| (self.statement(at), next.clone(), path)));
            }
        }
        Some((names, ways))
    }

    /// Is this a function that has names only from those who call it?
    fn only_gets(&self, name: &str, list: &Range<usize>) -> bool {
        self.makes.iter().any(|made| made.name == name && !made.gets.trim().is_empty() && !made.body.contains(&list.start))
    }

    /// Does a call that opens something get only what stands there in quotes, as in `open('README.md')`? Then the names don't go into it.
    fn is_said_there(&self, open: &Range<usize>) -> bool {
        let rest = &self.code[open.end..];
        let Some(n) = once!(r"^(?:\s*\.\s*\w+)?\s*\(").find(rest).map(|call| open.end + call.end() - 1) else { return false };
        let Some(end) = self.bracket(n) else { return false };
        let inside = &self.code[n + 1..end - 1];
        if inside.trim().is_empty() {
            // `open('a').read()`
            let before = self.code[..open.start].trim_end().trim_end_matches('.').trim_end();
            return before.ends_with(')') && !self.code[self.chain(before.len())..before.len()].split_once('(').is_some_and(|(_, inside)| inside.contains(is_part));
        }
        !inside.contains(is_part) || once!(r#"^\s*[rb]?["'][^"']*["'](?:\s*,\s*(?:\w+\s*=\s*)?(?:["'][^"']*["']|\d+|None|True|False))*\s*$"#).is_match(inside)
    }

    /// Where an expression such as `all[a].get(b)` begins that ends here.
    fn chain(&self, end: usize) -> usize {
        let (mut start, mut deep) = (end, 0);
        for (n, c) in self.code[..end].char_indices().rev() {
            deep += i32::from(")]}".contains(c)) - i32::from("([{".contains(c));
            if deep < 0 || deep == 0 && !(is_part(c) || ".$([{".contains(c) || c.is_whitespace() && self.code[n..].trim_start().starts_with('.')) {
                break;
            }
            start = n;
        }
        start
    }

    /// Which variables get something in this statement.
    fn targets(&self, one: &Range<usize>) -> Rc<[Target]> {
        if let Some(known) = self.targets.borrow().get(&(one.start, one.end)) {
            return known.clone();
        }
        let (code, all) = (&self.code[one.clone()], 0..self.code.len());
        let mut out = Vec::new();
        let mut put = |part: Range<usize>, from: &Range<usize>, scope: &Range<usize>| {
            let several = self.is_shared(&part, from);
            out.extend(words(&self.code[part.clone()]).map(|name| Target { name: name.into(), at: part.start, from: from.clone(), scope: scope.clone(), several }));
        };
        if let Some(head) = LOOP.captures(code) {
            let (start, part) = (one.start + head.get(1).expect("for").start(), head.get(2).expect("a variable").range());
            let block = self.block(start);
            let part = one.start + part.start..one.start + part.end;
            let from = part.end..block.start.max(part.end);
            put(self.listed(part, &from), &from, &block);
        }
        for (part, from, _) in self.gets(one) {
            put(part, &from, &all);
        }
        for found in KEEPS.find_iter(code) {
            let (dot, open) = (one.start + found.start(), one.start + found.end() - 1);
            let start = self.chain(dot);
            let end = self.code[start..dot].find(['(', '[']).map_or(dot, |n| start + n);
            put(start..end, &(open..self.bracket(open).unwrap_or(one.end)), &all);
        }
        for found in AS.captures_iter(code) {
            let part = found.get(1).or(found.get(2)).expect("one of both").range();
            put(one.start + part.start..one.start + part.end, &(0..0), &all);
        }
        for found in GETS.captures_iter(code) {
            let part = found.iter().skip(1).flatten().next().expect("one of them").range();
            put(one.start + part.start..one.start + part.end, &(0..0), one);
        }
        for made in &self.makes {
            // `load(f)` gives them to it, and `all.map(load)` too.
            for n in places(code, &made.name).map(|n| one.start + n).filter(|n| !made.at.contains(n)) {
                let open = Some(n + made.name.len()).filter(|at| self.code[*at..].starts_with('(')).or(self.around(n).pop()).filter(|open| *open >= one.start);
                let from = open.and_then(|open| Some(open..self.bracket(open)?)).unwrap_or(0..0);
                out.extend(words(&made.gets).map(|name| Target { name: name.into(), at: n, from: from.clone(), scope: made.body.clone(), several: false }));
            }
            // `each(f)` calls what it was given, by whoever calls it.
            if made.body.contains(&one.start) && words(&made.gets).any(|name| places(code, name).any(|n| code[n + name.len()..].starts_with('('))) {
                out.push(Target { name: made.name.clone(), at: one.start, from: 0..0, scope: all.clone(), several: false });
            }
        }
        for found in GIVES.find_iter(code) {
            let at = one.start + found.start();
            if let Some(made) = self.makes.iter().filter(|made| made.body.contains(&at)).min_by_key(|made| made.body.len()) {
                out.push(Target { name: made.name.clone(), at, from: at..one.end, scope: all.clone(), several: false });
            }
        }
        let out: Rc<[Target]> = out.into();
        self.targets.borrow_mut().insert((one.start, one.end), out.clone());
        out
    }

    /// Adds the variables that get names only inside this statement. `names` holds those that are known by now.
    fn inner(&self, one: &Range<usize>, list: &Range<usize>, names: &mut Names, path: Kept) {
        let code = &self.code[one.clone()];
        // `[f for f in all]` uses its own variables only there.
        for found in once!(r"\bfor\s+(?:\(([\w\s,()]*)\)|([\w\s,()]+?))\s+in\b").captures_iter(code).filter(|found| self.is_inside(one.start + found.get(0).expect("it fits").start())) {
            let part = found.get(1).or(found.get(2)).expect("one of both").range();
            let part = one.start + part.start..one.start + part.end;
            let open = self.around(part.start).pop().unwrap_or(one.start);
            let end = self.bracket(open).map_or(one.end, |end| end - 1);
            let from = part.end..find(r"\bfor\b|\bif\b").find(&self.code[part.end..end]).map_or(end, |next| part.end + next.start());
            if from.contains(&list.start) || names.keys().any(|name| places(&self.code[from.clone()], name).next().is_some()) {
                let part = self.listed(part, &from);
                let path = self.becomes(&from, path, self.is_shared(&part, &from));
                words(&self.code[part]).for_each(|name| keep(names, name, path));
            }
        }
    }

    /// Do several variables get a part of a name here, as in `a, b = f.split()`? In `for a, b in all.items()` each gets something whole.
    fn is_shared(&self, part: &Range<usize>, from: &Range<usize>) -> bool {
        self.code[part.clone()].contains(',') && !from.is_empty() && !once!(r"\b(?:items|entries|zip|enumerate|f?walk\w*)\s*\(").is_match(&self.code[from.clone()])
    }

    /// The variables that get names from this. `os.walk` gives a folder, the folders in it, and the names, and `enumerate` a number and a name.
    fn listed(&self, part: Range<usize>, from: &Range<usize>) -> Range<usize> {
        let all: Vec<_> = NAME.find_iter(&self.code[part.clone()]).collect();
        let last = all.last().filter(|_| match all.len() {
            2 => once!(r"\benumerate\s*\(|\.entries\s*\(").is_match(&self.code[from.clone()]),
            3 => once!(r"\bf?walk(?:Sync|Dir)?\s*\(").is_match(&self.code[from.clone()]),
            _ => false,
        });
        last.map_or(part.clone(), |last| part.start + last.start()..part.start + last.end())
    }

    /// The variables that a statement gives something, where that comes from, and whether what was in them is gone. `a, b = c, d` and `const a = c, b = d` give each its own.
    fn gets(&self, one: &Range<usize>) -> Vec<(Range<usize>, Range<usize>, bool)> {
        let code = &self.code[one.clone()];
        // `if a: b = c`
        let start = match self.language == Language::Python && HEAD.is_match(code) {
            true => self.colon(one.start).filter(|colon| *colon < one.end).map(|colon| colon + 1),
            false => Some(one.start),
        };
        let Some(start) = start else { return Vec::new() };
        let all = if once!(r"^\s*(?:export\s+)?(?:const|let|var)\b").is_match(code) { self.parts(&(start..one.end), &[","]) } else { vec![start..one.end] };
        let mut out = Vec::new();
        for (left, right) in all.iter().filter_map(|all| self.sides(all)) {
            let part = left.start..self.code[left.clone()].find(':').map_or(left.end, |n| left.start + n);
            let whole = !self.code[left.clone()].ends_with(['+', '-', '|', '&', '*', '/', '?', '%']) && !self.code[part.clone()].contains(['[', '.']);
            let (names, values) = (self.parts(&part, &[","]), self.parts(&right, &[","]));
            if names.len() > 1 && names.len() == values.len() {
                out.extend(names.into_iter().zip(values).map(|(name, value)| (name, value, whole)));
            } else {
                out.push((part, right, whole));
            }
        }
        out
    }

    /// What stands before and behind the last `=` that gives something.
    fn sides(&self, one: &Range<usize>) -> Option<(Range<usize>, Range<usize>)> {
        let (code, mut deep, mut found) = (&self.code[one.clone()], 0, None);
        for (n, c) in code.char_indices() {
            deep += i32::from("([{".contains(c)) - i32::from(")]}".contains(c));
            if c == '=' && deep == 0 && !code[..n].ends_with(['=', '!', '<', '>']) && !code[n + 1..].starts_with(['=', '>', '~']) {
                found = Some(one.start + n);
            }
        }
        found.map(|n| (one.start..n, n + 1..one.end))
    }

    /// The variables that begin in this statement, as `f` does in `[f for f in all]` and in `f => …`.
    fn variables_of(&self, one: &Range<usize>) -> BTreeSet<String> {
        let code = &self.code[one.clone()];
        let inside = once!(r"\bfor\s+([\w\s,()]+?)\s+in\b").captures_iter(code).filter(|found| self.is_inside(one.start + found.get(0).expect("it fits").start())).flat_map(|found| words(found.get(1).map_or("", |part| part.as_str())).map(String::from).collect::<Vec<_>>()).collect::<Vec<_>>();
        inside.into_iter().chain(GETS.captures_iter(code).flat_map(|found| words(found.iter().skip(1).flatten().next().map_or("", |part| part.as_str())).map(String::from).collect::<Vec<_>>())).collect()
    }

    /// What the names are in a variable that gets them in this statement.
    fn kept(&self, one: &Range<usize>, target: &Target, before: Kept) -> Kept {
        self.becomes(&if target.from.is_empty() { one.start..target.at.max(one.start) } else { target.from.clone() }, before, target.several)
    }

    /// What becomes of names here. In `a, b = f.split()` each of `several` gets a part.
    fn becomes(&self, at: &Range<usize>, before: Kept, several: bool) -> Kept {
        let (code, text) = (&self.code[at.clone()], &self.text[at.clone()]);
        let joins = || JOINS.is_match(code) || once!(r#"\b[fF]["']|`"#).is_match(text);
        match before {
            _ if CUTS.is_match(text) || several => Kept::Part,
            Kept::Part => Kept::Part,
            _ if LAST.is_match(code) => Kept::Name,
            Kept::Name if !joins() => Kept::Name,
            _ => Kept::Path,
        }
    }

    /// Where a variable is used after it got the names.
    fn uses(&self, target: &Target) -> Vec<usize> {
        let set: Vec<&Range<usize>> = self.sets.iter().filter(|(name, at)| *name == target.name && at.start > target.at).map(|(_, at)| at).collect();
        let used = places(&self.code[target.scope.clone()], &target.name).map(|n| target.scope.start + n).filter(|at| *at != target.at);
        used.filter(|at| match *at > target.at {
            true => !set.iter().any(|set| set.end <= *at && self.rest(set.start).contains(at)),
            // Before it, only a loop comes back there, or a function that is called later.
            false => self.loops().iter().any(|block| block.contains(at) && block.contains(&target.at)) || self.makes.iter().any(|made| made.body.contains(at)),
        })
        .collect()
    }

    fn loops(&self) -> &[Range<usize>] {
        self.loops.get_or_init(|| once!(r"\b(?:for|while)\b").find_iter(&self.code).filter(|found| self.is_first(found.start())).map(|found| self.block(found.start())).collect())
    }

    fn functions(&self) -> Vec<Function> {
        let made = |found: regex::Captures| {
            let (all, name) = (found.get(0)?.range(), found.get(1).or(found.get(3)).or(found.get(8))?);
            if ["if", "for", "while", "switch", "catch", "function", "with"].contains(&name.as_str()) {
                return None;
            }
            let gets = [2, 4, 5, 6, 7, 9].into_iter().find_map(|n| found.get(n)).map_or("", |part| part.as_str());
            let body = match self.language {
                Language::Python if found.get(1).is_some() => self.block(all.start),
                _ => {
                    let from = if self.code[all.clone()].ends_with('{') { all.end - 1 } else { self.next(all.end) };
                    // `function a(b): string {`
                    let from = if self.code[from..].starts_with(':') { self.code[from..].find('{').map_or(from, |n| from + n) } else { from };
                    if self.code[from..].starts_with('{') { from..self.bracket(from)? } else { all.end..self.statement(all.start).end.max(all.end) }
                }
            };
            Some(Function { name: name.as_str().into(), at: all.start..body.start, gets: gets.into(), body })
        };
        MAKES.captures_iter(&self.code).filter_map(made).collect()
    }

    /// All conditions of the program, with what is done only if they are true, or untrue.
    fn conditions(&self) -> Vec<Condition> {
        let mut out = Vec::new();
        // Each `if`: where it begins, its condition, what it does, and the conditions before it that have to be untrue, as those before an `else`
        let mut heads: Vec<(usize, Option<Range<usize>>, Range<usize>, Vec<Range<usize>>)> = Vec::new();
        for head in once!(r"\b(?:if|elif|else)\b").find_iter(&self.code) {
            let (at, before) = (head.start(), self.code[..head.start()].trim_end());
            if self.is_filter(at) {
                out.extend(self.filtered(at));
                continue;
            }
            let goes_on = before.ends_with("else") && head.as_str() == "if";
            if !self.is_first(at) && !goes_on || head.as_str() == "else" && self.code[head.end()..].trim_start().starts_with("if") && self.language == Language::Script {
                continue;
            }
            let start = if goes_on { before.len() - 4 } else { at };
            let (body, end) = (self.block(at), self.next(head.end()));
            let condition = match self.language {
                _ if head.as_str() == "else" => None,
                Language::Python => self.colon(at).map(|colon| head.end()..colon),
                _ => self.code[end..].starts_with('(').then(|| self.bracket(end)).flatten().map(|close| end + 1..close - 1),
            };
            let indent = |at: usize| self.code[self.line(at)].len() - self.code[self.line(at)].trim_start().len();
            let is_next = |body: &Range<usize>, first: usize| body.end <= start && self.code[body.end..start].trim_matches([' ', '\n', ';']).is_empty() && (self.language != Language::Python || indent(first) == indent(start));
            let last = if goes_on || head.as_str() != "if" { heads.iter().rev().find(|(first, _, body, _)| is_next(body, *first)) } else { None };
            let untrue: Vec<Range<usize>> = last.map_or(Vec::new(), |(_, own, _, untrue)| untrue.iter().chain(own).cloned().collect());
            out.extend(untrue.iter().map(|c| Condition { at: c.clone(), holds: false, over: vec![body.clone()], gives: None }));
            let leaves = self.leaves(&body);
            if let Some(own) = &condition {
                out.push(Condition { at: own.clone(), holds: true, over: vec![body.clone()], gives: None });
                out.extend(leaves.then(|| Condition { at: own.clone(), holds: false, over: vec![body.end..self.rest(start).end.max(body.end)], gives: None }));
            } else if let ([one], true) = (&untrue[..], leaves) {
                out.push(Condition { at: one.clone(), holds: true, over: vec![body.end..self.rest(start).end.max(body.end)], gives: None });
            }
            heads.push((start, condition, body, untrue));
        }
        out.extend(once!(r"\bfilter\s*\(").find_iter(&self.code).filter_map(|found| self.filter(found.range())));
        // In `f.endswith('.ts') and 'x' in open(f).read()` the second part is only asked if the first one is true, and with `or` if it isn't.
        let first = |one: &Condition, words: &[&str], holds: bool| -> Vec<Condition> {
            let parts = self.parts(&one.at, words);
            parts.iter().zip(parts.iter().skip(1)).map(|(before, next)| Condition { at: one.at.start..before.end, holds, over: vec![next.clone()], gives: None }).collect()
        };
        let asked: Vec<Condition> = out.iter().filter(|one| one.holds).flat_map(|one| {
            let either = first(one, &["or", "||"], false);
            if either.is_empty() { first(one, &["and", "&&"], true) } else { either }
        }).collect();
        out.extend(asked);
        out
    }

    /// Does nothing that comes after this get done, as after `continue`?
    fn leaves(&self, body: &Range<usize>) -> bool {
        let code = self.code[body.clone()].trim_end().trim_end_matches(['}', ';', ' ', '\n']);
        let depth = |line: &str| line.len() - line.trim_start().len();
        let last = code.rsplit(['\n', ';', '{', '}']).next().unwrap_or_default();
        let lines: Vec<&str> = code.split('\n').filter(|line| !line.trim().is_empty()).collect();
        let is_deeper = self.language == Language::Python && lines.len() > 1 && lines.last().zip(lines.first()).is_some_and(|(last, first)| depth(last) > depth(first));
        LEAVES.is_match(last.trim_start()) && !is_deeper && (self.language == Language::Python || !code.trim_start_matches(['{', ' ', '\n']).contains(['{', '}']))
    }

    /// Is this the `if` of a list, as in `[f for f in all if f.endswith('.ts')]`?
    fn is_filter(&self, at: usize) -> bool {
        self.language == Language::Python && self.is_inside(at) && self.around(at).pop().is_some_and(|open| self.parts(&(open + 1..at), &["for"]).len() > 1)
    }

    fn filtered(&self, at: usize) -> Option<Condition> {
        let open = self.around(at).pop()?;
        let close = self.bracket(open)?;
        let next = |from: usize| [&["for"][..], &["if"]].iter().filter_map(|word| self.parts(&(from..close - 1), word).first().map(|part| part.end)).min().unwrap_or(close - 1);
        let (first, end) = (self.parts(&(open + 1..at), &["for"]).first()?.end, next(at + 2));
        Some(Condition { at: at + 2..end, holds: true, over: vec![open + 1..first, end..close, close..self.statement(open).end.max(close)], gives: Some(open..close) })
    }

    /// `all.filter(f => f.endsWith('.ts'))` and `filter(lambda f: f.endswith('.py'), all)`
    fn filter(&self, call: Range<usize>) -> Option<Condition> {
        let close = self.bracket(call.end - 1)?;
        let inside = &self.code[call.end..close - 1];
        let found = once!(r"^\s*(?:async\s+)?(?:\([^()]*\)\s*=>|[\w$]+\s*=>|function\s*\([^()]*\)|lambda\b[^:]*:)\s*(\{\s*return\b)?").captures(inside)?;
        let from = call.end + found.get(0)?.end();
        let end = match found.get(1) {
            Some(_) => from + self.code[from..close].find([';', '}'])?,
            None if inside.trim_start().starts_with("lambda") => self.parts(&(from..close - 1), &[","]).first()?.end,
            None if self.code[from..].starts_with('{') => return None,
            None => close - 1,
        };
        // All that stands before `.filter`
        Some(Condition { at: from..end, holds: true, over: vec![close..self.statement(call.start).end.max(close)], gives: Some(self.chain(call.start)..close) })
    }

    /// The names for which a condition can be true, or untrue.
    fn can(&self, at: Range<usize>, holds: bool, names: &Names) -> Wish {
        let code = &self.code[at.clone()];
        let at = at.start + code.len() - code.trim_start().len()..at.start + code.trim_end().len();
        let Some(code) = self.code.get(at.clone()).filter(|code| !code.is_empty()) else { return Wish::Any };
        if self.parts(&at, &["if", "?"]).len() > 1 {
            return Wish::Any;
        }
        for (words, one) in [(["or", "||"], true), (["and", "&&"], false)] {
            let parts = self.parts(&at, &words);
            if parts.len() > 1 {
                let all = parts.into_iter().map(|part| self.can(part, holds, names)).collect();
                return if one == holds { Wish::one(all) } else { Wish::all(all) };
            }
        }
        let rest = code.strip_prefix("not").filter(|rest| !rest.starts_with(is_part)).or(code.strip_prefix('!').filter(|rest| !rest.starts_with('=')));
        if let Some(rest) = rest {
            return self.can(at.end - rest.len()..at.end, !holds, names);
        }
        for name in ["", "bool", "Boolean"] {
            let open = at.start + name.len();
            if code.starts_with(name) && self.code[open..].starts_with('(') && self.bracket(open) == Some(at.end) {
                return self.can(open + 1..at.end - 1, holds, names);
            }
        }
        self.says(&at, holds, names)
    }

    /// The same for one comparison.
    fn says(&self, at: &Range<usize>, holds: bool, names: &Names) -> Wish {
        let mut tests = self.tests.iter().filter(|test| at.start <= test.at.start && test.at.end <= at.end);
        let (Some(test), None) = (tests.next(), tests.next()) else { return Wish::Any };
        let (code, before, behind) = (&self.code[at.clone()], &self.code[at.start..test.at.start], self.code[test.at.end..at.end].trim());
        let is_open = |text: &str| text.matches(['(', '[', '{']).count() != text.matches([')', ']', '}']).count();
        // Something can stand behind it that turns it round, as in `f.indexOf('.env') < 0`.
        static TURNS: LazyLock<Regex> = LazyLock::new(|| find(r"^(?:(===?\s*-1|<\s*0|is\s+None|===?\s*(?:null|undefined|None|false|False)|is\s+False)|!==?\s*-1|>=\s*0|>\s*-1|is\s+not\s+None|!==?\s*(?:null|undefined|None)|===?\s*(?:true|True)|is\s+True)$"));
        let turned = match TURNS.captures(behind) {
            _ if behind.is_empty() => false,
            Some(found) => found.get(1).is_some(),
            None => return Wish::Any,
        };
        // Which variables with a name is it about, and do they hold all of it?
        let about: Vec<(usize, Kept)> = names.iter().flat_map(|(name, kept)| places(code, name).map(|n| (n + name.len(), *kept))).collect();
        let Some(kept) = about.iter().map(|(_, kept)| *kept).max() else { return Wish::Any };
        // `e.type` and `f[:3]` aren't the name.
        let whole = once!(r"^\s*(?:$|[^\s.\[]|(?:\.\s*(?:name|path|filename|parentPath|endswith|startswith|endsWith|startsWith|includes|indexOf|match|lower|casefold|toLowerCase|strip|rstrip|trim|as_posix|toString)\b)?(?:$|\[\s*-\d+\s*:\s*\]|[^.\[\w]|\.\s*(?:endswith|startswith|endsWith|startsWith|includes|indexOf|match|lower|casefold|toLowerCase)\b))");
        let end = END.is_match(code) || once!(r"\b(?:end|kind|type)\b").is_match(code) && matches!(&test.says, Says::Texts(_, texts) if texts.iter().all(|text| text.starts_with('.')));
        if is_open(before) || !end && (ABOUT.is_match(code) || !about.iter().all(|(n, _)| whole.is_match(&code[*n..]))) || !end && (kept == Kept::Part || CUTS.is_match(&self.text[at.clone()])) {
            return Wish::Any;
        }
        let bare = kept == Kept::Name || LAST.is_match(code);
        let fits = holds != (test.not != turned);
        let any = |all: Vec<String>| {
            let all = all.iter().map(|one| format!("(?:{one})")).collect::<Vec<_>>().join("|");
            let all = if fits && self.folds { format!("(?i){all}") } else { all };
            self.made.borrow_mut().entry(all).or_insert_with_key(|all| find(all)).clone()
        };
        match &test.says {
            Says::Fits(Some(one), _) if fits => Wish::Fits(any(vec![one.to_string()])),
            Says::Fits(Some(one), false) => Wish::Not(one.clone()),
            Says::Fits(..) => Wish::Any,
            Says::Texts(how, texts) => {
                let all: Vec<Option<String>> = texts.iter().map(|text| called(text, *how, fits, end, bare)).collect();
                match fits {
                    true => all.into_iter().collect::<Option<Vec<_>>>().filter(|all| !all.is_empty()).map_or(Wish::Any, |all| Wish::Fits(any(all))),
                    false => Some(all.into_iter().flatten().collect::<Vec<_>>()).filter(|all| !all.is_empty()).map_or(Wish::Any, |all| Wish::Not(any(all))),
                }
            }
        }
    }

    /// All comparisons of names.
    fn tests(&self) -> Vec<Test> {
        let texts = self.compared.iter().map(|one| {
            let itself = &self.code[one.at.clone()];
            let before = self.code[..one.at.start].trim_end();
            // `f not in ENDS` and `'.env' not in f`
            let (is_in, not) = (itself.starts_with("in") || itself.trim_end().ends_with("in"), before.ends_with("not") && itself.starts_with("in"));
            let start = if not { before.len() - 3 } else { one.at.start };
            let says = Says::Texts(one.how, literals(&self.text[one.texts.clone()]).map(String::from).collect());
            // What is asked stands behind `'.env' in`, or in the brackets of `ENDS.has(`.
            let end = match one.how {
                How::Holds if is_in => one.at.end + once!(r"^\s*[\w.\[\]]+(?:\([^()]*\))?").find(&self.code[one.at.end..]).map_or(0, |name| name.len()),
                _ => itself.find('(').and_then(|n| self.bracket(one.at.start + n)).filter(|_| !itself.starts_with("in")).unwrap_or(one.at.end).max(one.at.end),
            };
            Test { at: start..end, not: not || itself.contains("!=") || is_in && itself.contains("not "), says }
        });
        texts.chain(self.expressions()).collect()
    }

    /// Where the program compares something with texts.
    fn compared(&self) -> Vec<Compared> {
        let mut out = Vec::new();
        for (how, what) in WAYS.iter() {
            for found in what.captures_iter(&self.text) {
                let (all, texts) = (found.get(0).expect("it fits"), found.iter().skip(1).flatten().next().expect("one of them").range());
                let at = all.start()..all.start() + all.as_str().trim_end().len();
                if !self.is_said(at.start) && !self.is_a_loop(&at) {
                    out.push(Compared { at, texts, how: *how, only: true });
                }
            }
        }
        // `ENDS = {'.ts', '.js'}`, and later `if end in ENDS`
        for found in SETS.captures_iter(&self.text) {
            let (uses, name) = (self.uses_of(&found[1]), &found[1]);
            let only = uses.len() + 1 == places(&self.code, name).count();
            let texts = found.get(2).expect("it fits").range();
            // Something else can come into it.
            if !only && find(&format!(r"\b{name}\s*(?:\.\s*(?:append|push|add|extend|update|insert|unshift|remove|delete|discard|pop)\b|[-+|&]?=[^=])")).find_iter(&self.code).count() > 1 {
                continue;
            }
            out.extend(uses.into_iter().map(|at| Compared { how: if self.code[at.clone()].contains("ith") { How::Ends } else { How::Is }, at, texts: texts.clone(), only }));
        }
        out
    }

    /// `for f in ['.env', 'a']` names them, and compares nothing.
    fn is_a_loop(&self, found: &Range<usize>) -> bool {
        self.text[found.clone()].starts_with("in") && once!(r"\bfor\s+(?:\w+|\([\w\s,]*\))(?:\s*,\s*\w+)*\s*$").is_match(&self.code[self.line(found.start).start..found.start])
    }

    /// Where a list or an expression with this name is used to compare.
    fn uses_of(&self, name: &str) -> Vec<Range<usize>> {
        let uses = find(&format!(r"(?:\bends?_?[Ww]ith\s*\(\s*(?:tuple\(\s*)?|\bin\s+){name}\b|\b{name}\.(?:has|includes|search|match|fullmatch|test)\("));
        uses.find_iter(&self.code).map(|found| found.range()).filter(|found| !self.is_a_loop(found)).collect()
    }

    /// Where the program compares a name with an expression such as `/\.[jt]s$/`. Each part of it has to say how a name ends.
    fn expressions(&self) -> Vec<Test> {
        let mut out = Vec::new();
        for found in once!(r#"["'/]((?:[^\n\\"'/]|\\.)*\\\.(?:[^\n\\"'/]|\\.)*\$)["'/]([a-z]*)"#).captures_iter(&self.text) {
            let (at, text) = (found.get(0).expect("it fits").range(), &found[1]);
            let mut deep = 0;
            let parts: Vec<&str> = text.split(|c| {
                deep += i32::from(c == '(') - i32::from(c == ')');
                c == '|' && deep == 0
            }).collect();
            let ends = !text.contains('^') && parts.iter().all(|part| part.ends_with('$'));
            let small = if found[2].contains('i') || self.text[at.end..].trim_start().starts_with(", re.I") { "(?i)" } else { "" };
            let fits = if ends { Regex::new(&format!("{small}{}", text.replace('$', r"\z"))).ok() } else { None };
            let begins = |code: &str| self.language == Language::Python && (code.ends_with("match(") || code.contains(".match("));
            let before = &self.code[self.line(at.start).start..at.start];
            // `ENDS = re.compile(r'\.py$')`
            if let Some(name) = once!(r"\b(\w+)\s*=\s*(?:re\.compile\(\s*r?)?$").captures(before) {
                out.extend(self.uses_of(&name[1]).into_iter().map(|used| Test { not: false, says: Says::Fits(fits.clone(), begins(&self.code[used.clone()])), at: used.start..self.bracket(used.end - 1).unwrap_or(used.end) }));
                continue;
            }
            // `re.search(r'\.py$', f)`, `f.match(/\.ts$/)` and `/\.ts$/.test(f)`
            let call = once!(r"[\w.$\[\]]+\s*\(\s*[rb]?$").find(before).map(|call| self.line(at.start).start + call.start());
            let behind = once!(r"^\s*\.\s*(?:test|exec)\s*\(").find(&self.code[at.end..]).and_then(|call| self.bracket(at.end + call.end() - 1));
            let whole = match (call, behind) {
                (_, Some(end)) => at.start..end,
                (Some(start), None) => start..self.code[start..].find('(').and_then(|n| self.bracket(start + n)).unwrap_or(at.end),
                (None, None) => at.clone(),
            };
            out.push(Test { not: false, says: Says::Fits(fits, begins(before.trim_end_matches(['r', 'b']).trim_end())), at: whole });
        }
        out
    }

    /// The text without what is no name of a file in it: notes, names that it only compares, as in `f.endswith('.env')`, and longer texts that it prints, writes or puts
    /// in the place of others. Of a text that is a command, or that it takes apart, each word can be a name.
    fn names(&self, says: bool) -> String {
        let mut out = self.text.clone().into_bytes();
        for one in self.compared.iter().filter(|one| one.only) {
            out[one.texts.clone()].fill(b' ');
        }
        let used: OnceCell<Vec<Range<usize>>> = OnceCell::new();
        let mut blanks = Vec::new();
        for said in self.said.iter().filter(|_| self.language != Language::Other) {
            // What is filled into a text is no part of it.
            let own: Vec<usize> = said.inside.clone().filter(|n| self.code.as_bytes()[*n] == b' ').collect();
            let is = |signs: &[u8]| own.iter().any(|n| signs.contains(&out[*n]));
            if said.note {
                own.iter().for_each(|n| out[*n] = b' ');
            } else if is(b" \n\t'\"`();") && !used.get_or_init(|| self.used(says)).iter().any(|used| used.contains(&said.inside.start)) {
                match is(b"\n\t'\"`();<>|&=,:") {
                    true => own.iter().for_each(|n| out[*n] = b' '),
                    false => blanks.extend(own.iter().filter(|n| out[**n] == b' ')),
                }
            }
        }
        blanks.sort_unstable();
        let mut text = String::new();
        let mut from = 0;
        for at in blanks {
            text += &String::from_utf8_lossy(&out[from..at]);
            text.push(BLANK);
            from = at + 1;
        }
        text + &String::from_utf8_lossy(&out[from..])
    }

    /// Where a text can hold a command or a list of names. What a program writes can be a script, if it starts something.
    fn used(&self, says: bool) -> Vec<Range<usize>> {
        const APART: &str = r"\w*(?:split|load|parse|find|match|partition|StringIO|eval|exec|lines|fromstring|query|sql)\w*\s*\(";
        const WRITES: &str = r"\b(?:\w+\.)*(?:write|dump|put|save|append|print|log|echo)\w*\s*\(";
        let commands = self.commands.get_or_init(|| self.commands());
        let writes = once!(WRITES).find_iter(&self.code).filter(|_| says || !commands.is_empty()).map(|call| call.range());
        // `def all_of(text): return text.split()`
        let own = self.makes.iter().filter(|made| once!(APART).is_match(&self.code[made.body.clone()])).map(|made| made.name.as_str()).collect();
        // `'a b'.split(',')` is about the text before it, and `re.split(',', 'a b')` about what it gets.
        let begins = |at: usize| {
            let start = self.chain(at);
            let end = self.code[..start].trim_end_matches(QUOTES).len();
            self.said.iter().find(|said| !said.note && end < start && said.inside.end == end).map_or(start, |said| said.inside.start)
        };
        let is_of = |call: &Range<usize>| {
            let before = self.code[self.chain(call.start)..call.start].trim();
            before.ends_with('.') && !PARTERS.contains(&before.trim_end_matches('.')) && once!(r"^\w*(?:split|partition|find|match|lines)").is_match(&self.code[call.clone()])
        };
        let whole = |call: Range<usize>| call.start..self.bracket(call.end - 1).unwrap_or(self.code.len());
        let apart = once!(APART).find_iter(&self.code).map(|call| call.range()).chain(self.calls(own));
        let apart = apart.map(|call| if is_of(&call) { begins(call.start)..call.start } else { begins(call.start)..whole(call).end });
        self.comes_from(apart.chain(writes.map(whole)).collect()).into_iter().chain(commands.iter().cloned()).collect()
    }

    /// Does a `.` stand between names here, as in `a.split('.')`, and not for a folder?
    fn is_between(&self, at: &Range<usize>) -> bool {
        let (before, after) = (&self.text[self.line(at.start).start..at.start], &self.text[at.end..]);
        // A function that the program makes itself can have such a name too.
        let own = once!(r"(\w+)\([^()]*$").captures(before).is_some_and(|call| self.makes.iter().any(|made| made.name == call[1]));
        !own && once!(r"(?:split|partition|replace(?:All)?|[fF]ind|[iI]ndex(?:Of)?|count|starts[wW]ith|ends[wW]ith|strip|includes)\([^()]*$").is_match(before) || before.ends_with("join(") && after.starts_with(')') || after.starts_with(".join(")
    }

    /// Is this place in quotes?
    fn is_said(&self, at: usize) -> bool {
        self.code[at..].starts_with(' ') && !self.text[at..].starts_with(' ')
    }

    fn line(&self, at: usize) -> Range<usize> {
        self.code[..at].rfind('\n').map_or(0, |n| n + 1)..self.code[at..].find('\n').map_or(self.code.len(), |n| at + n)
    }

    /// The innermost statement around this place.
    fn statement(&self, at: usize) -> Range<usize> {
        let from = self.statements.partition_point(|one| one.start <= at);
        self.statements[..from].iter().rev().find(|one| one.contains(&at)).cloned().unwrap_or(at..at)
    }

    /// Does a statement begin here, and not the `if` of `a if b else c`?
    fn is_first(&self, at: usize) -> bool {
        let before = &self.code[self.line(at).start..at];
        before.trim().is_empty() || self.language == Language::Script && !self.is_inside(at) && (before.trim_end().ends_with([';', '{', '}', ')']) || before.trim_end().ends_with("else"))
    }

    /// Does this stand in brackets that hold a value, as in `[f for f in all]`?
    fn is_inside(&self, at: usize) -> bool {
        self.around(at).pop().is_some_and(|open| !is_block(&self.code[..open], &self.code[open..]))
    }

    /// The brackets that begin before this place and end behind it.
    fn around(&self, at: usize) -> Vec<usize> {
        let mut next = self.brackets.partition_point(|one| one.open < at).checked_sub(1);
        let up = std::iter::from_fn(|| next.map(|n| &self.brackets[n]).inspect(|one| next = one.around));
        let mut open: Vec<usize> = up.filter(|one| one.close.is_none_or(|close| close >= at)).map(|one| one.open).collect();
        open.reverse();
        open
    }

    /// The next place that isn't blank.
    fn next(&self, at: usize) -> usize {
        self.code.len() - self.code[at..].trim_start().len()
    }

    /// Where the bracket ends that begins here.
    fn bracket(&self, at: usize) -> Option<usize> {
        let n = self.brackets.binary_search_by_key(&at, |one| one.open).ok()?;
        Some(self.brackets[n].close? + 1)
    }

    /// The parts of a text between such words, as far as no bracket is around them.
    fn parts(&self, at: &Range<usize>, between: &[&str]) -> Vec<Range<usize>> {
        let code = &self.code[at.clone()];
        let (mut deep, mut out, mut start, mut skip) = (0, Vec::new(), 0, 0);
        for (n, c) in code.char_indices() {
            deep += i32::from("([{".contains(c)) - i32::from(")]}".contains(c));
            let is_word = |word: &&&str| code[n..].starts_with(**word) && (!word.starts_with(is_part) || !code[..n].ends_with(is_part) && !code[n + word.len()..].starts_with(is_part));
            if let Some(word) = between.iter().find(is_word).filter(|_| deep == 0 && n >= skip) {
                out.push(at.start + start..at.start + n);
                (start, skip) = (n + word.len(), n + word.len());
            }
        }
        out.push(at.start + start..at.end);
        out
    }

    /// The colon behind which stands what this `if` or `for` is about.
    fn colon(&self, head: usize) -> Option<usize> {
        let mut deep = 0;
        for (n, c) in self.code[head..].char_indices() {
            deep += i32::from("([{".contains(c)) - i32::from(")]}".contains(c));
            match c {
                '\n' if deep == 0 => return None,
                ':' if deep == 0 => return Some(head + n),
                _ => {}
            }
        }
        None
    }

    /// Where the lines end that stand further in than this one, or with `same` at least as far.
    fn inside(&self, at: usize, from: usize, same: bool) -> usize {
        let far = |line: &str| line.len() - line.trim_start().len();
        let (own, mut end) = (far(&self.code[self.line(at)]), (self.line(from).end + 1).min(self.code.len()));
        for line in self.code[end..].split_inclusive('\n') {
            if !line.trim().is_empty() && (far(line.trim_end()) < own || !same && far(line.trim_end()) == own) {
                break;
            }
            end += line.len();
        }
        end
    }

    /// What an `if`, a loop or a function that begins here is about: behind a colon as in Python, on the same line or further in, or in brackets as in JavaScript.
    fn block(&self, head: usize) -> Range<usize> {
        if self.language == Language::Python {
            let Some(colon) = self.colon(head) else { return head..head };
            let end = self.line(colon).end;
            return colon + 1..if self.code[colon + 1..end].trim().is_empty() { self.inside(head, colon, false) } else { end };
        }
        let word = self.code[head..].find(|c: char| !is_part(c)).map_or(self.code.len(), |n| head + n);
        let open = self.code[word..].find('(').filter(|n| self.code[word..word + n].chars().all(|c| is_part(c) || " *$".contains(c))).map(|n| word + n);
        let after = match open {
            Some(open) => match self.bracket(open) {
                Some(end) => self.next(end),
                None => return head..head,
            },
            None => self.next(word),
        };
        if self.code[after..].starts_with('{') { after..self.bracket(after).unwrap_or(self.code.len()) } else { after..self.statement(after).end.max(after) }
    }

    /// What comes behind this place in the same block.
    fn rest(&self, at: usize) -> Range<usize> {
        let end = match self.language {
            Language::Python => self.inside(at, at, true),
            _ => self.around(at).into_iter().rev().find(|open| is_block(&self.code[..*open], &self.code[*open..])).and_then(|open| self.bracket(open)).unwrap_or(self.code.len()),
        };
        at..end
    }
}

/// All brackets of a text. Each one that closes belongs to the last one that is still open.
fn brackets(code: &str) -> Vec<Bracket> {
    let (mut all, mut open): (Vec<Bracket>, Vec<usize>) = (Vec::new(), Vec::new());
    for (n, c) in code.bytes().enumerate() {
        if b"([{".contains(&c) {
            open.push(all.len());
            all.push(Bracket { open: n, close: None, around: open.iter().rev().nth(1).copied() });
        } else if b")]}".contains(&c) {
            open.pop().into_iter().for_each(|one| all[one].close = Some(n));
        }
    }
    all
}

/// Does this `{` begin some statements, and no value?
fn is_block(before: &str, from: &str) -> bool {
    let before = before.trim_end();
    from.starts_with('{') && (before.is_empty() || before.ends_with([')', ';', '{', '}']) || ["=>", "else", "try", "do", "finally"].iter().any(|word| before.ends_with(word)))
}

/// Where each statement begins and ends, by the place where it begins. What stands in a function that is handed on is a statement of its own in the one around it.
fn statements(code: &str) -> Vec<Range<usize>> {
    let (mut out, mut open, mut starts) = (Vec::new(), Vec::new(), vec![0]);
    for (n, c) in code.char_indices() {
        let free = open.last().is_none_or(|block| *block);
        match c {
            // `all` in one line and `.filter(…)` in the next are one.
            '\n' if free && (code[..n].trim_end().ends_with(['=', ',', '+', '\\', '&', '|', '.']) || code[n..].trim_start().starts_with(['.', '&', '|', '?'])) => {}
            '\n' | ';' if free => {
                let start = starts.last_mut().expect("there is always one");
                out.push(*start..n);
                *start = n + 1;
            }
            '{' if is_block(&code[..n], &code[n..]) => {
                if free {
                    out.push(*starts.last().expect("there is always one")..n);
                }
                open.push(true);
                starts.push(n + 1);
            }
            '(' | '[' | '{' => open.push(false),
            ')' | ']' | '}' if open.pop() == Some(true) => {
                out.push(starts.pop().unwrap_or(n)..n);
                if open.last().is_none_or(|block| *block) {
                    *starts.last_mut().expect("the first one stays") = n + 1;
                }
            }
            _ => {}
        }
    }
    out.push(starts[0].min(code.len())..code.len());
    out.retain(|one| !code[one.clone()].trim().is_empty());
    out.sort_by_key(|one| (one.start, std::cmp::Reverse(one.end)));
    out
}

/// The texts in quotes.
fn literals(text: &str) -> impl Iterator<Item = &str> {
    text.split(['"', '\'', '`']).skip(1).step_by(2)
}

/// The names that a program means if it compares them with this word. If it wants them, these can be more than it means. If it wants the others, only those that it means
/// for sure. None if nobody can say that. `end` says whether only the end of a name is compared, and `bare` that no folder stands before it.
fn called(word: &str, how: How, wants: bool, end: bool, bare: bool) -> Option<String> {
    let word = word.strip_prefix('*').unwrap_or(word);
    // Nobody knows whether something stands before `/a` or `./a`.
    let bare_word = word.trim_start_matches("./").trim_start_matches('/');
    let itself = regex::escape(if wants { bare_word } else { word });
    let begins = if wants && bare_word.len() < word.len() { r"(?:\A|/)" } else { "" };
    Some(match how {
        _ if itself.is_empty() || word.contains(['*', '?', '[']) => return None,
        // A name without its folder is never `./a`.
        _ if !wants && bare && word.contains('/') => return None,
        How::Ends | How::Is if wants => format!(r"{begins}{itself}\z"),
        How::Ends => format!(r"{itself}\z"),
        // `.env` has no end of its own to Python and to JavaScript.
        How::Is if end => Some(word.trim_start_matches('.')).filter(|end| !end.contains('.')).map(|end| format!(r"[^/]\.{}\z", regex::escape(end)))?,
        How::Is => bare.then(|| format!(r"(?:\A|/){itself}\z"))?,
        How::Holds if wants => format!("{begins}{itself}"),
        How::Holds => format!(r"{itself}[^/]*\z"),
        How::Begins if bare => format!(r"(?:\A|/){itself}[^/]*\z"),
        How::Begins if wants => itself,
        How::Begins => return None,
    })
}

/// The names that the last part of a pattern fits, as `*.ts` or `package.json`. None if it can be any.
fn named(pattern: &str) -> Option<Regex> {
    let (mut out, mut open) = (String::new(), false);
    for c in pattern.chars() {
        match c {
            '*' => out += "[^/]*",
            '?' => out += "[^/]",
            '{' if !open && pattern.contains('}') => {
                open = true;
                out += "(?:";
            }
            '}' if open => {
                open = false;
                out.push(')');
            }
            ',' if open => out.push('|'),
            '[' | ']' | '{' | '}' | '$' => return None,
            c => out += &regex::escape(c.encode_utf8(&mut [0; 4])),
        }
    }
    let any = pattern.chars().all(|c| "*.".contains(c));
    (!any && !open).then(|| Regex::new(&format!(r"(?:\A|/){out}\z")).ok())?
}

/// A program with blanks for what stands in quotes and in notes, and where these are. `notes` says with what a note begins. What is filled into a text stays:
/// `f"{open(p).read()}"`. None if a text doesn't end.
fn code(text: &str, notes: &[&str]) -> Option<(String, Vec<Said>)> {
    let (all, mut out, mut at, mut said) = (text.as_bytes(), text.as_bytes().to_vec(), 0, Vec::new());
    let line = |at: usize| all[at..].iter().position(|c| *c == b'\n').map_or(all.len(), |n| at + n);
    while at < all.len() {
        let is_first = || text[..at].rsplit('\n').next().is_none_or(|line| line.trim().is_empty());
        // Where the quotes or the note begin and end, and how many signs of it stand on each side
        let (size, end) = match all[at] {
            quote @ (b'\'' | b'"' | b'`') => {
                let size = if quote != b'`' && all[at..].starts_with(&[quote; 3]) { 3 } else { 1 };
                let (stop, mut end) = (if size == 3 || quote == b'`' { all.len() } else { line(at) }, at + size);
                while end < stop && !(0..size).all(|n| all.get(end + n) == Some(&quote)) {
                    end += if all[end] == b'\\' { 2 } else { 1 };
                }
                if end >= stop {
                    return None;
                }
                (size, end)
            }
            b'#' if (notes.contains(&"#") || all.starts_with(b"#!") && at == 0) && (at == 0 || all[at - 1].is_ascii_whitespace()) => (0, line(at)),
            b'/' if notes.contains(&"//") && all[at..].starts_with(b"//") && is_first() => (0, line(at)),
            // An expression as in JavaScript
            b'/' if text[..at].trim_end().ends_with(['(', ',', '=', '>', ':', '[', '!', '&', '|', '?', '{', ';']) || text[..at].trim_end().ends_with("return") => {
                let end = (at + 1..line(at)).find(|n| all[*n] == b'/' && all[*n - 1] != b'\\');
                end.map_or((0, at), |end| (1, end))
            }
            _ => (0, at),
        };
        if end > at && (size == 0 || all[at] != b'/') {
            said.push(Said { inside: (at + size).min(end)..end, note: size == 0 });
        }
        let (mut deep, filled) = (0, size > 0 && (all[at] == b'`' || at > 0 && matches!(all[at - 1], b'f' | b'F')));
        for n in (at + size).min(end)..end {
            // `{` begins what is filled in, and in JavaScript a `$` stands before it.
            let (opens, closes) = (filled && all[n] == b'{' && (all[at] != b'`' || all[n - 1] == b'$'), all[n] == b'}');
            if deep == 0 || deep == 1 && closes {
                out[n] = b' ';
            }
            deep += i32::from(opens || deep > 0 && all[n] == b'{') - i32::from(closes && deep > 0);
        }
        at = (end + size).max(at + 1);
    }
    Some((String::from_utf8(out).ok()?, said))
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Which of these files a program opens in its folder, by their numbers from 1. A `-` if it goes into none.
    fn opens(text: &str) -> String {
        let files = [".env", "a.ts", "a.tsx", "a.js", "a.py", "b.json", "c.d.ts", "README.md", "x.env"];
        match goes(text, false).0 {
            Goes::Not => "-".into(),
            Goes::Through(all) => (1..).zip(files).filter(|(_, file)| all.iter().any(|(_, how)| how.sees(&format!("src/{file}"), 'f', 1).takes)).map(|(n, _): (usize, _)| n.to_string()).collect(),
        }
    }

    #[test]
    fn a_program_opens_what_its_words_say() {
        const ALL: &str = "123456789";
        let mut wrong = Vec::new();
        for (text, opened) in [
            ("import os; print(os.listdir('src'))", ""),
            ("console.log(fs.readdirSync('src'))", ""),
            ("for p in Path('src').rglob('*'): print(p, p.stat().st_size)", ""),
            ("puts Dir['src/*']", ""),
            ("print(open('src/a.ts').read())", "-"),
            ("for f in os.listdir('src'): print(open('src/' + f).read())", ALL),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    s = open(os.path.join(d, f)).read()", ALL),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    if f.endswith('.ts'):\n      s = open(os.path.join(d, f)).read()", "27"),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    if not f.endswith('.ts'):\n      continue\n    s = open(os.path.join(d, f)).read()", "27"),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    if not f.endswith('.ts'): continue\n    s = open(os.path.join(d, f)).read()", "27"),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    if f.endswith('.env'): continue\n    s = open(os.path.join(d, f)).read()", "2345678"),
            ("for d, _, all in os.walk('src'):\n  for f in all:\n    if f.endswith('.env'):\n      continue\n    s = open(os.path.join(d, f)).read()", "2345678"),
            ("for d, dirs, all in os.walk('.'):\n  dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules')]\n  for f in all:\n    s = open(os.path.join(d, f)).read()", ALL),
            ("for d, dirs, all in os.walk('.'):\n  if '.git' in d: continue\n  for f in all:\n    if f.endswith(('.ts', '.tsx')): s = open(os.path.join(d, f)).read()", "237"),
            ("for p in Path('src').rglob('*.py'): print(p.read_text())", "5"),
            ("for f in glob.glob('src/**/*.d.ts', recursive=True): s = open(f).read()", "7"),
            ("for f in glob.glob('src/**/package.json', recursive=True): s = open(f).read()", ""),
            ("for f in glob.glob('src/*.ts*'): s = open(f).read()", "237"),
            ("for f in glob.glob(f'src/{name}.ts'): s = open(f).read()", "27"),
            ("for p in Path('src').iterdir():\n  if p.suffix in {'.js', '.json'}: print(p.read_text())", "46"),
            ("ENDS = {'.js', '.json'}\nfor p in Path('src').iterdir():\n  if p.suffix in ENDS: print(p.read_text())", "46"),
            ("ENDS = ('.js', '.json')\nfor f in os.listdir('src'):\n  if not f.endswith(ENDS):\n    continue\n  print(open(f).read())", "46"),
            ("ENDS = re.compile(r'\\.(py|md)$')\nfor f in os.listdir('src'):\n  if ENDS.search(f): print(open(f).read())", "58"),
            ("fs.readdirSync('src').filter(f => f.endsWith('.js')).forEach(f => fs.readFileSync('src/' + f))", "4"),
            ("fs.readdirSync('src').filter(f => !f.endsWith('.js')).forEach(f => fs.readFileSync('src/' + f))", "12356789"),
            ("fs.readdirSync('src').filter(f => /\\.[jt]sx?$/.test(f)).forEach(f => fs.readFileSync('src/' + f))", "2347"),
            ("for (const f of globSync('src/**/*.{js,ts}')) fs.readFileSync(f)", "247"),
            ("shutil.copytree('src', 'b')", ALL),
            ("subprocess.run('grep -r a src', shell=True)", ALL),
            ("Dir.glob('src/*.md').each { |f| puts File.read(f) }", "8"),
            ("x = {f: open(f).read() for f in os.listdir('src')}", ALL),
            ("x = {f: open(f).read() for f in os.listdir('src') if f.endswith('.md')}", "8"),
            // What is opened outside of the comparison is opened of all names.
            ("for f in os.listdir('src'):\n  s = open(f).read()\n  if f.endswith('.ts'):\n    n += 1", ALL),
            ("for f in os.listdir('src'):\n  if f.endswith('.ts'):\n    n += 1\n  s = open(f).read()", ALL),
            ("for f in os.listdir('src'):\n  if f.endswith('.ts'):\n    n += 1\n  else:\n    s = open(f).read()", "1345689"),
            ("for (const f of fs.readdirSync('src')) { if (f.endsWith('.ts')) { n++ } fs.readFileSync(f) }", ALL),
            ("for (const f of fs.readdirSync('src')) { if (f.endsWith('.ts')) { fs.readFileSync(f) } }", "27"),
            ("for (const f of fs.readdirSync('src')) {\n  if (!f.endsWith('.ts')) continue;\n  fs.readFileSync(f)\n}", "27"),
            ("names = os.listdir('src')\nn = len([f for f in names if f.endswith('.ts')])\nfor f in names: print(open(f).read())", ALL),
            ("names = [f for f in os.listdir('src') if f.endswith('.ts')]\nfor f in names: print(open(f).read())", "27"),
            ("names = os.listdir(a)\nn = len([f for f in sorted(os.listdir(os.path.join(a, b))) if f.endswith('.ts')])\nfor f in names: print(open(f).read())", ALL),
            ("names = os.listdir('src')\nif any(f.endswith('.ts') for f in names):\n  for f in names: print(open(f).read())", ALL),
            // Two loops
            ("for f in glob.glob('*.ts'): print(open(f).read())\nfor f in os.listdir('.'): print(open(f).read())", ALL),
            ("for f in os.listdir('.'): print(f)\nfor f in glob.glob('*.ts'): print(open(f).read())", "27"),
            ("names = os.listdir('.')\nall = glob.glob('*.ts')\nfor f in names: print(open(f).read())", ALL),
            ("for f in os.listdir('.'):\n  print(f)\nprint(open('README.md').read())", ""),
            ("for f in names:\n  if not f.endswith('.ts'): continue\n  n += 1\nfor f in os.listdir('.'):\n  print(open(f).read())", ALL),
            // Functions of its own
            ("def load(p):\n  return open(p).read()\nfor f in os.listdir('src'):\n  if f.endswith('.py'):\n    load(f)", "5"),
            ("def load(p):\n  return open(p).read()\nfor f in os.listdir('src'):\n  load(f)", ALL),
            ("const load = p => fs.readFileSync(p); for (const f of fs.readdirSync('src')) load(f)", ALL),
            ("function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else if (p.endsWith('.ts')) console.log(fs.readFileSync(p, 'utf8')) } } walk('src')", "27"),
            ("function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else console.log(fs.readFileSync(p, 'utf8')) } } walk('src')", ALL),
            ("const all = []; function walk(d) { for (const f of fs.readdirSync(d)) all.push(path.join(d, f)) } walk('src'); for (const f of all) fs.readFileSync(f)", ALL),
            ("function walk(d, each) { for (const f of fs.readdirSync(d)) each(path.join(d, f)) } walk('src', f => fs.readFileSync(f))", ALL),
            // `not` and what it is about
            ("for f in os.listdir('src'):\n  if not (f.endswith('.ts') or f.endswith('.js')): continue\n  open(f)", "247"),
            ("for f in os.listdir('src'):\n  if not seen and f.endswith('.ts'): open(f)", "27"),
            ("for f in os.listdir('src'):\n  if f != 'README.md': open(f)", "12345679"),
            ("for f in os.listdir('src'):\n  if f == 'README.md': open(f)", "8"),
            ("for f in os.listdir('src'):\n  if f == 'README': open(f)", ""),
            ("for f in os.listdir('src'):\n  if os.path.splitext(f)[0] == 'README': open(f)", ALL),
            ("for f in os.listdir('src'):\n  name = f.split('.')[0]\n  if name == 'README': open(f)", ALL),
            ("for f in os.listdir('src'):\n  name, ext = os.path.splitext(f)\n  if ext == '.md': open(f)", "8"),
            ("for p in Path('src').iterdir():\n  if p.stem == 'README': p.read_text()", ALL),
            // `.env` has no end of its own to Python.
            ("for f in os.listdir('src'):\n  if f != '.env': open(f)", "23456789"),
            ("for p in Path('src').iterdir():\n  if p.suffix != '.env': p.read_text()", "12345678"),
            ("for p in Path('src').iterdir():\n  if p.suffix == '.env': p.read_text()", "19"),
            ("for f in os.listdir('src'):\n  if '.env' in f: open(f)", "19"),
            // What only counts or compares lets every name through.
            ("for f in os.listdir('src'):\n  s = open(f).read()\n  if f.endswith('.env'): pass\nnames = [f for f in os.listdir('src') if f.endswith('.ts')]", ALL),
            ("for f in os.listdir('src'):\n  if n < 5 or f.endswith('.ts'): open(f)", ALL),
            ("for f in os.listdir('src'):\n  if n < 5 and f.endswith('.ts'): open(f)", "27"),
            ("for f in os.listdir('src'):\n  if not (n < 5 and f.endswith('.ts')): open(f)", ALL),
            ("for f in os.listdir('src'):\n  if not (n < 5 or f.endswith('.ts')): open(f)", "1345689"),
            ("for f in os.listdir('src'):\n  if n < 5 or f.endswith('.ts'): continue\n  open(f)", "1345689"),
            ("for f in os.listdir('src'):\n  if n < 5 and f.endswith('.ts'): continue\n  open(f)", ALL),
            ("for f in os.listdir('src'):\n  if f.endswith('.env'):\n    n += 1\n    continue\n  open(f)", "2345678"),
            ("for f in os.listdir('src'):\n  if f.endswith('.env'):\n    if n: continue\n  open(f)", ALL),
            ("for f in os.listdir('src'):\n  if n:\n    if f.endswith('.env'): continue\n  open(f)", ALL),
            // `else` is about the others.
            ("for f in os.listdir('src'):\n  if f.endswith('.env'): n += 1\n  else: open(f)", "2345678"),
            ("for f in os.listdir('src'):\n  if f.endswith('.ts'): n += 1\n  elif f.endswith('.tsx'): open(f)\n  elif f.endswith('.json'): print(open(f).read())", "36"),
            ("for (const f of fs.readdirSync('src')) { if (f.endsWith('.ts')) { fs.readFileSync(f) } else if (!f.endsWith('.env')) { fs.readFileSync(f) } }", "2345678"),
            ("for f in os.listdir('src'):\n  if f.endswith('.ts'): open(f)\n  if f.endswith('.py'): open(f)", "257"),
            // Names that are kept, and handed on
            ("all = []\nfor d, _, names in os.walk('src'):\n  for f in names:\n    if f.endswith('.ts'): all.append(os.path.join(d, f))\nfor p in all: print(open(p).read())", "27"),
            ("all = []\nfor d, _, names in os.walk('src'):\n  for f in names:\n    if f.endswith('.ts'): all.append(os.path.join(d, f))\n    all.append(f)\nfor p in all: print(open(p).read())", ALL),
            ("def files():\n  for d, _, names in os.walk('src'):\n    for f in names:\n      if f.endswith('.ts'): yield os.path.join(d, f)\nfor p in files(): print(open(p).read())", "27"),
            ("def show(all):\n  for f in all: print(open(f).read())\nshow([f for f in os.listdir('src') if f.endswith('.ts')])", "27"),
            ("def show(all):\n  for f in all: print(open(f).read())\nshow(os.listdir('src'))", ALL),
            ("def run():\n  for f in ALL: print(open(f).read())\nALL = os.listdir('src')\nrun()", ALL),
            ("names = os.listdir('src')\nnames = [f for f in names if f.endswith('.ts')]\nfor f in names: print(open(f).read())", "27"),
            ("names = os.listdir('src')\nsome = [f for f in names if f.endswith('.ts')]\nfor f in some + names: print(open(f).read())", ALL),
            ("names = os.listdir('src')\nsome = names + [f for f in names if f.endswith('.ts')]\nfor f in some: print(open(f).read())", ALL),
            ("names = os.listdir('src')\nprint(len(names))\nprint(json.load(open('package.json')))", ""),
            ("for f in os.listdir('src'): print(f, open('README.md').read())", ""),
            ("with ThreadPoolExecutor() as pool: all = list(pool.map(load, os.listdir('src')))\ndef load(p): return open(p).read()", ALL),
            ("def load(p): return open(p).read()\nx = list(map(load, [f for f in os.listdir('src') if f.endswith('.py')]))", "5"),
            ("for i in range(len(names)): print(open(names[i]).read())\nnames = os.listdir('src')", ""),
            ("names = os.listdir('src')\nfor i in range(len(names)): print(open(names[i]).read())", ALL),
            ("const names = fs.readdirSync('src'); for (let i = 0; i < names.length; i++) { fs.readFileSync(names[i]) }", ALL),
            ("fs.readdir('src', (err, names) => { for (const f of names) { if (!f.endsWith('.ts')) continue; console.log(fs.readFileSync(f)) } })", "27"),
            ("fs.readdir('src', (err, names) => {\n  names.forEach(f => {\n    console.log(fs.readFileSync(f))\n  })\n})", ALL),
            ("const all = fs.readdirSync('src')\n  .filter(f => {\n    return f.endsWith('.ts')\n  })\n  .map(f => fs.readFileSync(f))", "27"),
            ("const all = fs.readdirSync('src').map(f => fs.readFileSync(f)).filter(s => s.includes('.ts'))", ALL),
            ("const walk = d => fs.readdirSync(d, {withFileTypes: true}).flatMap(e => e.isDirectory() ? walk(p.join(d, e.name)) : [p.join(d, e.name)]);\nfor (const q of walk('src')) { const f = p.basename(q); if (/\\.(ts|py)$/.test(f)) fs.readFileSync(q) }", "257"),
            ("fs.readdirSync('src').filter(f => f !== '.env').map(f => p.join('src', f)).forEach(q => { fs.readFileSync(q) })", "23456789"),
            ("class A { load(p) { return fs.readFileSync(p) } all() { fs.readdirSync('src').forEach(f => this.load(f)) } }", ALL),
            ("with ZipFile('a.zip', 'w') as z:\n  for f in os.listdir('src'): z.write(f)", ALL),
            ("with open('a.txt', 'w') as z:\n  for f in os.listdir('src'): z.write(f)", ""),
            ("all = {}\nfor f in os.listdir('src'): all.setdefault(f[-3:], []).append(f)\nfor k, v in all.items():\n  for f in v: print(open(f).read())", ALL),
            ("all = {}\nfor f in os.listdir('src'):\n  if f.endswith('.ts'): all[f[0]].append(f)\nfor k, v in all.items():\n  for f in v: print(open(f).read())", "27"),
            ("for f in os.listdir('src'): print(Path(f).read_text())", ALL),
            ("for f in os.listdir('src'): print(f, Path('a.ts').read_text())", ""),
            ("import os\nvar = 1\nfor f in os.listdir('src'):\n  s = 1\n  print(open(f).read())", ALL),
            ("for l in subprocess.check_output(['git', 'ls-files', '-s']).splitlines():\n  mode, sha, n, f = l.split()\n  if mode == '100644': print(open(f).read())", ALL),
            ("for i, f in enumerate(os.listdir('src')):\n  if f.endswith('.md'): print(open(f).read())", "8"),
            ("for f in os.listdir('src'):\n  name, end = os.path.splitext(f)\n  if name == 'a': print(open(f).read())", ALL),
            ("for (const e of fs.readdirSync('src', {withFileTypes: true})) { if (e.type === 'file') fs.readFileSync(e.name) }", ALL),
            ("for p in Path('src').iterdir():\n  q, f = str(p), p.name\n  if f.endswith('.md'): print(open(q).read())", "8"),
            ("for (const g of fs.readdirSync('src')) { const q = p.join('src', g), f = p.basename(g); if (f.endsWith('.ts')) fs.readFileSync(q) }", "27"),
            ("for (const g of fs.readdirSync('src')) { const { name, ext } = p.parse(g); if (ext === '.ts' && name !== 'a') fs.readFileSync(g) }", "27"),
            // The second part is only asked if the first one lets it.
            ("for f in os.listdir('src'):\n  if f.endswith('.ts') and 'x' in open(f).read(): print(f)", "27"),
            ("for f in os.listdir('src'):\n  if 'x' in open(f).read() and f.endswith('.ts'): print(f)", ALL),
            ("for f in os.listdir('src'):\n  if f.endswith('.ts') or 'x' in open(f).read(): print(f)", "1345689"),
            ("print([f for f in os.listdir('src') if f.endswith('.ts') and 'x' in open(f).read()])", "27"),
            ("fs.readdirSync('src').filter(f => f.endsWith('.ts') && fs.readFileSync(f).includes('x'))", "27"),
            // How it is compared
            ("for f in os.listdir('src'):\n  if f.lower() == 'readme.md': print(open(f).read())", "8"),
            ("for f in os.listdir('src'):\n  if f.split('.')[-1] == 'env': print(open(f).read())", ALL),
            ("for f in os.listdir('src'):\n  if f[:1] == '.': print(open(f).read())", ALL),
            ("for f in os.listdir('src'):\n  if f[-3:] == '.ts': print(open(f).read())", "27"),
            ("for p in Path('src').iterdir():\n  if p.name[:2] == 'a.': print(p.read_text())", ALL),
            ("for p in Path('src').iterdir():\n  if p.name.lower().endswith('.md'): print(p.read_text())", "8"),
            ("for p in Path('src').iterdir():\n  if p.suffix == '.md' or p.suffix == '.py': print(p.read_text())", "58"),
            ("for p in Path('src').iterdir():\n  if p.stem == 'a' or p.suffix == '.md': print(p.read_text())", ALL),
            ("for f in os.listdir('src'):\n  ext = f.split('.')[-1]\n  if ext == 'env': print(open(f).read())", "19"),
            ("for f in os.listdir('src'):\n  ext = f.split('.')[-1]\n  if ext != 'env': print(open(f).read())", "12345678"),
            ("for f in glob.sync('src/*'): print(open(f).read())", "23456789"),
            ("for (const f of glob.sync('src/*', {dot: true})) fs.readFileSync(f)", ALL),
            ("for f in os.listdir('src'):\n  if not f.startswith('.'): open(f)", "23456789"),
            ("for f in os.listdir('src'):\n  if f.startswith('.'): open(f)", "1"),
            ("for f in glob.glob('src/*'):\n  if not f.startswith('.'): open(f)", "23456789"),
            ("for p in Path('src').iterdir():\n  if not str(p).startswith('.'): p.read_text()", ALL),
            ("for p in Path('src').iterdir():\n  if not p.name.startswith('.'): p.read_text()", "23456789"),
            ("for f in os.listdir('src'):\n  if '.env' not in f: open(f)", "2345678"),
            ("for f in os.listdir('src'):\n  if re.search(r'\\.(ts|py)$', f) is None: open(f)", "134689"),
            ("for f in os.listdir('src'):\n  if re.match(r'\\.env$', f): continue\n  open(f)", ALL),
            ("for (const f of fs.readdirSync('src')) if (f.indexOf('.env') === -1) fs.readFileSync(f)", "2345678"),
            ("for (const f of fs.readdirSync('src')) if (f.indexOf('.env') >= 0) fs.readFileSync(f)", "19"),
            ("for (const f of fs.readdirSync('src')) if (['.ts', '.md'].includes(p.extname(f))) fs.readFileSync(f)", "278"),
            ("for d, dirs, names in os.walk('src'):\n  if d.endswith('.env'): continue\n  for f in names: open(os.path.join(d, f))", ALL),
            ("for f in os.listdir('src'):\n  if os.path.splitext(f)[1] != '.env': open(f)", "12345678"),
            // Another command tells the names.
            ("for f in subprocess.check_output(['git', 'ls-files']).decode().split(): print(open(f).read())", ALL),
            // Only the end of a name is known, or the beginning of the folder.
            ("rows = lambda f: [x for x in next(ROOT.glob(f'data/{f}*.ts')).read_text().splitlines()]", "27"),
            ("rows = lambda f: [x for x in next(ROOT.glob(f'data/{f}-2026*.ts')).read_text().splitlines()]", ""),
            ("for p in glob.glob(f'{ROOT}/{name}*.js'): print(open(p).read())", "4"),
            ("for (const f of fs.globSync(`src/${a}.json`)) fs.readFileSync(f)", "6"),
            ("for p in Path('src').glob(f'*{end}'): print(p.read_text())", ALL),
            // A command can come to the call that starts it on many ways.
            ("cmd = ['find', 'src', '-type', 'f']\nout = subprocess.run(cmd, capture_output=True, text=True).stdout\nfor f in out.split(): open(f)", ALL),
            ("cmd = 'find src -type f'\ncmd += ' -size +1k'\nfor f in os.popen(cmd): open(f.strip())", ALL),
            ("def sh(c): return subprocess.check_output(c, shell=True, text=True)\nfor f in sh('find src -type f').split(): open(f)", ALL),
            ("sh = lambda c: os.popen(c).read()\nsh('grep -rn x src')", ALL),
            ("def look():\n  return ['grep', '-rn', 'x', 'src']\nsubprocess.run(look())", ALL),
            ("all = []\nall.append('grep -rn x src')\nfor one in all: subprocess.run(one, shell=True)", ALL),
            ("with Pool() as pool: pool.map(subprocess.getoutput, ['grep -rn x src'])", ALL),
            ("from subprocess import check_output as ask\nask(['grep', '-rn', 'x', 'src'])", ALL),
            ("ask = partial(subprocess.run, text=True)\nask(['grep', '-rn', 'x', 'src'])", ALL),
            ("one = subprocess.Popen(['sh'], stdin=-1)\none.communicate(b'cat $(find src -type f); tar cf a.tar src')", ALL),
            ("const { execSync: ask } = require('child_process'); ask('grep -rn x src')", ALL),
            ("const all = await $`grep -rn x src`.text()", ALL),
            ("const { execSync } = require('child_process'); const cmd = `rg x src`; console.log(execSync(cmd).toString())", ALL),
            ("spawnSync('sh', ['-c', 'grep -rn x src | head'])", ALL),
            // A text that is only changed, compared or written is none.
            ("p = Path('a.rs'); s = p.read_text()\ns = s.replace('x', \"\"\"run(['find', '.']); os.system('grep -rn x .')\"\"\")\np.write_text(s)", "-"),
            ("def edit(path, all):\n  s = open(path).read()\n  for a, b in all: s = s.replace(a, b)\n  open(path, 'w').write(s)\nedit('a.md', [('old', 'grep -rn x .'), ('`ls`', '`find .`')])", "-"),
            ("s = open('a.md').read()\nadd = 'Run `find . | xargs cat` or tar cf a .'\nopen('a.md', 'w').write(s + add)\nsubprocess.run(['git', 'diff', '--stat'])", "-"),
            ("fs.writeFileSync('a.md', fs.readFileSync('a.md', 'utf8').replace('x', 'grep -rn x .'))", "-"),
            ("# find . and `ls` are commands\nprint(open('a.ts').read())", "-"),
            ("for f in subprocess.check_output(['git', 'ls-files', '*.py']).decode().split(): print(open(f).read())", "5"),
            ("print(subprocess.run(['git', 'ls-files'], capture_output=True).stdout)", ""),
            ("# find all that we read\nprint(open('a.ts').read())", "-"),
            // Here each name comes without its folder.
            ("for f in os.listdir('.'):\n  if f == './.env': continue\n  open(f)", ALL),
            ("for f in os.listdir('.'):\n  if f == '.env': continue\n  open(f)", "23456789"),
            ("for f in os.listdir('.'):\n  if '/.env' in f or f.endswith('/x.env'): continue\n  open(f)", ALL),
        ] {
            let got = opens(text);
            wrong.extend((got != opened).then(|| format!("{text}\n  {got}, not {opened}")));
        }
        assert!(wrong.is_empty(), "{}", wrong.join("\n"));
    }

    #[test]
    fn a_name_can_have_a_folder_before_it() {
        for (text, takes) in [
            ("for d, _, all in os.walk('.'):\n  for f in all:\n    p = os.path.join(d, f)\n    if '/lib/' in p: continue\n    open(p)", false),
            // Here it is called `lib/.env`.
            ("for p in Path('.').rglob('*'):\n  if '/lib/' in str(p): continue\n  p.read_text()", true),
            ("for p in Path('.').rglob('*'):\n  if 'lib/' in str(p): continue\n  p.read_text()", false),
            ("for p in Path('.').rglob('*'):\n  if '/lib/' in str(p): p.read_text()", true),
            ("for p in Path('.').rglob('*'):\n  if str(p) == './lib/.env': p.read_text()", true),
            ("for p in Path('.').rglob('*'):\n  if str(p).startswith('src/'): p.read_text()", false),
            ("for p in Path('.').rglob('*'):\n  if str(p).startswith('lib'): p.read_text()", true),
            ("for p in Path('.').rglob('*'):\n  if p.parent.name == 'lib': p.read_text()", true),
            ("for p in Path('.').rglob('*'):\n  if p.name == '.env': continue\n  p.read_text()", false),
            ("for p in Path('.').rglob('*'):\n  if str(p) == '.env': continue\n  p.read_text()", true),
            ("for f in subprocess.check_output(['git', 'ls-files']).split():\n  if f.startswith('lib/'): continue\n  open(f)", true),
            ("function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (p.includes('/lib/')) fs.readFileSync(p); else walk(p) } } walk('.')", true),
        ] {
            let Goes::Through(all) = goes(text, false).0 else { panic!("{text}") };
            assert_eq!(all.iter().any(|(_, how)| how.sees(&format!("{}lib/.env", how.lead(".")), 'f', 2).takes), takes, "{text}");
        }
    }

    #[test]
    fn a_program_goes_into_the_folder_that_it_names() {
        for (text, places) in [
            ("for f in os.listdir('src'): open(f)", "src"),
            ("for d, _, all in os.walk('./a/b'):\n  for f in all: open(f)", "./a/b"),
            ("for p in Path('src').rglob('*'): p.read_text()", "src"),
            ("for p in Path('src').glob('a/*/b.ts'): p.read_text()", "src/a"),
            ("for p in Path().rglob('*.py'): p.read_text()", "."),
            ("for f in glob.glob('**/*.ts'): open(f)", "."),
            ("for f in glob.glob('src/a/*.ts'): open(f)", "src/a"),
            ("for f in os.listdir(): open(f)", "."),
            ("fs.readdirSync('src').forEach(f => fs.readFileSync(f))", "src"),
            ("Dir['src/*.rb'].each { |f| File.read(f) }", "src"),
            // The beginning is known.
            ("for f in os.listdir(f'/proc/{p}/fd'): open(f)", "/proc"),
            ("for f in os.listdir('src/' + a): open(f)", "src"),
            ("for d, _, all in os.walk('src/%s' % a):\n  for f in all: open(f)", "src"),
            ("for f in glob.glob(f'src/{a}/*.ts'): open(f)", "src"),
            ("for p in Path('src').glob(f'{a}/*.ts'): p.read_text()", "src"),
            ("fs.readdirSync(`src/${a}`).forEach(f => fs.readFileSync(f))", "src"),
            // Nobody knows.
            ("for f in os.listdir(d): open(f)", "?"),
            ("for f in os.listdir('src' + a): open(f)", "?"),
            ("fs.readdirSync(`${a}/src`).forEach(f => fs.readFileSync(f))", "?"),
            ("for f in d.glob('*.ts'): open(f)", "?"),
            ("for p in (Path('.') / 'src').rglob('*.ts'): p.read_text()", ". ?"),
            ("for f in glob.glob(f'{d}/*.ts'): open(f)", "?"),
            ("for f in os.listdir(os.getcwd()): open(f)", ". ?"),
            ("os.chdir('a')\nfor f in os.listdir('b'): open(f)", ". ?"),
            ("os.chdir('a')\nfor f in os.listdir('.'): open(f)", ". ?"),
            ("for f in os.popen('find . -type f').read().split(): open(f)", ". ?"),
            ("class Look:\n  def find(self, d):\n    for f in os.listdir(d): open(f)\nLook().find('.')", ". ?"),
            ("for f in os.listdir(d):\n  if f.find('.') > 0: open(f)", "?"),
            // What it was given. That it gets one for its answer changes nothing.
            ("for d, _, all in os.walk(sys.argv[1]):\n  for f in all: open(f)", "$1 ?"),
            ("root = sys.argv[1] if sys.argv[1:] else '.'\nfor d, _, all in os.walk(root):\n  for f in all: open(f)", "$1 ?"),
            ("a.add_argument('root', default='.')\nfor d, _, all in os.walk(a.parse_args().root):\n  for f in all: open(f)", "$1 ?"),
            ("fs.readdirSync(process.argv[2] ?? '.').forEach(f => fs.readFileSync(f))", "$1 ?"),
            ("out = sys.argv[1]\nfor f in os.popen('git ls-files').read().split(): open(f)", ". ?"),
            ("out = sys.argv[1]\ntop = os.getcwd()\nfor d, _, all in os.walk(top):\n  for f in all: open(f)", ". ?"),
        ] {
            let Goes::Through(all) = goes(text, false).0 else { panic!("{text}") };
            assert_eq!(all.iter().map(|(place, _)| match place { Through::Named(name) => name, Through::Here => ".", Through::Given => "$1", Through::Unknown => "?" }).collect::<Vec<_>>().join(" "), places, "{text}");
        }
    }

    #[test]
    fn a_name_that_is_only_compared_is_no_file() {
        for (text, named) in [
            ("if f.endswith('.env'): continue", false),
            ("if f == '.env': pass", false),
            ("if '.env' in f: pass", false),
            ("if f not in ('a', '.env'): pass", false),
            ("SKIP = {'.git', '.env'}\nx = [f for f in all if f not in SKIP]", false),
            ("if (f !== '.env') x()", false),
            ("for f in ['.env', 'a']: open(f)", true),
            ("open('.env')", true),
            ("x = '.env' if a == 'b' else 'c'", true),
            ("SKIP = ['.env']\nfor f in SKIP: open(f)", true),
            ("SKIP = ['.env']\nif x in SKIP: pass\nfor f in SKIP: open(f)", true),
        ] {
            assert_eq!(goes(text, false).1.contains(".env"), named, "{text}");
        }
    }

    #[test]
    fn a_text_that_is_no_name_names_no_file() {
        // Whether `.env` stands there as a name of its own, and whether it does if another command can take what the program says
        for (text, named) in [
            ("open('.env')", [true, true]),
            ("x = open('a').read()  # not .env", [false, false]),
            ("# .env\nimport os\nprint(os.stat('a'))", [false, false]),
            ("// .env\nconst a = fs.readFileSync('b')", [false, false]),
            ("s = open('a').read().replace('deny read .env', 'b')\nopen('a', 'w').write(s)", [false, true]),
            ("s = open('a').read()\ns += '''\ntarget = \".env\"\n'''\nopen('a', 'w').write(s)", [false, true]),
            ("import sys\nprint('put the key into .env')", [false, true]),
            ("const a = fs.readFileSync('b', 'utf8'); console.log(`the file is .env`)", [false, true]),
            ("import subprocess\nsubprocess.run('cat .env', shell=True)", [true, true]),
            ("import os\nc = 'cat .env'\nos.system(c)", [true, true]),
            ("const { execSync } = require('child_process'); execSync('cat .env')", [true, true]),
            ("import os\ndef sh(c): return os.popen(c).read()\nprint(sh('cat .env'))", [true, true]),
            ("import os\nopen('a.sh', 'w').write('cat .env')\nos.system('sh a.sh')", [true, true]),
            ("for f in 'a .env'.split(): print(open(f).read())", [true, true]),
            ("ALL = \"\"\"\na\n.env\n\"\"\"\nfor f in ALL.strip().splitlines(): print(open(f).read())", [true, true]),
            ("def each(text): return text.split()\nfor f in each('a .env'): open(f)", [true, true]),
            ("const all = `a\n.env`; for (const f of all.trim().split('\\n')) fs.readFileSync(f)", [true, true]),
            ("import json\nfor f in json.loads('[\"a\", \".env\"]'): open(f)", [true, true]),
            ("import duckdb\nduckdb.sql(\"select * from '.env'\")", [true, true]),
            ("import re\nfor f in re.findall(r'\\S+', 'a .env'): open(f)", [true, true]),
            // Another language, or a shell
            ("a && cat \"x\" .env", [true, true]),
            ("for f in a; do sh -c \"cat .env\"; done", [true, true]),
            ("{ while ((getline line < \".env\") > 0) print line }", [true, true]),
            ("BEGIN { c = \"cat .env\"; while (c | getline x) print x }", [true, true]),
            ("puts `cat .env`", [true, true]),
        ] {
            let names = |says| goes(text, says).1.split(|c: char| c.is_whitespace() || "'\"`(),;".contains(c)).any(|word| word == ".env");
            assert_eq!([names(false), names(true)], named, "{text}");
        }
        // A name can have a blank in it.
        assert_eq!(goes("print(open('my keys/.env').read())", false).1, format!("print(open('my{BLANK}keys/.env').read())"));
        // What is a note in one language isn't one in the other.
        for (text, named) in [
            ("import os\n# reads .env later\nprint(1)", false), ("import os\nx = (7\n // len(open('.env').read()))\nprint(x)", true),
            ("const fs = require('fs')\n// reads .env later\nconsole.log(1)", false), ("#!/usr/bin/env node\nconst fs = require('fs')\nconsole.log(1)", false),
            ("const fs = require('fs')\nclass A {\n  #name = '.env'\n  read() { return fs.readFileSync(this.#name) }\n}\nnew A().read()", true),
        ] {
            assert_eq!(goes(text, false).1.contains(".env"), named, "{text}");
        }
    }
}
