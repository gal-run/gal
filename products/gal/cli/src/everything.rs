//! `gal scan --gal`: everything that decides what Claude Code does here, as one text in the form of GAL (questions 030 and 031). What people wrote comes as guidance and
//! controls, and what happened as queries. The next question is worked out from these, so it isn't in it: `gal ask --show` prints one.
//!
//! It only reads. The values of variables and everything that looks like a key stay out.

use crate::apply::all_rules_of;
use crate::follow::{effect_of, histories};
use crate::form::{self, Event};
use crate::record::sum;
use crate::servers::no_key;
use crate::guide;
use regex::Regex;
use serde_json::{json, Map, Value};
use std::fs;
use std::path::Path;
use std::sync::LazyLock;

/// So many steps are printed, unless all are asked for.
const LAST: usize = 20;
/// So much of what came back.
const RESULT: usize = 300;

/// The whole text for the project in `folder`. With `all`, every step.
pub fn text(folder: &Path, all: bool) -> String {
    let root = folder.canonicalize().unwrap_or_else(|_| folder.into());
    let mut out = String::from("# Everything that decides what Claude Code does here, in one form.\n");
    if let Some(own) = fs::read_to_string(root.join(form::FILE)).ok().filter(|t| form::read(t).is_ok()) {
        let own = without_key(own.trim_end()).replace(LEFT_OUT, &format!("# {LEFT_OUT}"));
        out += &format!("\n# {}\n{}\n", form::FILE, own.strip_suffix("[end]").unwrap_or(&own).trim());
    }
    for text in guide::texts(&root, true) {
        if text.places.is_empty() {
            out += &item(&text.file, "guidance", &[("say", json!(text.text.trim()))]);
        }
        // Claude Code gives it to the model when it has read such a file.
        for place in &text.places {
            out += &item(&text.file, "guidance", &[("after", json!({ "effect": "read", "target": place })), ("say", json!(text.text.trim()))]);
        }
    }
    for (what, effect, found) in [("Skill", "load", guide::skills(&root)), ("Helper", "agent", guide::helpers(&root))] {
        for one in found {
            out += &item(&one.file, "guidance", &[("say", json!(format!("{what} {}: {}", one.name, one.about)))]);
            out += &item("", "guidance", &[("after", json!({ "effect": effect, "target": one.name })), ("say", json!(one.text.trim()))]);
        }
    }
    for (file, settings) in guide::settings(&root, true) {
        out += &controls(&root, &guide::short(&root, &file), &settings);
    }
    let servers = fs::read_to_string(root.join(".mcp.json")).ok().and_then(|t| serde_json::from_str::<Value>(&t).ok()).unwrap_or_default();
    for name in servers["mcpServers"].as_object().into_iter().flat_map(Map::keys) {
        out += &item(".mcp.json", "control", &[("on", json!({ "effect": format!("mcp__{name}") })), ("perform", json!(name))]);
    }
    out += &steps(&root, all);
    out + "\n# What the next question holds is worked out from all of this: gal ask --show \"…\"\n\n[end]\n"
}

/// One item with where it comes from. A text of several lines keeps its lines.
fn item(from: &str, half: &str, parts: &[(&str, Value)]) -> String {
    let from = if from.is_empty() { String::new() } else { format!("\n# {}", from.replace(char::is_control, " ")) };
    parts.iter().fold(format!("{from}\n[[{half}]]\n"), |out, (word, value)| out + &format!("{word} = {}\n", written(value)))
}

