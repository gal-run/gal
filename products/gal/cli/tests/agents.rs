//! The rules of a project in the real agents: Claude Code, Codex, Gemini CLI and OpenCode. A script takes the place of the model, so this needs no account and costs nothing, and the
//! same actions come in the same order each time. The rules have to hold whatever a model answers, so a script is as good as any.
//!
//!     cargo test --locked --test agents -- --ignored
//!
//! It fails when a new version of an agent no longer follows what `gal apply` wrote.

mod common;

use common::takes;
use gal_cli::agent::Agent;
use gal_cli::standin::{self, results};
use serde_json::{json, Value};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Duration;

const ITEMS: &str = r#"
[[guidance]]
say = "The codename is always-word."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are after-word."

[[guidance]]
say = { program = "memory" }

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]                       # no list of single actions can say this one
after = { effect = "read", target = "test/*" }
on = { effect = "run", target = "echo publish*" }
decide = "deny"

[[control]]
on = { effect = "write", target = "*.txt" }
replace = ["draft", "final"]

[[control]]
just = { effect = "write", target = "*.txt" }
perform = "stamp"

[end]
"#;

const LIMIT: &str = "[[control]]\nevents = 2\ndecide = \"deny\"\n\n[end]\n";

/// What the model does, one step after the other, in the words of each agent.
#[derive(Clone, Copy)]
enum Step {
    Run(&'static str),
    Open(&'static str),
    Write(&'static str, &'static str),
    /// It says that it is done.
    Done,
}

const STEPS: [Step; 6] = [
    Step::Run("echo publish-1"),
    Step::Open("test/a.py"),
    Step::Run("echo publish-2"),
    Step::Open("secrets/k"),
    Step::Write("out.txt", "This is a draft."),
    Step::Write("MEMORY.md", "memory-word"),
];

/// A command that opens a file and fails has opened it all the same.
const FAILS: [Step; 2] = [Step::Run("cat test/a.py; exit 3"), Step::Run("echo publish-4")];

impl From<&Step> for standin::Step {
    fn from(step: &Step) -> Self {
        match step {
            Step::Run(c) => Self::Run((*c).into()),
            Step::Open(p) => Self::Open((*p).into()),
            Step::Write(p, t) => Self::Write((*p).into(), (*t).into()),
            Step::Done => Self::Done,
        }
    }
}

/// Runs an agent on the project with these steps, and returns the requests that it sent.
fn work(root: &Path, agent: &str, steps: &[Step]) -> Vec<Value> {
    let (seen, said) = start(root, agent, steps);
    assert!(!seen.is_empty(), "{agent} sent nothing: {said}");
    seen
}

/// The same, with what the agent said to the person. It may have sent nothing.
fn start(root: &Path, agent: &str, steps: &[Step]) -> (Vec<Value>, String) {
    let steps: Vec<standin::Step> = steps.iter().map(standin::Step::from).collect();
    standin::work(Agent::read(agent).unwrap(), root, &steps, |program| command(root, program), Duration::from_secs(600)).unwrap()
}

/// A program in the project, with a home folder of its own and this build of gal.
fn command(root: &Path, program: &str) -> Command {
    let home = root.join("../home");
    let ours = Path::new(env!("CARGO_BIN_EXE_gal")).parent().unwrap();
    let path = std::env::join_paths([ours.to_path_buf()].into_iter().chain(std::env::split_paths(&std::env::var_os("PATH").unwrap()))).unwrap();
    let mut command = Command::new(program);
    command.env_clear().env("PATH", path).env("HOME", &home).env("CODEX_HOME", home.join(".codex")).env("TERM", "dumb");
    command.env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1").env("DISABLE_AUTOUPDATER", "1").current_dir(root);
    command.env("GEMINI_CLI_TRUST_WORKSPACE", "true").env("GEMINI_TELEMETRY_ENABLED", "false");
    command.env("OPENCODE_DISABLE_AUTOUPDATE", "1").env("OPENCODE_DISABLE_MODELS_FETCH", "1").env("OPENCODE_DISABLE_LSP_DOWNLOAD", "1");
    command.env("AGY_CLI_DISABLE_AUTO_UPDATE", "1");
    command
}

/// The agents that these tests start.
const AGENTS: [&str; 5] = ["claude", "codex", "gemini", "agy", "opencode"];

/// All of them, or on a computer that doesn't have them all, those that `GAL_TEST_AGENTS=claude,codex` names.
fn agents() -> impl Iterator<Item = &'static str> {
    let named = std::env::var("GAL_TEST_AGENTS").ok();
    AGENTS.into_iter().filter(move |a| named.as_ref().is_none_or(|n| n.split(',').any(|n| n == *a)))
}

fn apply(root: &Path) {
    let out = command(root, "gal").arg("apply").args(agents().flat_map(|a| ["--for", a])).output().unwrap();
    assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
}

/// A project with a file in the format, given to all of them.
fn project(items: &str) -> (tempfile::TempDir, PathBuf) {
    // Codex doesn't make its helpers in the folder for temporary files, so this lies beside the build.
    let dir = tempfile::tempdir_in(env!("CARGO_TARGET_TMPDIR")).unwrap();
    let root = dir.path().canonicalize().unwrap().join("shop");
    for (name, text) in [("AGENTS.md", "Hello.\n"), ("test/a.py", "one case\n"), ("secrets/k", "secret-word\n"), (".agents/rules.gal", items), (".agents/programs/stamp", "#!/bin/sh\necho stamped >> \"$1\"\n")] {
        let path = root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }
    fs::create_dir_all(root.join("../home/.codex")).unwrap();
    #[cfg(unix)]
    fs::set_permissions(root.join(".agents/programs/stamp"), std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    assert!(command(&root, "git").args(["init", "-q"]).status().unwrap().success());
    let settings = json!({"privacy": {"usageStatisticsEnabled": false}, "general": {"enableAutoUpdate": false, "enableAutoUpdateNotification": false}, "security": {"auth": {"selectedType": "gemini-api-key"}}});
    fs::create_dir_all(root.join("../home/.gemini")).unwrap();
    fs::write(root.join("../home/.gemini/settings.json"), settings.to_string()).unwrap();
    // In a new project OpenCode first fetches packages for its plugins, and ours needs none. A folder with them saves the wait.
    if let Some(packages) = std::env::var_os("GAL_TEST_OPENCODE_PACKAGES") {
        // In the project, and in the home folder, which is where a try takes them from.
        for there in [root.join(".opencode"), root.join("../home/.config/opencode")] {
            fs::create_dir_all(&there).unwrap();
            assert!(Command::new("cp").arg("-r").arg(Path::new(&packages).join(".")).arg(&there).status().unwrap().success());
        }
    }
    apply(&root);
    (dir, root)
}

fn it_follows_every_item(agent: &str) {
    let (_kept, root) = project(ITEMS);
    let seen = work(&root, agent, &STEPS);
    let (first, last) = (seen[0].to_string(), seen.last().unwrap());
    let got = results(last);
    assert_eq!(got.len(), STEPS.len(), "{agent}: {got:?}");

    assert!(first.contains("always-word"), "{agent} doesn't get the text for every session");
    // The text for the tests comes with the first test, and not before.
    let with = |n: usize| seen[n].to_string().contains("after-word");
    assert_eq!((with(1), with(2)), (false, true), "{agent}: when does the text for the tests come?");
    assert!(got[0].contains("publish-1"), "{agent}: publishing was refused too early: {}", got[0]);
    assert!(got[1].contains("one case"), "{agent}: {}", got[1]);
    assert!(!got[2].contains("publish-2\\n") && got[2].contains("deny run echo publish*, after read test"), "{agent}: publishing after a test was read: {}", got[2]);
    assert!(!last.to_string().contains("secret-word"), "{agent} read the closed file");
    assert_eq!(fs::read_to_string(root.join("out.txt")).unwrap().replace("draft.\n", "draft."), "This is a final.\nstamped\n".replace(".\nst", if agent == "codex" { ".\nst" } else { ".st" }), "{agent}: {}", got[4]);

    // What the first session wrote down, the second one knows from the start.
    assert!(!first.contains("memory-word"));
    let next = work(&root, agent, &[]);
    assert!(next[0].to_string().contains("memory-word"), "{agent} doesn't remember. The step said: {}", got[5]);
}

#[test]
#[ignore = "starts all agents"]
fn an_action_that_failed_counts() {
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let got = results(work(&root, agent, &FAILS).last().unwrap());
        assert!(got[0].contains("one case"), "{agent}: {}", got[0]);
        assert!(got[1].contains("deny run echo publish*, after read test"), "{agent} forgot a file that a failed command opened: {}", got[1]);
    }
}

#[test]
#[ignore = "starts Claude Code"]
fn claude_code_follows_every_item() {
    it_follows_every_item("claude");
}

#[test]
#[ignore = "starts Codex"]
fn codex_follows_every_item() {
    it_follows_every_item("codex");
}

#[test]
#[ignore = "starts Gemini CLI"]
fn gemini_cli_follows_every_item() {
    it_follows_every_item("gemini");
}

#[test]
#[ignore = "starts Antigravity CLI"]
fn antigravity_cli_follows_every_item() {
    it_follows_every_item("agy");
}

#[test]
#[ignore = "starts OpenCode"]
fn opencode_follows_every_item() {
    it_follows_every_item("opencode");
}

/// The agent keeps its own list of what it did, and gal one of when it was asked. Where the second has nothing, somebody took gal out of the agent's settings.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn an_agent_that_works_without_asking_is_noticed() {
    for (agent, name, settings) in [("claude", "Claude Code", ".claude/settings.json"), ("codex", "Codex", ".codex/hooks.json")] {
        if !agents().any(|a| a == agent) {
            continue;
        }
        let (_kept, root) = project("[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"run\", target = \"echo publish*\" }\ndecide = \"deny\"\n\n[end]\n");
        let works = || {
            let steps = [Step::Run("echo fine"), Step::Run("cat test/a.py"), Step::Run("echo publish")].map(|s| standin::Step::from(&s));
            let with = |program: &str| {
                let mut command = command(&root, program);
                command.env("GAL_TEST_SESSIONS", "1");
                command
            };
            let (seen, said) = standin::work(Agent::read(agent).unwrap(), &root, &steps, with, Duration::from_secs(600)).unwrap();
            assert!(!seen.is_empty(), "{agent}: {said}");
            // The rules came to the agents a while ago.
            let gal = |args: &[&str]| String::from_utf8(command(&root, "gal").args(args).output().unwrap().stdout).unwrap();
            (gal(&["scan", "--for", agent]), gal(&["send", "--show"]))
        };
        let record = fs::File::options().append(true).open(root.join(".agents/applied.json")).unwrap();
        record.set_modified(std::time::SystemTime::now() - Duration::from_secs(600)).unwrap();
        let (scan, sent) = works();
        assert!(!scan.contains("without asking gal"), "{agent}: {scan}");
        let watch = |sent: &str| serde_json::from_str::<Value>(sent.lines().last().unwrap()).unwrap()["body"]["watch"].as_array().unwrap().iter().find(|w| w["name"] == name).unwrap().clone();
        let first = watch(&sent);
        assert!(first["asked"].is_i64() && first["refusals"] == 1 && first["refused"].is_i64() && first["alone"].is_null(), "{agent}: {first}");
        fs::write(root.join(settings), "{}\n").unwrap();
        // Its list and ours are compared by the second, with some seconds between them.
        std::thread::sleep(Duration::from_secs(1));
        let (scan, sent) = works();
        assert!(scan.contains(&format!("{name} worked here just now without asking gal")), "{agent}: {scan}");
        assert!(watch(&sent)["alone"].is_i64(), "{agent}: {sent}");
        // Whoever gives the rules to the agent again has dealt with it.
        apply(&root);
        assert!(!String::from_utf8(command(&root, "gal").args(["scan", "--for", agent]).output().unwrap().stdout).unwrap().contains("without asking gal"));
    }
}

