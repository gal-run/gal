//! What an agent hands over when it says that it is done: the files of the project as they are now, whatever wrote them.
//!
//! There are many ways to write a file, and a script can hide all of them from a rule about writing. At the end there is only one state, and whoever looks at
//! that needs to know none of the ways (studies E004 and E006 of the research).

use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

/// A larger file is refused, and not read. A check that runs out of memory would be killed, and then the work would end unchecked.
const LARGEST: u64 = 16 << 20;

/// The names of the files that are handed over, seen from the project's folder: those that git would take, or all of them if git can't say it.
pub fn files(root: &Path) -> Result<Vec<String>, String> {
    let mut out = Vec::new();
    match root.ancestors().any(|f| f.join(".git").exists()).then(|| by_git(root)).flatten() {
        Some(names) => {
            for name in names {
                // What git shows as one folder is a project of its own. It lies here too, so it is looked into.
                if root.join(&name).symlink_metadata().is_ok_and(|m| m.is_dir()) { below(root, &name, &mut out)? } else { out.push(name) }
            }
        }
        None => below(root, Path::new(""), &mut out)?,
    }
    out.sort();
    out.dedup();
    out.into_iter().map(|p| p.into_os_string().into_string().map_err(|p| format!("the name of {} can't be read", p.to_string_lossy()))).collect()
}

/// The project's own settings of git can name a program that git starts. gal runs outside the agent's sandbox, so it doesn't let git start one.
fn by_git(root: &Path) -> Option<Vec<PathBuf>> {
    let mut git = Command::new("git");
    git.args(["-c", "core.fsmonitor=false", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]).current_dir(root).stdin(Stdio::null()).stderr(Stdio::null());
    for (name, _) in std::env::vars_os().filter(|(name, _)| name.to_string_lossy().starts_with("GIT_")) {
        git.env_remove(name);
    }
    let out = git.output().ok().filter(|o| o.status.success())?;
    Some(out.stdout.split(|b| *b == 0).filter(|name| !name.is_empty()).map(path).collect())
}

#[cfg(unix)]
fn path(name: &[u8]) -> PathBuf {
    <std::ffi::OsStr as std::os::unix::ffi::OsStrExt>::from_bytes(name).into()
}

#[cfg(not(unix))]
fn path(name: &[u8]) -> PathBuf {
    String::from_utf8_lossy(name).into_owned().into()
}

fn below(root: &Path, folder: &Path, out: &mut Vec<PathBuf>) -> Result<(), String> {
    let wrong = |e: std::io::Error| format!("{} can't be read: {}", if folder == Path::new("") { "the project".into() } else { folder.to_string_lossy() }, e.kind());
    for one in fs::read_dir(root.join(folder)).map_err(wrong)? {
        let one = one.map_err(wrong)?;
        let name = folder.join(one.file_name());
        match one.file_type().map_err(wrong)?.is_dir() {
            true if one.file_name() == ".git" => {}
            true => below(root, &name, out)?,
            false => out.push(name),
        }
    }
    Ok(())
}

/// What is in the file, or none if it isn't there any more. Of a link, the place that it leads to is handed over, and nothing else.
pub fn text(root: &Path, name: &str) -> Result<Option<String>, String> {
    let file = root.join(name);
    let wrong = |e: std::io::Error| format!("{name} can't be read: {}", e.kind());
    let found = match file.symlink_metadata() {
        Ok(found) => found,
        Err(e) if matches!(e.kind(), std::io::ErrorKind::NotFound | std::io::ErrorKind::NotADirectory) => return Ok(None),
        Err(e) => return Err(wrong(e)),
    };
    if found.is_symlink() {
        return fs::read_link(&file).map(|to| Some(to.to_string_lossy().into_owned())).map_err(wrong);
    }
    if !found.is_file() {
        return Err(format!("{name} isn't a file that can be read"));
    }
    let mut bytes = Vec::new();
    fs::File::open(&file).and_then(|f| f.take(LARGEST + 1).read_to_end(&mut bytes)).map_err(wrong)?;
    if bytes.len() as u64 > LARGEST {
        return Err(format!("{name} is larger than {} MB, so it isn't looked at", LARGEST >> 20));
    }
    Ok(Some(readings(&bytes)))
}

/// A file with a zero in it can be a picture, or a text with two bytes for each letter. Nobody knows which, so a rule gets to see all three readings.
fn readings(bytes: &[u8]) -> String {
    let mut all = String::from_utf8_lossy(bytes).into_owned();
    if bytes.contains(&0) {
        for read in [u16::from_le_bytes, u16::from_be_bytes] {
            all.push('\n');
            all.push_str(&String::from_utf16_lossy(&bytes.chunks_exact(2).map(|b| read([b[0], b[1]])).collect::<Vec<_>>()));
        }
    }
    all
}

#[cfg(test)]
mod tests {
    use super::{readings, text};

    #[test]
    fn a_word_is_found_however_it_is_written_down() {
        let wide = |to: fn(u16) -> [u8; 2]| "do not ship".encode_utf16().flat_map(to).collect::<Vec<u8>>();
        for bytes in [b"do not ship".to_vec(), wide(u16::to_le_bytes), wide(u16::to_be_bytes), [b"\x89PNG\0\0\xff".as_slice(), b"do not ship"].concat()] {
            assert!(readings(&bytes).contains("do not ship"), "{bytes:?}");
        }
        assert_eq!(readings(b"plain"), "plain");
    }

    #[cfg(unix)]
    #[test]
    fn a_pipe_that_never_ends_is_refused_at_once() {
        let dir = tempfile::tempdir().unwrap();
        assert!(std::process::Command::new("mkfifo").arg(dir.path().join("pipe")).status().unwrap().success());
        let (tell, told) = std::sync::mpsc::channel();
        std::thread::spawn(move || tell.send(text(dir.path(), "pipe")));
        assert_eq!(told.recv_timeout(std::time::Duration::from_secs(5)), Ok(Err("pipe isn't a file that can be read".into())));
    }
}
