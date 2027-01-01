//! The actual commands, Git snapshots and a loopback model. No paid calls.
mod common;
use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");
const POLICY: &str = r#"
version = 1
rule = "setup-undo"
owner = "docs"
decide = { judge = "The instructions say how to undo setup." }
stages = ["manual", "agent-finish", "pre-commit", "pre-push", "ci", "pull-request", "scheduled"]
paths = ["guide.md","steps.md"]
"#;
struct Project {
    repo: TempDir,
    state: TempDir,
}
impl Project {
    fn new(policy: &str) -> Self {
        let p = Self {
            repo: tempfile::tempdir().unwrap(),
            state: tempfile::tempdir().unwrap(),
        };
        p.git(&["init", "-q", "-b", "main"]);
        p.write("plan.toml", policy);
        p.write("guide.md", "old");
        p.write("steps.md", "retained context");
        p.write("other.md", "unrelated document");
        p.commit();
        p
    }
    fn git(&self, args: &[&str]) -> String {
        let o = Command::new("git")
            .current_dir(self.repo.path())
            .args([
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
            ])
            .args(args)
            .output()
            .unwrap();
        assert!(o.status.success());
        String::from_utf8(o.stdout).unwrap().trim().to_owned()
    }
    fn commit(&self) -> String {
        self.git(&["add", "."]);
        self.git(&["commit", "-qm", "change"]);
        self.git(&["rev-parse", "HEAD"])
    }
    fn write(&self, path: &str, body: &str) {
        fs::write(self.repo.path().join(path), body).unwrap();
    }
    fn cli(&self) -> Command {
        let mut c = Command::new(BIN);
        c.env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("GAL_EVAL_STATE", self.state.path())
            .current_dir(self.repo.path());
        c
    }
    fn ask(&self, url: &str, stage: &str, extra: &[&str]) -> Output {
        self.cli()
            .args(["eval", "--plan", "plan.toml", "--stage", stage])
            .args(extra)
            .env("GAL_EVAL_OWN_URL", format!("{url}/v1/chat/completions"))
            .env("GAL_EVAL_OWN_KEY", "test-own")
            .env("GAL_EVAL_OWN_MODEL", "fixture")
            .env("GAL_EVAL_HOSTED_KEY", "unused-test")
            .output()
            .unwrap()
    }
    fn read(&self, base: &str, head: &str, data: &[u8]) -> Output {
        let mut cmd = self
            .cli()
            .args(["review", "--base", base, "--head", head])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        cmd.stdin.take().unwrap().write_all(data).unwrap();
        cmd.wait_with_output().unwrap()
    }
}
fn record(o: &Output) -> Value {
    let text = String::from_utf8_lossy(&o.stdout);
    assert!(
        !text.contains("test-own")
            && !text.contains("unused-test")
            && !text.contains("retained context")
    );
    serde_json::from_slice(&o.stdout)
        .unwrap_or_else(|_| panic!("{} {}", text, String::from_utf8_lossy(&o.stderr)))
}
fn reply() -> String {
    let msg = json!({"status":"finding","reason":"No undo step.","path":"guide.md","line":1,"suggestion":"Show the undo command."});
    let body = json!({"choices":[{"message":{"content":msg.to_string()},"finish_reason":"stop"}]})
        .to_string();
    format!("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}",body.len())
}
#[test]
fn never_store_answers_in_the_work_being_judged() {
    let p = Project::new(POLICY);
    p.write("guide.md", "new");
    let mut paths = vec![p.repo.path().join("state"), p.repo.path().join("../state")];
    #[cfg(unix)]
    {
        let alias = p.state.path().join("linked");
        std::os::unix::fs::symlink(p.repo.path(), &alias).unwrap();
        paths.push(alias.join("new/state"));
    }
    for path in paths {
        let o = p
            .cli()
            .env("GAL_EVAL_STATE", path)
            .env("GAL_EVAL_OWN_URL", "http://127.0.0.1:1/v1/chat/completions")
            .env("GAL_EVAL_OWN_MODEL", "fixture")
            .args(["eval", "--plan", "plan.toml", "--provider", "own", "--send"])
            .output()
            .unwrap();
        assert_eq!(o.status.code(), Some(2));
        assert!(String::from_utf8_lossy(&o.stderr).contains("outside the repository"));
        assert!(o.stdout.is_empty());
    }
    assert!(!p.repo.path().join("state").exists());
    assert!(!p.repo.path().join("new").exists());
}
#[test]
fn a_review_is_only_a_reader() {
    let p = Project::new(POLICY);
    let base = p.git(&["rev-parse", "HEAD"]);
    p.write("guide.md", "install");
    p.write("plan.toml", &POLICY.replace("steps.md", "other.md"));
    let head = p.commit();
    p.write("guide.md", "later");
    let later = p.commit();
    let (url, got) = common::says(1, reply());
    let opts = [
        "--base",
        &base,
        "--head",
        &head,
        "--provider",
        "own",
        "--send",
    ];
    let first = p.ask(&url, "ci", &opts);
    assert!(first.status.success(), "{:?}", first);
    let r = record(&first);
    assert_eq!(r["answer"]["status"], "finding");
    let requests = got.join().unwrap();
    assert!(requests[0].contains("retained context") && requests[0].contains("install"));
    assert!(requests[0].contains("Bearer test-own") && !requests[0].contains("unused-test"));
    assert!(!requests[0].contains("unrelated document") && !requests[0].contains("later"));
    for stage in ["pre-push", "scheduled", "pull-request"] {
        let same = record(&p.ask(&url, stage, &opts));
        assert_eq!(same["submission"], r["submission"]);
        assert_eq!(same["reused"], true);
    }
    let md = p.read(&base, &head, &first.stdout);
    assert!(md.status.success(), "{md:?}");
    let body = String::from_utf8(md.stdout).unwrap();
    assert!(body.contains("guide.md:1") && body.contains("Show the undo command."));
    for (b, h) in [(&head, &head), (&base, &later), (&head, &later)] {
        let stale = p.read(b, h, &first.stdout);
        assert_eq!(stale.status.code(), Some(2));
        assert!(stale.stdout.is_empty());
    }
    let mut changed = r.clone();
    changed["evidence"] = json!("other");
    assert!(!p
        .read(&base, &head, changed.to_string().as_bytes())
        .status
        .success());
    let mut bogus = r;
    bogus["answer"]["reason"] = json!("injected\n# Title");
    assert!(!p
        .read(&base, &head, bogus.to_string().as_bytes())
        .status
        .success());
}

