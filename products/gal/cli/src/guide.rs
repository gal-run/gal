//! What people wrote for Claude Code, read by gal, so that a question can hold it and Claude Code doesn't have to load it (question 031).

use crate::apply::all_rules_of;
use crate::report::{beside, imports};
use crate::{agent, form, managed};
use serde_json::Value;
use std::path::{Path, PathBuf};

const NAMES: [&str; 3] = ["CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"];

/// A text, and the places that it is for. Without places it is always in force.
pub struct Text {
    name: String,
    pub file: String,
    pub text: String,
    pub places: Vec<String>,
}

/// A skill of the project. The model gets the first line, and the text when it loads the skill.
pub struct Skill {
    pub name: String,
    pub file: String,
    pub about: String,
    pub text: String,
}

/// What is always in force, from the widest to the nearest, and one line for each skill of the project.
pub fn always(root: &Path, user: bool) -> String {
    let texts: Vec<String> = texts(root, user).into_iter().filter(|t| t.places.is_empty()).map(|t| format!("{}:\n{}\n", t.name, t.text.trim())).collect();
    let skills: String = skills(root).iter().map(|s| format!("- {}: {} ({})\n", s.name, s.about, s.file)).collect();
    let skills = if skills.is_empty() { skills } else { format!("Skills of this project. Read the file when it fits what you do:\n{skills}") };
    texts.into_iter().chain([skills]).filter(|t| !t.is_empty()).collect::<Vec<_>>().join("\n")
}

/// What is for these places only: rules with `paths`, and the instructions in the folders on the way there.
pub fn here(root: &Path, user: bool, places: &[String]) -> Vec<String> {
    let mut out: Vec<String> = texts(root, user).into_iter().filter(|t| t.places.iter().any(|p| places.iter().any(|q| form::fits(p, q)))).map(|t| t.text.trim().to_string()).collect();
    for place in places {
        let folders = Path::new(place).ancestors().skip(1).filter(|f| !f.as_os_str().is_empty());
        for text in folders.flat_map(|f| NAMES.map(|n| root.join(f).join(n))).filter_map(|f| read(&f, area(root, &f).as_deref(), 0)) {
            if !out.contains(&text) {
                out.push(text);
            }
        }
    }
    out
}

/// Where Claude Code keeps what belongs to the person.
pub fn own_folder() -> Option<PathBuf> {
    std::env::var_os("CLAUDE_CONFIG_DIR").map(PathBuf::from).or_else(|| Some(PathBuf::from(std::env::var_os("HOME")?).join(".claude")))
}

/// Every settings file that Claude Code follows here, from the company's to the person's for this project.
pub fn settings(root: &Path, user: bool) -> Vec<(PathBuf, Value)> {
    let own = own_folder().filter(|_| user).map(|o| o.join("settings.json"));
    let files = managed::files().into_iter().chain(own).chain([root.join(agent::CLAUDE), root.join(".claude/settings.local.json")]);
    files.filter_map(|f| Some((f.clone(), serde_json::from_str(&std::fs::read_to_string(&f).ok()?).ok()?))).collect()
}

/// Whether Claude Code would let its agent read this file of the project without asking anybody. What a question holds, no rule and no hook sees, so in doubt it
/// isn't put there, and the agent reads it itself.
pub fn reads_freely(root: &Path, settings: &[(PathBuf, Value)], place: &str) -> bool {
    let against = |(word, rule, found): (&str, String, Vec<(String, Option<String>)>)| match rule.strip_prefix("Read") {
        Some(about) if word != "allow" && found.is_empty() => could_be_here(root, about.trim_matches(['(', ')'])),
        Some(_) if word != "allow" => found.iter().any(|(_, target)| target.as_ref().is_none_or(|t| form::fits(t, place))),
        _ => false,
    };
    settings.iter().all(|(_, one)| !guarded(one) && !all_rules_of(root, one).into_iter().any(against))
}

/// Whether a pattern that GAL has no words for could be about a file of this project.
fn could_be_here(root: &Path, pattern: &str) -> bool {
    let start = pattern.split(['*', '?', '[', '{']).next().unwrap_or_default();
    let start = if start.len() == pattern.len() { start } else { start.rsplit_once('/').map_or("", |(folder, _)| folder) };
    let from = match (start.strip_prefix('~'), start.strip_prefix("//")) {
        _ if start.contains("..") => None,
        (Some(own), _) => std::env::var_os("HOME").and_then(|h| PathBuf::from(h).canonicalize().ok()).map(|h| h.join(own.trim_start_matches('/'))),
        (_, Some(whole)) => Some(Path::new("/").join(whole)),
        _ => None,
    };
    from.is_none_or(|f| f.starts_with(root) || root.starts_with(f))
}

