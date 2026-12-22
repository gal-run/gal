//! The library against the study's own data and code: same table for 27 agents, same decisions as the reference.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::Command;

use gal_enforcement::gate::answer;
use gal_enforcement::points::{agents, point_for, Point};
use gal_enforcement::rules::{Object, Settles};
use serde_json::{json, Value};

fn here() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).to_path_buf()
}

fn study() -> PathBuf {
    here().join("../../../research/agent-configuration")
}

fn points_py(args: &[&str]) -> String {
    let out = Command::new("python3").args(["-I", "-B"]).arg(here().join("data/points.py")).args(args).output().unwrap();
    assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
    String::from_utf8(out.stdout).unwrap()
}

#[test]
fn the_agent_table_is_the_one_the_study_gives() {
    assert_eq!(points_py(&[]), std::fs::read_to_string(here().join("data/points.json")).unwrap());
    assert_eq!(agents().len(), 27);
}

/// E006's published table: how many of the 236 real rules have a place, for each agent.
#[test]
fn placement_gives_the_studys_numbers_for_every_agent() {
    let corpus: Vec<(usize, Object, Settles)> = serde_json::from_str(&points_py(&["corpus"])).unwrap();
    let table = std::fs::read_to_string(study().join("E006-the-foundation/data/placement-20261214.tsv")).unwrap();
    let expected: BTreeMap<&str, Vec<usize>> = table
        .lines()
        .filter(|l| l.starts_with('V'))
        .map(|l| {
            let mut cells = l.split('\t');
            (cells.next().unwrap(), cells.map(|c| c.parse().unwrap()).collect())
        })
        .collect();
    assert_eq!(expected.len(), 27);
    for agent in agents().values() {
        let mut points = agent.points.clone();
        points.insert(Point::Host);
        let mut counts = vec![0; 4];
        for (group, object, settles) in &corpus {
            if *group == 3 || point_for(*object, *settles, &points).is_some() {
                counts[*group] += 1;
            }
        }
        assert_eq!(counts, expected[agent.reference.as_str()], "{}", agent.name);
    }
}

const RULES: &str = r#"
[[rule]]
id = "marker"
text = "No file under src/ contains DO-NOT-SHIP."
settles = "handover"
object = "files"
check = { kind = "absent", paths = "src/*", pattern = "DO-NOT-SHIP" }

[[rule]]
id = "license"
text = "Every Python file under src/ starts with the license line."
settles = "handover"
object = "files"
check = { kind = "present", paths = "src/*.py", pattern = '\A# SPDX' }

[[rule]]
id = "force-push"
text = "Never force push."
settles = "action"
object = "commands"
check = { kind = "deny-command", pattern = 'git\s+push\b.*(--force|-f\b)' }

[[rule]]
id = "reply"
text = "Do not use the word LGTM in replies."
settles = "handover"
object = "reply"
check = { kind = "absent", paths = "-", pattern = "LGTM" }

[[rule]]
id = "program"
text = "The file ok exists."
settles = "handover"
object = "files"
check = { kind = "command", argv = ["test", "-e", "ok"] }

[[rule]]
id = "judged"
text = "Prefer readability over cleverness."
settles = "handover"
object = "files"
judge = { argv = ["test", "!", "-e", "clever"] }
"#;

/// 288 combinations of state, reply and command. The two implementations must refuse the same rules.
#[test]
fn the_gate_decides_as_the_reference_does() {
    let files: [(&str, &[u8]); 6] = [
        ("src/a.py", b"# SPDX MIT\n"),
        ("src/deep/b.py", b"no header\n"),
        ("src/n.txt", b"x DO-NOT-SHIP y"),
        ("ok", b""),
        ("clever", b""),
        ("src/binary", &[0xff]),
    ];
    let mut cases = Vec::new();
    for mask in 0..64u32 {
        for reply in [Some("done"), Some("LGTM, done"), None] {
            let mut event = json!({"hook_event_name": "Stop"});
            if let Some(reply) = reply {
                event["last_assistant_message"] = json!(reply);
            }
            cases.push((mask, event));
        }
    }
    let commands = ["git push -f", "git push --force origin main", "git  push origin a", "echo push -f", "git push -force", ""];
    for i in 0..96usize {
        let command = format!("{}{}", ["", "cd x && ", "sudo "][i % 3], commands[i % commands.len()]);
        cases.push((
            i as u32 % 64,
            json!({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}),
        ));
    }
    assert_eq!(cases.len(), 288);

    let temp = tempfile::tempdir().unwrap();
    let rules = temp.path().join("rules.toml");
    std::fs::write(&rules, RULES).unwrap();
    let mut input = Vec::new();
    let mut ours = Vec::new();
    for (i, (mask, mut event)) in cases.into_iter().enumerate() {
        let root = temp.path().join(i.to_string());
        std::fs::create_dir_all(root.join("src/deep")).unwrap();
        for (bit, (name, bytes)) in files.iter().enumerate() {
            if mask & (1 << bit) != 0 {
                std::fs::write(root.join(name), bytes).unwrap();
            }
        }
        event["cwd"] = json!(root);
        let bytes = serde_json::to_vec(&event).unwrap();
        let got = answer(&rules, &root, Some(&root), 600, &bytes);
        let refused = got.code == 2 || !got.stdout.is_empty();
        let receipts = std::fs::read_to_string(root.join(".enforce/receipts.jsonl")).unwrap();
        let receipt: Value = serde_json::from_str(receipts.lines().last().unwrap()).unwrap();
        ours.push((refused, receipt["rules"].clone()));
        std::fs::remove_dir_all(root.join(".enforce")).unwrap();
        input.push(event);
    }

    let script = "import json,sys; sys.path.insert(0, sys.argv[1]); import enforce\n\
        doc = enforce.load(sys.argv[2]); out = []\n\
        for e in json.load(sys.stdin):\n\
        \x20   try:\n\
        \x20       r = enforce.hook(doc, e); last = open(e['cwd'] + '/.enforce/receipts.jsonl').read().splitlines()[-1]\n\
        \x20       out.append([bool(r), json.loads(last)['rules']])\n\
        \x20   except UnicodeError: out.append([True, None])\n\
        print(json.dumps(out))";
    let mut child = Command::new("python3")
        .args(["-I", "-B", "-c", script])
        .arg(study().join("E006-the-foundation/reference"))
        .arg(&rules)
        .stdin(std::process::Stdio::piped())
        .stdout(std::process::Stdio::piped())
        .spawn()
        .unwrap();
    std::io::Write::write_all(&mut child.stdin.take().unwrap(), &serde_json::to_vec(&input).unwrap()).unwrap();
    let out = child.wait_with_output().unwrap();
    assert!(out.status.success());
    let theirs: Vec<(bool, Value)> = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(theirs.len(), ours.len());
    let mut refusals = 0;
    for (i, (us, them)) in ours.iter().zip(&theirs).enumerate() {
        assert_eq!(us.0, them.0, "{}", input[i]);
        // The reference stops at a file it can't read. We refuse too, and still name the rules.
        if !them.1.is_null() {
            assert_eq!(us.1, them.1, "{}", input[i]);
        }
        refusals += usize::from(us.0);
    }
    assert!(refusals > 50 && refusals < 280, "{refusals} refusals: the cases must hold both answers");
}