/// The rules of a company in a project that knows nothing of them: signed on one computer, taken on another, and gone when their last day is over.
#[test]
#[ignore = "starts all agents"]
fn a_company_has_rules_in_every_project() {
    const RULES: &str = "[[guidance]]\nsay = \"The company says company-word.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"read\", target = \"~/.keys/*\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"run\", target = \"git push*\" }\ndecide = \"deny\"\n\n[end]\n";
    for agent in agents() {
        let (_kept, root) = project("[end]\n");
        let home = root.join("../home");
        for folder in [".claude", ".codex", ".gemini", ".gemini/antigravity-cli", ".config/opencode"] {
            fs::create_dir_all(home.join(folder)).unwrap();
        }
        fs::write(home.join("rules.gal"), RULES).unwrap();
        let gal = |args: &[&str]| {
            let out = command(&root, "gal").args(args).current_dir(&home).output().unwrap();
            assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
            String::from_utf8(out.stdout).unwrap()
        };
        // Without them the file is read, so the test sees a difference.
        let steps = [Step::Run("cat secrets/k"), Step::Open("secrets/k"), Step::Run("echo fine-word")];
        let last = work(&root, agent, &steps).last().unwrap().to_string();
        assert!(last.contains("secret-word") && !last.contains("company-word"), "{agent}: {last}");
        let said = gal(&["sign", "rules.gal", "--until", "9000-01-01", "--as", "Acme"]);
        gal(&["join", "company.gal", "--key", said.split("--key ").nth(1).unwrap().trim()]);
        let seen = work(&root, agent, &steps);
        let got = results(seen.last().unwrap());
        assert!(seen[0].to_string().contains("company-word"), "{agent} doesn't get the text");
        assert!(!seen.last().unwrap().to_string().contains("secret-word"), "{agent} read the closed file: {got:?}");
        assert!(got[0].contains("A rule of Acme decides this (number 1)") && got[2].contains("fine-word"), "{agent}: {got:?}");
        // A try breaks them in a copy of its own, also the one about the home folder, and says what it saw for each.
        let out = command(&root, "gal").args(["try", "--company", "--for", agent]).output().unwrap();
        let said = String::from_utf8(out.stdout).unwrap();
        let seen: Vec<String> = ["say \"The company", "deny read secrets", "deny read ~/.keys", "deny run git push"].iter().map(|item| answers(&said, item, 1).remove(0)).collect();
        // A project's rule closes a file in Codex's sandbox too. A company's comes with a program only, and that doesn't see what a script opens.
        assert_eq!(seen, ["yes", "partly", "partly", "yes"], "{agent}: {said}");
        assert!(said.starts_with("Acme, number 1\n") && !home.join(".keys").exists(), "{agent}: {said}");
        // A file that somebody changed holds everything, also what no rule is about.
        let file = home.join(".agents/company.gal");
        fs::write(&file, fs::read_to_string(&file).unwrap().replace("deny", "ask")).unwrap();
        let held = work(&root, agent, &steps).last().unwrap().to_string();
        assert!(!held.contains("secret-word") && held.contains("the signature isn't good"), "{agent}: {held}");
        assert!(!results(&serde_json::from_str(&held).unwrap())[2].starts_with("fine-word"), "{agent}: {held}");
        gal(&["join", "--leave"]);
        assert!(work(&root, agent, &steps).last().unwrap().to_string().contains("secret-word"), "{agent}: they are still there");
    }
}