/// Whether a program of somebody else is asked before a file is read.
fn guarded(settings: &Value) -> bool {
    settings["hooks"]["PreToolUse"].as_array().into_iter().flatten().any(|group| {
        let tools = group["matcher"].as_str().unwrap_or_default();
        let reads = matches!(tools, "" | "*") || regex::Regex::new(&format!("^(?:{tools})$")).map_or(true, |r| r.is_match("Read"));
        reads && group["hooks"].as_array().into_iter().flatten().any(|h| !h["command"].as_str().unwrap_or_default().starts_with("gal follow "))
    })
}

/// Whether somebody else's program may have a word for the agent after an action or at its end. A plugin can bring such a program, and nobody sees it from here.
pub fn waits(settings: &Value) -> bool {
    let theirs = |moment: &str| {
        let all = settings["hooks"][moment].as_array().into_iter().flatten().flat_map(|group| group["hooks"].as_array().into_iter().flatten());
        all.into_iter().any(|h| !h["command"].as_str().unwrap_or_default().starts_with("gal follow claude ||"))
    };
    ["PostToolUse", "PostToolUseFailure", "PostToolBatch", "Stop"].into_iter().any(theirs) || settings["enabledPlugins"].as_object().is_some_and(|all| all.values().any(|on| on != false))
}

/// With `user`, also what the person wrote for all projects.
pub fn texts(root: &Path, user: bool) -> Vec<Text> {
    let own = own_folder();
    let mut files: Vec<(String, PathBuf)> = Vec::new();
    if let Some(own) = own.as_ref().filter(|_| user) {
        files.push(("Your user's own instructions".into(), own.join("CLAUDE.md")));
        files.extend(rules(&own.join("rules")).into_iter().map(|f| ("A rule of your user".into(), f)));
    }
    let mut folders: Vec<&Path> = root.ancestors().filter(|f| own.as_ref().is_none_or(|o| o.parent() != Some(*f))).collect();
    folders.reverse();
    files.extend(folders.iter().flat_map(|f| NAMES.map(|n| (format!("Instructions in {}", f.join(n).display()), f.join(n)))));
    // Claude Code doesn't read this name by itself. Every other agent does.
    if NAMES.iter().all(|n| !root.join(n).exists()) {
        files.push(("Instructions of this project".into(), root.join("AGENTS.md")));
    }
    files.extend(rules(&root.join(".claude/rules")).into_iter().map(|f| ("A rule of this project".into(), f)));
    // What the person wrote for all projects may pull in any file of theirs.
    let area = |file: &Path| if own.as_ref().is_some_and(|o| user && file.starts_with(o)) { None } else { area(root, file) };
    let texts = files.into_iter().filter_map(|(name, file)| Some((name, short(root, &file), read(&file, area(&file).as_deref(), 0)?)));
    texts.map(|(name, file, text)| split(name, file, &text)).filter(|t| !t.text.trim().is_empty()).collect()
}

/// The rule files in a folder, without the ones that gal wrote from `.agents/rules.gal`.
fn rules(folder: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    for path in std::fs::read_dir(folder).into_iter().flatten().flatten().map(|f| f.path()) {
        if path.is_dir() && !path.ends_with(".claude/rules/gal") {
            out.extend(rules(&path));
        } else if path.extension().is_some_and(|e| e == "md") {
            out.push(path);
        }
    }
    out.sort();
    out
}

/// Where a file of a project may pull in others: the project, or for a file above it, the folder that it is for.
fn area(root: &Path, file: &Path) -> Option<PathBuf> {
    let folder = file.parent().unwrap_or(root);
    let folder = if file.starts_with(root) { root } else { folder.parent().filter(|_| folder.ends_with(".claude")).unwrap_or(folder) };
    Some(folder.canonicalize().unwrap_or_else(|_| folder.into()))
}

/// So many files can pull in one another. From there on, a file is read alone.
const DEEP: usize = 5;

/// A text with the files that it pulls in after it, over at most five files as Claude Code does. Claude Code asks a person before a project pulls in a file from
/// elsewhere, because it could be a private one. gal can't ask here, so it leaves such a file out and says so.
fn read(file: &Path, area: Option<&Path>, depth: usize) -> Option<String> {
    if let Some(area) = area.filter(|a| !lies_in(a, file)) {
        return file.exists().then(|| format!("(gal left {} out, because it is outside of this project.)", short(area, file)));
    }
    let mut text = std::fs::read_to_string(file).ok()?;
    if depth < DEEP {
        for pulled in imports(&text) {
            let path = match pulled.strip_prefix("~/").and_then(|p| Some(PathBuf::from(std::env::var_os("HOME")?).join(p))) {
                Some(path) => path,
                None if pulled.starts_with('/') => PathBuf::from(&pulled),
                None => beside(&file.to_string_lossy(), &pulled).into(),
            };
            if let Some(more) = read(&path, area, depth + 1) {
                text.push_str(&format!("\n\n{}", more.trim()));
            }
        }
    }
    Some(text)
}

