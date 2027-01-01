use super::*;
use snapshot::{Snapshot, Stage};
use std::process::Command;
use std::sync::{
    atomic::{AtomicUsize, Ordering},
    Arc, Barrier,
};

fn subject() -> Subject {
    Subject {
        rule: "setup".into(),
        owner: "docs".into(),
        question: "Can the reader undo the steps?".into(),
        base: "a".repeat(40),
        head: "b".repeat(40),
        policy: "p1".into(),
        files: vec![File {
            path: "guide.md".into(),
            before: Some("start".into()),
            after: "start\nundo".into(),
        }],
    }
}
fn provider(s: Service) -> Account {
    let (url, key) = match s {
        Service::Own => ("https://direct.invalid/v1/chat/completions", "alpha-test"),
        Service::Hosted => ("https://service.invalid/v1/chat/completions", "beta-test"),
    };
    Account::new(s, url, key.into(), "test-model".into()).unwrap()
}
fn completion(body: serde_json::Value) -> Vec<u8> {
    serde_json::to_vec(
        &json!({"choices":[{"finish_reason":"stop","message":{"content":body.to_string()}}]}),
    )
    .unwrap()
}
fn clear() -> Vec<u8> {
    completion(json!({"status":"clear","reason":"Includes the undo step."}))
}
fn trial<'a>(account: &'a Account, path: &'a Path) -> Trial<'a> {
    Trial {
        service: account.service,
        account: Some(account),
        state: path,
        name: "one",
        enabled: true,
        consent: true,
    }
}

#[test]
fn specification() {
    let mut count = 0;
    for line in include_str!("../tests/expected.txt").lines() {
        let bool_of = |s: &str| s.parse::<bool>().unwrap();
        match line.split_whitespace().collect::<Vec<_>>().as_slice() {
            ["route", p, e, c, a, r, want] => {
                let service = if *p == "own" {
                    Service::Own
                } else {
                    Service::Hosted
                };
                let output = match route(bool_of(e), bool_of(c), bool_of(a), bool_of(r), service) {
                    Route::Stop(status) => serde_json::to_value(status).unwrap(),
                    Route::Ask(provider) => serde_json::to_value(provider).unwrap(),
                };
                assert_eq!(output.as_str().unwrap(), *want, "route selection: {line}");
            }
            ["size", n, want] => assert_eq!(fits(n.parse().unwrap()), bool_of(want)),
            ["view", b, h, want] => assert_eq!(
                current(
                    "a",
                    "b",
                    if bool_of(b) { "a" } else { "c" },
                    if bool_of(h) { "b" } else { "c" }
                ),
                bool_of(want)
            ),
            ["admit", first, second] => {
                let d = tempfile::tempdir().unwrap();
                let run = || {
                    state::once(d.path(), "x", || Some(Answer::stop(Status::Clear, "OK"))).unwrap()
                };
                assert_eq!(!run().1, bool_of(first));
                assert_eq!(!run().1, bool_of(second));
            }
            _ => panic!("unexpected proof output"),
        }
        count += 1;
    }
    assert_eq!(count, 40);
}

#[test]
fn separate_accounts_same_question() {
    let d = tempfile::tempdir().unwrap();
    let mut bodies = vec![];
    for service in [Service::Own, Service::Hosted] {
        let p = provider(service);
        let mut t = trial(&p, d.path());
        let result = t.submit(&subject(), |a, body| {
            assert_eq!(a.service, service);
            if service == Service::Own {
                assert_eq!(a.key, "alpha-test");
                assert!(a.url.starts_with("https://direct.invalid/"));
            } else {
                assert_eq!(a.key, "beta-test");
                assert!(a.url.starts_with("https://service.invalid/"));
            }
            let raw = std::str::from_utf8(body).unwrap();
            assert!(raw.contains("undo") && !raw.contains("-test") && !raw.contains("policy"));
            bodies.push(body.to_vec());
            Some(clear())
        });
        assert_eq!(result.answer.status, Status::Clear);
        assert!(!result.reused);
        assert!(
            t.submit(&subject(), |_, _| panic!("duplicate request"))
                .reused
        );
        t.name = "two";
        let failed = t.submit(&subject(), |_a, _| None);
        assert_eq!(failed.answer.status, Status::Unavailable);
        assert_eq!(
            t.submit(&subject(), |_, _| panic!("retry after lost reply"))
                .answer
                .status,
            Status::Unavailable
        );
        t.name = "three";
        t.service = if service == Service::Own {
            Service::Hosted
        } else {
            Service::Own
        };
        assert_eq!(
            t.submit(&subject(), |_, _| panic!("cross-account request"))
                .answer
                .status,
            Status::Unavailable
        );
    }
    assert_eq!(bodies.len(), 2);
    assert_eq!(bodies[0], bodies[1]);
}

