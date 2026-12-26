//! `gal suggest --usual`: ready rules for what is in the project. They need no model, and no line that anybody wrote.
//!
//! Many projects ask the same of their agents: stay out of the keys, run the tests, ask before something goes out, leave old migrations alone. Whether that makes
//! sense in a project can be seen in its files. So each rule comes with the file that speaks for it, and without such a file it isn't offered. What a person
//! said no to in the agents' own sessions speaks too: what was refused once shouldn't depend on somebody saying no again.

use super::{Action, Line, Project, Rule, Suggestion};
use crate::agent::Agent;
use crate::{apply, finish, form, numbers, past, shell, watch};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;

/// The script of a rule about files that others have already. The last `"target":` is that of the action, because quotes in a text are written `\"`.
const ONLY_NEW: &str = r#"#!/bin/sh
# Lets a new file through, and refuses to change one that is on the server already.
file=$(sed 's/.*"target":"\([^"]*\)".*/\1/')
for main in origin/HEAD origin/main origin/master unknown; do
    git rev-parse -q --verify "$main" > /dev/null && break
done
if there=$(git ls-tree --name-only "$main" -- "$file"); then
    [ -z "$there" ] && echo allow || echo deny
else
    echo ask
fi
"#;

/// What git shouldn't take, as projects write it, and which files hold keys then. Each with a name that shows it.
const KEYS: [(&[&str], &str, &str); 11] = [
    (&[".env", "*.env", ".env*"], "*.env", ".env"),
    (&[".env.local", ".env*.local", ".env.*.local", ".env*", ".env.*"], "*.env.local", ".env.local"),
    (&[".env.production", ".env*", ".env.*"], "*.env.production", ".env.production"),
    (&[".envrc"], "*.envrc", ".envrc"),
    (&[".dev.vars", ".dev.vars*"], "*.dev.vars", ".dev.vars"),
    (&["*.pem"], "*.pem", "server.pem"),
    (&["*.key"], "*.key", "server.key"),
    (&["*.tfvars"], "*.tfvars", "prod.tfvars"),
    (&["secrets"], "secrets/*", "secrets/a.txt"),
    (&[".secrets"], ".secrets/*", ".secrets/a.txt"),
    (&["credentials.json"], "*credentials.json", "credentials.json"),
];

/// Files that say with what a project goes out, and the commands that do it. Each with a use of the tool that changes nothing.
const GOES_OUT: [(&[&str], &[&str], &str); 10] = [
    (&["wrangler.toml", "wrangler.json", "wrangler.jsonc"], &["wrangler deploy", "npx wrangler deploy"], "wrangler dev"),
    (&["fly.toml"], &["fly deploy"], "fly logs"),
    (&["firebase.json"], &["firebase deploy", "npx firebase deploy"], "firebase emulators:start"),
    (&["netlify.toml"], &["netlify deploy", "npx netlify deploy"], "netlify dev"),
    (&["vercel.json"], &["vercel*--prod", "npx vercel*--prod"], "vercel dev"),
    (&["cdk.json"], &["cdk deploy", "npx cdk deploy"], "cdk synth"),
    (&["Pulumi.yaml"], &["pulumi up"], "pulumi preview"),
    (&["serverless.yml"], &["serverless deploy", "sls deploy"], "serverless package"),
    (&["Chart.yaml"], &["helm install", "helm upgrade"], "helm template ."),
    (&["skaffold.yaml"], &["skaffold run"], "skaffold build"),
];

/// Files with checks that git runs before a commit.
const CHECKS: [&str; 7] = [".husky/pre-commit", ".husky/commit-msg", ".pre-commit-config.yaml", "lefthook.yml", "lefthook.yaml", ".lefthook.yml", ".githooks/pre-commit"];

/// A lock file, what it says about the tool of the project, what then isn't used, and what is.
type Tool = (&'static [&'static str], &'static str, &'static [&'static str], &'static str);
const PACKAGES: [Tool; 4] = [
    (&["pnpm-lock.yaml"], "This project uses pnpm.", &["npm install*", "npm i *", "yarn add*"], "pnpm install"),
    (&["yarn.lock"], "This project uses yarn.", &["npm install*", "npm i *", "pnpm add*"], "yarn install"),
    (&["bun.lock", "bun.lockb"], "This project uses bun.", &["npm install*", "npm i *", "yarn add*"], "bun install"),
    (&["package-lock.json"], "This project uses npm.", &["yarn add*", "pnpm add*", "pnpm install*"], "npm install"),
];
const PYTHON: [Tool; 2] = [
    (&["uv.lock"], "This project uses uv: uv add NAME, or uv sync.", &["pip install*", "poetry add*"], "uv sync"),
    (&["poetry.lock"], "This project uses Poetry: poetry add NAME, or poetry install.", &["pip install*", "uv add*"], "poetry install"),
];