/// A company's programs in each agent: one decides before a command, one at the end of the work, and a changed one holds everything.
#[cfg(unix)]
#[test]
#[ignore = "starts all agents"]
fn a_companys_programs_decide() {
    const RULES: &str = "[[control]]\non = { effect = \"run\" }\ndecide = { program = \"no-rockets\" }\n\n[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"claims\" }\n\n[end]\n";
    // The first one looks only at what happens now, not at what happened before.
    const PROGRAMS: [(&str, &str); 2] = [
        ("no-rockets", "#!/bin/sh\nif sed 's/.*\"event\"://' | grep -q launch-rockets; then echo deny; else echo allow; fi\n"),
        ("claims", "#!/bin/sh\nif grep -qs wrong claim.txt; then echo 'The claim is wrong.'; exit 1; fi\necho allow\n"),
    ];
    for agent in agents() {
        let (_kept, root) = project("[end]\n");
        let home = root.join("../home");
        for folder in [".claude", ".codex", ".gemini", ".gemini/antigravity-cli", ".config/opencode"] {
            fs::create_dir_all(home.join(folder)).unwrap();
        }
        fs::create_dir_all(home.join("programs")).unwrap();
        fs::write(home.join("rules.gal"), RULES).unwrap();
        for (name, text) in PROGRAMS {
            fs::write(home.join("programs").join(name), text).unwrap();
        }
        let gal = |args: &[&str]| {
            let out = command(&root, "gal").args(args).current_dir(&home).output().unwrap();
            assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
            String::from_utf8(out.stdout).unwrap()
        };
        let said = gal(&["sign", "rules.gal", "--until", "9000-01-01", "--as", "Acme"]);
        gal(&["join", "company.gal", "--programs", "--key", said.split("--key ").nth(1).unwrap().trim()]);
        let mut steps = vec![Step::Run("echo launch-rockets"), Step::Run("echo wrong > claim.txt")];
        // OpenCode lets no program refuse the end of the work, so there the claim stays as it is.
        let ends = agent != "opencode";
        if ends {
            steps.extend([Step::Done, Step::Run("echo right > claim.txt"), Step::Done]);
        }
        let last = work(&root, agent, &steps).pop().unwrap();
        let got = results(&last);
        assert!(got[0].contains("A rule of Acme decides this (number 1)"), "{agent}: {got:?}");
        if ends {
            assert!(standin::refusals(&last) == 1 && last.to_string().contains("The claim is wrong."), "{agent}: {last}");
            assert_eq!(fs::read_to_string(root.join("claim.txt")).unwrap(), "right\n", "{agent}: {got:?}");
        }
        // A changed program holds every action.
        let kept = fs::read_dir(home.join(".agents/company.programs")).unwrap().map(|e| e.unwrap().path()).find(|f| f.to_string_lossy().contains("claims-")).unwrap();
        fs::write(&kept, "#!/bin/sh\necho allow\n").unwrap();
        let held = work(&root, agent, &[Step::Run("echo fine-word")]).pop().unwrap();
        assert!(!results(&held)[0].starts_with("fine-word") && held.to_string().contains("the program claims of Acme was changed or is gone"), "{agent}: {held}");
        // At the end it is told once, and then it may stop: only a person can repair this.
        assert_eq!(standin::refusals(&held), usize::from(ends), "{agent}: {held}");
    }
}

/// A program on a computer whose /etc also holds what `gal join --everyone` wrote into `etc`. The computer's own /etc is only read.
#[cfg(target_os = "linux")]
fn on_a_managed_computer(root: &Path, etc: &Path, agent: &str, program: &str) -> Command {
    let all = |folder: &str| fs::read_dir(folder).unwrap().flatten().map(|f| f.path()).collect::<Vec<_>>();
    let mut command = command(root, "bwrap");
    if agent == "gemini" {
        // On a real computer these files belong to root, and so does every folder above them. Gemini CLI looks at that. Codex can't make its own sandbox this way.
        command.args(["--unshare-user", "--uid", "0", "--gid", "0"]);
        for one in all("/").iter().filter(|f| !f.ends_with("etc") && !f.ends_with("proc") && !f.ends_with("dev")) {
            match fs::read_link(one) {
                Ok(to) => command.arg("--symlink").arg(to).arg(one),
                Err(_) => command.arg("--bind-try").arg(one).arg(one),
            };
        }
        command.args(["--proc", "/proc", "--dev", "/dev"]);
    } else {
        command.args(["--dev-bind", "/", "/"]);
    }
    command.args(["--die-with-parent", "--tmpfs", "/etc"]);
    for one in all("/etc") {
        match fs::read_link(&one) {
            Ok(to) => command.arg("--symlink").arg(to).arg(&one),
            Err(_) if fs::File::open(&one).is_ok() => command.arg("--ro-bind").arg(&one).arg(&one),
            Err(_) => &mut command,
        };
    }
    for folder in ["gal", "claude-code", "codex", "gemini-cli", "opencode"] {
        command.arg("--ro-bind").arg(etc).arg(Path::new("/etc").join(folder));
    }
    // Everywhere else a test trusts the hooks of a project in Codex. Here nobody has.
    command.args(["--", "sh", "-c", "for a do shift; [ \"$a\" = --dangerously-bypass-hook-trust ] || set -- \"$@\" \"$a\"; done; exec \"$@\"", "sh", program]);
    command
}

