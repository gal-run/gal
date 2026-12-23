//! Reads lines {"format", "text"} and prints what a Rust reader makes of each text.
use serde_json::{Value, json};
use std::io::BufRead;

fn from_toml(v: toml::Value) -> Value {
    match v {
        toml::Value::String(s) => json!(s),
        toml::Value::Integer(n) => json!(n),
        toml::Value::Float(f) if f.is_finite() => json!(f),
        toml::Value::Float(f) => json!({"number": f.to_string()}),
        toml::Value::Boolean(b) => json!(b),
        toml::Value::Datetime(_) => json!({"date": true}),
        toml::Value::Array(a) => a.into_iter().map(from_toml).collect(),
        toml::Value::Table(t) => Value::Object(t.into_iter().map(|(k, v)| (k, from_toml(v))).collect()),
    }
}

fn from_yaml(v: serde_yaml_ng::Value) -> Value {
    use serde_yaml_ng::Value as Y;
    match v {
        Y::Mapping(m) => Value::Object(m.into_iter().map(|(k, v)| (k.as_str().map_or_else(|| serde_yaml_ng::to_string(&k).unwrap_or_default().trim().to_string(), str::to_string), from_yaml(v))).collect()),
        Y::Sequence(s) => s.into_iter().map(from_yaml).collect(),
        Y::Number(n) if n.as_f64().is_some_and(|f| !f.is_finite()) => json!({"number": n.to_string()}),
        Y::Tagged(t) => json!({"tag": t.tag.to_string(), "value": from_yaml(t.value)}),
        other => serde_json::to_value(other).unwrap_or(Value::Null),
    }
}

fn main() {
    for line in std::io::stdin().lock().lines() {
        let line: Value = serde_json::from_str(&line.unwrap()).unwrap();
        let text = line["text"].as_str().unwrap();
        let (name, value) = match line["format"].as_str().unwrap() {
            "TOML" => ("toml", toml::from_str::<toml::Value>(text).ok().map(from_toml)),
            "JSON" => ("serde_json", serde_json::from_str(text).ok()),
            "JSON with Comments" => ("jsonc-parser (Rust)", jsonc_parser::parse_to_serde_value::<Value>(text, &Default::default()).ok()),
            _ => ("serde_yaml_ng", serde_yaml_ng::from_str(text).ok().map(from_yaml)),
        };
        println!("{}", json!({name: value.map_or(json!({"refused": true}), |v| json!({"value": v}))}));
    }
}