/// Files that a Terraform project has. One alone, such as `variables.tf`, can be anything.
const TERRAFORM: [&str; 5] = ["main.tf", "providers.tf", "versions.tf", "backend.tf", ".terraform.lock.hcl"];
/// What lies in such a folder is there to be read or tried, and says nothing about the project itself.
const SAMPLES: [&str; 14] = ["test", "tests", "__tests__", "e2e", "e2e-tests", "testdata", "fixtures", "__fixtures__", "example", "examples", "demo", "demos", "docs", "templates"];
/// What the name of a script can say after `deploy`, `release` or `publish` if it brings something out. `release:notes` and `deploy-dry-run` don't.
const OUT: [&str; 9] = ["prod", "production", "live", "npm", "patch", "minor", "major", "latest", "all"];

/// An action as `run git status`: what it does, and on what.
fn action(text: &str) -> Action {
    let (effect, target) = text.split_once(' ').unwrap_or((text, ""));
    Action { effect: effect.into(), target: Some(target.into()), ..Action::default() }
}

/// A rule on one action, with some that it must refuse and some that look alike and are fine.
fn rule(on: &str, decide: &str, say: Option<&str>, breaks: &[String], keeps: &[String]) -> Rule {
    let (effect, target) = on.split_once(' ').unwrap_or((on, "*"));
    let say = say.map_or(String::new(), |say| format!("say = {say:?}\n"));
    Rule {
        item: format!("[[control]]\non = {{ effect = {effect:?}, target = {target:?} }}\ndecide = {decide:?}\n{say}"),
        program: None,
        breaks: breaks.iter().map(|text| action(text)).collect(),
        keeps: keeps.iter().map(|text| action(text)).collect(),
    }
}

/// A command that a person is asked about, however it goes on.
fn asks(command: &str, keeps: &str) -> Rule {
    rule(&format!("run {command}*"), "ask", None, &[format!("run {}", command.replace('*', " "))], &[format!("run {keeps}")])
}

/// A ready rule in a few words.
pub(super) fn told(rule: &Rule) -> String {
    let item = form::read(&format!("{}\n[end]\n", rule.item)).ok().and_then(|mut items| items.pop());
    let label = item.as_ref().map(apply::label).unwrap_or_default();
    match &rule.program {
        None => label,
        Some((_, script)) if script == ONLY_NEW => label.replacen("decide", "deny", 1) + ", if it is on the server already",
        Some((_, command)) => format!("finish only when {command} passes"),
    }
}

/// What speaks for the rules: a line of a file, or that the file is there.
fn sign(file: &str, number: usize, text: &str) -> Line {
    Line { file: file.into(), number, text: text.trim().into(), decided: None }
}

/// All that fit: first what a person said no to, then the ones that guard what can't be made good again.
pub(super) fn all(project: &Project) -> Vec<Suggestion> {
    let one = |found: Option<Suggestion>| found.into_iter().collect::<Vec<_>>();
    [refused(project), one(keys(project)), git(project), ends(project), one(numbers_hold(project)), one(checks(project)), one(migrations(project)), goes_out(project), one(tool(project, &PACKAGES)), one(tool(project, &PYTHON))].concat()
}

/// So many days back, gal looks for what a person said no to, and so many of those it offers.
const NO_DAYS: i64 = 30;
const NO_MOST: usize = 5;
/// Commands that only look. In a line that somebody refused, they aren't what was refused.
const LOOKS: [&str; 12] = ["cat", "cd", "echo", "grep", "head", "ls", "pwd", "sleep", "sort", "tail", "true", "wc"];
/// These say what they do in the word after their name, and some of them in the one after that too.
const SAY_MORE: [&str; 19] =
    ["aws", "az", "bun", "bunx", "cargo", "docker", "gcloud", "gh", "git", "go", "kubectl", "npm", "npx", "pip", "pnpm", "pnpx", "terraform", "uvx", "yarn"];
/// These do whatever they are given, so their name says nothing.
const ANYTHING: [&str; 10] = ["awk", "bash", "find", "node", "perl", "python", "ruby", "sed", "sh", "zsh"];