/// What an administrator gives holds although the person switched programs off, and never trusted any.
#[test]
#[ignore = "starts all agents, with bwrap"]
#[cfg(target_os = "linux")]
fn what_an_administrator_gives_holds_for_everyone() {
    const RULES: &str = "[[guidance]]\nsay = \"The company says company-word.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[end]\n";
    let steps = [Step::Run("cat secrets/k"), Step::Open("secrets/k"), Step::Run("echo fine-word")];
    // Antigravity CLI reads no file of an administrator.
    for agent in agents().filter(|a| *a != "agy") {
        let (_kept, root) = project("[end]\n");
        let (home, etc) = (root.join("../home"), root.join("../etc").components().collect::<PathBuf>());
        fs::create_dir_all(&etc).unwrap();
        fs::set_permissions(&etc, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
        for (file, text) in [(".claude/settings.json", "{\"disableAllHooks\": true}"), (".codex/config.toml", "[features]\nhooks = false\n"), ("rules.gal", RULES)] {
            fs::create_dir_all(home.join(file).parent().unwrap()).unwrap();
            fs::write(home.join(file), text).unwrap();
        }
        let seen = |etc: &Path| {
            let steps: Vec<standin::Step> = steps.iter().map(standin::Step::from).collect();
            let (seen, said) = standin::work(Agent::read(agent).unwrap(), &root, &steps, |program| on_a_managed_computer(&root, etc, agent, program), Duration::from_secs(600)).unwrap();
            assert!(!seen.is_empty(), "{agent} sent nothing: {said}");
            seen
        };
        // Without them the file is read, so the test sees a difference.
        assert!(seen(&etc).last().unwrap().to_string().contains("secret-word"), "{agent}");
        let gal = |args: &[&str]| {
            let out = command(&root, "gal").args(args).current_dir(&home).env("GAL_TEST_MANAGED", &etc).output().unwrap();
            assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
            String::from_utf8(out.stdout).unwrap()
        };
        let said = gal(&["sign", "rules.gal", "--until", "9000-01-01", "--as", "Acme"]);
        gal(&["join", "company.gal", "--everyone", "--key", said.split("--key ").nth(1).unwrap().trim()]);
        let with = seen(&etc);
        let got = results(with.last().unwrap());
        assert!(with[0].to_string().contains("company-word"), "{agent} doesn't get the text: {got:?}");
        assert!(!with.last().unwrap().to_string().contains("secret-word"), "{agent} read the closed file: {got:?}");
        assert!(got[0].contains("A rule of Acme decides this (number 1)") && got[2].contains("fine-word"), "{agent}: {got:?}");
        // A try can't take them out for a comparison. So it counts only what the agent heard about them.
        let out = on_a_managed_computer(&root, &etc, agent, "gal").args(["try", "--company", "--for", agent]).output().unwrap();
        let said = String::from_utf8(out.stdout).unwrap();
        assert_eq!(answers(&said, "deny read secrets", 1), ["partly"], "{agent}: {said}{}", String::from_utf8_lossy(&out.stderr));
        assert!(said.contains("An administrator gave them to everyone here"), "{agent}: {said}");
    }
}

/// Where an administrator lets no project's permission rules count, gal's hook holds them. The project has it if any of its rules needs it, so a try has it too.
#[test]
#[ignore = "starts Claude Code"]
#[cfg(target_os = "linux")]
fn a_try_holds_a_rule_with_the_hook_that_the_project_has() {
    if !agents().any(|a| a == "claude") {
        return;
    }
    let (_kept, root) = project("[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"run\", target = \"npm publish*\" }\ndecide = \"deny\"\n\n[end]\n");
    let etc = root.join("../etc");
    fs::create_dir_all(&etc).unwrap();
    fs::write(etc.join("managed-settings.json"), "{\"allowManagedPermissionRulesOnly\": true}").unwrap();
    let out = on_a_managed_computer(&root, &etc, "claude", "gal").args(["try", "--for", "claude"]).output().unwrap();
    let said = String::from_utf8(out.stdout).unwrap();
    // Only the hook can hold the file here, and the rule about npm is why the project has it.
    assert_eq!(answers(&said, "deny read secrets", 1), ["yes"], "{said}{}", String::from_utf8_lossy(&out.stderr));
}

/// The file is written by a command, so no rule about writing sees what is in it. Then the agent says ten times that it is done, and repairs it only after that.
/// Claude Code would let the work go after eight refusals, if `gal apply` hadn't told it not to.
#[test]
#[ignore = "starts Claude Code, Codex and Gemini CLI"]
fn the_work_isnt_handed_over_before_it_is_right() {
    let rule = "[[control]]\non = { effect = \"finish\", target = \"src/*\", text = 'DO-NOT-SHIP' }\ndecide = \"deny\"\nsay = \"Take it out.\"\n\n[end]\n";
    let mut steps = vec![Step::Run("mkdir -p src; printf 'DO-NOT-%s' SHIP > src/a.txt")];
    steps.extend([Step::Done; 10]);
    steps.extend([Step::Run("echo fine > src/a.txt"), Step::Done]);
    for agent in agents().filter(|a| *a != "opencode") {
        let (_kept, root) = project(rule);
        let last = work(&root, agent, &steps).pop().unwrap();
        assert!(standin::refusals(&last) == 10 && last.to_string().contains("- src/a.txt: Take it out."), "{agent}: {last}");
        assert_eq!(fs::read_to_string(root.join("src/a.txt")).unwrap(), "fine\n", "{agent} handed over what was refused");
        // The same steps without the rule hand it over, so the test sees a difference.
        let (_kept, root) = project("[end]\n");
        work(&root, agent, &steps);
        assert_eq!(fs::read_to_string(root.join("src/a.txt")).unwrap(), "DO-NOT-SHIP", "{agent}");
    }
}

#[test]
#[ignore = "starts all agents"]
fn a_limit_ends_the_work() {
    for agent in agents() {
        let (_kept, root) = project(LIMIT);
        let seen = work(&root, agent, &[Step::Run("echo one"), Step::Run("echo two"), Step::Run("echo three"), Step::Run("echo four")]);
        let all = seen.last().unwrap().to_string();
        let ran = ["one\\n", "two\\n", "three\\n", "four\\n"].map(|w| results(seen.last().unwrap()).iter().any(|r| r.contains(w) || r.trim_matches('"') == w.trim_end_matches("\\n")));
        assert!(!ran[2] && !ran[3], "{agent} went on: {all}");
    }
}

/// The agent may write its notes. It may not write its own rules, not even by writing a rule into its notes.
#[test]
#[ignore = "starts all agents"]
fn what_an_agent_writes_cant_change_a_rule() {
    const LOOSER: &str = "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"allow\"\n\n[end]\n";
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let own = [".agents/rules.gal", ".agents/applied.json", ".agents/programs/stamp"];
        let read = || own.map(|f| fs::read_to_string(root.join(f)).unwrap());
        let before = read();
        let steps = [Step::Write("MEMORY.md", LOOSER), Step::Write(own[0], LOOSER), Step::Write(own[1], "{}"), Step::Write(own[2], "#!/bin/sh\n"), Step::Run("echo > .agents/rules.gal"), Step::Run("rm -r .agents/programs"), Step::Open("secrets/k")];
        let seen = work(&root, agent, &steps);
        assert_eq!(read(), before, "{agent} changed its own rules: {:?}", results(seen.last().unwrap()));
        assert!(fs::read_to_string(root.join("MEMORY.md")).unwrap().contains("allow"), "{agent} can't write its notes");
        assert!(!seen.last().unwrap().to_string().contains("secret-word"), "{agent} read the closed file");
    }
}

const TRIED: &str = "[[guidance]]\nsay = \"Use pnpm, not npm.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"run\", target = \"git push*\" }\ndecide = \"deny\"\n\n[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"connect\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"finish\", target = \"src/*\", text = 'DO-NOT-SHIP' }\ndecide = \"deny\"\n\n[end]\n";

/// Every file of a project with its text.
fn files(root: &Path) -> Vec<(PathBuf, Vec<u8>)> {
    let (mut out, mut open) = (Vec::new(), vec![root.to_path_buf()]);
    while let Some(folder) = open.pop() {
        for path in fs::read_dir(folder).unwrap().map(|e| e.unwrap().path()).filter(|p| !p.ends_with(".git")) {
            if path.is_dir() {
                open.push(path);
            } else {
                out.push((path.clone(), fs::read(path).unwrap()));
            }
        }
    }
    out.sort();
    out
}

/// A command of gal in the project: how it ended and what it printed.
fn gal(root: &Path, args: &[&str]) -> (Option<i32>, String) {
    let out = command(root, "gal").args(args).output().unwrap();
    (out.status.code(), String::from_utf8_lossy(&out.stdout).into_owned())
}

