//! Advisory only. A project describes one question. The operator chooses the service.
//! The read-only reviewer below never obtains a model account.
use advisory_eval as eval;
use eval::snapshot::{self, Snapshot, Stage};
use eval::{Account, Answer, Service, Status, Subject, Trial};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::io::Read;
use std::path::{Path, PathBuf};

const USAGE: &str = "usage: gal eval --plan PATH [--stage STAGE] [--base SHA --head SHA]
                [--provider own|hosted --send] [--trial NAME]

Preview by default. Run from the repository root. Read the plan from the base.
Use manual, agent-finish or pre-commit locally. For pre-push, ci, pull-request
and scheduled, give both full commit IDs. Output is one advisory JSON record.
See docs/eval.md for provider settings. Native checks still run separately.";
const REVIEW: &str = "usage: gal review --base SHA --head SHA < result.json

Read a saved evaluation from a trusted job and check the exact base and head.
Print a Markdown summary. No model request, credential or write is needed.";

type Result<T> = std::result::Result<T, &'static str>;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Plan {
    version: u8,
    rule: String,
    owner: String,
    decide: serde_json::Value,
    paths: Vec<String>,
    stages: Vec<String>,
}
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Record {
    version: u8,
    plan: String,
    rule: String,
    owner: String,
    stage: String,
    base: String,
    head: String,
    paths: Vec<String>,
    policy: String,
    evidence: Option<String>,
    provider: Option<Service>,
    model: Option<String>,
    trial: String,
    submission: Option<String>,
    reused: bool,
    answer: Answer,
}

fn args(words: Vec<String>, allowed: &[&str]) -> Result<BTreeMap<String, String>> {
    let mut args = BTreeMap::new();
    let mut words = words.into_iter();
    while let Some(key) = words.next() {
        if !allowed.contains(&key.as_str()) || args.contains_key(&key) {
            return Err("Unknown or repeated option.");
        }
        let value = if key == "--send" {
            String::new()
        } else {
            words
                .next()
                .filter(|s| !s.is_empty() && !s.starts_with("--"))
                .ok_or("Missing option value.")?
        };
        args.insert(key, value);
    }
    Ok(args)
}
fn profile(provider: Service) -> &'static str {
    match provider {
        Service::Own => "GAL_EVAL_OWN",
        Service::Hosted => "GAL_EVAL_HOSTED",
    }
}
fn setting(provider: Service, field: &str) -> Option<String> {
    std::env::var(format!("{}_{field}", profile(provider))).ok()
}
fn account(provider: Service) -> Option<Account> {
    Account::new(
        provider,
        &setting(provider, "URL")?,
        setting(provider, "KEY").unwrap_or_default(),
        setting(provider, "MODEL")?,
    )
}
// Never let the evaluated change supply reservations or cached answers. Resolve
// the existing prefix too, since the last directories may not yet exist.
fn state() -> Option<PathBuf> {
    let path = std::env::var_os("GAL_EVAL_STATE")
        .map(PathBuf::from)
        .or_else(|| {
            std::env::var_os("HOME").map(|home| PathBuf::from(home).join(".local/state/gal/evals"))
        })?;
    if !path.is_absolute() || path.components().any(|p| p == std::path::Component::ParentDir) {
        return None;
    }
    let root = Path::new(".").canonicalize().ok()?;
    if path.starts_with(&root) {
        return None;
    }
    for prefix in path.ancestors() {
        match prefix.symlink_metadata() {
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
            Err(_) => return None,
            Ok(_) => {
                let dir = prefix.canonicalize().ok()?;
                if !dir.is_dir() || dir.starts_with(&root) {
                    return None;
                }
                return Some(dir.join(path.strip_prefix(prefix).ok()?));
            }
        }
    }
    None
}