/// What a person said no to in this project: each becomes a rule that asks first. What it says in the project's file holds no command, which can hold a password.
fn refused(project: &Project) -> Vec<Suggestion> {
    let since = watch::now() - NO_DAYS * 86_400;
    let mut times: BTreeMap<String, usize> = BTreeMap::new();
    for agent in [Agent::Claude, Agent::Codex] {
        for (_, list) in watch::lists(agent, &project.root, since) {
            for did in watch::refused(agent, &list, &project.root, since) {
                if let Some(on) = asked_about(&did.call) {
                    *times.entry(on).or_default() += 1;
                }
            }
        }
    }
    let mut all: Vec<(String, usize)> = times.into_iter().collect();
    all.sort_by_key(|(_, n)| std::cmp::Reverse(*n));
    let offer = |(on, n): (String, usize)| {
        let line = sign("refused by a person", 0, &format!("{} in the last {NO_DAYS} days", past::times(n)));
        // What the rule stops at the least, by which one that is there already is known.
        Suggestion { line, rules: vec![rule(&on, "ask", None, &[on.trim_end_matches('*').into()], &[])] }
    };
    all.into_iter().take(NO_MOST).map(offer).collect()
}

/// What to ask about after a person refused this call: a tool of a server, or a command by its name and what it does.
fn asked_about(call: &Value) -> Option<String> {
    let tool = call["tool_name"].as_str()?;
    if tool.starts_with("mcp__") {
        return Some(tool.into());
    }
    // Of a file that somebody refused to have written, mostly the text was wrong and not the file.
    let line = shell::read(call["tool_input"]["command"].as_str().filter(|_| tool == "Bash")?);
    // Of a line with several commands that do something, nobody knows which one was meant. Of `sudo` and `timeout`, what they start is meant.
    let mut acting = line.commands.iter().filter(|c| !c.starts_another() && c.words.first().is_some_and(|w| !LOOKS.contains(&w.as_str())));
    let (one, None) = (acting.next()?, acting.next()) else { return None };
    let (written, name) = (one.words[0].as_str(), one.head());
    // `/usr/bin/git` is `git`, and a program of the project stays as it is written.
    let program = if written.starts_with('/') { name } else { written };
    if line.lost || shell::has_sign(program) || ANYTHING.contains(&one.program()) {
        return None;
    }
    let more = SAY_MORE.contains(&name);
    // A digit only where the word is surely no key or password: `aws s3`, `aws ec2`.
    let says = |w: &str| w.len() <= 20 && w.starts_with(|c: char| c.is_ascii_lowercase()) && w.chars().all(|c| c.is_ascii_lowercase() || c == '-' || c == ':' || (more && c.is_ascii_digit()));
    let mut head = vec![program];
    // `git -C app push` is `git push`.
    let second = if name == "git" { Some(one.git_does()).filter(|w| !w.is_empty()) } else { one.words.get(1).map(String::as_str) };
    match second {
        Some(word) if says(word) => {
            head.push(word);
            // `gh release delete`, `aws s3 rm`, `docker compose down`, `npm run deploy`.
            let deeper = ["aws", "az", "gcloud", "gh"].contains(&name) || word == "compose" || word == "run";
            head.extend(one.words.get(2).map(String::as_str).filter(|w| deeper && says(w)));
        }
        // Without the word that says what it does, the rule would ask about each use of the program.
        _ if more => return None,
        // How much `rm` takes away is in its options.
        Some(word) if name == "rm" && word.starts_with('-') && word.len() <= 4 => head.push(word),
        _ => {}
    }
    Some(format!("run {}*", head.join(" ")))
}

/// The files of the project itself, by their names.
fn own<'p>(project: &'p Project, names: &'p [&str]) -> impl Iterator<Item = &'p String> {
    project.files.iter().filter(|file| file.split('/').next_back().is_some_and(|name| names.contains(&name)) && !file.split('/').any(|part| SAMPLES.contains(&part)))
}

fn has(project: &Project, name: &str) -> bool {
    project.files.iter().any(|file| file == name)
}