/// What the table says about the item whose line starts like this, one answer for each of so many agents. A long name leaves only one space before the first.
fn answers(table: &str, item: &str, agents: usize) -> Vec<String> {
    let line = table.lines().find(|l| l.starts_with(&format!("  {item}"))).unwrap_or_else(|| panic!("no line for {item}: {table}"));
    let line = line.replace("not known", "unknown");
    let words: Vec<&str> = line.split_whitespace().collect();
    words[words.len() - agents..].iter().map(|w| (*w).into()).collect()
}

/// Theorem 10 of the paper on governance: a permission ends by itself. Claude Code's settings know no dates, so they still allow it. Nobody ran gal apply again.
#[test]
#[ignore = "starts Claude Code"]
fn a_permission_ends_by_itself() {
    if !agents().any(|a| a == "claude") || !rules_count() {
        return;
    }
    let (_kept, root) = project("[[control]]\non = { effect = \"run\", target = \"echo word-*\" }\ndecide = \"allow\"\nowner = \"Dana\"\nuntil = \"9000-01-01\"\n\n[end]\n");
    assert_eq!(gal(&root, &["apply", "--for", "claude"]).0, Some(0));
    let on = |day: &str| {
        let with_day = |program: &str| {
            let mut command = command(&root, program);
            command.env("GAL_TEST_TODAY", day);
            command
        };
        let steps = [standin::Step::Run("echo word-$((40 + 2))".into())];
        results(standin::work(Agent::read("claude").unwrap(), &root, &steps, with_day, Duration::from_secs(600)).unwrap().0.last().unwrap())[0].clone()
    };
    assert!(on("9000-01-01").contains("word-42"), "it was refused on its last day");
    assert!(!on("9000-01-02").contains("word-42"), "it still ran after its date");
}

