//! The plugin with our skill, as the script makes it, and the commands that our words tell a person to type.

use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::sync::LazyLock;

const BIN: &str = env!("CARGO_BIN_EXE_gal");

/// The folder of the product.
fn product() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap().into()
}

fn make(folder: &Path) -> Output {
    Command::new("python3").arg("-I").arg(product().join("plugin/make.py")).arg(folder).output().unwrap()
}

/// All files of a folder, by their names in it.
fn files(folder: &Path) -> BTreeMap<String, Vec<u8>> {
    let mut out = BTreeMap::new();
    let mut todo = vec![folder.to_path_buf()];
    while let Some(next) = todo.pop() {
        for entry in fs::read_dir(next).unwrap().map(|e| e.unwrap()) {
            assert!(!entry.file_type().unwrap().is_symlink(), "a directory of plugins takes no links: {:?}", entry.path());
            match entry.file_type().unwrap().is_dir() {
                true => todo.push(entry.path()),
                false => drop(out.insert(entry.path().strip_prefix(folder).unwrap().to_string_lossy().into_owned(), fs::read(entry.path()).unwrap())),
            }
        }
    }
    out
}

#[test]
fn the_plugin_has_what_each_agent_reads() {
    let dir = tempfile::tempdir().unwrap();
    let (one, two) = (dir.path().join("one"), dir.path().join("two"));
    let made = make(&one);
    assert!(made.status.success(), "{}", String::from_utf8_lossy(&made.stderr));
    let all = files(&one);
    let skill = "skills/agent-instructions-and-rules/SKILL.md";
    let names = [".claude-plugin/icon.png", ".claude-plugin/marketplace.json", ".claude-plugin/plugin.json", "LICENSE", "PRIVACY.md", "README.md", "gemini-extension.json", "plugin.json", skill];
    assert_eq!(all.keys().map(String::as_str).collect::<Vec<_>>(), names);

    let read = |name: &str| -> Value { serde_json::from_slice(&all[name]).unwrap() };
    for name in [".claude-plugin/plugin.json", "plugin.json", "gemini-extension.json"] {
        assert_eq!((&read(name)["name"], &read(name)["version"]), (&"gal".into(), &env!("CARGO_PKG_VERSION").into()), "{name}");
    }
    // The directory of Claude reads the icon and the privacy note from here.
    let listed = read(".claude-plugin/plugin.json");
    assert_eq!((&listed["icon"], &listed["privacyPolicyUrl"]), (&".claude-plugin/icon.png".into(), &"https://github.com/gal-run/plugin/blob/main/PRIVACY.md".into()));

    // `claude plugin install gal@gal-run`
    let market = read(".claude-plugin/marketplace.json");
    assert_eq!((&market["name"], &market["plugins"][0]["name"], &market["plugins"][0]["source"]), (&"gal-run".into(), &"gal".into(), &"./".into()));

    // The head of the skill: Codex tells its model only the name, and a skill lies in a folder with its name. No agent takes more than 1,024 signs.
    let text = String::from_utf8(all[skill].clone()).unwrap();
    let head = text.strip_prefix("---\n").and_then(|rest| rest.split_once("\n---\n")).unwrap().0;
    let field = |name: &str| head.lines().find_map(|line| line.strip_prefix(name)?.strip_prefix(": ")).unwrap_or_default();
    assert_eq!(field("name"), "agent-instructions-and-rules");
    assert!((200..=1024).contains(&field("description").chars().count()), "{}", field("description"));
    assert!(!field("description").contains(": "), "without quotes, YAML takes this for another field");
    assert!(!text.contains("| sh"), "the skill carries a line that downloads and runs, and the directory of Claude warns of that");

    // The same twice, and never over something that is there.
    make(&two);
    assert!(all == files(&two), "it isn't the same each time");
    fs::write(two.join("README.md"), "mine").unwrap();
    assert!(!make(&two).status.success());
    assert_eq!(fs::read_to_string(two.join("README.md")).unwrap(), "mine");
}

/// Each command and each option that our pages and the skill name is one that `gal` knows.
#[test]
fn every_command_in_our_words_exists() {
    static CODE: LazyLock<regex::Regex> = LazyLock::new(|| regex::Regex::new(r"(?s)```.*?```|`[^`\n]+`").unwrap());
    static TYPED: LazyLock<regex::Regex> = LazyLock::new(|| regex::Regex::new(r"(?m)(?:^|[`$|;(] ?|&& )gal ([a-z]+)([^`|;&#\n]*)").unwrap());
    let nowhere = tempfile::tempdir().unwrap();
    let mut helps: BTreeMap<String, String> = BTreeMap::new();
    let mut pages: Vec<PathBuf> = fs::read_dir(product().join("docs")).unwrap().map(|e| e.unwrap().path()).collect();
    pages.extend(["README.md", "plugin/README.md", "plugin/the-skill.md"].map(|name| product().join(name)));
    let mut seen = 0;
    for page in pages.iter().filter(|p| p.extension().is_some_and(|e| e == "md")) {
        let text = fs::read_to_string(page).unwrap();
        for typed in CODE.find_iter(&text).flat_map(|code| TYPED.captures_iter(code.as_str())) {
            let (command, rest) = (&typed[1], &typed[2]);
            // Only the agents start this one.
            if command == "follow" {
                continue;
            }
            let help = helps.entry(command.into()).or_insert_with(|| {
                let out = Command::new(BIN).env_clear().env("HOME", nowhere.path()).current_dir(nowhere.path()).args([command, "--help"]).output().unwrap();
                assert!(out.status.success(), "{}: there is no `gal {command}`", page.display());
                String::from_utf8(out.stdout).unwrap()
            });
            for option in rest.split_whitespace().filter(|word| word.starts_with("--")).map(|word| word.trim_end_matches(['.', ',', ')', ':'])) {
                let option = option.split('=').next().unwrap();
                assert!(help.split(|c: char| c.is_whitespace() || ",[]<>=".contains(c)).any(|word| word == option), "{}: `gal {command}` has no {option}", page.display());
            }
            seen += 1;
        }
    }
    assert!(seen > 100 && helps.len() > 9, "only {seen} commands of {} kinds were found", helps.len());
}