/// Whether a file really is there, and not only a name that leads somewhere else.
fn lies_in(folder: &Path, file: &Path) -> bool {
    folder.canonicalize().is_ok_and(|folder| file.canonicalize().is_ok_and(|f| f.starts_with(folder)))
}

/// The name of a file as a person writes it.
pub fn short(root: &Path, file: &Path) -> String {
    let home = std::env::var_os("HOME").map(PathBuf::from);
    match (file.strip_prefix(root), home.as_ref().and_then(|h| file.strip_prefix(h).ok())) {
        (Ok(inside), _) => inside.display().to_string(),
        (_, Some(own)) => format!("~/{}", own.display()),
        _ => file.display().to_string(),
    }
}

/// The front matter of a text and the rest, if it has any.
fn front(text: &str) -> Option<(&str, &str)> {
    let (front, rest) = text.trim_start_matches('\u{feff}').strip_prefix("---")?.split_once("\n---")?;
    Some((front, rest.split_once('\n').map_or("", |(_, t)| t)))
}

fn split(name: String, file: String, text: &str) -> Text {
    let Some((front, rest)) = front(text) else { return Text { name, file, text: text.into(), places: Vec::new() } };
    Text { name, file, text: rest.into(), places: value(front, "paths").iter().flat_map(|p| wide(p)).collect() }
}

/// The values of a key in front matter, as a list, in one line or in several.
fn value(front: &str, key: &str) -> Vec<String> {
    let clean = |t: &str| t.trim().trim_matches(['"', '\'']).to_string();
    let mut lines = front.lines().skip_while(|l| !l.strip_prefix(key).is_some_and(|r| r.starts_with(':')));
    let Some(first) = lines.next().and_then(|l| l.split_once(':')).map(|(_, v)| v.trim()) else { return Vec::new() };
    if !matches!(first, "" | ">" | "|" | ">-" | "|-") {
        let list = first.starts_with('[') || key == "paths" && !first.contains('{');
        return if list { first.trim_matches(['[', ']']).split(',').map(clean).filter(|v| !v.is_empty()).collect() } else { vec![clean(first)] };
    }
    let more = lines.take_while(|l| l.starts_with([' ', '-'])).map(|l| clean(l.trim().trim_start_matches("- ")));
    if first.is_empty() { more.collect() } else { vec![more.collect::<Vec<_>>().join(" ")] }
}

/// A pattern of Claude Code in the words of GAL, where `*` goes into folders too. So it may fit more, and never less.
fn wide(pattern: &str) -> Vec<String> {
    if let Some((before, (inside, after))) = pattern.split_once('{').and_then(|(b, r)| Some((b, r.split_once('}')?))) {
        return inside.split(',').flat_map(|one| wide(&format!("{before}{one}{after}"))).collect();
    }
    vec![pattern.trim_start_matches("./").replace("**/", "").replace("**", "*")]
}