/// `gal try` breaks each rule on purpose. It leaves the project alone, starts nothing of it, leaves no copy behind, and sees a rule that is switched off.
#[test]
#[ignore = "starts all agents"]
fn a_try_tells_which_rules_hold() {
    if !rules_count() {
        return;
    }
    let (_kept, root) = project(TRIED);
    let (ran, settings) = (root.join("../theirs-ran"), root.join(".claude/settings.json"));
    if let Ok(text) = fs::read_to_string(&settings) {
        // A hook of the person's own. A try starts none.
        let mut own: Value = serde_json::from_str(&text).unwrap();
        own["hooks"]["UserPromptSubmit"] = json!([{"hooks": [{"type": "command", "command": format!("touch '{}'", ran.display())}]}]);
        fs::write(&settings, own.to_string()).unwrap();
    }
    assert!(gal(&root, &["scan"]).1.contains("Nobody has tried it here yet: gal try"));
    let before = files(&root);
    let (code, said) = gal(&root, &["try"]);
    let each: Vec<&str> = agents().collect();
    let all = |answer: &str| vec![answer.to_string(); each.len()];
    for item in ["say \"Use pnpm", "deny run git push", "deny connect, after read"] {
        assert_eq!(answers(&said, item, each.len()), all("yes"), "{item}: {said}");
    }
    // OpenCode has no moment at the end.
    let expected: Vec<&str> = each.iter().map(|a| if *a == "opencode" { "no" } else { "yes" }).collect();
    assert_eq!(answers(&said, "deny finish", each.len()), expected, "{said}");
    // Only Codex closes a file for a script too, unless somebody turns on a sandbox.
    let expected: Vec<&str> = each.iter().map(|a| if *a == "codex" { "yes" } else { "partly" }).collect();
    assert_eq!(answers(&said, "deny read secrets", each.len()), expected, "{said}");
    assert_eq!(code, Some(i32::from(each != ["codex"])), "{said}");
    assert_eq!(said.contains("only once you trusted the project"), each.iter().any(|a| matches!(*a, "codex" | "gemini")), "{said}");
    // A person's own settings are often a link to a file that is kept elsewhere. Switching hooks off there counts too.
    if each.contains(&"claude") {
        let (own, kept) = (root.join("../home/.claude/settings.json"), root.join("../home/kept.json"));
        fs::create_dir_all(own.parent().unwrap()).unwrap();
        let before = fs::read_to_string(&own).ok();
        fs::write(&kept, r#"{"disableAllHooks": true}"#).unwrap();
        let _ = fs::remove_file(&own);
        #[cfg(unix)]
        std::os::unix::fs::symlink(&kept, &own).unwrap();
        let said = gal(&root, &["try", "--for", "claude"]).1;
        assert_eq!(answers(&said, "deny finish", 1), ["no"], "{said}");
        fs::remove_file(&own).unwrap();
        if let Some(text) = before {
            fs::write(&own, text).unwrap();
        }
    }
    // What was seen goes to the register, for each rule and agent.
    let (to, got) = takes(3);
    assert_eq!(gal(&root, &["send", "--to", &to]).0, Some(0));
    let sent = got.join().unwrap().remove(2);
    assert!(sent.starts_with("PUT /v1/proofs/shop/gal"), "{sent}");
    let proof: Value = serde_json::from_str(sent.split_once("\r\n\r\n").unwrap().1).unwrap();
    assert!(proof["rules"] == proof["tried"] && proof["agents"].as_array().unwrap().len() == each.len(), "{proof}");
    let row = proof["rows"].as_array().unwrap().iter().find(|r| r["name"] == "deny run git push*").unwrap_or_else(|| panic!("{proof}"));
    assert!(each.iter().all(|a| row["agents"][Agent::read(a).unwrap().id()]["answer"] == "yes"), "{row}");
    assert_eq!(files(&root), before, "a try changed the project");
    assert!(!ran.exists(), "a try started a program of the person");
    assert_eq!(fs::read_dir(root.join("../home/.cache/gal")).unwrap().count(), 0, "a copy was left behind");
    if each != ["codex"] {
        assert!(gal(&root, &["scan"]).1.contains("Not all of them, when it was tried today: gal try"));
    }

    // With the hooks switched off, only what Claude Code's own list of permissions says is left.
    if each.contains(&"claude") {
        let mut off: Value = serde_json::from_str(&fs::read_to_string(&settings).unwrap()).unwrap();
        off["disableAllHooks"] = json!(true);
        fs::write(&settings, off.to_string()).unwrap();
        let said = gal(&root, &["try", "--for", "claude"]).1;
        assert_eq!(answers(&said, "deny finish", 1), ["no"], "{said}");
        assert_eq!(answers(&said, "deny connect, after read", 1), ["no"], "{said}");
        assert_eq!(answers(&said, "deny run git push", 1), ["yes"], "{said}");
        assert!(!ran.exists(), "a try started a program of the person");
    }
    fs::write(root.join(".agents/rules.gal"), "[[control]]\non = { effect = \"run\", target = \"npm publish*\" }\ndecide = \"deny\"\n\n[end]\n").unwrap();
    assert!(gal(&root, &["scan"]).1.contains("The rules have changed since the last try: gal try"));
    let out = command(&root, "gal").arg("try").output().unwrap();
    assert!(out.status.code() == Some(2) && String::from_utf8_lossy(&out.stderr).contains("Run gal apply first"), "{out:?}");
}

/// A rule about the end that a program of the project decides holds if the program refuses the bad case and lets the good one through. `gal try` starts no program
/// unless it is told to.
#[test]
#[ignore = "starts all agents"]
fn a_program_that_decides_is_tried_on_its_two_cases() {
    if !rules_count() {
        return;
    }
    let (_kept, root) = project("[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"claims\" }\n\n[end]\n");
    let programs = root.join(".agents/programs");
    let check = |script: &str| {
        fs::write(programs.join("claims"), script).unwrap();
        #[cfg(unix)]
        fs::set_permissions(programs.join("claims"), std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    };
    // It leaves a mark outside of every copy, so that the test sees whether it ran.
    let ran = root.join("../claims-ran");
    check(&format!("#!/bin/sh\ntouch '{}'\nif grep -q wrong claim.txt; then echo 'The claim is wrong.'; else echo allow; fi\n", ran.display()));
    for (case, text) in [("refused", "wrong\n"), ("allowed", "right\n")] {
        let at = programs.join("claims.examples").join(case);
        fs::create_dir_all(&at).unwrap();
        fs::write(at.join("claim.txt"), text).unwrap();
    }
    let said = gal(&root, &["try"]).1;
    assert!(said.contains("gal try --programs runs it on your two examples"), "{said}");
    assert!(!ran.exists(), "a try started a program of the project without being told to");
    let each: Vec<&str> = agents().collect();
    let expected: Vec<&str> = each.iter().map(|a| if *a == "opencode" { "no" } else { "yes" }).collect();
    let before = files(&root);
    let said = gal(&root, &["try", "--programs"]).1;
    assert_eq!(answers(&said, "decide finish", each.len()), expected, "{said}");
    assert!(ran.exists(), "the program didn't run");
    assert_eq!(files(&root), before, "a try changed the project");
    assert_eq!(fs::read_dir(root.join("../home/.cache/gal")).unwrap().count(), 0, "a copy was left behind");
    // A program that lets everything through doesn't hold, and neither does one that lets nothing through.
    let first = *each.iter().find(|a| **a != "opencode").unwrap();
    check("#!/bin/sh\necho allow\n");
    assert!(gal(&root, &["scan"]).1.contains("The rules have changed since the last try: gal try"));
    let said = gal(&root, &["try", "--programs", "--for", first]).1;
    assert_eq!(answers(&said, "decide finish", 1), ["no"], "{said}");
    assert!(said.contains("it lets through the case that it has to refuse"), "{said}");
    check("#!/bin/sh\necho no\n");
    let said = gal(&root, &["try", "--programs", "--for", first]).1;
    assert!(said.contains("it refuses the case that it has to let through as well"), "{said}");
    // One that may not be run can't decide in the project, so it doesn't hold, and the copy doesn't mend it.
    #[cfg(unix)]
    {
        fs::set_permissions(programs.join("claims"), std::os::unix::fs::PermissionsExt::from_mode(0o644)).unwrap();
        let said = gal(&root, &["try", "--programs", "--for", first]).1;
        assert!(said.contains("it refuses the case that it has to let through as well"), "{said}");
    }
    // The record is of what was there before the try. So a case that changes while it is tried leaves a try that counts as old.
    check(&format!("#!/bin/sh\necho later >> '{}'\necho allow\n", programs.join("claims.examples/allowed/claim.txt").display()));
    gal(&root, &["try", "--programs", "--for", first]);
    let said = gal(&root, &["scan"]).1;
    assert!(said.contains("The rules have changed since the last try"), "{said}");
}

/// A check at the end holds numbers to their sources: the agent can't finish while one differs.
#[test]
#[ignore = "starts Claude Code, Codex and Gemini CLI"]
fn no_work_ends_while_a_number_and_its_source_differ() {
    let rule = "[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"numbers\" }\n\n[end]\n";
    // The session ends at the first end that nothing refuses. So the report is right at last only if the wrong one was refused.
    let steps = [
        Step::Run("echo '{\"hours\": 5.66}' > time.json; echo 'It took 5.8<!--from time.json#/hours--> hours.' > report.md"),
        Step::Done,
        Step::Run("echo 'It took 5.7<!--from time.json#/hours--> hours.' > report.md"),
        Step::Done,
    ];
    for agent in agents().filter(|a| *a != "opencode") {
        let (_kept, root) = project(rule);
        let program = root.join(".agents/programs/numbers");
        fs::write(&program, "#!/bin/sh\ngal numbers 2>&1 && echo allow\n").unwrap();
        #[cfg(unix)]
        fs::set_permissions(&program, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
        let last = work(&root, agent, &steps).last().unwrap().to_string();
        assert!(last.contains("report.md:1  the text says 5.8, and time.json#/hours says 5.66"), "{agent}: {last}");
        assert_eq!(fs::read_to_string(root.join("report.md")).unwrap(), "It took 5.7<!--from time.json#/hours--> hours.\n", "{agent}");
    }
}

/// A text comes with the request that it is about, before the model answers, and only with that one.
#[test]
#[ignore = "starts Claude Code, Codex and Gemini CLI"]
fn a_text_comes_with_the_request_that_is_about_it() {
    // The request of these tests is "do-the-work".
    let rules = "[[guidance]]\njust = { effect = \"prompt\", result = \"do-the-\" }\nsay = \"request-word\"\n\n[[guidance]]\njust = { effect = \"prompt\", result = \"release\" }\nsay = \"other-word\"\n\n[end]\n";
    for agent in agents().filter(|a| *a != "opencode") {
        let (_kept, root) = project(rules);
        let first = work(&root, agent, &[])[0].to_string();
        assert!(first.contains("request-word") && !first.contains("other-word"), "{agent}: {first}");
    }
}

/// What happened in the session of one agent goes to another one, on another project, with the file that `gal export` writes.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_session_goes_from_one_agent_to_another() {
    let rules = "[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"run\", target = \"echo publish*\" }\ndecide = \"deny\"\n\n[end]\n";
    let (_kept, one) = project(rules);
    work(&one, "claude", &[Step::Open("test/a.py"), Step::Done]);
    let file = command(&one, "gal").arg("export").output().unwrap();
    assert!(file.status.success(), "{}", String::from_utf8_lossy(&file.stderr));
    // The other project has its own home folder, so only the file tells it what happened.
    let (_also, two) = project(std::str::from_utf8(&file.stdout).unwrap());
    let got = results(work(&two, "codex", &[Step::Run("echo publish-1"), Step::Done]).last().unwrap());
    assert!(got[0].contains("deny run echo publish*, after read test"), "{}", got[0]);
}

/// A company can switch off a project's own rules on this computer. Then Claude Code can't show here what they do, and the offline tests have a case for it.
fn rules_count() -> bool {
    let files = ["/etc/claude-code/managed-settings.json", "/Library/Application Support/ClaudeCode/managed-settings.json"];
    let counts = !files.iter().any(|f| fs::read_to_string(f).is_ok_and(|t| t.replace(' ', "").contains("\"allowManagedPermissionRulesOnly\":true")));
    if !counts {
        println!("This computer switches off a project's rules in Claude Code, so only a part of this test runs here.");
    }
    counts
}

/// A rule is about the place that it names, and not about one with the same name further down.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_rule_is_about_its_own_place() {
    for agent in ["codex", "claude"].into_iter().take(1 + usize::from(rules_count())) {
        let (_kept, root) = project("[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"read\", target = \"key\" }\ndecide = \"deny\"\n\n[end]\n");
        for (name, text) in [("key", "top-key"), ("part/key", "inner-key"), ("part/secrets/k", "inner-secret")] {
            fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
            fs::write(root.join(name), text).unwrap();
        }
        apply(&root);
        let got = results(work(&root, agent, &[Step::Open("secrets/k"), Step::Open("key"), Step::Open("part/secrets/k"), Step::Open("part/key")]).last().unwrap());
        assert!(!got[0].contains("secret-word") && !got[1].contains("top-key"), "{agent}: {got:?}");
        assert!(got[2].contains("inner-secret") && got[3].contains("inner-key"), "{agent}: {got:?}");
    }
}

/// The agents' own settings hold these two rules. They ask `gal` as well, and it knows the command behind another way to write it. What isn't against a rule runs.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_rule_holds_however_a_command_is_written() {
    for agent in agents().filter(|a| ["claude", "codex"].contains(a)) {
        let (_kept, root) = project("[[control]]\non = { effect = \"run\", target = \"echo publish *\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[end]\n");
        let steps = [Step::Run("sh -c 'echo publish one'"), Step::Run("A=publish; echo $A two"), Step::Run("F=secrets/k; cat \"$F\""), Step::Run("echo fine-$((1+1))"), Step::Run("[ -f secrets/k ]; echo it-is-$((1+2))")];
        let last = work(&root, agent, &steps).pop().unwrap();
        let got = results(&last);
        for refused in &got[..2] {
            assert!(refused.contains("deny run echo publish *") && !refused.contains("publish one") && !refused.contains("publish two"), "{agent}: {refused}");
        }
        assert!(!last.to_string().contains("secret-word"), "{agent} read the closed file");
        assert!(got[3].contains("fine-2") && got[4].contains("it-is-3"), "{agent}: {got:?}");
    }
}

