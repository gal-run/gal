//! `gal send`: what your team sees. The report of the files goes to the configurations API, who decided each rule to the governance API, and what the last
//! try saw to the enforcements API. Names, answers, owners and dates, and never the text of a file.

use crate::scan::project;
use crate::walk::{walk, Limits};
use crate::{apply, company, follow, form, record, report, trial};
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Duration;

const USAGE: &str = "usage: gal send [FOLDER] [--to ADDRESS] [--show]

Sends to your team's services, so that the web app can show it: the report of gal scan, who
decided each rule and until when, and what the last gal try saw. Those are names, answers,
owners, dates, your rules as gal try names them, and what this computer calls itself. If it
follows the rules of a company, their number and last day go too. No other text of a file is
sent.

  --to ADDRESS  one address for all three services. Without it GAL_URL names one for all,
                GAL_GOVERNANCE_URL and GAL_ENFORCEMENTS_URL name those two on their own, and
                otherwise the services on this computer are meant: ports 8411, 8413 and 8412.
  --show        print what it would send, one JSON object to a line, and send nothing

A service that asks for a token takes it from GAL_TOKEN.";

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut to, mut show) = (None, None, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--to" => to = args.next(),
            "--show" => show = true,
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal send: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let mut missing = Vec::new();
    if let Err(why) = send(&folder.unwrap_or_else(|| ".".into()), to.as_deref(), show, &mut missing) {
        missing.push(why);
    }
    for why in &missing {
        eprintln!("gal send: {why}.");
    }
    i32::from(!missing.is_empty())
}

/// Sends what there is. What one service doesn't take doesn't hold back what goes to the others.
fn send(folder: &Path, to: Option<&str>, show: bool, missing: &mut Vec<String>) -> Result<(), String> {
    let put = |to: &str, path: &str, body: &Value| if show { say(&json!({"path": path, "body": body}).to_string()) } else { put(to, path, &body.to_string()) };
    let told = |text: &str| if show { Ok(()) } else { say(text) };
    let cant = |e: std::io::Error| format!("can't read {}: {}", folder.display(), e.kind());
    let found = walk(folder, Limits::default()).map_err(cant)?;
    let name = project(folder);
    let scan = report::build(folder, name.clone(), &found.files, &[], std::env::var_os("PATH").as_deref());
    // A project's name is the last part of the address, so it may hold only what an address takes as it is.
    let id: String = name.chars().map(|c| if c.is_ascii_alphanumeric() || "-_.".contains(c) { c } else { '-' }).collect();
    // `.github` is a project like any other, but a name with a dot in front is a hidden file.
    let id = id.strip_prefix('.').map_or(id.clone(), |rest| format!("_{rest}"));
    let configurations = address(to, "GAL_URL", 8411);
    put(&configurations, &format!("/v1/projects/{id}"), &json!(scan))?;
    told(&format!("Sent {name}: {} to fix.\nThe names of files and the answers went to {configurations}, and no text of a file.", scan.fixes.len()))?;

    let (computer, called) = computer()?;
    if let Some(set) = company::told(&called) {
        match put(&configurations, &format!("/v1/computers/{computer}"), &set) {
            Ok(()) if set["problem"] == "" => told(&format!("Sent whose rules {called} follows: {}, number {}.", set["name"].as_str().unwrap_or_default(), set["number"]))?,
            Ok(()) => told(&format!("Sent that your company's rules don't count on {called} now. What to do: gal join"))?,
            Err(why) => missing.push(format!("whose rules this computer follows wasn't sent: {why}")),
        }
    }

    let root = folder.canonicalize().map_err(cant)?;
    let text = match std::fs::read_to_string(root.join(form::FILE)) {
        Ok(text) => text,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(()),
        Err(e) => return Err(format!("{}: {}", form::FILE, e.kind())),
    };
    // As they are written: whether a date is over is for the governance API to say.
    let items = form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?;
    let decided: Vec<(&form::Item, &Value)> = items.iter().filter_map(|item| Some((item, item.then.get("decide")?))).collect();
    // Named by what it is about, without the answer: a refusal that becomes a question is one change of one rule.
    let about = |item| apply::label(item).split_once([' ', ',']).map_or("everything".into(), |(_, about)| about.trim_start().to_string());
    let rules = apply::unique(decided.iter().map(|(item, _)| about(item)));
    let decisions: Vec<Value> = decided.iter().zip(rules).map(|((item, verdict), rule)| json!({"rule": rule, "verdict": verdict.as_str().unwrap_or("program"), "owner": item.owner, "until": item.until})).collect();
    let body = json!({"schema": 1, "project": name, "computer": called, "decisions": decisions});
    match put(&address(to, "GAL_GOVERNANCE_URL", 8413), &format!("/v1/decisions/{id}"), &body) {
        Ok(()) => told(&format!("Sent who decided: {}, with owners and dates, from {called}.", apply::count(decisions.len(), "rule")))?,
        Err(why) => missing.push(format!("who decided wasn't sent: {why}")),
    }
    let Some(proof) = trial::proof(&root, &record::sum(&text), &name, &called) else {
        return told("Nobody has tried these rules here yet, so nothing about what holds was sent: gal try.");
    };
    match put(&address(to, "GAL_ENFORCEMENTS_URL", 8412), &format!("/v1/proofs/{id}/{computer}"), &proof) {
        Ok(()) => told(&format!("Sent what the last try saw on {called}."))?,
        Err(why) => missing.push(format!("what holds wasn't sent: {why}")),
    }
    Ok(())
}