#[test]
fn saved_and_staged_views_diverge() {
    let p = Project::new(POLICY);
    p.write("guide.md", "index-only");
    p.git(&["add", "guide.md"]);
    p.write("guide.md", "saved-only");
    let (url, got) = common::says(2, reply());
    let opts = ["--provider", "own", "--send"];
    let a = record(&p.ask(&url, "pre-commit", &opts));
    let b = record(&p.ask(&url, "agent-finish", &opts));
    let c = record(&p.ask(&url, "manual", &opts));
    assert_ne!(a["evidence"], b["evidence"]);
    assert_eq!(c["reused"], true);
    let asks = got.join().unwrap();
    assert!(asks[0].contains("index-only") && !asks[0].contains("saved-only"));
    assert!(asks[1].contains("saved-only") && !asks[1].contains("index-only"));
}

#[test]
fn no_implicit_provider_or_consent_or_change() {
    let p = Project::new(&POLICY.replace("\"pre-commit\",", ""));
    let run = |stage: &str, opts: &[&str]| p.ask("http://127.0.0.1:1", stage, opts);
    let opts = ["--provider", "own", "--send"];
    assert_eq!(record(&run("manual", &opts))["answer"]["status"], "skipped");
    p.write("guide.md", "install");
    p.git(&["add", "guide.md"]);
    assert_eq!(record(&run("manual", &[]))["answer"]["status"], "preview");
    assert_eq!(
        record(&run("pre-commit", &opts))["answer"]["status"],
        "skipped"
    );
    for args in [
        &["--send"][..],
        &["--provider", "invalid"],
        &["--provider", "own", "--provider", "hosted"],
        &["--head", "HEAD"],
    ] {
        assert_eq!(run("manual", args).status.code(), Some(2));
    }
    let down = run("manual", &["--send", "--provider", "hosted"]);
    assert_eq!(down.status.code(), Some(2));
    assert_eq!(record(&down)["answer"]["status"], "unavailable");
    fs::remove_file(p.repo.path().join("steps.md")).unwrap();
    assert_eq!(
        record(&run("manual", &opts))["answer"]["status"],
        "insufficient"
    );
    assert_eq!(p.state.path().read_dir().unwrap().count(), 0);
    assert_eq!(run("ci", &opts).status.code(), Some(2));
}

#[test]
fn refused_redirect_and_ambiguous_responses_stay_unavailable() {
    for http in ["HTTP/1.1 307 Temporary Redirect\r\nLocation: http://127.0.0.1:1/other\r\nContent-Length: 0\r\n\r\n",
                 "HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}",
                 "HTTP/1.1 403 Forbidden\r\nContent-Length: 8\r\n\r\ntest-own"]{
        let p=Project::new(POLICY);p.write("guide.md","install");
        let (url,got)=common::says(1,http.into());
        let opts=["--provider","own","--send"];
        let r=p.ask(&url,"manual",&opts);
        assert_eq!(r.status.code(),Some(2));assert_eq!(record(&r)["answer"]["status"],"unavailable");
        assert_eq!(got.join().unwrap().len(),1);
        assert_eq!(record(&p.ask(&url,"manual",&opts))["answer"]["status"],"unavailable");
    }
}