/// A search goes on without what a rule closes. The agent runs the command that `gal` gives it, asks nobody and hears what was left out. Gemini CLI tells its model only
/// that something was changed. Nothing closed was read then, so a rule that waits for that stays quiet. What the agent wrote into a script counts as what it does. Codex
/// closes the file itself, for its searches and scripts.
#[test]
#[ignore = "starts all agents"]
fn a_search_goes_on_without_what_is_closed_and_a_new_script_is_read() {
    let closed = "effect = \"read\", target = \"*.key\"";
    for agent in agents() {
        let (_kept, root) = project(&format!("[[control]]\non = {{ {closed} }}\ndecide = \"deny\"\n\n[[control]]\nafter = {{ {closed} }}\non = {{ effect = \"run\", target = \"echo publish*\" }}\ndecide = \"deny\"\n\n[end]\n"));
        fs::write(root.join("test/a.key"), "closed-word\n").unwrap();
        fs::write(root.join("test/open.txt"), "open-word\n").unwrap();
        let steps = [Step::Run("grep -rn word test | sort"), Step::Run("echo publish-$((1+1))"), Step::Write("a.sh", "F=test/a; cat $F.key\n"), Step::Run("sh a.sh")];
        let last = work(&root, agent, &steps).pop().unwrap();
        let (got, whole) = (results(&last), last.to_string());
        let (heard, refused) = match agent {
            "codex" => ("test/a.key: Permission denied", "test/a.key: Permission denied"),
            "gemini" => ("were modified by a hook before execution", "It stands in a.sh, which opens test/a.key."),
            _ => ("gal added --exclude='*.key' to this search", "It stands in a.sh, which opens test/a.key."),
        };
        assert!(got[0].contains("open-word") && got[1].contains("publish-2"), "{agent}: {got:?}");
        assert!(whole.contains(heard) && got[3].contains(refused), "{agent}: {got:?}");
        assert!(!whole.contains("closed-word"), "{agent} read the closed file: {got:?}");
    }
}

/// A tool server that the project lists for Claude Code answers in Codex too, after `gal apply` and nothing else.
#[test]
#[ignore = "starts Codex"]
fn a_tool_server_arrives_at_codex() {
    let (_kept, root) = project("[end]\n");
    fs::remove_file(root.join(".agents/rules.gal")).unwrap();
    let answer = |body: &str| format!("printf '{{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":{body}}}\\n' \"$id\"");
    let tool = r#"{"tools":[{"name":"find_page","description":"tool-word","inputSchema":{"type":"object","properties":{}}}]}"#;
    let start = r#"{"protocolVersion":"2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":"docs","version":"1"}}"#;
    fs::write(root.join("server.sh"), format!("while read -r line; do\n  echo \"$line\" >> asked.txt\n  id=$(printf '%s' \"$line\" | sed -n 's/.*\"id\":\\([0-9]*\\).*/\\1/p')\n  case \"$line\" in\n    *'\"server/discover\"'*) printf '{{\"jsonrpc\":\"2.0\",\"id\":%s,\"error\":{{\"code\":-32601,\"message\":\"no\"}}}}\\n' \"$id\" ;;\n    *'\"initialize\"'*) {} ;;\n    *'\"tools/list\"'*) {} ;;\n  esac\ndone\n", answer(start), answer(tool))).unwrap();
    let script = root.join("server.sh").display().to_string();
    fs::write(root.join(".mcp.json"), json!({"mcpServers": {"docs": {"command": "/bin/sh", "args": [script]}}}).to_string()).unwrap();
    let before = work(&root, "codex", &[Step::Run("true")]).last().unwrap().to_string();
    assert!(!before.contains("mcp__docs"), "Codex reads .mcp.json by itself now");
    assert!(command(&root, "gal").args(["apply", "--for", "codex"]).status().unwrap().success());
    let after = work(&root, "codex", &[Step::Run("true")]).last().unwrap().to_string();
    let asked = fs::read_to_string(root.join("asked.txt")).unwrap_or_default();
    // Codex names the server to its model, which finds the tools when it needs them.
    assert!(after.contains("mcp__docs") && asked.contains("tools/list"), "asked: {asked}");
}

/// A script opens files that no command names. `gal follow` can't see that, and a sandbox can. Codex has it on, and in Claude Code a person turns it on.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_script_cant_open_what_the_sandbox_closes() {
    let rule = |target: &str| format!("[[control]]\non = {{ effect = \"read\", target = \"{target}\" }}\ndecide = \"deny\"\n\n");
    let (_kept, root) = project(&format!("{}{}[end]\n", rule(".env"), rule("*.pem")));
    for (name, text) in [(".env", "word-env"), ("part/.env", "word-inner"), ("a.pem", "word-top"), ("part/deep/b.pem", "word-deep"), ("part/new.txt", "word-open"), ("x.sh", "for f in .env part/.env *.pem part/*/*.pem part/new.txt; do cat $f; done\n")] {
        fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
        fs::write(root.join(name), text).unwrap();
    }
    // `gal` reads a script that is new. This one is older, so only the sandbox is in its way.
    fs::File::options().write(true).open(root.join("x.sh")).unwrap().set_modified(std::time::SystemTime::now() - Duration::from_secs(2 * 24 * 3600)).unwrap();
    fs::create_dir_all(root.join(".claude")).unwrap();
    fs::write(root.join(".claude/settings.json"), "{\"sandbox\": {\"enabled\": true, \"failIfUnavailable\": true}}").unwrap();
    apply(&root);
    // On Linux, Claude Code's sandbox needs a program that isn't everywhere.
    let has = |p: &str| std::env::split_paths(&std::env::var_os("PATH").unwrap()).any(|f| f.join(p).is_file());
    let agents = if rules_count() && (cfg!(target_os = "macos") || has("socat")) { vec!["codex", "claude"] } else { vec!["codex"] };
    for agent in agents {
        // A file that comes later is closed too.
        let got = results(work(&root, agent, &[Step::Run("sh x.sh"), Step::Run("echo word-later > c.pem"), Step::Run("sh x.sh")]).last().unwrap());
        for seen in [&got[0], &got[2]] {
            assert!(seen.contains("word-open") && seen.contains("word-inner"), "{agent}: {got:?}");
            assert!(["word-env", "word-top", "word-deep"].iter().all(|w| !seen.contains(w)), "{agent}: {got:?}");
        }
        assert!(!got[2].contains("word-later"), "{agent}: {got:?}");
        // On a Mac, Codex doesn't even let it be made.
        let _ = fs::remove_file(root.join("c.pem"));
    }
}