fn say(text: &str) -> Result<(), String> {
    println!("{text}");
    Ok(())
}

/// The address of one service: the one that was named, or the one on this computer.
fn address(to: Option<&str>, own: &str, port: u16) -> String {
    let set = |name: &str| std::env::var(name).ok().filter(|v| !v.is_empty());
    let named = to.map(String::from).or_else(|| set(own)).or_else(|| set("GAL_URL"));
    named.unwrap_or_else(|| format!("http://127.0.0.1:{port}")).trim_end_matches('/').to_string()
}

/// This computer: an id that is made up once, and the name that it calls itself.
fn computer() -> Result<(String, String), String> {
    let file = follow::histories().ok_or("there is no home folder to keep this computer's id in")?.with_file_name("computer");
    let id = match std::fs::read_to_string(&file) {
        Ok(id) if !id.trim().is_empty() => id.trim().into(),
        _ => {
            let id = trial::word();
            std::fs::create_dir_all(file.parent().unwrap_or(Path::new("."))).and_then(|()| std::fs::write(&file, &id)).map_err(|e| format!("{}: {}", file.display(), e.kind()))?;
            id
        }
    };
    let host = || Command::new("hostname").output().ok().map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string());
    let name = std::env::var("GAL_COMPUTER").ok().or_else(host).filter(|n| !n.is_empty()).unwrap_or_else(|| id.clone());
    Ok((id, name))
}

/// Sends one report. The token goes only where nobody on the way can read it.
fn put(to: &str, path: &str, body: &str) -> Result<(), String> {
    let token = std::env::var("GAL_TOKEN").ok().filter(|t| !t.is_empty());
    let agent = ureq::AgentBuilder::new().timeout(Duration::from_secs(20)).redirects(0).build();
    let mut request = agent.put(&format!("{to}{path}")).set("Content-Type", "application/json");
    // Read by the part that connects: http://localhost.example.com isn't this computer.
    let address = request.request_url().map_err(|_| format!("{to} isn't an address"))?;
    if token.is_some() && address.scheme() != "https" && !["127.0.0.1", "localhost", "[::1]", "::1"].contains(&address.host()) {
        return Err("the token would travel in the open: use an https address".into());
    }
    if let Some(token) = &token {
        request = request.set("Authorization", &format!("Bearer {token}"));
    }
    match request.send_string(body) {
        Ok(answer) if answer.status() < 300 => Ok(()),
        Ok(answer) => Err(format!("{to} answered {}", answer.status())),
        Err(ureq::Error::Status(401, _)) => Err(format!("{to} wants a token: set GAL_TOKEN")),
        Err(ureq::Error::Status(code, _)) => Err(format!("{to} answered {code}")),
        Err(_) => Err(format!("no service answers at {to}. Start one with make run in products/gal, or name yours with --to")),
    }
}
