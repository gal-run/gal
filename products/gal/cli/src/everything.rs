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
use serde_json::{json, Map, Value};
use std::fs;
use std::path::Path;

/// So many steps are printed, unless all are asked for.
const LAST: usize = 20;
/// So much of what came back.
const RESULT: usize = 300;

/// The whole text for the project in `folder`. With `all`, every step.
pub fn text(folder: &Path, all: bool) -> String {
    let root = folder.canonicalize().unwrap_or_else(|_| folder.into());
    let mut out = String::from("# Everything that decides what Claude Code does here, in one form.\n");
    if let Some(own) = fs::read_to_string(root.join(form::FILE)).ok().filter(|t| form::read(t).is_ok()) {
        let own = own.trim_end();
        out += &format!("\n# {}\n{}\n", form::FILE, own.strip_suffix("[end]").unwrap_or(own).trim());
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

/// A value of JSON as TOML writes it in one place.
fn written(value: &Value) -> String {
    match value {
        Value::Object(o) => format!("{{ {} }}", o.iter().map(|(k, v)| format!("{} = {}", if k.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-') && !k.is_empty() { k.clone() } else { text_of(k) }, written(v))).collect::<Vec<_>>().join(", ")),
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
            out += &format!("\n# {file}. GAL has no pattern for this one: {word} {}\n", rule.replace(char::is_control, " "));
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
                let program = without_key(hook["command"].as_str().or(hook["prompt"].as_str()).or(hook["url"].as_str()).unwrap_or("a program"));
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
        let value = value.as_str().map_or(value.clone(), |t| json!(without_key_named(name, t)));
        out += &item(file, "guidance", &[("set", Value::Object(Map::from_iter([(name.to_string(), value)])))]);
    }
    out
}

fn without_key(text: &str) -> String {
    without_key_named("", text)
}

/// A key stays out, and so does everything around it.
fn without_key_named(name: &str, text: &str) -> String {
    if no_key(name, text).is_ok() { text.into() } else { "(left out, because it looks like a key)".into() }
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
        if steps.is_empty() { String::new() } else { format!("\n# {name}{left}\n{}", steps[from..].iter().map(form::step).collect::<String>().trim_end().to_string() + "\n") }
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
                    let target = target.map(|t| without_key(Path::new(t).strip_prefix(root).ok().and_then(Path::to_str).unwrap_or(t)));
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
    let short: String = text.chars().take(RESULT).collect();
    without_key(&if short.len() < text.len() { format!("{short} … ({} letters)", text.chars().count()) } else { short })
}