/// Files with keys: those that git must not take, and their like that are here.
fn keys(project: &Project) -> Option<Suggestion> {
    let text = fs::read_to_string(project.root.join(".gitignore")).unwrap_or_default();
    let lines: Vec<(usize, &str, &str)> = text.lines().enumerate().map(|(n, line)| (n + 1, line, line.trim().trim_start_matches("**/").trim_matches('/'))).collect();
    let (mut from, mut closed): (Option<Line>, Vec<(String, String)>) = (None, Vec::new());
    for (written, pattern, name) in KEYS {
        if let Some((n, line, _)) = lines.iter().find(|(.., said)| written.contains(said)) {
            from = from.or_else(|| Some(sign(".gitignore", *n, line)));
            closed.push((pattern.into(), name.into()));
        }
    }
    // `.env.staging` that is here, if git leaves it out. `.env.example` is there for everybody, whatever git says.
    let shows = ["example", "sample", "template", "dist"];
    let name_of = |file: &str| file.rsplit('/').next().unwrap_or(file).to_string();
    let others = project.files.iter().filter(|file| name_of(file).starts_with(".env.") && !shows.iter().any(|end| file.ends_with(end)) && !closed.iter().any(|(pattern, _)| form::fits(pattern, file)));
    let others: Vec<&String> = others.take(8).filter(|file| finish::is_overlooked(&project.root, file)).collect();
    for file in others {
        let name = name_of(file);
        from = from.or_else(|| Some(sign(file, 0, "git leaves it out")));
        if !closed.iter().any(|(_, other)| *other == name) {
            closed.push((format!("*{name}"), name));
        }
    }
    let shown = shows.iter().map(|end| format!(".env.{end}")).find(|name| has(project, name));
    let say = |pattern: &str| match &shown {
        Some(name) if pattern.contains(".env") => format!("It holds keys. {name} shows their names."),
        _ => "It holds keys. Ask a person for what you need from it.".into(),
    };
    let fine = [format!("read {}", shown.as_deref().unwrap_or(".env.example")), "read README.md".into()];
    let rules = closed.iter().map(|(pattern, name)| rule(&format!("read {pattern}"), "deny", Some(&say(pattern)), &[format!("read {name}")], &fine)).collect();
    Some(Suggestion { line: from?, rules })
}

/// What can't be brought back: work that git doesn't have yet, and what others pushed.
fn git(project: &Project) -> Vec<Suggestion> {
    let all = |list: &[&str]| list.iter().map(|text| format!("run {text}")).collect::<Vec<_>>();
    let mut out = Vec::new();
    if finish::is_in_git(&project.root) {
        let rules = vec![
            rule("run git reset --hard*", "ask", None, &all(&["git reset --hard", "git reset --hard HEAD~1"]), &all(&["git reset HEAD a.txt", "git status"])),
            rule("run git clean -*f*", "ask", None, &all(&["git clean -fd", "git clean -xdf"]), &all(&["git clean -n", "git status"])),
        ];
        out.push(Suggestion { line: sign(".git", 0, "what isn't committed has no second copy"), rules });
    }
    if finish::has_a_server(&project.root) {
        let fine = all(&["git push origin main", "git push -u origin new"]);
        let rules = vec![
            rule("run git push*--force*", "ask", None, &all(&["git push --force", "git push origin main --force-with-lease"]), &fine),
            rule("run git push* -f*", "ask", None, &all(&["git push -f", "git push origin -f main"]), &fine),
        ];
        out.push(Suggestion { line: sign(".git", 0, "others have what is on the server"), rules });
    }
    out
}

/// Texts with numbers that name their sources: the work isn't done while one of them differs.
fn numbers_hold(project: &Project) -> Option<Suggestion> {
    let marked = |file: &String| {
        let text = fs::read_to_string(project.root.join(file)).ok()?;
        let line = numbers::first(&text)?;
        Some(sign(file, line, text.lines().nth(line - 1).unwrap_or_default()))
    };
    // Reports lie in docs/ as often as anywhere. What lies with the rules is no text of the project.
    let apart = |part: &str| part == ".agents" || (part != "docs" && SAMPLES.contains(&part));
    let line = project.files.iter().filter(|file| numbers::is_a_text(file) && !file.split('/').any(apart)).find_map(marked)?;
    let item = "[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"numbers\" }\n".into();
    Some(Suggestion { line, rules: vec![Rule { item, program: Some(("numbers".into(), "gal numbers".into())), breaks: Vec::new(), keeps: Vec::new() }] })
}