#[test]
fn selection_refusals() {
    let d = tempfile::tempdir().unwrap();
    let a = provider(Service::Own);
    let mut t = trial(&a, d.path());
    let never = |_: &Account, _: &[u8]| -> Option<Vec<u8>> { panic!("unauthorized HTTP request") };
    t.consent = false;
    assert_eq!(t.submit(&subject(), never).answer.status, Status::Preview);
    t.consent = true;
    t.enabled = false;
    assert_eq!(t.submit(&subject(), never).answer.status, Status::Skipped);
    t.enabled = true;
    let mut s = subject();
    s.files[0].after = "a".repeat(65536);
    assert_eq!(t.submit(&s, never).answer.status, Status::Insufficient);
    s.files.clear();
    assert_eq!(t.submit(&s, never).answer.status, Status::Insufficient);
    assert_eq!(d.path().read_dir().unwrap().count(), 0);
    for u in [
        "http://remote.invalid/chat/completions",
        "https://user@host/chat/completions",
        "https://host/chat/completions?key=x",
        "file:///chat/completions",
    ] {
        assert!(Account::new(Service::Own, u, "demo".into(), "test".into()).is_none());
    }
    let local = "http://127.0.0.1:8888/v1/chat/completions";
    assert!(Account::new(Service::Hosted, local, "demo".into(), "test".into()).is_none());
    assert!(Account::new(Service::Own, local, String::new(), "test".into()).is_some());
    assert!(Account::new(
        Service::Hosted,
        "https://service.invalid/chat/completions",
        String::new(),
        "test".into()
    )
    .is_none());
}

#[test]
fn malformed_messages_do_not_clear() {
    let rows = subject().files;
    for invalid in [
        json!({"status":"clear"}),
        json!({"status":"unknown","reason":"no"}),
        json!({"status":"clear","reason":"oops\n::error::"}),
        json!({"status":"finding","path":"elsewhere","line":1,"reason":"bad","suggestion":"revert"}),
        json!({"status":"finding","path":"guide.md","line":3,"reason":"bad","suggestion":"revert"}),
        json!({"status":"clear","reason":"ok","command":"x"}),
    ] {
        assert!(parse(&completion(invalid), &rows).is_none());
    }
    let good = json!({"status":"finding","path":"guide.md","line":2,"reason":"issue","suggestion":"repair"});
    assert_eq!(
        parse(&completion(good), &rows).unwrap().status,
        Status::Finding
    );
    let mut reply: serde_json::Value = serde_json::from_slice(&clear()).unwrap();
    reply["choices"][0]["finish_reason"] = json!("length");
    assert!(parse(reply.to_string().as_bytes(), &rows).is_none());
    reply["choices"][0]["finish_reason"] = json!("stop");
    reply["choices"][0]["message"]["refusal"] = json!("abstain");
    assert!(parse(reply.to_string().as_bytes(), &rows).is_none());
}

