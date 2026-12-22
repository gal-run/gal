//! The files this scanner knows as an agent's configuration, at any depth. Recognising a file is separate from the study's registry: the registry says
//! which half a file belongs to, this says which agent and kind the scanner itself takes a file to be. A file the scanner recognises and the registry
//! does not name is reported as "not coded in 001".

/// What the scanner takes a file to be.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Recognized {
    pub agent: &'static str,
    pub kind: &'static str,
}

fn is(agent: &'static str, kind: &'static str) -> Option<Recognized> {
    Some(Recognized { agent, kind })
}

/// The last two segments are `a` then `b`.
fn tail_pair(seg: &[&str], a: &str, b: &str) -> bool {
    seg.len() >= 2 && seg[seg.len() - 2] == a && seg[seg.len() - 1] == b
}

/// A file somewhere under a directory `a/b`.
fn under_pair(seg: &[&str], a: &str, b: &str) -> bool {
    seg.len() >= 3 && (0..seg.len() - 2).any(|i| seg[i] == a && seg[i + 1] == b)
}

/// Agent and kind of a known configuration path (relative, `/`-separated), or `None`.
pub fn classify(rel: &str) -> Option<Recognized> {
    let seg: Vec<&str> = rel.split('/').collect();
    match seg[seg.len() - 1] {
        "CLAUDE.md" => return is("claude", "instruction"),
        "AGENTS.md" => return is("codex", "instruction"),
        "GEMINI.md" => return is("gemini", "instruction"),
        ".cursorrules" => return is("cursor", "instruction"),
        ".windsurfrules" => return is("windsurf", "instruction"),
        ".mcp.json" => return is("mcp", "mcp"),
        _ => {}
    }
    if tail_pair(&seg, ".claude", "settings.json") {
        return is("claude", "settings");
    }
    if tail_pair(&seg, ".claude", "settings.local.json") {
        return is("claude", "settings-local");
    }
    for dir in ["agents", "commands", "skills", "hooks", "rules"] {
        if under_pair(&seg, ".claude", dir) {
            return is("claude", dir);
        }
    }
    if tail_pair(&seg, ".codex", "config.toml") {
        return is("codex", "config");
    }
    if tail_pair(&seg, ".codex", "hooks.json") {
        return is("codex", "hooks");
    }
    if under_pair(&seg, ".codex", "rules") {
        return is("codex", "rules");
    }
    if tail_pair(&seg, ".cursor", "mcp.json") {
        return is("cursor", "mcp");
    }
    if under_pair(&seg, ".cursor", "rules") {
        return is("cursor", "rules");
    }
    if tail_pair(&seg, ".vscode", "mcp.json") {
        return is("mcp", "mcp");
    }
    if tail_pair(&seg, ".github", "copilot-instructions.md") || under_pair(&seg, ".github", "instructions") {
        return is("copilot", "instruction");
    }
    if under_pair(&seg, ".windsurf", "rules") || tail_pair(&seg, ".windsurf", "rules") {
        return is("windsurf", "rules");
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    fn got(p: &str) -> Option<(&'static str, &'static str)> {
        classify(p).map(|r| (r.agent, r.kind))
    }

    #[test]
    fn it_knows_each_agents_files() {
        for (path, expected) in [
            ("CLAUDE.md", ("claude", "instruction")),
            ("AGENTS.md", ("codex", "instruction")),
            ("GEMINI.md", ("gemini", "instruction")),
            (".cursorrules", ("cursor", "instruction")),
            (".windsurfrules", ("windsurf", "instruction")),
            (".mcp.json", ("mcp", "mcp")),
            (".claude/settings.json", ("claude", "settings")),
            (".claude/settings.local.json", ("claude", "settings-local")),
            (".claude/agents/reviewer.md", ("claude", "agents")),
            (".claude/commands/ship.md", ("claude", "commands")),
            (".claude/skills/x/SKILL.md", ("claude", "skills")),
            (".claude/hooks/pre.sh", ("claude", "hooks")),
            (".claude/rules/style.md", ("claude", "rules")),
            (".codex/config.toml", ("codex", "config")),
            (".codex/hooks.json", ("codex", "hooks")),
            (".codex/rules/default.rules", ("codex", "rules")),
            (".cursor/mcp.json", ("cursor", "mcp")),
            (".cursor/rules/style.mdc", ("cursor", "rules")),
            (".vscode/mcp.json", ("mcp", "mcp")),
            (".github/copilot-instructions.md", ("copilot", "instruction")),
            (".github/instructions/ts.instructions.md", ("copilot", "instruction")),
            (".windsurf/rules/style.md", ("windsurf", "rules")),
        ] {
            assert_eq!(got(path), Some(expected), "{path}");
        }
    }

    #[test]
    fn it_finds_them_at_any_depth() {
        assert_eq!(got("packages/app/CLAUDE.md"), Some(("claude", "instruction")));
        assert_eq!(got("a/b/.claude/settings.json"), Some(("claude", "settings")));
        assert_eq!(got("services/x/.cursor/rules/a/b.mdc"), Some(("cursor", "rules")));
    }

    #[test]
    fn it_does_not_take_look_alikes_for_agent_files() {
        for path in ["README.md", "CLAUDE.md.bak", "xCLAUDE.md", "settings.json", ".claude/other.json", ".claude", ".claude/agents", ".github/other.md", "config.toml", ".env", ".gitignore"] {
            assert_eq!(got(path), None, "{path}");
        }
    }
}