fn policy(snap: &Snapshot, path: &str) -> Result<(Plan, String)> {
    let text = snap
        .policy(path)
        .ok_or("Commit a reviewed plan on the base first. Use its exact relative path.")?;
    let p: Plan =
        toml::from_str(&text).map_err(|_| "Invalid evaluation plan. See docs/eval.md.")?;
    if p.version != 1
        || !eval::label(&p.rule, 100)
        || !eval::label(&p.owner, 100)
        || crate::form::judged(&p.decide).is_none_or(|s| s.len() > 4096)
        || p.stages.iter().any(|s| Stage::parse(s).is_none())
        || !(1..=16).contains(&p.paths.len())
        || p.paths.iter().enumerate().any(|(i, name)| {
            !snapshot::safe_path(name) || p.paths[..i].contains(name) || name == path
        })
    {
        return Err("Unsupported plan. Check the judge, stages, rule, owner and exact paths.");
    }
    Ok((p, eval::digest(text)))
}

fn subject(snap: &Snapshot, p: &Plan, policy: &str) -> Option<Subject> {
    let (head, files) = snap.collect(&p.paths)?;
    Some(Subject {
        rule: p.rule.clone(),
        owner: p.owner.clone(),
        question: crate::form::judged(&p.decide)?.into(),
        base: snap.base.clone(),
        head,
        policy: policy.into(),
        files,
    })
}
fn assess(words: Vec<String>) -> Result<Record> {
    let opts = args(
        words,
        &[
            "--plan",
            "--stage",
            "--provider",
            "--send",
            "--trial",
            "--base",
            "--head",
        ],
    )?;
    let get = |key: &str| opts.get(key).map(String::as_str);
    let path = get("--plan").ok_or("Supply --plan.")?;
    let name = get("--stage").unwrap_or("manual");
    let stage = Stage::parse(name).ok_or("Unknown stage.")?;
    let provider = match get("--provider") {
        Some("own") => Some(Service::Own),
        Some("hosted") => Some(Service::Hosted),
        None if !opts.contains_key("--send") => None,
        _ => return Err("Choose exactly one provider with --provider own or --provider hosted."),
    };
    let send = opts.contains_key("--send");
    let trial = get("--trial").unwrap_or("default");
    if !eval::label(trial, 64) {
        return Err("Invalid trial name.");
    }
    let open = || Snapshot::open(Path::new("."), stage, get("--base"), get("--head"));
    let snap =
        open().ok_or("Unavailable Git comparison. Check stage, repository root, base and head.")?;
    let (p, hash) = policy(&snap, path)?;
    let mut record = Record {
        version: 1,
        plan: path.into(),
        rule: p.rule.clone(),
        owner: p.owner.clone(),
        stage: name.into(),
        base: snap.base.clone(),
        head: snap.head.clone(),
        paths: p.paths.clone(),
        policy: hash,
        evidence: None,
        provider,
        model: provider
            .and_then(|s| setting(s, "MODEL"))
            .filter(|s| eval::label(s, 160)),
        trial: trial.into(),
        submission: None,
        reused: false,
        answer: Answer::stop(Status::Skipped, "This stage is disabled."),
    };
    if !p.stages.iter().any(|s| s == name) {
        return Ok(record);
    }
    let Some(work) = subject(&snap, &p, &record.policy) else {
        record.answer = Answer::stop(
            Status::Insufficient,
            "Missing, deleted or unreadable context. No files sent.",
        );
        return Ok(record);
    };
    record.head = work.head.clone();
    record.evidence = Some(work.evidence());
    let changed = work
        .files
        .iter()
        .any(|f| f.before.as_ref() != Some(&f.after));
    let service = provider.unwrap_or(Service::Own); // A preview never opens an account.
    let selected = if send && changed {
        account(service)
    } else {
        None
    };
    let state = if selected.is_some() {
        state().ok_or("Choose a trusted absolute GAL_EVAL_STATE outside the repository.")?
    } else {
        PathBuf::new()
    };
    let valid = || {
        open().is_some_and(|now| {
            now == snap
                && subject(&now, &p, &record.policy)
                    .is_some_and(|s| s.evidence() == work.evidence())
        })
    };
    if send && changed && !valid() {
        return Err("Snapshot changed before submission. Run a fresh preview.");
    }
    let result = Trial {
        service,
        account: selected.as_ref(),
        consent: send,
        enabled: changed,
        state: &state,
        name: trial,
    }
    .run(&work);
    record.submission = result.id;
    record.reused = result.reused;
    record.answer = if send && changed && !valid() {
        Answer::stop(
            Status::Insufficient,
            "Snapshot changed during the trial. The old answer is withheld.",
        )
    } else {
        result.answer
    };
    Ok(record)
}