/// The commands with which the project checks itself: the work isn't done until they pass.
fn ends(project: &Project) -> Vec<Suggestion> {
    let package: serde_json::Value = project.says.iter().find(|(name, _)| name == "package.json").and_then(|(_, text)| serde_json::from_str(text).ok()).unwrap_or_default();
    // One that waits for changes never ends, and npm writes one that always fails.
    let is_one = |name: &str| package["scripts"][name].as_str().is_none_or(|script| !script.contains("watch") && !script.contains("no test specified"));
    let kinds: [&[&str]; 3] = [&["test", "tests", "check"], &["typecheck", "type-check", "check-types", "types", "tsc"], &["lint", "vet", "clippy"]];
    let found = kinds.iter().filter_map(|names| names.iter().find_map(|name| project.commands.get_key_value(*name)).filter(|(name, _)| is_one(name)));
    found
        .map(|(name, command)| {
            // In the name of the rule's program, `type:check` is `type-check`.
            let written = command.rsplit(' ').next().unwrap_or(name);
            let begins = [format!("\"{written}\""), format!("{written}:")];
            let line = |(file, text): &(String, String)| text.lines().enumerate().find(|(_, line)| begins.iter().any(|b| line.trim_start().starts_with(b.as_str()))).map(|(n, line)| sign(file, n + 1, line.trim().trim_end_matches(',')));
            let tool = |(file, _): &(String, String)| [("cargo", "Cargo.toml"), ("go ", "go.mod"), ("", "pyproject.toml")].iter().any(|(begin, name)| file == name && command.starts_with(begin)).then(|| sign(file, 0, &format!("checks itself with {command}")));
            let line = project.says.iter().find_map(line).or_else(|| project.says.iter().find_map(tool)).unwrap_or_else(|| sign(command, 0, ""));
            let item = format!("[[control]]\non = {{ effect = \"finish\" }}\ndecide = {{ program = {name:?} }}\n");
            Suggestion { line, rules: vec![Rule { item, program: Some((name.clone(), command.clone())), breaks: Vec::new(), keeps: Vec::new() }] }
        })
        .collect()
}

/// Checks before a commit that nobody should pass by.
fn checks(project: &Project) -> Option<Suggestion> {
    // The files of `.husky` can be any of those that git knows.
    let file = CHECKS.iter().find(|name| has(project, name))?;
    let all = |list: &[&str]| list.iter().map(|text| format!("run {text}")).collect::<Vec<_>>();
    let say = "The checks before a commit are there to be passed. Repair what they report.";
    let rules = vec![rule("run git*--no-verify*", "deny", Some(say), &all(&["git commit -m x --no-verify", "git push --no-verify"]), &all(&["git commit -m x", "git push"]))];
    Some(Suggestion { line: sign(file, 0, "checks each commit"), rules })
}

/// Migrations that somebody may have run already. They are where others have them from, so only what is on the server counts.
fn migrations(project: &Project) -> Option<Suggestion> {
    if !finish::knows_the_main_branch(&project.root) {
        return None;
    }
    let ends = [".sql", ".py", ".rb", ".ts", ".js", ".go", ".php", ".ex", ".exs", ".cs", ".java", ".kt"];
    // Each has a number or a day in its name. What lists them, such as `index.ts`, has none, and it changes with each new one.
    let folder = |file: &String| -> Option<String> {
        let parts: Vec<&str> = file.split('/').collect();
        let n = parts.iter().position(|part| ["migrations", "migrate", "alembic"].contains(part)).filter(|_| !parts.iter().any(|part| SAMPLES.contains(part)))?;
        let is_one = ends.iter().any(|end| file.ends_with(end)) && parts[n + 1..].iter().any(|part| part.contains(|c: char| c.is_ascii_digit()));
        is_one.then(|| parts[..=n].join("/"))
    };
    let folders: BTreeSet<String> = project.files.iter().filter_map(folder).collect();
    let name_of = |folder: &str| folder.rsplit('/').next().unwrap_or(folder).to_string();
    let many = |folder: &str| folder.contains('/') && folders.iter().filter(|other| name_of(other) == name_of(folder)).count() > 1;
    let targets: BTreeSet<String> = folders.iter().map(|folder| if many(folder) { format!("*/{}/*[0-9]*", name_of(folder)) } else { format!("{folder}/*[0-9]*") }).collect();
    let say = "Others have this migration already. Write a new one.";
    let item = |target: &String| format!("[[control]]\non = {{ effect = \"write\", target = {target:?} }}\ndecide = {{ program = \"only-new\" }}\nsay = {say:?}\n");
    let rules = targets.iter().map(|target| Rule { item: item(target), program: Some(("only-new".into(), ONLY_NEW.into())), breaks: Vec::new(), keeps: Vec::new() }).collect();
    Some(Suggestion { line: sign(folders.first()?, 0, "somebody may have run these already"), rules })
}