/// A value of JSON as TOML writes it in one place. Every text of an item comes through here, so here the keys are left out.
fn written(value: &Value) -> String {
    let secret = |name: &str, value: &Value| value.is_string() && no_key(name, "").is_err();
    match value {
        Value::String(t) if without_key(t) != *t => written(&json!(without_key(t))),
        Value::Object(o) => format!("{{ {} }}", o.iter().map(|(k, v)| format!("{} = {}", if k.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-') && !k.is_empty() { k.clone() } else { text_of(k) }, if secret(k, v) { text_of(LEFT_OUT) } else { written(v) })).collect::<Vec<_>>().join(", ")),
        Value::Array(a) => format!("[{}]", a.iter().map(written).collect::<Vec<_>>().join(", ")),
        Value::String(t) if t.contains('\n') && !t.contains("'''") && !t.contains(|c: char| c.is_control() && c != '\n' && c != '\t') && !t.ends_with('\'') => format!("'''\n{t}'''"),
        Value::String(t) => text_of(t),
        Value::Null => "\"\"".into(),
        other => other.to_string(),
    }
}

/// A text in TOML is the same as in JSON, but for the delete sign.
fn text_of(text: &str) -> String {
    json!(text).to_string().replace('\u{7f}', "\\u007f")
}

/// The permissions, hooks and other settings of one file.
fn controls(root: &Path, file: &str, settings: &Value) -> String {
    let mut out = String::new();
    for (word, rule, found) in all_rules_of(root, settings) {
        if found.is_empty() {
            out += &format!("\n# {file}. GAL has no pattern for this one: {word} {}\n", without_key(&rule).replace(char::is_control, " "));
        }
        for (effect, target) in found {
            let mut on = Map::from_iter([("effect".to_string(), json!(effect))]);
            on.extend(target.map(|t| ("target".to_string(), json!(t))));
            out += &item(file, "control", &[("on", on.into()), ("decide", json!(word))]);
        }
    }
    for (moment, groups) in settings["hooks"].as_object().into_iter().flatten() {
        for group in groups.as_array().into_iter().flatten() {
            let effects: Vec<Value> = match group["matcher"].as_str().unwrap_or_default() {
                "" | "*" => vec![json!({})],
                tools => tools.split('|').map(|tool| json!({ "effect": effect(tool) })).collect(),
            };
            for hook in group["hooks"].as_array().into_iter().flatten() {
                let program = hook["command"].as_str().or(hook["prompt"].as_str()).or(hook["url"].as_str()).unwrap_or("a program");
                // gal's own part says nothing that isn't in its file.
                if program.starts_with("gal follow ") {
                    continue;
                }
                match moment.as_str() {
                    "SessionStart" | "UserPromptSubmit" => out += &item(file, "guidance", &[("say", json!({ "program": program }))]),
                    "PreToolUse" | "PermissionRequest" => effects.iter().for_each(|on| out += &item(file, "control", &[("on", on.clone()), ("decide", json!({ "program": program }))])),
                    "PostToolUse" => effects.iter().for_each(|on| {
                        // `just` needs to say something, and after every action the one thing that is sure is who did it.
                        let just = if on == &json!({}) { json!({ "by": "model" }) } else { on.clone() };
                        out += &item(file, "control", &[("just", just), ("perform", json!(program))]);
                    }),
                    other => out += &item(file, "control", &[("just", json!({ "effect": if other == "Stop" { "say" } else { other } })), ("perform", json!(program))]),
                }
            }
        }
    }
    let plain = |v: &Value| !v.is_object() && !v.is_null() && !v.is_array();
    for (name, value) in settings.as_object().into_iter().flatten().filter(|(k, v)| plain(v) && !k.starts_with('$')) {
        let name = if name == "effortLevel" { "effort" } else { name };
        out += &item(file, "guidance", &[("set", Value::Object(Map::from_iter([(name.to_string(), value.clone())])))]);
    }
    out
}

const LEFT_OUT: &str = "(left out, because it looks like a key)";

/// The text without the lines that seem to hold a key.
fn without_key(text: &str) -> String {
    static HEAD: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[> ]*[A-Za-z][A-Za-z-]*: \S").unwrap());
    let lines: Vec<&str> = text.split('\n').collect();
    let mut inside = 0;
    let open = lines.iter().enumerate().map(|(n, &line)| {
        if line.contains("-----BEGIN") && line.contains("PRIVATE KEY") {
            // Such a key has many lines. Without its last one, everything counts that isn't a sentence. Lines such as `Version: 2` can stand before them.
            let part = |l: &&&str| {
                let words = l.trim_start_matches(['>', ' ']).split_whitespace();
                words.clone().count() < 2 || words.clone().any(|w| w.len() >= 40)
            };
            let end = lines[n..].iter().position(|l| l.contains("-----END")).unwrap_or_else(|| {
                let heads = lines[n + 1..].iter().take_while(|l| HEAD.is_match(l)).count();
                heads + lines[n + 1 + heads..].iter().take_while(part).count()
            });
            inside = inside.max(n + end + 1);
        }
        if n < inside || holds_key(line) { LEFT_OUT } else { line }
    });
    open.collect::<Vec<_>>().join("\n")
}

/// Does a line hold a key: one that says itself what it is, or a value beside a name such as `API_KEY`? What only names a variable is none.
fn holds_key(line: &str) -> bool {
    static NAME: LazyLock<Regex> = LazyLock::new(|| Regex::new(r#"([\w.-]+)[\\"']*\s*(:=|=>|=+|:)\s*"#).unwrap());
    // `password: string = "…"`: a value can also stand behind the kind.
    static TYPED: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^[\w.<>\[\]|?&' ]*=\s*([^=>\s].*)$").unwrap());
    static KIND: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(?i:bearer|basic|token)\s+").unwrap());
    let signs = |c: char| !c.is_ascii_alphanumeric() && c != '_' && c != '-';
    let quotes = |c: char| c == '\\' || c == '"' || c == '\'';
    let secret = |name: &str| no_key(name, "").is_err();
    // `--password x`, also as a list of words.
    let words: Vec<&str> = line.split(|c: char| c.is_whitespace() || quotes(c) || ",[]".contains(c)).filter(|w| !w.is_empty()).collect();
    line.split(signs).chain(line.split_whitespace()).any(|word| no_key("", word).is_err())
        || words.windows(2).any(|w| w[0].starts_with('-') && !w[0].contains(['=', ':']) && secret(w[0]) && !w[1].starts_with('-') && is_value(w[1]))
        // The names are looked for one by one, because one can stand in what looks like the value of another: `x=API_KEY=…`.
        || NAME.captures_iter(line).filter(|found| secret(&found[1])).any(|found| {
            let given = |rest: &str, sure: bool| {
                let bare = rest.trim_start_matches(quotes);
                let bare = &bare[KIND.find(bare).map_or(0, |k| k.end())..];
                let (value, after) = bare.split_at(bare.find(|c: char| c.is_whitespace() || quotes(c) || ",;()".contains(c)).unwrap_or(bare.len()));
                // Behind a colon there can be a sentence: `The key: ask Dana`. And `token = readToken(file)` is a call.
                let sentence = value.chars().all(char::is_alphabetic) && value.len() < 8 && after.trim_start().starts_with(char::is_alphanumeric);
                let count = found[1].to_ascii_lowercase().ends_with("tokens") && value.chars().all(|c| c.is_ascii_digit());
                (sure || rest.starts_with(quotes) || !sentence) && !count && is_value(value) && !after.starts_with('(')
            };
            let rest = &line[found.get(0).unwrap().end()..];
            given(rest, found[2].contains('=')) || TYPED.captures(rest).is_some_and(|c| given(c.get(1).unwrap().as_str(), true))
        })
}

/// Is this a value, and not a variable, a kind of value, or a word that stands for one?
fn is_value(word: &str) -> bool {
    const NONE: [&str; 22] = ["string", "str", "number", "boolean", "bool", "true", "false", "null", "none", "undefined", "any", "required", "optional", "to", "is", "for", "and", "or", "as", "with", "in", "from"];
    let stands_for = word.chars().all(|c| c.is_ascii_uppercase() || c == '_') && ["KEY", "TOKEN", "SECRET", "PASSWORD", "NAME", "VALUE"].iter().any(|w| word.contains(w));
    !word.is_empty() && !word.starts_with(['$', '<', '{', '(', '[', '*', '|']) && !stands_for && !NONE.contains(&word.to_ascii_lowercase().as_str())
}

fn effect(tool: &str) -> &str {
    effect_of(tool).unwrap_or(if matches!(tool, "Agent" | "Task") { "agent" } else { tool })
}

/// What happened: the requests of `gal ask` here, and the last session of Claude Code in this project.
fn steps(root: &Path, all: bool) -> String {
    let asked = histories().map(|h| h.join(format!("asked-{}.gal", sum(&root.to_string_lossy()))));
    let asked = asked.and_then(|f| fs::read_to_string(f).ok()).and_then(|t| form::steps(&t).ok()).map_or(Vec::new(), |(steps, _)| steps);
    let slug: String = root.to_string_lossy().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
    let sessions = guide::own_folder().map(|o| o.join("projects").join(slug)).and_then(|f| fs::read_dir(f).ok()).into_iter().flatten().flatten().map(|f| f.path());
    let last = sessions.filter(|f| f.extension().is_some_and(|e| e == "jsonl")).max_by_key(|f| f.metadata().and_then(|m| m.modified()).ok());
    let session = last.and_then(|f| fs::read_to_string(f).ok()).map_or(Vec::new(), |t| transcript(root, &t));
    let part = |name: &str, steps: Vec<Event>| {
        let from = if all { 0 } else { steps.len().saturating_sub(LAST) };
        let left = if from == 0 { String::new() } else { format!(". {from} earlier steps: --all") };
        let open = |e: &Event| form::step(&Event { target: e.target.as_deref().map(without_key), result: e.result.as_deref().map(without_key), ..e.clone() });
        if steps.is_empty() { String::new() } else { format!("\n# {name}{left}\n{}", steps[from..].iter().map(open).collect::<String>().trim_end().to_string() + "\n") }
    };
    part("What you asked with gal ask, and what happened", asked) + &part("The last session of Claude Code here", session)
}

/// A session as Claude Code keeps it, as steps. Long results are cut.
fn transcript(root: &Path, text: &str) -> Vec<Event> {
    let mut out: Vec<(String, Event)> = Vec::new();
    for line in text.lines().filter_map(|l| serde_json::from_str::<Value>(l).ok()).filter(|l| l["isMeta"] != true) {
        let by = if line["isSidechain"] == true { "sub" } else { "model" };
        let content = &line["message"]["content"];
        let parts = content.as_str().map(|t| vec![json!({ "type": "text", "text": t })]).or_else(|| content.as_array().cloned()).unwrap_or_default();
        for part in parts {
            let said = |by: &str, effect: &str| (String::new(), Event { by: by.into(), effect: Some(effect.into()), result: part["text"].as_str().map(cut), allowed: true, ..Event::default() });
            match (line["type"].as_str(), part["type"].as_str()) {
                (Some("user"), Some("text")) => out.push(said("person", "prompt")),
                (Some("assistant"), Some("text")) => out.push(said(by, "say")),
                (Some("assistant"), Some("tool_use")) => {
                    let input = &part["input"];
                    let target = ["file_path", "notebook_path", "path", "command", "url", "skill", "subagent_type", "query", "pattern"].iter().find_map(|k| input[*k].as_str());
                    let target = target.map(|t| Path::new(t).strip_prefix(root).ok().and_then(Path::to_str).unwrap_or(t).into());
                    out.push((part["id"].as_str().unwrap_or_default().into(), Event { by: by.into(), effect: part["name"].as_str().map(|n| effect(n).into()), target, allowed: true, ..Event::default() }));
                }
                (Some("user"), Some("tool_result")) => {
                    if let Some((_, event)) = out.iter_mut().rev().find(|(id, _)| !id.is_empty() && part["tool_use_id"] == **id) {
                        let got = &part["content"];
                        let got = got.as_str().map(String::from).unwrap_or_else(|| got.as_array().into_iter().flatten().filter_map(|p| p["text"].as_str()).collect::<Vec<_>>().join("\n"));
                        event.result = Some(cut(&got)).filter(|t| !t.is_empty());
                    }
                }
                _ => {}
            }
        }
    }
    out.into_iter().map(|(_, event)| event).collect()
}

fn cut(text: &str) -> String {
    // First the keys, because half of one doesn't look like one.
    let text = without_key(text);
    let short: String = text.chars().take(RESULT).collect();
    if short.len() < text.len() { format!("{short} … ({} letters)", text.chars().count()) } else { short }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_key_stays_out_and_the_rest_stays() {
        let made_up = "a1".repeat(12);
        for line in [
            format!("export API_KEY={made_up}"),
            format!("  \"password\": \"{made_up}\","),
            format!("curl -H 'Authorization: Bearer {made_up}' https://a.org"),
            format!("[\"sk-{made_up}\"]"),
            format!("(ghp_{made_up})"),
            format!("DB_PASSWORD: '{made_up}'"),
            "git clone https://me:hunter2@a.org/b".into(),
            "-----BEGIN PRIVATE KEY-----".into(),
            "DB_PASSWORD=abc".into(),
            "x=API_KEY=hunter2 npm test".into(),
            "a?b=1&password=hunter2".into(),
            "{\\\"password\\\": \\\"hunter2\\\"}".into(),
            "password: hunter2".into(),
            "mysql --password hunter2 shop".into(),
            "\"args\": [\"--token\",\"hunter2\"]".into(),
            "password = hunter2 # prod".into(),
            "password = abc # prod".into(),
            "password: hunter2 # prod".into(),
            "password: hunter2 is the old one".into(),
            "curl -H 'X-Api-Key: abc123' https://a.org".into(),
            "const password: string = \"hunter2\"".into(),
            "password: str = \"hunter2\"".into(),
            "let token: Option<&str> = \"hunter2\";".into(),
            "password := \"hunter2\"".into(),
            "{ :password => 'hunter2' }".into(),
            "password: hunter2hunter2 host=$HOST".into(),
            "password: 'hunter2' debug=true".into(),
        ] {
            assert_eq!(without_key(&format!("before\n{line}\nand after")), format!("before\n{LEFT_OUT}\nand after"), "{line}");
        }
        for line in ["Never print a password.", "const token = readToken(file)", "API_KEY=$API_KEY npm test", "Authorization: Bearer ${TOKEN}", "The key: ask Dana", "(password: string) => check(password)", "let token: String = read(file);", "if token == null", "tests: 12 passed", "sk-learn", "https://a.org/b?page=2",
            "function login(password: string)", "maxTokens: 4096", "Use --token to sign in", "gh auth --token TOKEN", "a --key \"$KEY\"", "API_KEY=YOUR_KEY"] {
            assert_eq!(without_key(line), line);
        }
        // A key of many lines, whole, cut off, and in a quote. A sentence that names one takes nothing else away.
        let body = "MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7".to_string();
        for kind in ["PRIVATE KEY-----", "RSA PRIVATE KEY-----", "OPENSSH PRIVATE KEY-----", "PGP PRIVATE KEY BLOCK-----"] {
            for (open, last) in [("", format!("{body}\nQ7==\n-----END {kind}\n")), ("", format!("{body}\nQ7==\n\n")), ("> ", format!("> {body}\n"))] {
                let clean = without_key(&format!("before\n{open}-----BEGIN {kind}\n{open}{body}\n{last}And after it."));
                assert!(clean.starts_with("before\n") && clean.ends_with("\nAnd after it.") && !clean.contains("MII") && !clean.contains("Q7"), "{clean}");
            }
        }
        // With lines before the key itself, and cut off.
        for heads in ["Proc-Type: 4,ENCRYPTED\nDEK-Info: AES-128-CBC,AB12\n\n", "Version: GnuPG v2\n\n", "Version: 2\nComment: one key of many\n"] {
            for open in ["", "> "] {
                let clean = without_key(&format!("before\n-----BEGIN RSA PRIVATE KEY-----\n{heads}{body}\nQ7==\n\nAnd after it.").replace('\n', &format!("\n{open}")));
                assert!(clean.starts_with("before\n") && clean.ends_with("And after it.") && !clean.contains("MII") && !clean.contains("Q7"), "{clean}");
            }
        }
        assert!(without_key("Look for -----BEGIN PRIVATE KEY----- in files.\nThen run the tests.").ends_with("\nThen run the tests."));
        // In an item, wherever it stands.
        let one = item("a", "control", &[("on", json!({ "effect": "run", "target": format!("a --key={made_up}") })), ("set", json!({ "password": "x", "effort": "low" })), ("say", json!(["a", { "program": format!("TOKEN={made_up} a") }]))]);
        assert!(one.matches(LEFT_OUT).count() == 3 && !one.contains(&made_up) && !one.contains("\"x\"") && one.contains("low"), "{one}");
        // Half of a key at the place where a long result is cut.
        assert!(!cut(&format!("{} sk-{made_up}", "x".repeat(RESULT - 12))).contains("sk-"));
    }
}