pub fn run(words: Vec<String>) -> i32 {
    if words == ["--help"] || words == ["-h"] {
        println!("{USAGE}");
        return 0;
    }
    match assess(words) {
        Ok(record) => {
            println!("{}", serde_json::to_string(&record).unwrap());
            if record.answer.status == Status::Unavailable {
                2
            } else {
                0
            }
        }
        Err(why) => {
            eprintln!("gal eval: {why}\n{USAGE}");
            2
        }
    }
}

fn render(words: Vec<String>) -> Result<String> {
    let opts = args(words, &["--base", "--head"])?;
    let base = opts.get("--base").ok_or("Supply --base.")?;
    let head = opts.get("--head").ok_or("Supply --head.")?;
    let mut bytes = Vec::new();
    std::io::stdin()
        .lock()
        .take(32769)
        .read_to_end(&mut bytes)
        .map_err(|_| "Cannot read the record.")?;
    if bytes.len() > 32768 {
        return Err("Oversized record.");
    }
    let r: Record = serde_json::from_slice(&bytes).map_err(|_| "Invalid evaluation record.")?;
    if r.version != 1
        || !eval::current(&r.base, &r.head, base, head)
        || !matches!(
            Stage::parse(&r.stage),
            Some(Stage::Ci | Stage::PrePush | Stage::PullRequest | Stage::Scheduled)
        )
    {
        return Err("Stale or incompatible record. Check both revisions.");
    }
    let snap = Snapshot::open(Path::new("."), Stage::PullRequest, Some(base), Some(head))
        .ok_or("Missing revisions.")?;
    let (p, hash) = policy(&snap, &r.plan)?;
    if r.policy != hash || r.paths != p.paths || r.owner != p.owner || r.rule != p.rule {
        return Err("Record does not match the trusted plan.");
    }
    let mut output = format!(
        "### GAL Review · advisory\n\n    {} ({})\n    {} -> {}\n",
        r.rule, r.owner, base, head
    );
    let answer = &r.answer;
    let s = match answer.status {
        Status::Skipped => "Skipped. No assessment.",
        Status::Preview => "Preview. No assessment.",
        Status::Unavailable => "Provider unavailable. No assessment.",
        Status::Insufficient => "Insufficient evidence. Ask the owner for context.",
        Status::Clear | Status::Finding => {
            let work = subject(&snap, &p, &hash).ok_or("Required evidence is unavailable.")?;
            if !p.stages.contains(&r.stage)
                || r.evidence != Some(work.evidence())
                || !answer.valid(&work.files)
                || r.provider.is_none()
                || r.submission.is_none()
                || !work
                    .files
                    .iter()
                    .any(|f| f.before.as_ref() != Some(&f.after))
            {
                return Err("Unverified evaluation context.");
            }
            if answer.status == Status::Finding {
                "Finding"
            } else {
                "No finding"
            }
        }
    };
    output.push_str(&format!("    {s}\n"));
    if matches!(answer.status, Status::Clear | Status::Finding) {
        if let (Some(path), Some(line)) = (&answer.path, answer.line) {
            output.push_str(&format!("    {path}:{line}\n"));
        }
        output.push_str(&format!("    {}\n", answer.reason));
        if let Some(fix) = &answer.suggestion {
            output.push_str(&format!("    Suggested change: {fix}\n"));
        }
    }
    Ok(output)
}

/// Only consumes a trusted evaluation record. Never submits a model request.
pub fn review(words: Vec<String>) -> i32 {
    if words == ["--help"] || words == ["-h"] {
        println!("{REVIEW}");
        return 0;
    }
    match render(words) {
        Ok(md) => {
            print!("{md}");
            0
        }
        Err(why) => {
            eprintln!("gal review: {why}\n{REVIEW}");
            2
        }
    }
}