/// What reaches others, or changes real machines: a person says yes each time.
fn goes_out(project: &Project) -> Vec<Suggestion> {
    let mut out = Vec::new();
    if let Some(file) = own(project, &TERRAFORM).next() {
        let rules = ["terraform apply", "terraform destroy"].map(|command| asks(command, "terraform plan")).into();
        out.push(Suggestion { line: sign(file, 0, "changes real machines"), rules });
    }
    for (files, commands, fine) in GOES_OUT {
        if let Some(file) = own(project, files).next() {
            out.push(Suggestion { line: sign(file, 0, "brings this project out"), rules: commands.iter().map(|command| asks(command, fine)).collect() });
        }
    }
    for (file, text) in &project.says {
        let package = serde_json::from_str::<serde_json::Value>(text).ok().filter(|_| file == "package.json").unwrap_or_default();
        let runs = super::runner(&project.files);
        let name_of = |line: &str| -> Option<String> {
            let name = match file.as_str() {
                "package.json" => line.trim().strip_prefix('"')?.split_once("\":")?.0,
                "Makefile" | "justfile" => line.split_once(':')?.0.trim(),
                _ => return None,
            };
            (super::is_plain(name) && (file != "package.json" || package["scripts"][name].is_string())).then(|| name.into())
        };
        let names: Vec<(usize, &str, String)> = text.lines().enumerate().filter_map(|(n, line)| Some((n + 1, line, name_of(line)?))).collect();
        for (n, line, name) in &names {
            let mut words = name.split([':', '-', '_', '.']);
            if words.next().is_some_and(|first| ["deploy", "release", "publish"].contains(&first)) && words.all(|word| OUT.contains(&word)) {
                let command = match file.as_str() {
                    "Makefile" => format!("make {name}"),
                    "justfile" => format!("just {name}"),
                    _ => format!("{runs} run {name}"),
                };
                // `npm run release*` would be about `release:notes` too.
                let alone = !names.iter().any(|(.., other)| other != name && other.starts_with(name.as_str()));
                let one = if alone { asks(&command, "git status") } else { rule(&format!("run {command}"), "ask", None, &[format!("run {command}")], &["run git status".into()]) };
                out.push(Suggestion { line: sign(file, *n, line.trim().trim_end_matches(',')), rules: vec![one] });
            }
        }
        if package["name"].is_string() && package["version"].is_string() && package["private"] != true {
            out.push(Suggestion { line: sign(file, 0, "has a version and isn't private, so it can be published"), rules: vec![asks(&format!("{runs} publish"), &format!("{runs} pack"))] });
        }
    }
    out
}

