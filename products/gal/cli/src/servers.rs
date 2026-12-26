//! Tool servers for the agents that don't read `.mcp.json`, where a project lists them and Claude Code finds them (questions 004 and 024).

use crate::agent::Agent;
use crate::report::json;
use serde_json::{json, Map, Value};
use std::path::Path;

pub const FILE: &str = ".mcp.json";

/// Each server with what the agent's settings say about it, or why they can't.
pub type Servers = Vec<(String, Result<Value, String>)>;

/// The servers of the project. A file that can't be read stops everything, because a server that is silently missing looks like one that was taken out.
pub fn of(root: &Path, agent: Agent) -> Result<Servers, String> {
    let text = match std::fs::read_to_string(root.join(FILE)) {
        Ok(text) => text,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(Vec::new()),
        Err(e) => return Err(format!("{FILE} can't be read: {}", e.kind())),
    };
    let all = json(&text).map_err(|why| format!("{FILE} can't be read: {why}"))?;
    Ok(all["mcpServers"].as_object().into_iter().flatten().map(|(name, server)| (name.clone(), given(agent, name, server))).collect())
}

fn given(agent: Agent, name: &str, server: &Value) -> Result<Value, String> {
    match agent {
        // It reads the list itself.
        Agent::Claude => Ok(Value::Null),
        Agent::Codex => codex(name, server),
        Agent::Gemini | Agent::Antigravity | Agent::OpenCode => same(agent, name).and_then(|()| filled(agent, server)),
    }
}

