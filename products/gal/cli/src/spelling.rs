//! A setting whose name is misspelled does nothing, and no agent but Codex says so (question 018). The names come from the agents' documentation (question 024).
//!
//! Only a name that is close to a documented one is told. A name that is far from all of them can be a new setting, or one that the maker doesn't document.

use serde_json::Value;

const CLAUDE: &str = include_str!("../../../../research/agent-configuration/024-one-form-for-every-file/data/fields.json");
const CODEX: &str = include_str!("../../../../research/agent-configuration/024-one-form-for-every-file/data/codex/fields.json");

/// Names from the documentation, each cut at its dots. A part such as `<name>` stands for any name.
fn documented(codex: bool) -> Vec<Vec<String>> {
    let (text, file) = if codex { (CODEX, "config.toml") } else { (CLAUDE, "settings.json") };
    let all: Value = serde_json::from_str(text).expect("the study's data");
    let fields = all["fields"].as_array().into_iter().flatten().filter_map(|f| Some((f["kind"].as_str()?, f["name"].as_str()?)));
    let names = fields.filter_map(|(kind, name)| match kind {
        "hook event" if !codex => Some(format!("hooks.{name}")),
        kind if kind == file => Some(name.split(" = ").next().unwrap_or(name).to_string()),
        _ => None,
    });
    names.map(|n| n.split('.').map(String::from).collect()).collect()
}

/// Names in the settings that are close to a documented one, each with the name that it may stand for.
pub fn slips(settings: &Value, codex: bool) -> Vec<(String, String)> {
    let mut out = Vec::new();
    look(settings, &documented(codex).iter().map(Vec::as_slice).collect::<Vec<_>>(), "", &mut out);
    out
}

fn look(value: &Value, names: &[&[String]], above: &str, out: &mut Vec<(String, String)>) {
    let Some(table) = value.as_object() else { return };
    // With no documented names in here, or with names that a person chooses, there is nothing to compare.
    if names.is_empty() || names.iter().any(|n| n[0].starts_with('<')) {
        return;
    }
    for (key, inside) in table {
        let here: Vec<&[String]> = names.iter().filter(|n| n[0] == *key).map(|n| &n[1..]).filter(|n| !n.is_empty()).collect();
        if names.iter().any(|n| n[0] == *key) {
            look(inside, &here, &format!("{above}{key}."), out);
            continue;
        }
        let near = names.iter().map(|n| &n[0]).filter(|n| !table.contains_key(*n)).map(|n| (distance(key, n), n)).min();
        // One slip in a short name, and up to two in a longer one.
        if let Some((_, meant)) = near.filter(|(d, _)| *d <= if key.len() < 8 { 1 } else { 2 }) {
            out.push((format!("{above}{key}"), meant.clone()));
        }
    }
}

/// The fewest slips from one word to the other: a letter more, less or changed, or two neighbours swapped.
fn distance(a: &str, b: &str) -> usize {
    let (a, b): (Vec<char>, Vec<char>) = (a.chars().collect(), b.chars().collect());
    let mut d = vec![vec![0; b.len() + 1]; a.len() + 1];
    for i in 0..=a.len() {
        for j in 0..=b.len() {
            d[i][j] = if i == 0 || j == 0 {
                i + j
            } else {
                let swapped = i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1];
                let best = (d[i - 1][j] + 1).min(d[i][j - 1] + 1).min(d[i - 1][j - 1] + usize::from(a[i - 1] != b[j - 1]));
                if swapped { best.min(d[i - 2][j - 2] + 1) } else { best }
            };
        }
    }
    d[a.len()][b.len()]
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn question_018_a_slip_is_found_and_a_new_name_is_not() {
        let found = |v: Value, codex| slips(&v, codex).into_iter().map(|(a, b)| format!("{a}>{b}")).collect::<Vec<_>>();
        assert_eq!(found(json!({"permisions": {}, "permissions": {"denny": [], "allow": []}, "hooks": {"PreToolUze": []}, "efortLevel": "high"}), false), ["permissions.denny>deny", "hooks.PreToolUze>PreToolUse", "efortLevel>effortLevel"]);
        assert_eq!(found(json!({"permisions": {"deny": []}}), false), ["permisions>permissions"]);
        assert_eq!(found(json!({"modle": "x", "features": {"omit_skil_descriptions": false}, "mcp_servers": {"modell": {}}, "sandbox_mod": "x"}), true), ["modle>model", "sandbox_mod>sandbox_mode"]);
        assert!(found(json!({"somethingNew": 1, "env": {"PATHS": "x"}, "x": 1}), false).is_empty());
        // Every documented name is right.
        for codex in [false, true] {
            for name in documented(codex) {
                let v = name.iter().rev().fold(json!(1), |inside, part| json!({ part.clone(): inside }));
                assert!(slips(&v, codex).is_empty(), "{name:?}");
            }
        }
    }
}
