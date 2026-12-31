//! `gal send`: what your team sees. The report of the files goes to the configurations API, who decided each rule to the governance API, and what the last
//! try saw to the enforcements API. Names, answers, owners and dates, and never the text of a file.

use crate::scan::project;
use crate::table::clean;
use crate::walk::{walk, Limits};
use crate::{apply, company, follow, form, record, report, trial, watch};
use serde_json::{json, Value};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime};

const USAGE: &str = "usage: gal send [FOLDER] [--to ADDRESS] [--show | --keep | --stop]

Sends to your team's services, so that the web app can show it: the report of gal scan, who
decided each rule and until when, what the last gal try saw, when each agent last asked gal,
was refused something, and by which rules, or worked without asking. Those are names, answers,
owners, dates, times, your rules as gal try names them, and what this computer calls itself. If it
follows the rules of a company, their number and last day go too. No other text of a file is sent.

  --to ADDRESS  one address for all three services. Without it GAL_URL names one for all,
                GAL_GOVERNANCE_URL and GAL_ENFORCEMENTS_URL name those two on their own, and
                otherwise the services on this computer are meant: ports 8411, 8413 and 8412.
  --show        print what it would send, one JSON object to a line, and send nothing
  --keep        send it now, and again while your agents work here, every ten minutes at most
  --stop        stop that

A service that asks for a token takes it from GAL_TOKEN.";

pub fn run(args: Vec<String>) -> i32 {
    let (mut folder, mut to, mut show, mut keep, mut stop, mut again) = (None, None, false, false, false, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--to" => to = args.next(),
            "--show" => show = true,
            "--keep" => keep = true,
            "--stop" => stop = true,
            // `again` starts it this way.
            "--again" => again = true,
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal send: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    let folder: PathBuf = folder.unwrap_or_else(|| ".".into());
    if u8::from(show) + u8::from(keep) + u8::from(stop) > 1 {
        eprintln!("gal send: --show, --keep and --stop don't go together");
        return 2;
    }
    // The agents name the project's folder in full, so this does too.
    let note = std::env::current_dir().ok().and_then(|here| kept(&follow::real(&here.join(&folder))));
    if keep || stop {
        let done = note.clone().ok_or("there is no home folder to keep this in".into()).and_then(|file| if keep { remember(&file, to.as_deref()) } else { forget(&file) });
        if let Err(why) = done.and_then(|text| say(text)) {
            eprintln!("gal send: {why}.");
            return 1;
        }
        if stop {
            return 0;
        }
    }
    let mut missing = Vec::new();
    if let Err(why) = send(&folder, to.as_deref(), show, &mut missing) {
        missing.push(why);
    }
    if let Some(file) = note.filter(|_| keep || again).map(|f| f.with_extension("problem")) {
        let _ = if missing.is_empty() { std::fs::remove_file(file) } else { std::fs::write(file, missing.join("; ")) };
    }
    for why in &missing {
        eprintln!("gal send: {why}.");
    }
    i32::from(!missing.is_empty())
}

/// What the sending needs, and nothing else of the environment.
const NEEDS: [&str; 5] = ["GAL_URL", "GAL_GOVERNANCE_URL", "GAL_ENFORCEMENTS_URL", "GAL_TOKEN", "GAL_COMPUTER"];
/// So long after the last time it is sent again.
const PAUSE: Duration = Duration::from_secs(600);

/// Where it stands that a project's reports go out by themselves. It can hold a key, so it lies outside the project, and only this person can read it.
fn kept(root: &Path) -> Option<PathBuf> {
    Some(follow::histories()?.with_file_name("keep").join(record::sum(&root.to_string_lossy())))
}

fn remember(file: &Path, to: Option<&str>) -> Result<&'static str, String> {
    let set: Vec<(&str, String)> = NEEDS.iter().filter_map(|n| Some((*n, std::env::var(n).ok().filter(|v| !v.is_empty())?))).collect();
    let wrong = |e: std::io::Error| format!("{}: {}", file.display(), e.kind());
    std::fs::create_dir_all(file.parent().unwrap_or(Path::new("."))).map_err(wrong)?;
    // A new file each time, so that nobody who had the old one open sees the key.
    let new = file.with_extension("new");
    let _ = std::fs::remove_file(&new);
    let mut open = std::fs::OpenOptions::new();
    open.write(true).create_new(true);
    #[cfg(unix)]
    std::os::unix::fs::OpenOptionsExt::mode(&mut open, 0o600);
    open.open(&new).and_then(|mut f| f.write_all(json!({ "to": to, "set": set }).to_string().as_bytes())).and_then(|()| std::fs::rename(&new, file)).map_err(wrong)?;
    Ok("From now on this goes out by itself while your agents work here, every ten minutes at most. To end it: gal send --stop\n")
}

fn forget(file: &Path) -> Result<&'static str, String> {
    let _ = std::fs::remove_file(file.with_extension("problem"));
    match std::fs::remove_file(file) {
        Ok(()) => Ok("Nothing goes out by itself any more."),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok("Nothing went out by itself."),
        Err(e) => Err(format!("{}: {}", file.display(), e.kind())),
    }
}

