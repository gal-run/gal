//! Runs a check or a judge with a time limit.

use std::io::{Read, Write};
use std::path::Path;
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant};

pub struct Finished {
    pub ok: bool,
    pub code: String,
    /// All of its standard output.
    pub out: String,
    /// The last 500 characters of what the program printed.
    pub said: String,
}

/// Runs `argv` in `root`. `Err` when it could not start or ran out of time.
pub fn run(argv: &[String], root: &Path, input: &str, limit: Duration) -> Result<Finished, String> {
    let (program, args) = argv.split_first().ok_or("no program")?;
    let mut command = Command::new(program);
    command.args(args).current_dir(root).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped());
    #[cfg(unix)]
    std::os::unix::process::CommandExt::process_group(&mut command, 0);
    let mut child = command.spawn().map_err(|e| format!("could not run: {}", e.kind()))?;
    let (mut stdin, stdout, stderr) = (child.stdin.take(), child.stdout.take(), child.stderr.take());
    let input = input.to_owned();
    // A program that never reads its input must not hold the gate, so the write has its own thread.
    thread::spawn(move || stdin.as_mut().map(|s| s.write_all(input.as_bytes())));
    let (out, err) = (reader(stdout), reader(stderr));
    let start = Instant::now();
    let status = loop {
        if let Some(status) = child.try_wait().map_err(|e| format!("could not run: {}", e.kind()))? {
            break status;
        }
        if start.elapsed() >= limit {
            stop(&mut child);
            return Err("could not run: out of time".into());
        }
        thread::sleep(Duration::from_millis(10));
    };
    let left = limit.saturating_sub(start.elapsed());
    let said = out.recv_timeout(left).and_then(|o| Ok((o, err.recv_timeout(left)?)));
    // Something the program started still holds its output open. It could still change the state.
    let Ok((out, err)) = said else {
        stop(&mut child);
        return Err("could not run: left a process behind".into());
    };
    let code = status.code().map_or("a signal".into(), |c| c.to_string());
    let said = tail(if out.trim().is_empty() { err.trim() } else { out.trim() });
    Ok(Finished { ok: status.success(), code, out, said })
}

fn reader(pipe: Option<impl Read + Send + 'static>) -> std::sync::mpsc::Receiver<String> {
    let (send, receive) = std::sync::mpsc::channel();
    thread::spawn(move || {
        let mut bytes = Vec::new();
        if let Some(mut pipe) = pipe {
            let _ = pipe.read_to_end(&mut bytes);
        }
        let _ = send.send(String::from_utf8_lossy(&bytes).into_owned());
    });
    receive
}

/// Stops the program and everything in its group.
fn stop(child: &mut std::process::Child) {
    #[cfg(unix)]
    let _ = Command::new("kill").args(["-KILL", "--", &format!("-{}", child.id())]).stderr(Stdio::null()).status();
    let _ = child.kill();
    let _ = child.wait();
}

fn tail(text: &str) -> String {
    let skip = text.chars().count().saturating_sub(500);
    text.chars().skip(skip).collect()
}
