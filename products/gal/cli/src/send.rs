//! `gal send`: the report goes to the service of your team. Names and answers only, never the text of a file.

use crate::report;
use crate::scan::project;
use crate::walk::{walk, Limits};
use std::path::PathBuf;
use std::time::Duration;

const USAGE: &str = "usage: gal send [FOLDER] [--to ADDRESS]

Sends the report of gal scan to your team's service, so that the web app can show it. The
report holds the names of files and the answers, never the text of a file.

  --to ADDRESS  the service. Default: GAL_URL, or http://127.0.0.1:8411

A service that asks for a token takes it from GAL_TOKEN.";

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut to) = (None, None);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--to" => to = args.next(),
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal send: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let folder = folder.unwrap_or_else(|| ".".into());
    let to = to.or_else(|| std::env::var("GAL_URL").ok()).unwrap_or_else(|| "http://127.0.0.1:8411".into());
    match send(&folder, to.trim_end_matches('/')) {
        Ok(text) => {
            println!("{text}");
            0
        }
        Err(why) => {
            eprintln!("gal send: {why}.");
            1
        }
    }
}

fn send(folder: &PathBuf, to: &str) -> Result<String, String> {
    let found = walk(folder, Limits::default()).map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let name = project(folder);
    let report = report::build(folder, name.clone(), &found.files, &[], std::env::var_os("PATH").as_deref());
    // A project's name is the last part of the address, so it may hold only what an address takes as it is.
    let id: String = name.chars().map(|c| if c.is_ascii_alphanumeric() || "-_.".contains(c) { c } else { '-' }).collect();
    let token = std::env::var("GAL_TOKEN").ok().filter(|t| !t.is_empty());
    let agent = ureq::AgentBuilder::new().timeout(Duration::from_secs(20)).redirects(0).build();
    let mut request = agent.put(&format!("{to}/v1/projects/{id}")).set("Content-Type", "application/json");
    // Read by the part that connects: http://localhost.example.com isn't this computer.
    let address = request.request_url().map_err(|_| format!("{to} isn't an address"))?;
    if token.is_some() && address.scheme() != "https" && !["127.0.0.1", "localhost", "[::1]", "::1"].contains(&address.host()) {
        return Err("the token would travel in the open: use an https address".into());
    }
    if let Some(token) = &token {
        request = request.set("Authorization", &format!("Bearer {token}"));
    }
    let body = serde_json::to_string(&report).map_err(|e| e.to_string())?;
    match request.send_string(&body) {
        Ok(answer) if answer.status() < 300 => Ok(format!("Sent {name}: {} to fix.\nThe names of files and the answers went to {to}, and no text of a file.", report.fixes.len())),
        Ok(answer) => Err(format!("{to} answered {}", answer.status())),
        Err(ureq::Error::Status(401, _)) => Err(format!("{to} wants a token: set GAL_TOKEN")),
        Err(ureq::Error::Status(code, _)) => Err(format!("{to} answered {code}")),
        Err(_) => Err(format!("no service answers at {to}. Start one with make run in products/gal, or name yours with --to")),
    }
}
