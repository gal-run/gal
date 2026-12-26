//! One question to a model, for what no program can decide: what a sentence means as a rule (`gal suggest`), and whether a text is good enough (`judge`).
//!
//! It goes through an agent that is installed here, with the person's own sign-in, and without tools, settings or tool servers. So whatever stands in the
//! question, the answer is only a text, and gal decides what follows from it.

use crate::agent::Agent;
use serde_json::Value;
use std::io::{Read, Write};
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

/// Set where a question is answered. The rules of a company are there too, and one that asks another agent at the end would ask about the answer, and so on.
pub const INSIDE: &str = "GAL_ASKED";

/// What a question needs besides itself.
pub struct Asked<'a> {
    pub words: &'a str,
    /// A JSON Schema that the answer has to fit.
    pub shape: &'a Value,
    pub model: Option<&'a str>,
    pub most: Duration,
}

/// The one of the two that is installed here. If both are, the one that works here is asked, because its person has signed in there.
pub fn installed(works: Agent) -> Option<Agent> {
    let folders: Vec<PathBuf> = std::env::split_paths(&std::env::var_os("PATH")?).collect();
    let mut both = [Agent::Claude, Agent::Codex];
    both.sort_by_key(|a| *a != works);
    both.into_iter().find(|a| folders.iter().any(|f| f.join(a.word()).is_file()))
}

/// A name for a question or a file, which nobody can find another one for.
pub fn name(of: impl AsRef<[u8]>) -> String {
    ring::digest::digest(&ring::digest::SHA256, of.as_ref()).as_ref().iter().map(|b| format!("{b:02x}")).collect()
}

/// The answer, and what it cost in dollars if the agent says so.
pub fn answer(agent: Agent, asked: &Asked, question: &str) -> Result<(Value, Option<f64>), String> {
    let folder = Folder::new()?;
    let shape = asked.shape.to_string();
    let mut program = Command::new(agent.word());
    match agent {
        Agent::Claude => {
            program.args(["-p", "--output-format", "json", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--tools", "", "--setting-sources", ""]);
            program.args(["--system-prompt", asked.words, "--json-schema", &shape]);
        }
        Agent::Codex => {
            std::fs::write(folder.0.join("shape.json"), &shape).map_err(|e| e.to_string())?;
            // Without the person's settings, which can name tool servers. Only the sign-in stays.
            program.args(["exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "-s", "read-only", "--output-schema", "shape.json", "-o", "answer.json"]);
            program.args(["features.shell_tool=false", "web_search=\"disabled\"", "model_reasoning_effort=\"medium\""].iter().flat_map(|c| ["-c", c]));
        }
        other => return Err(format!("only Claude Code and Codex can be asked, and not {}", other.name())),
    }
    program.args(asked.model.iter().flat_map(|m| ["--model", m]));
    let question = if agent == Agent::Codex {
        program.arg("-");
        format!("{}\n\n{question}", asked.words)
    } else {
        question.into()
    };
    let out = heard(program.current_dir(&folder.0).env(INSIDE, "1"), question, asked.most).map_err(|why| format!("{} {why}", agent.name()))?;
    if agent == Agent::Codex {
        let text = std::fs::read_to_string(folder.0.join("answer.json")).map_err(|_| "Codex gave no answer")?;
        return Ok((serde_json::from_str(&text).map_err(|_| "Codex gave an answer that can't be read")?, None));
    }
    let all: Value = serde_json::from_str(&out).map_err(|_| "Claude Code gave an answer that can't be read")?;
    if all["is_error"] == true {
        return Err(format!("Claude Code says: {}", all["result"].as_str().unwrap_or("it didn't work").chars().take(300).collect::<String>()));
    }
    let said = Some(all["structured_output"].clone()).filter(|v| !v.is_null()).ok_or("Claude Code gave an answer without the parts that were asked for")?;
    Ok((said, all["total_cost_usd"].as_f64()))
}

/// Starts it with the question as its input, and gives what it printed.
pub fn heard(program: &mut Command, question: String, most: Duration) -> Result<String, String> {
    let mut child = program.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).spawn().map_err(|e| format!("didn't start: {}", e.kind()))?;
    let (stdin, stdout) = (child.stdin.take(), child.stdout.take());
    // In threads of their own, so that neither waits for the other.
    std::thread::spawn(move || stdin.map(|mut i| i.write_all(question.as_bytes())));
    let reads = std::thread::spawn(move || {
        let mut text = String::new();
        stdout.map(|mut o| o.read_to_string(&mut text));
        text
    });
    let start = Instant::now();
    loop {
        match child.try_wait().map_err(|e| e.to_string())? {
            Some(_) => return reads.join().map_err(|_| "gave an answer that can't be read".into()),
            None if start.elapsed() > most => {
                let _ = child.kill().and_then(|()| child.wait());
                return Err(format!("gave no answer in {} seconds", most.as_secs()));
            }
            None => std::thread::sleep(Duration::from_millis(20)),
        }
    }
}

/// An empty folder that is gone afterwards, so that the agent finds no project around it.
struct Folder(PathBuf);

impl Folder {
    fn new() -> Result<Self, String> {
        let path = std::env::temp_dir().join(format!("gal-{}", crate::trial::word()));
        std::fs::create_dir(&path).map_err(|e| format!("{}: {}", path.display(), e.kind()))?;
        Ok(Folder(path))
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}