/// Sends the reports of this project again, if a person asked for that and the last time is long enough ago. The agent doesn't wait for it.
pub fn again(root: &Path) {
    let Some(file) = kept(root).filter(|f| f.metadata().and_then(|m| m.modified()).is_ok_and(|t| t.elapsed().is_ok_and(|ago| ago > PAUSE))) else { return };
    let Some(all) = std::fs::read_to_string(&file).ok().and_then(|t| serde_json::from_str::<Value>(&t).ok()) else { return };
    // Whoever comes next sees the new time, and doesn't start another one.
    if std::fs::File::options().append(true).open(&file).and_then(|f| f.set_modified(SystemTime::now())).is_err() {
        return;
    }
    let Ok(gal) = std::env::current_exe() else { return };
    let mut to = Command::new(gal);
    to.args(["send", "--again"]).args(all["to"].as_str().iter().flat_map(|a| ["--to", a])).arg(root);
    for name in NEEDS {
        to.env_remove(name);
    }
    to.envs(all["set"].as_array().into_iter().flatten().filter_map(|one| Some((one[0].as_str()?, one[1].as_str()?))));
    to.stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
    // Of its own, so that it can finish when the agent ends.
    #[cfg(unix)]
    std::os::unix::process::CommandExt::process_group(&mut to, 0);
    let _ = to.spawn();
}

/// Why the last report that should have gone out by itself didn't arrive.
pub fn problem(root: &Path) -> Option<String> {
    std::fs::read_to_string(kept(root).filter(|f| f.exists())?.with_extension("problem")).ok()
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
    let this = computer();
    let (path, mut report) = (format!("/v1/projects/{id}"), json!(scan));
    // A pipeline's runner has a new hostname each time, and every new name is one more report that the project keeps.
    let pipeline = std::env::var_os("GAL_COMPUTER").is_none() && std::env::var("CI").is_ok_and(|ci| !matches!(ci.as_str(), "" | "false"));
    if let Ok((_, called)) = &this {
        report["computer"] = json!(if pipeline { "pipeline" } else { called.as_str() });
    }
    // A service that is older than this gal refuses a field that it doesn't know, so it gets the report without it.
    let sent = put(&configurations, &path, &report);
    let older = this.is_ok() && sent.as_ref().is_err_and(|why|
        why.starts_with(&format!("{configurations} answered 400: ")) && why.contains("unknown field \"computer\""));
    if older {
        put(&configurations, &path, &json!(scan))?;
    } else {
        sent?;
    }
    let names = if older || this.is_err() { "The names of files and the answers" } else { "The names of files, the answers and this computer's name" };
    told(&format!("Sent {name}: {} to fix.\n{names} went to {configurations}, and no text of a file.", scan.fixes.len()))?;

    let (computer, called) = this?;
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
    let decision = |(item, verdict): &(&form::Item, &Value), rule| {
        let mut one = json!({"rule": rule, "verdict": verdict.as_str().unwrap_or("program"), "owner": item.owner, "until": item.until});
        if let Some(number) = &item.r#ref {
            one["ref"] = json!(number);
        }
        one
    };
    let decisions: Vec<Value> = decided.iter().zip(rules).map(|(one, rule)| decision(one, rule)).collect();
    let body = json!({"schema": 1, "project": name, "computer": called, "decisions": decisions});
    match put(&address(to, "GAL_GOVERNANCE_URL", 8413), &format!("/v1/decisions/{id}"), &body) {
        Ok(()) => told(&format!("Sent who decided: {}, with owners and dates, from {called}.", apply::count(decisions.len(), "rule")))?,
        Err(why) => missing.push(format!("who decided wasn't sent: {why}")),
    }
    let of = trial::sum_of(&root, &text);
    let proof = trial::proof(&root, &of, &name, &called);
    let watch: Vec<Value> = watch::watched(&root)
        .iter()
        .map(|w| {
            let mut one = json!({"id": w.agent.id(), "name": w.agent.name(), "asked": w.asked, "refused": w.refused, "refusals": w.refusals, "alone": w.quiet()});
            if !w.which.is_empty() {
                one["which"] = w.which.iter().map(|(at, rules)| json!({"at": at, "rules": rules})).collect();
            }
            one
        })
        .collect();
    if proof.is_none() {
        told("Nobody has tried these rules here yet, so nobody knows whether they hold: gal try.")?;
        if watch.is_empty() {
            return Ok(());
        }
    }
    let sent = if proof.is_some() { "what the last try saw" } else { "when the agents last asked gal" };
    let mut body = proof.unwrap_or_else(|| json!({"schema": 1, "project": name, "computer": called, "rules": of, "tried": "", "agents": [], "rows": []}));
    body["watch"] = json!(watch);
    let (enforcements, path) = (address(to, "GAL_ENFORCEMENTS_URL", 8412), format!("/v1/proofs/{id}/{computer}"));
    let mut answer = put(&enforcements, &path, &body);
    // A service from before the list of what was refused takes no report that has it, so it gets the report without.
    let older = answer.as_ref().is_err_and(|why| why.contains("unknown field \"which\""));
    if older {
        body["watch"].as_array_mut().into_iter().flatten().filter_map(Value::as_object_mut).for_each(|w| drop(w.remove("which")));
        answer = put(&enforcements, &path, &body);
    }
    match answer {
        Ok(()) => told(&format!("Sent {sent} on {called}.{}", if older { " This service is older, so it has no list of what was refused." } else { "" }))?,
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

/// What the service says about its refusal. A page in HTML comes from somebody on the way, and says nothing to a person here.
fn why(answer: ureq::Response) -> String {
    let (kind, mut said) = (answer.content_type().to_string(), String::new());
    let read = answer.into_reader().take(4000).read_to_string(&mut said);
    let text = match kind.as_str() {
        "application/json" => serde_json::from_str::<Value>(&said).ok().and_then(|v| v["error"].as_str().map(String::from)),
        "text/plain" => Some(said),
        _ => None,
    };
    let text = clean(text.unwrap_or_default().trim());
    if read.is_err() || text.is_empty() { String::new() } else { format!(": {}", text.chars().take(300).collect::<String>()) }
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
        Err(ureq::Error::Status(code, answer)) => Err(format!("{to} answered {code}{}", why(answer))),
        Err(_) => Err(format!("no service answers at {to}. Start one with make run in products/gal, or name yours with --to")),
    }
}
