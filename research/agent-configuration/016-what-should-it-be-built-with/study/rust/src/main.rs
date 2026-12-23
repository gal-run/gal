//! The part of `gal scan` that costs time: walk a folder, read the settings files and the skills' headers, print a line for each file.
use std::fs;
use std::io::{self, BufWriter, Write};
use std::path::Path;

const SKIP: [&str; 4] = ["node_modules", ".git", "dist", "target"];

fn walk(folder: &Path, name: &str, depth: usize, files: &mut Vec<String>) {
    let Ok(entries) = fs::read_dir(folder) else { return };
    let mut entries: Vec<_> = entries.flatten().filter_map(|e| Some((e.file_name().into_string().ok()?, e.file_type().ok()?))).collect();
    entries.sort_by(|a, b| a.0.cmp(&b.0));
    for (entry, kind) in entries {
        if files.len() == 5000 {
            return;
        }
        let path = if name.is_empty() { entry.clone() } else { format!("{name}/{entry}") };
        if kind.is_file() {
            files.push(path);
        } else if kind.is_dir() && depth < 8 && !SKIP.contains(&entry.as_str()) {
            walk(&folder.join(&entry), &path, depth + 1, files);
        }
    }
}

fn skill(text: &str) -> &'static str {
    let Some(rest) = text.strip_prefix("---\n") else { return "no name" };
    let header = &rest[..rest.find("\n---").unwrap_or(rest.len())];
    let has = |key: &str| header.lines().any(|line| line.strip_prefix(key).is_some_and(|value| !value.trim().is_empty()));
    if !has("name:") {
        "no name"
    } else if !has("description:") {
        "no description"
    } else {
        "ok"
    }
}

fn answer(root: &Path, path: &str) -> &'static str {
    let read = || String::from_utf8_lossy(&fs::read(root.join(path)).unwrap_or_default()).into_owned();
    let said = |ok| if ok { "ok" } else { "can't be read" };
    if path.ends_with(".json") {
        said(serde_json::from_str::<serde_json::Value>(&read()).is_ok())
    } else if path.ends_with(".toml") {
        said(toml::from_str::<toml::Table>(&read()).is_ok())
    } else if path.rsplit('/').next() == Some("SKILL.md") {
        skill(&read())
    } else {
        "-"
    }
}

fn main() -> io::Result<()> {
    let root = std::env::args().nth(1).expect("a folder");
    let root = Path::new(&root);
    let mut files = Vec::new();
    walk(root, "", 0, &mut files);
    let mut out = BufWriter::new(io::stdout().lock());
    for path in files {
        writeln!(out, "{path}\t{}", answer(root, &path))?;
    }
    Ok(())
}