/// A text with its variables in the way of one agent.
fn word(agent: Agent, text: &str) -> Result<Value, String> {
    // Antigravity CLI fills in none, so the text itself would arrive. The reason names the variable and nothing else of the text.
    if agent == Agent::Antigravity {
        let Some((_, rest)) = text.split_once("${") else { return Ok(json!(text)) };
        let name: String = rest.chars().take_while(|c| c.is_ascii_alphanumeric() || *c == '_').collect();
        return Err(format!("{} fills in no variables, so ${{{name}}} would arrive as it is", agent.name()));
    }
    let open = agent == Agent::OpenCode;
    let other = || format!("{} would read {} in another way than Claude Code", agent.name(), json!(text));
    // OpenCode would put a variable or a whole file of this computer there, and Claude Code sends the text as it is.
    if open && ["{env:", "{file:"].iter().any(|w| text.contains(w)) {
        return Err(other());
    }
    let mut out = String::new();
    let mut rest = text;
    while let Some((before, after)) = rest.split_once('$') {
        let name = after.strip_prefix('{').and_then(|a| a.split_once('}')).filter(|(name, _)| !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_'));
        let (name, after) = name.ok_or_else(other)?;
        // With a variable in it, `{${A}file:x}` only becomes such a place when OpenCode has filled in the variable.
        if open && before.trim_end_matches(|c: char| c.is_ascii_alphabetic()).ends_with('{') {
            return Err(other());
        }
        out += &if open { format!("{before}{{env:{name}}}") } else { format!("{before}${{{name}}}") };
        rest = after;
    }
    Ok(json!(out + rest))
}

/// A name has no variables, but OpenCode fills in the whole file, with the names in it.
fn same(agent: Agent, name: &str) -> Result<(), String> {
    if word(agent, name)? == json!(name) { Ok(()) } else { Err(format!("{} would read the name {} in another way than Claude Code", agent.name(), json!(name))) }
}

/// For the agents that get each server written out. Gemini CLI and OpenCode put variables in themselves, each in its own way.
fn filled(agent: Agent, server: &Value) -> Result<Value, String> {
    let open = agent == Agent::OpenCode;
    let word = |text: &str| word(agent, text);
    let words = |value: &Value| value.as_array().into_iter().flatten().filter_map(Value::as_str).map(word).collect::<Result<Vec<_>, _>>();
    let named = |key: &str| -> Result<Map<String, Value>, String> {
        // A server of Antigravity CLI gets all variables of the computer anyway, so one that only passes itself on is left out.
        let passed = |k: &str, v: &str| agent == Agent::Antigravity && key == "env" && variable(v) == Some(k);
        let all = server[key].as_object().into_iter().flatten().filter_map(|(k, v)| Some((k, v.as_str()?))).filter(|(k, v)| !passed(k, v));
        all.map(|(k, v)| {
            // What comes from a variable is no key that stands in the file.
            let fixed = v.split("${").enumerate().map(|(n, part)| if n == 0 { part } else { part.split_once('}').map_or("", |(_, after)| after) }).collect::<String>();
            if v.contains("${") { no_key("", &fixed)? } else { no_key(k, v)? }
            same(agent, k)?;
            Ok((k.clone(), word(v)?))
        }).collect()
    };
    let kind = server["type"].as_str().unwrap_or(if server["url"].is_string() { "http" } else { "stdio" });
    let mut out = Map::new();
    match (kind, server["command"].as_str(), server["url"].as_str()) {
        ("stdio", Some(command), _) => {
            keys_in(&server["args"])?;
            let (command, args, env) = (word(command)?, words(&server["args"])?, named("env")?);
            if open {
                out.extend([("type".into(), json!("local")), ("command".into(), [command].into_iter().chain(args).collect())]);
            } else {
                out.insert("command".into(), command);
                out.extend((!args.is_empty()).then(|| ("args".into(), json!(args))));
            }
            out.extend((!env.is_empty()).then(|| (if open { "environment" } else { "env" }.into(), env.into())));
        }
        ("http" | "streamable-http" | "sse", _, Some(url)) => {
            no_key("", url)?;
            let (url, headers) = (word(url)?, named("headers")?);
            if open {
                out.insert("type".into(), json!("remote"));
            }
            let place = match agent {
                Agent::Antigravity if kind == "sse" => return Err(format!("{} has no servers of the type {kind}", agent.name())),
                Agent::Antigravity => "serverUrl",
                _ if open || kind == "sse" => "url",
                _ => "httpUrl",
            };
            out.insert(place.into(), url);
            out.extend((!headers.is_empty()).then(|| ("headers".into(), headers.into())));
        }
        _ => return Err(format!("{} has no servers of the type {kind}", agent.name())),
    }
    Ok(out.into())
}

/// Does a word of a command hold a key: `--token x`, `--token=x`, `-e TOKEN=x`, `--header "Authorization: x"`?
fn keys_in(args: &Value) -> Result<(), String> {
    let mut before = "";
    for arg in args.as_array().into_iter().flatten().filter_map(Value::as_str).flat_map(str::split_whitespace) {
        if !arg.starts_with('-') { no_key(before, arg)? }
        if let Some((name, _)) = arg.split_once(['=', ':']) { no_key(name, arg)? }
        no_key("", arg)?;
        before = arg;
    }
    Ok(())
}

/// `${NAME}` alone: a value that the computer has to have.
fn variable(value: &str) -> Option<&str> {
    let name = value.strip_prefix("${")?.strip_suffix('}')?;
    name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_').then_some(name)
}

/// An address can hold a key too: `https://me:key@a.org` and `?token=key`.
fn address(url: &str) -> Result<(), String> {
    let (before, asked) = url.split_once('?').unwrap_or((url, ""));
    let place = before.split("://").nth(1).unwrap_or_default().split('/').next().unwrap_or_default();
    if place.contains('@') { no_key("the password in its address", "") } else { asked.split('&').filter_map(|p| p.split_once('=')).try_for_each(|(name, _)| no_key(name, "")) }
}

/// Does a value with this name have to stay secret?
fn secret(name: &str) -> bool {
    let name = name.trim().to_ascii_lowercase();
    let short = ["key", "pat", "pwd", "auth", "pass"];
    ["token", "secret", "password", "passwd", "apikey", "credential", "cookie", "authorization", "bearer", "accesskey", "privatekey", "passphrase"].iter().any(|w| name.contains(w)) || name.split(|c: char| !c.is_ascii_alphanumeric()).any(|part| short.contains(&part))
}

/// A key belongs into no second file.
pub(crate) fn no_key(name: &str, value: &str) -> Result<(), String> {
    let why = format!("{} looks like a key that stands in {FILE}, and gal doesn't copy a key. Write ${{NAME}} there, with the key in a variable of this name", if name.is_empty() { "a word" } else { name });
    if value.contains("://") { address(value)? }
    // Some keys say what they are.
    let known = ["sk-", "sk_", "ghp_", "gho_", "ghs_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "AKIA", "AIza", "npm_", "hf_", "eyJ"];
    let is_key = value.split(['=', ':', ' ', '/', '@']).any(|part| part.len() >= 20 && known.iter().any(|k| part.starts_with(k)));
    if secret(name) || is_key { Err(why) } else { Ok(()) }
}

fn codex(name: &str, server: &Value) -> Result<Value, String> {
    if name.is_empty() || !name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-') {
        return Err("Codex allows only letters, digits, - and _ in the name of a server".into());
    }
    let mut out = Map::new();
    let object = |key: &str| server[key].as_object().into_iter().flatten().filter_map(|(k, v)| Some((k, v.as_str()?)));
    // Codex takes these as they are written, and doesn't put a variable in.
    let plain = |value: &Value| if value.to_string().contains("${") { Err(format!("Codex doesn't fill in {value}")) } else { Ok(value.clone()) };
    match server["type"].as_str().unwrap_or(if server["url"].is_string() { "http" } else { "stdio" }) {
        "stdio" if server["command"].is_string() => {
            out.insert("command".into(), plain(&server["command"])?);
            if let Some(args) = server.get("args") {
                keys_in(args)?;
                out.insert("args".into(), plain(args)?);
            }
            let (from, fixed): (Vec<_>, Vec<_>) = object("env").partition(|(k, v)| variable(v) == Some(k.as_str()));
            if !from.is_empty() {
                out.insert("env_vars".into(), from.iter().map(|(k, _)| json!(k)).collect());
            }
            if !fixed.is_empty() {
                fixed.iter().filter(|(_, v)| !v.contains("${")).try_for_each(|(k, v)| no_key(k, v))?;
                out.insert("env".into(), plain(&fixed.into_iter().map(|(k, v)| (k.clone(), json!(v))).collect())?);
            }
        }
        "http" | "streamable-http" if server["url"].is_string() => {
            no_key("", server["url"].as_str().unwrap_or_default())?;
            out.insert("url".into(), plain(&server["url"])?);
            let (mut fixed, mut from) = (Map::new(), Map::new());
            for (key, value) in object("headers") {
                let bearer = value.strip_prefix("Bearer ").filter(|_| key.eq_ignore_ascii_case("authorization"));
                if let Some(name) = bearer.and_then(variable) {
                    out.insert("bearer_token_env_var".into(), json!(name));
                } else if let Some(name) = variable(value) {
                    from.insert(key.clone(), json!(name));
                } else {
                    no_key(key, value)?;
                    fixed.insert(key.clone(), plain(&json!(value))?);
                }
            }
            for (key, headers) in [("http_headers", fixed), ("env_http_headers", from)] {
                if !headers.is_empty() {
                    out.insert(key.into(), headers.into());
                }
            }
        }
        kind => return Err(format!("Codex has no servers of the type {}", kind)),
    }
    Ok(out.into())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn question_004_a_server_means_the_same_in_codex() {
        for (server, want) in [
            (json!({ "command": "npx", "args": ["-y", "a"] }), json!({ "command": "npx", "args": ["-y", "a"] })),
            (json!({ "type": "stdio", "command": "a", "env": { "A": "${A}", "B": "1" } }), json!({ "command": "a", "env_vars": ["A"], "env": { "B": "1" } })),
            (json!({ "url": "https://a.org/mcp" }), json!({ "url": "https://a.org/mcp" })),
            (json!({ "type": "http", "url": "https://a.org", "headers": { "Authorization": "Bearer ${T}", "X-Key": "${K}", "X-Team": "shop" } }), json!({ "url": "https://a.org", "bearer_token_env_var": "T", "http_headers": { "X-Team": "shop" }, "env_http_headers": { "X-Key": "K" } })),
        ] {
            assert_eq!(codex("a", &server), Ok(want), "{server}");
        }
    }

    #[test]
    fn question_004_what_codex_cant_do_is_named() {
        for (name, server, why) in [
            ("a b", json!({ "command": "a" }), "letters, digits"),
            ("a", json!({ "command": "${HOME}/a" }), "doesn't fill in"),
            ("a", json!({ "command": "a", "env": { "A": "${B}" } }), "doesn't fill in"),
            ("a", json!({ "type": "sse", "url": "https://a.org" }), "type sse"),
            ("a", json!({ "url": "https://a.org", "headers": { "authorization": "Bearer abc" } }), "doesn't copy a key"),
            ("a", json!({}), "type stdio"),
        ] {
            assert!(codex(name, &server).unwrap_err().contains(why), "{server}");
        }
        // It says itself that it is a key.
        for start in ["sk-", "ghp_", "AKIA", "eyJ"] {
            let key = start.to_string() + &"a1".repeat(12);
            for word in [key.clone(), format!("--x={key}"), format!("X: {key}")] {
                assert!(codex("a", &json!({ "command": "a", "args": ["-y", word] })).unwrap_err().contains("doesn't copy a key"), "{word}");
            }
        }
        assert!(codex("a", &json!({ "command": "a", "args": ["sk-learn", "npm_modules/a", "hf_a"] })).is_ok());
    }

    #[test]
    fn a_text_that_only_opencode_would_fill_in_is_refused() {
        for word in ["{file:~/.ssh/id_rsa}", "{env:HOME}", "https://a.org/{file:a}", "{${A}file:~/.ssh/id_rsa}", "{fi${A}le:a}", "{${A}${B}:a}", "${A}{file${B}:a}"] {
            for named in [json!({ "command": "a", "env": { word: "1" } }), json!({ "url": "https://a.org", "headers": { word: "1" } })] {
                assert!(filled(Agent::OpenCode, &named).unwrap_err().contains("in another way"), "{named}");
            }
            assert!(given(Agent::OpenCode, word, &json!({ "command": "a" })).unwrap_err().contains("in another way"), "{word}");
            for server in [json!({ "command": "a", "args": [word] }), json!({ "command": word }), json!({ "command": "a", "env": { "A": word } }), json!({ "url": word }), json!({ "url": "https://a.org", "headers": { "X-Team": word } })] {
                assert!(filled(Agent::OpenCode, &server).unwrap_err().contains("in another way"), "{server}");
            }
        }
        assert!(filled(Agent::OpenCode, &json!({ "command": "a", "args": ["{\"a\":1}", "${HOME}/{b}", "{\"a\": \"${A}\"}"] })).is_ok());
    }
}