/// The tool that the project uses for its packages, if all its lock files are of the same one. Somebody can need another one in a folder with another lock file.
fn tool(project: &Project, all: &[Tool]) -> Option<Suggestion> {
    let mut found = all.iter().filter(|(names, ..)| project.files.iter().any(|file| file.split('/').next_back().is_some_and(|name| names.contains(&name))));
    let (names, say, others, fine) = found.next().filter(|_| found.next().is_none())?;
    let file = names.iter().find(|name| has(project, name))?;
    let rules = others.iter().map(|command| rule(&format!("run {command}"), "deny", Some(say), &[format!("run {} left-pad", command.trim_end_matches([' ', '*']))], &[format!("run {fine}"), "run git status".into()])).collect();
    Some(Suggestion { line: sign(file, 0, &say[..=say.find(['.', ':']).unwrap_or(say.len() - 1)].trim_end_matches(['.', ':']).to_lowercase()), rules })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::form::Decision;

    /// Each rule refuses what it is there for, and leaves alone what looks alike: for every file that can speak for one.
    #[test]
    fn each_ready_rule_does_what_it_says() {
        let folder = tempfile::tempdir().unwrap();
        let root = folder.path().canonicalize().unwrap();
        let put = |name: &str, text: &str| {
            fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
            fs::write(root.join(name), text).unwrap();
        };
        assert!(all(&Project::read(&root).unwrap()).is_empty(), "nothing speaks for a rule in an empty folder");
        let git = |args: &[&str]| assert!(std::process::Command::new("git").args(args).current_dir(&root).output().unwrap().status.success(), "{args:?}");
        git(&["init", "-q"]);
        git(&["remote", "add", "origin", "https://example.org/a.git"]);
        git(&["-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "x"]);
        git(&["update-ref", "refs/remotes/origin/main", "HEAD"]);
        let ignored: String = KEYS.iter().flat_map(|(written, ..)| written.iter()).map(|name| format!("{name}\n")).collect();
        put(".gitignore", &(ignored + "!.env.example\n.env.staging\n"));
        ["README.md", ".env.example", ".env.staging", "db/migrate/001.sql", "main.tf", ".pre-commit-config.yaml", "pnpm-lock.yaml"].iter().for_each(|name| put(name, "x\n"));
        GOES_OUT.iter().for_each(|(files, ..)| put(files[0], "{}\n"));
        put("package.json", "{\n  \"name\": \"a\",\n  \"version\": \"1.0.0\",\n  \"scripts\": {\n    \"test\": \"vitest run\",\n    \"type:check\": \"tsc\",\n    \"deploy:prod\": \"x\",\n    \"deployed\": \"y\"\n  }\n}\n");
        put("Makefile", "release: test\n\techo\n");
        let project = Project::read(&root).unwrap();
        let found = all(&project);
        assert!(found[0].rules.iter().any(|rule| rule.item.contains("\"*.env.staging\"")) && !found[0].rules.iter().any(|rule| rule.item.contains("\"*.env.example\"")), "{:?}", found[0]);
        let signs: Vec<String> = found.iter().map(|one| format!("{}:{}", one.line.file, one.line.number)).collect();
        for sign in [".gitignore:1", ".git:0", "package.json:5", "package.json:6", ".pre-commit-config.yaml:0", "db/migrate:0", "main.tf:0", "fly.toml:0", "package.json:7", "package.json:0", "Makefile:1", "pnpm-lock.yaml:0"] {
            assert!(signs.iter().any(|s| s == sign), "{sign} is missing in {signs:?}");
        }
        assert!(!signs.contains(&"package.json:8".into()), "{signs:?}");
        let mut asked = 0;
        for rule in found.iter().flat_map(|one| &one.rules) {
            let items = form::read(&format!("{}\n[end]\n", rule.item)).unwrap_or_else(|why| panic!("{why}: {}", rule.item));
            assert!(items.iter().all(|item| item.unknown().is_none()), "{}", rule.item);
            let says = |action: &Action| super::super::would(&root, &items, action).unwrap();
            for action in &rule.breaks {
                assert!(says(action) > Decision::Allow, "{} lets {action:?} through", rule.item);
            }
            for action in &rule.keeps {
                assert_eq!(says(action), Decision::Allow, "{} is against {action:?}", rule.item);
            }
            asked += rule.breaks.len();
        }
        assert!(asked > 40, "{asked}");
    }

    /// What lists the migrations changes with each new one, so it is none of them.
    #[test]
    fn a_migration_has_a_number_or_a_day_in_its_name() {
        let closed = |files: &[&str]| {
            let folder = tempfile::tempdir().unwrap();
            let root = folder.path().canonicalize().unwrap();
            let git = |args: &[&str]| assert!(std::process::Command::new("git").args(args).current_dir(&root).output().unwrap().status.success(), "{args:?}");
            git(&["init", "-q"]);
            git(&["remote", "add", "origin", "https://example.org/a.git"]);
            git(&["-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "x"]);
            for name in files {
                fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
                fs::write(root.join(name), "").unwrap();
            }
            assert!(migrations(&Project::read(&root).unwrap()).is_none(), "nobody knows what is on the server");
            git(&["update-ref", "refs/remotes/origin/main", "HEAD"]);
            migrations(&Project::read(&root).unwrap()).map_or(Vec::new(), |found| found.rules.iter().map(|rule| rule.item.split('"').nth(3).unwrap_or_default().to_string()).collect())
        };
        for (files, targets) in [
            (&["prisma/migrations/20260102_a/migration.sql", "prisma/migrations/migration_lock.toml"][..], &["prisma/migrations/*[0-9]*"][..]),
            (&["alembic/env.py", "alembic/versions/3f2a_users.py"], &["alembic/*[0-9]*"]),
            (&["a/migrations/0001_initial.py", "b/migrations/0001_initial.py", "b/migrations/__init__.py"], &["*/migrations/*[0-9]*"]),
            (&["migrations/1.sql", "b/migrations/2.sql"], &["*/migrations/*[0-9]*", "migrations/*[0-9]*"]),
            (&["db/migrate/1_a.rb", "b/migrations/2.sql"], &["b/migrations/*[0-9]*", "db/migrate/*[0-9]*"]),
            (&["src/migrations/index.ts", "docs/migrations/v2.md", "scripts/migrate.py"], &[]),
        ] {
            assert_eq!(closed(files), targets, "{files:?}");
        }
    }

    /// `release:notes` brings nothing out, and an example says nothing about the project itself.
    #[test]
    fn what_goes_out_has_a_clear_name() {
        let folder = tempfile::tempdir().unwrap();
        let root = folder.path().canonicalize().unwrap();
        for (name, text) in [
            ("package.json", "{\n\"private\": true,\n\"scripts\": {\n\"release\": \"x\",\n\"release:notes\": \"x\",\n\"release:minor\": \"x\",\n\"deploy:prod\": \"x\",\n\"deploy-dry-run\": \"x\"\n}\n}\n"),
            ("Makefile", "publish: build\n\techo\nrelease-notes:\n\techo\n"),
            ("examples/a/fly.toml", ""),
            ("tests/fixtures/main.tf", ""),
            ("infra/variables.tf", ""),
            ("pnpm-lock.yaml", ""),
            ("examples/a/package-lock.json", ""),
            ("uv.lock", ""),
        ] {
            fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
            fs::write(root.join(name), text).unwrap();
        }
        let rules: Vec<String> = all(&Project::read(&root).unwrap()).iter().flat_map(|one| &one.rules).map(told).collect();
        assert_eq!(rules, ["ask run pnpm run release", "ask run pnpm run release:minor*", "ask run pnpm run deploy:prod*", "ask run make publish*", "deny run pip install*", "deny run poetry add*"]);
    }

    /// A lock file of another tool too says that nobody knows which one it is, and a test that never ends is none.
    #[test]
    fn a_ready_rule_needs_a_clear_sign() {
        let folder = tempfile::tempdir().unwrap();
        let root = folder.path().canonicalize().unwrap();
        for (name, text) in [("yarn.lock", ""), ("package-lock.json", ""), ("package.json", "{\"private\": true, \"name\": \"a\", \"version\": \"1.0.0\", \"scripts\": {\"test\": \"jest --watch\"}}"), (".env.example", "A=\n"), ("db/migrate/1.sql", "")] {
            fs::create_dir_all(root.join(name).parent().unwrap()).unwrap();
            fs::write(root.join(name), text).unwrap();
        }
        let found = all(&Project::read(&root).unwrap());
        assert!(found.is_empty(), "{:?}", found.iter().map(|one| &one.line).collect::<Vec<_>>());
    }

    #[test]
    fn a_refused_call_is_asked_about_by_what_it_does() {
        use serde_json::json;
        let bash = |command: &str| asked_about(&json!({ "tool_name": "Bash", "tool_input": { "command": command } }));
        for (command, on) in [
            ("git push origin main", "run git push*"),
            ("cd app && git push --force 2>&1 | tail -3", "run git push*"),
            ("gh pr view 5 --web", "run gh pr view*"),
            ("aws s3 ls s3://bucket/x", "run aws s3 ls*"),
            ("docker compose down -v", "run docker compose down*"),
            ("npm run deploy:prod", "run npm run deploy:prod*"),
            ("rm -rf build", "run rm -rf*"),
            ("rm build/a.o", "run rm*"),
            ("timeout 30 git push", "run git push*"),
            ("sudo make deploy", "run make deploy*"),
            ("nohup ./serve.sh &", "run ./serve.sh*"),
            ("/usr/bin/git -C app push", "run git push*"),
            ("curl -H 'Authorization: Bearer s3cret' https://example.org/x", "run curl*"),
            ("TOKEN=s3cret ./deploy.sh", "run ./deploy.sh*"),
            ("mytool sk-abc123", "run mytool*"),
        ] {
            assert_eq!(bash(command).as_deref(), Some(on), "{command}");
        }
        // Nobody knows which part was meant, or the name of the program says nothing.
        for command in ["git add -A && git commit -m done", "python3.12 clean.py", "bash -c 'rm -rf build'", "find . -name '*.log' -delete", "npx -y cowsay hi", "ls -la", "$TOOL --now", "npm"] {
            assert_eq!(bash(command), None, "{command}");
        }
        assert_eq!(asked_about(&json!({ "tool_name": "mcp__shop__refund", "tool_input": {} })).as_deref(), Some("mcp__shop__refund"));
        assert_eq!(asked_about(&json!({ "tool_name": "Write", "tool_input": { "file_path": "a" } })), None);
    }
}