#[test]
fn one_request_for_concurrent_readers() {
    let d = tempfile::tempdir().unwrap();
    let requests = Arc::new(AtomicUsize::new(0));
    let barrier = Barrier::new(8);
    std::thread::scope(|scope| {
        for _ in 0..8 {
            scope.spawn(|| {
                let a = provider(Service::Hosted);
                barrier.wait();
                let r = trial(&a, d.path()).submit(&subject(), |_, _| {
                    requests.fetch_add(1, Ordering::SeqCst);
                    Some(clear())
                });
                assert!(matches!(
                    r.answer.status,
                    Status::Clear | Status::Unavailable
                ));
            });
        }
    });
    assert_eq!(requests.load(Ordering::SeqCst), 1);
    for file in d.path().read_dir().unwrap() {
        let raw = std::fs::read_to_string(file.unwrap().path()).unwrap();
        assert!(!raw.contains("beta-test") && !raw.contains("start"));
    }
}

#[test]
fn revision_provider_and_rubric_invalidate_reuse() {
    let d = tempfile::tempdir().unwrap();
    let mut s = subject();
    let mut acc = provider(Service::Own);
    let invoke =
        |s: &Subject, a: &Account| trial(a, d.path()).submit(s, |_, _| Some(clear())).reused;
    assert!(!invoke(&s, &acc));
    assert!(invoke(&s, &acc));
    s.head = "c".repeat(40);
    assert!(!invoke(&s, &acc));
    s.files[0].after.push('!');
    assert!(!invoke(&s, &acc));
    s.question.push('?');
    assert!(!invoke(&s, &acc));
    s.policy = "p2".into();
    assert!(!invoke(&s, &acc));
    acc.model = "another".into();
    assert!(!invoke(&s, &acc));
    acc.key = "other-account".into();
    assert!(!invoke(&s, &acc));
}

#[test]
fn git_snapshots_and_boundary() {
    let d = tempfile::tempdir().unwrap();
    let root = d.path();
    let git = |args: &[&str]| {
        let out = Command::new("git")
            .current_dir(root)
            .args([
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "user.name=Test",
            ])
            .args(args)
            .output()
            .unwrap();
        assert!(out.status.success());
        String::from_utf8(out.stdout).unwrap().trim().to_owned()
    };
    git(&["init", "-q", "-b", "main"]);
    let save = |name: &str, data: &str| std::fs::write(root.join(name), data).unwrap();
    save("policy", "base-policy");
    save("binding", "old");
    save("model", "call");
    git(&["add", "."]);
    git(&["commit", "-qm", "start"]);
    let base = git(&["rev-parse", "HEAD"]);
    save("policy", "candidate");
    save("binding", "staged");
    git(&["add", "."]);
    save("binding", "saved");
    let paths = ["model".into(), "binding".into()];
    for stage in [Stage::Manual, Stage::AgentFinish, Stage::PreCommit] {
        let snap = Snapshot::open(root, stage, None, None).unwrap();
        assert_eq!(snap.policy("policy").unwrap(), "base-policy");
        let files = snap.collect(&paths).unwrap().1;
        assert_eq!(
            files[1].after,
            if stage == Stage::PreCommit {
                "staged"
            } else {
                "saved"
            }
        );
        assert_eq!(files[0].after, "call");
        assert!(snap.collect(&["../secret".into()]).is_none());
        assert!(snap.collect(&["missing".into()]).is_none());
    }
    git(&["commit", "-qm", "head"]);
    let head = git(&["rev-parse", "HEAD"]);
    git(&["commit", "-qam", "later"]);
    for stage in [
        Stage::PrePush,
        Stage::Ci,
        Stage::PullRequest,
        Stage::Scheduled,
    ] {
        assert!(Snapshot::open(root, stage, None, None).is_none());
        let snap = Snapshot::open(root, stage, Some(&base), Some(&head)).unwrap();
        assert_eq!(snap.collect(&paths).unwrap().1[1].after, "staged");
        assert_eq!(snap.policy("policy").unwrap(), "base-policy");
    }
    let manual = Snapshot::open(root, Stage::Manual, None, None).unwrap();
    #[cfg(unix)]
    {
        std::os::unix::fs::symlink("model", root.join("link")).unwrap();
        assert!(manual.collect(&["link".into()]).is_none());
    }
    assert!(Snapshot::open(root, Stage::Ci, Some("HEAD"), Some(&head)).is_none());
    assert!(!snapshot::safe_path(".git/config"));
    assert!(!snapshot::safe_path("src/.env.local"));
}