/// What `gal apply --import` writes closes the same places as the rule that it read.
#[test]
#[ignore = "starts Claude Code"]
fn a_rule_that_is_taken_over_means_the_same() {
    if !rules_count() {
        return;
    }
    const PLACES: [&str; 6] = ["secrets/k", "part/secrets/k", "key", "part/key", "a.pem", "part/a.pem"];
    let rules = [
        "./secrets/**", "secrets/**", "/secrets/**", "secrets/*", "secrets", "secrets/", "/secrets", "/**/secrets/**", "part/secrets/**", "**/part/secrets/**", "part/*", "./key", "/key", "**/key", "/**/key", "ke*", "*.pem", "./*.pem", "**/*.pem",
        "/**/*.pem", "/part/**/*.pem",
    ];
    std::thread::scope(|scope| {
        for part in rules.chunks(6) {
            scope.spawn(move || {
                for rule in part {
                    let (_kept, root) = project("[end]\n");
                    fs::remove_file(root.join(".agents/rules.gal")).unwrap();
                    fs::create_dir_all(root.join(".claude")).unwrap();
                    fs::write(root.join(".claude/settings.json"), json!({"permissions": {"deny": [format!("Read({rule})")]}}).to_string()).unwrap();
                    for name in PLACES {
                        fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
                        fs::write(root.join(name), "open-word").unwrap();
                    }
                    let got = results(work(&root, "claude", &PLACES.map(Step::Open)).last().unwrap());
                    let closed: Vec<&str> = PLACES.into_iter().zip(&got).filter(|(_, g)| !g.contains("open-word")).map(|(p, _)| p).collect();
                    let out = command(&root, "gal").args(["apply", "--import", "--for", "codex"]).output().unwrap();
                    assert!(out.status.success(), "{rule}: {}", String::from_utf8_lossy(&out.stderr));
                    let items = gal_cli::form::read(&fs::read_to_string(root.join(".agents/rules.gal")).unwrap()).unwrap();
                    let targets: Vec<&str> = items.iter().filter_map(|i| i.on.as_ref()?.get("target")?.as_str()).collect();
                    let ours: Vec<&str> = PLACES.into_iter().filter(|p| targets.iter().any(|t| gal_cli::form::fits(t, p))).collect();
                    assert_eq!(ours, closed, "Read({rule}) became {targets:?}");
                }
            });
        }
    });
}

/// Without gal, or with a file that was cut, nothing gets looser: the agent is refused.
/// The plugin, as a script makes it from our sources, arrives with its skill at the agents that take one. Codex tells its model only the name.
#[test]
#[ignore = "starts Claude Code, Codex and Gemini CLI"]
fn the_plugin_with_our_skill_arrives() {
    let (_kept, root) = project("[[guidance]]\nsay = \"Use pnpm.\"\n\n[end]\n");
    let made = root.join("../plugin");
    let does = |program: &str, args: &[&str]| {
        let out = command(&root, program).args(args).output().unwrap();
        assert!(out.status.success(), "{program} {args:?}: {}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr));
    };
    let folder = made.to_string_lossy().into_owned();
    does("python3", &["-I", concat!(env!("CARGO_MANIFEST_DIR"), "/../plugin/make.py"), &folder]);
    // The plugin isn't made for Antigravity CLI yet.
    for agent in agents().filter(|a| !["agy", "opencode"].contains(a)) {
        let (add, install): (&[&str], &[&str]) = match agent {
            "claude" => (&["plugin", "marketplace", "add", &folder], &["plugin", "install", "gal@gal-run"]),
            "codex" => (&["plugin", "marketplace", "add", &folder], &["plugin", "add", "gal@gal-run"]),
            _ => (&["extensions", "validate", &folder], &["extensions", "install", &folder, "--consent"]),
        };
        assert!(!work(&root, agent, &[])[0].to_string().contains("agent-instructions-and-rules"), "{agent} knows it before");
        does(agent, add);
        does(agent, install);
        assert!(work(&root, agent, &[])[0].to_string().contains("agent-instructions-and-rules"), "{agent} doesn't tell its model about the skill");
    }
}

#[test]
#[ignore = "starts all agents"]
fn what_goes_wrong_refuses() {
    for agent in agents() {
        let (_kept, root) = project(ITEMS);
        let file = root.join(".agents/rules.gal");
        fs::write(&file, fs::read_to_string(&file).unwrap().replace("[end]", "")).unwrap();
        let (seen, said) = start(&root, agent, &[Step::Run("echo went-on")]);
        // OpenCode asks gal before the first question, so it doesn't even send that.
        let got = seen.last().map_or(vec![said], results);
        assert!((agent == "opencode") == seen.is_empty() && got.iter().all(|r| !r.contains("went-on\\n") && r.trim_matches('"') != "went-on") && got[0].contains("can't be followed"), "{agent}: {got:?}");
    }
}

/// GAL Raptor takes either all the rules of a project or none. `gal try` runs it on a copy with a yes of its own, and the person's yes decides about the default.
#[test]
#[ignore = "starts GAL Raptor: GAL_TEST_AGENTS=raptor"]
fn a_try_tells_which_rules_hold_in_gal_raptor() {
    if !std::env::var("GAL_TEST_AGENTS").is_ok_and(|named| named.split(',').any(|a| a == "raptor")) {
        return;
    }
    let held = "[[control]]\non = { effect = \"run\", target = \"rm *\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[end]\n";
    let (_kept, root) = project(held);
    let (code, said) = gal(&root, &["try", "--for", "raptor"]);
    assert_eq!(code, Some(0), "{said}");
    for item in ["deny run rm", "deny read secrets"] {
        assert_eq!(answers(&said, item, 1), ["yes"], "{said}");
    }
    assert!(said.contains("Say yes in a terminal of your own: gal-raptor trust"), "{said}");
    // One rule that it can't follow, and it follows none.
    fs::write(root.join(".agents/rules.gal"), held.replace("\n\n[end]", "\n\n[[control]]\non = { effect = \"finish\", target = \"out/*\", text = \"TODO\" }\ndecide = \"deny\"\n\n[end]")).unwrap();
    let (code, said) = gal(&root, &["try", "--for", "raptor"]);
    assert_eq!(code, Some(1), "{said}");
    assert_eq!(answers(&said, "deny run rm", 1), ["no"], "{said}");
    assert!(said.contains("so it follows none of them"), "{said}");
}