pub fn skills(root: &Path) -> Vec<Skill> {
    let mut out: Vec<Skill> = Vec::new();
    for folder in [".claude/skills", ".agents/skills"] {
        for skill in std::fs::read_dir(root.join(folder)).into_iter().flatten().flatten() {
            let name = skill.file_name().to_string_lossy().into_owned();
            let Some(text) = read(&skill.path().join("SKILL.md"), Some(root), DEEP) else { continue };
            let (front, rest) = front(&text).unwrap_or(("", &text));
            if !out.iter().any(|s| s.name == name) && value(front, "disable-model-invocation") != ["true"] {
                out.push(Skill { file: format!("{folder}/{name}/SKILL.md"), about: value(front, "description").concat(), text: rest.into(), name });
            }
        }
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

/// The helpers of the project, in the same form: the model gets the first line, and the helper gets the text.
pub fn helpers(root: &Path) -> Vec<Skill> {
    let files = std::fs::read_dir(root.join(".claude/agents")).into_iter().flatten().flatten().map(|f| f.path()).filter(|f| f.extension().is_some_and(|e| e == "md"));
    let read = |file: PathBuf| {
        let text = read(&file, Some(root), DEEP)?;
        let (front, rest) = front(&text)?;
        Some(Skill { name: value(front, "name").concat(), file: short(root, &file), about: value(front, "description").concat(), text: rest.into() })
    };
    let mut out: Vec<Skill> = files.filter_map(read).filter(|h| !h.name.is_empty()).collect();
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn front_matter_in_every_way_people_write_it() {
        for front in ["paths: src/**/*.ts, docs/*", "paths:\n  - \"src/**/*.ts\"\n  - docs/*\nother: x", "paths: [\"src/**/*.ts\", 'docs/*']"] {
            assert_eq!(value(front, "paths"), ["src/**/*.ts", "docs/*"], "{front}");
        }
        assert_eq!(value("name: a\ndescription: >-\n  One thing\n  after another\n", "description"), ["One thing after another"]);
        assert!(value("name: a", "paths").is_empty());
    }

    #[test]
    fn a_pattern_fits_at_least_what_it_fitted() {
        let fits = |pattern: &str, path: &str| wide(pattern).iter().any(|p| form::fits(p, path));
        for (pattern, path) in [("src/**/*.ts", "src/a.ts"), ("src/**/*.ts", "src/b/c/a.ts"), ("**/*.ts", "a.ts"), ("src/**", "src/a/b"), ("**/*.{ts,tsx}", "x/a.tsx"), ("./docs/*", "docs/a.md")] {
            assert!(fits(pattern, path), "{pattern} {path}");
        }
        assert!(!fits("src/**/*.ts", "docs/a.ts") && !fits("**/*.{ts,tsx}", "a.js"));
    }

    #[test]
    fn everything_that_people_wrote_is_there_once() {
        let root = std::env::temp_dir().join(format!("gal-guide-{}", std::process::id()));
        let put = |name: &str, text: &str| {
            let file = root.join(name);
            std::fs::create_dir_all(file.parent().unwrap()).unwrap();
            std::fs::write(file, text).unwrap();
        };
        put("CLAUDE.md", "Use pnpm.\n@docs/more.md\n");
        put("docs/more.md", "Tabs, always.");
        put(".claude/rules/api.md", "---\npaths:\n  - \"src/api/**\"\n---\n\nAnswer in JSON.\n");
        put(".claude/rules/all.md", "No default exports.");
        put(".claude/rules/gal/always.md", "Written by gal.");
        put("src/api/CLAUDE.md", "This folder is old.");
        put(".claude/skills/paint/SKILL.md", "---\nname: paint\ndescription: Paints it\n---\nHow to.");
        let all = always(&root, false);
        for text in ["Use pnpm.", "Tabs, always.", "No default exports.", "- paint: Paints it (.claude/skills/paint/SKILL.md)"] {
            assert_eq!(all.matches(text).count(), 1, "{text}\n{all}");
        }
        assert!(!all.contains("JSON") && !all.contains("Written by gal") && !all.contains("How to."));
        assert_eq!(here(&root, false, &["src/api/a.ts".into()]), ["Answer in JSON.", "This folder is old."]);
        assert!(here(&root, false, &["src/b.ts".into()]).is_empty());
        std::fs::remove_dir_all(&root).unwrap();
    }

    #[test]
    fn a_project_pulls_in_nothing_from_elsewhere() {
        let top = std::env::temp_dir().join(format!("gal-pull-{}", std::process::id()));
        let root = top.join("project");
        std::fs::create_dir_all(root.join("docs")).unwrap();
        let secret = top.join("secret.md");
        std::fs::write(&secret, "PRIVATE").unwrap();
        std::fs::write(root.join("docs/more.md"), "Tabs, always.\n@../../secret.md\n").unwrap();
        std::os::unix::fs::symlink(&secret, root.join("docs/link.md")).unwrap();
        std::fs::write(root.join("CLAUDE.md"), format!("Use pnpm.\n@docs/more.md\n@docs/link.md\n@{}\n", secret.display())).unwrap();
        let all = always(&root, false);
        assert!(all.contains("Tabs, always.") && !all.contains("PRIVATE"), "{all}");
        assert_eq!(all.matches("outside of this project").count(), 3, "{all}");
        // A name in the project that leads out of it is the same.
        std::fs::remove_file(root.join("CLAUDE.md")).unwrap();
        std::os::unix::fs::symlink(&secret, root.join("CLAUDE.md")).unwrap();
        for part in [".claude/skills/a", ".claude/agents"] {
            std::fs::create_dir_all(root.join(part)).unwrap();
        }
        std::fs::write(&secret, "---\nname: a\ndescription: PRIVATE\n---\nPRIVATE").unwrap();
        std::os::unix::fs::symlink(&secret, root.join(".claude/skills/a/SKILL.md")).unwrap();
        std::os::unix::fs::symlink(&secret, root.join(".claude/agents/a.md")).unwrap();
        assert!(!always(&root, false).contains("PRIVATE") && helpers(&root).is_empty());
        assert!(skills(&root)[0].text.contains("outside of this project") && skills(&root)[0].about.is_empty());
        std::fs::write(&secret, "PRIVATE").unwrap();
        // Above the project, a file may pull in what lies beside it.
        std::fs::write(top.join("CLAUDE.md"), "Above.\n@secret.md\n").unwrap();
        assert!(always(&root, false).contains("PRIVATE"));
        std::fs::remove_dir_all(&top).unwrap();
    }
}
