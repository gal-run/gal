//! What an agent hands over when it says that it is done: the files of the project as they are now, whatever wrote them.
//!
//! There are many ways to write a file, and a script can hide all of them from a rule about writing. At the end there is only one state, and whoever looks at
//! that needs to know none of the ways (studies E004 and E006 of the research).

use crate::shell::Search;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

/// A larger file is refused, and not read. A check that runs out of memory would be killed, and then the work would end unchecked.
const LARGEST: u64 = 16 << 20;

/// The names of the files that are handed over, seen from the project's folder: those that git would take, or all of them if git can't say it.
pub fn files(root: &Path) -> Result<Vec<String>, String> {
    let mut out = Vec::new();
    match named(root) {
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

/// The names that git would take. None if it can't say it.
pub fn named(root: &Path) -> Option<Vec<PathBuf>> {
    let asked = root.ancestors().any(|f| f.join(".git").exists()) && !is_left_out(root);
    asked.then(|| names(root, &["ls-files", "-z", "--cached", "--others", "--exclude-standard"])).flatten()
}

/// Whether the project lies in a folder that git keeps without it, such as a home folder with a list of what to keep. Then git names no file of it.
fn is_left_out(root: &Path) -> bool {
    !root.join(".git").exists() && git(root, &["check-ignore", "--quiet", "--no-index", "."]).is_some()
}

/// What git kept of a file: in which project, and under which name of its own.
#[derive(Debug, Clone)]
pub struct Kept {
    project: PathBuf,
    id: String,
}

impl Kept {
    pub fn text(&self) -> Option<String> {
        git(&self.project, &["cat-file", "blob", &self.id]).map(|b| readings(&b))
    }
}

/// Which of the files that are asked about are new, different or gone since this state of the project, each with what git kept of it. None if git can't say it. The
/// files are read and compared here: git may start a program that the project names, and it can be told to overlook a change.
pub fn changed(root: &Path, since: &str, about: &dyn Fn(&str) -> bool) -> Option<BTreeMap<String, Option<Kept>>> {
    if is_left_out(root) {
        return None;
    }
    let mut out = BTreeMap::new();
    compare(root, "", since, about, &mut out)?;
    Some(out)
}

/// The same for a project that lies `under` a folder of another one.
fn compare(project: &Path, under: &str, since: &str, about: &dyn Fn(&str) -> bool, out: &mut BTreeMap<String, Option<Kept>>) -> Option<()> {
    let text = |args: &[&str]| String::from_utf8(git(project, args)?).ok();
    let tree = text(&["rev-parse", "--verify", "--quiet", "--end-of-options", &format!("{since}^{{tree}}")])?;
    // `MODE KIND ID` and the name, and `TAG MODE ID STAGE` and the name.
    let split = |list: String, id: usize| -> Vec<(String, String, String)> {
        list.split('\0').filter_map(|line| line.split_once('\t')).filter_map(|(about, name)| Some((name.into(), about.split(' ').next()?.into(), about.split(' ').nth(id)?.into()))).collect()
    };
    let kept = split(text(&["ls-tree", "-r", "-z", tree.trim()])?, 2);
    // Those that were files or links, and not projects in the project.
    let files: BTreeSet<String> = kept.iter().filter(|(_, mode, _)| mode != "160000").map(|(name, ..)| name.clone()).collect();
    let mut old: BTreeMap<String, String> = kept.into_iter().map(|(name, _, id)| (name, id)).collect();
    let mut now: BTreeMap<String, (String, String)> = split(text(&["ls-files", "-z", "-t", "--stage"])?, 2).into_iter().map(|(name, tag, id)| (name, (tag, id))).collect();
    let others = text(&["ls-files", "-z", "--others", "--exclude-standard"])?;
    now.extend(others.split('\0').filter(|n| !n.is_empty()).map(|n| (n.trim_end_matches('/').to_string(), Default::default())));
    for (name, (tag, id)) in now {
        let (path, whole, before) = (project.join(&name), format!("{under}{name}"), old.remove(&name));
        let found = path.symlink_metadata();
        // With a sparse checkout, git leaves files out here and keeps them.
        if tag == "S" && found.is_err() && before.as_ref() == Some(&id) {
            continue;
        }
        if !found.is_ok_and(|m| m.is_dir()) {
            if about(&whole) && before.as_ref().is_none_or(|id| !same(project, &name, id)) {
                out.insert(whole, before.map(|id| Kept { project: project.into(), id }));
            }
            continue;
        }
        // A file or a link whose place a folder took is gone, also while the index still names it.
        if let Some(id) = before.clone().filter(|_| files.contains(&name) && about(&whole)) {
            out.insert(whole.clone(), Some(Kept { project: project.into(), id }));
        }
        let fetched = path.join(".git").exists();
        if !fetched {
            // A project in the project that wasn't fetched. Only its number can be compared, and nobody sees what is in it.
            let there = format!("{whole}/");
            if before.as_ref() != Some(&id) && (about(&whole) || about(&there)) {
                out.insert(there, None);
            }
            if fs::read_dir(&path).ok()?.next().is_none() {
                continue;
            }
        }
        if !fetched || before.is_none_or(|id| compare(&path, &format!("{whole}/"), &id, about, out).is_none()) {
            // It is new here, git doesn't know its old state any more, or files lie there that git knows nothing of. So all of it counts.
            let mut all = Vec::new();
            below(project, Path::new(&name), &mut all).ok()?;
            for file in all {
                let whole = format!("{under}{}", file.to_str()?);
                if about(&whole) {
                    out.insert(whole, None);
                }
            }
        }
    }
    out.extend(old.into_iter().map(|(name, id)| (format!("{under}{name}"), Some(Kept { project: project.into(), id }))).filter(|(name, _)| about(name)));
    Some(())
}

/// Is this file still what git kept under this name?
fn same(root: &Path, name: &str, id: &str) -> bool {
    let path = root.join(name);
    let bytes = match path.symlink_metadata() {
        Ok(m) if m.is_symlink() => fs::read_link(&path).ok().map(|to| to.to_string_lossy().into_owned().into_bytes()),
        Ok(m) if m.is_file() => fs::read(&path).ok(),
        _ => None,
    };
    let Some(bytes) = bytes else { return false };
    let hex = |algorithm, parts: &[&[u8]]| -> String { ring::digest::digest(algorithm, &parts.concat()).as_ref().iter().map(|b| format!("{b:02x}")).collect() };
    let of = |b: &[u8]| hex(if id.len() == 64 { &ring::digest::SHA256 } else { &ring::digest::SHA1_FOR_LEGACY_USE_ONLY }, &[format!("blob {}\0", b.len()).as_bytes(), b]) == id;
    // git may write lines with another end than it keeps, and it keeps a file of Git LFS as a note with the file's sum.
    let lines = || bytes.windows(2).any(|two| two == b"\r\n") && of(&String::from_utf8_lossy(&bytes).replace("\r\n", "\n").into_bytes());
    let note = || Kept { project: root.into(), id: id.into() }.text().is_some_and(|note| note.starts_with("version https://git-lfs") && note.contains(&format!("oid sha256:{}\n", hex(&ring::digest::SHA256, &[&bytes]))));
    of(&bytes) || lines() || note()
}

/// git's own name for a state of the project.
pub fn state(root: &Path, name: &str) -> Option<String> {
    Some(String::from_utf8(git(root, &["rev-parse", "--verify", "--quiet", "--end-of-options", &format!("{name}^{{commit}}")])?).ok()?.trim().to_string())
}

/// Where this state of the project and the one that is here went apart. What came in there later isn't part of the change here.
pub fn apart(root: &Path, since: &str) -> Option<String> {
    Some(String::from_utf8(git(root, &["merge-base", since, &state(root, "HEAD")?])?).ok()?.trim().to_string())
}

/// What a file with this name held in that state of the project, or none if there was no such file.
pub fn held(root: &Path, state: &str, name: &str) -> Result<Option<String>, String> {
    let name = format!("./{name}");
    let there = git(root, &["ls-tree", "-z", state, "--", &name]).ok_or(format!("git can't say what was in {state}"))?;
    if there.is_empty() {
        return Ok(None);
    }
    git(root, &["show", "--no-textconv", &format!("{state}:{name}")]).map(|b| Some(String::from_utf8_lossy(&b).into_owned())).ok_or(format!("git doesn't have {name} of {state} here"))
}

/// Is git told to overlook this file, as people do with what a build makes?
pub fn is_overlooked(folder: &Path, name: &str) -> bool {
    git(folder, &["check-ignore", "--quiet", "--", name]).is_some()
}

/// Is the project kept in git?
pub fn is_in_git(root: &Path) -> bool {
    git(root, &["rev-parse", "--is-inside-work-tree"]).is_some_and(|said| said.starts_with(b"true"))
}

/// Does the project know a server that others have it from?
pub fn has_a_server(root: &Path) -> bool {
    git(root, &["remote"]).is_some_and(|names| !names.is_empty())
}

/// Does git know here what is on the server's main branch?
pub fn knows_the_main_branch(root: &Path) -> bool {
    ["origin/HEAD", "origin/main", "origin/master"].iter().any(|main| git(root, &["rev-parse", "-q", "--verify", main]).is_some())
}

/// The project's own settings of git can name a program that git starts, also one that fetches what isn't here. gal runs outside the agent's sandbox, so it doesn't
/// let git start one.
pub fn asks_git(root: &Path, args: &[&str]) -> Command {
    let mut git = Command::new("git");
    git.args(["-c", "core.fsmonitor=false", "-c", "protocol.allow=never"]).args(args).current_dir(root).stdin(Stdio::null()).stderr(Stdio::null());
    for (name, _) in std::env::vars_os().filter(|(name, _)| name.to_string_lossy().starts_with("GIT_")) {
        git.env_remove(name);
    }
    // An empty list allows no way to another place, whatever the project's settings say about a single one.
    git.env("GIT_ALLOW_PROTOCOL", "").env("GIT_NO_LAZY_FETCH", "1").env("GIT_OPTIONAL_LOCKS", "0");
    git
}

fn git(root: &Path, args: &[&str]) -> Option<Vec<u8>> {
    asks_git(root, args).output().ok().filter(|o| o.status.success()).map(|o| o.stdout)
}

/// Which of these files a search in the folder leaves out: those that git ignores, or all that it doesn't keep, or all that it does. None, if git can't say it or
/// ignores the whole folder: who names such a folder wants what is in it.
pub fn left_out(folder: &Path, files: &[PathBuf], how: &Search) -> BTreeSet<PathBuf> {
    let inside: Vec<&str> = files.iter().filter_map(|f| f.strip_prefix(folder).ok()?.to_str()).collect();
    if inside.is_empty() || how.new && !how.ignored && git(folder, &["check-ignore", "-q", "."]).is_some() {
        return BTreeSet::new();
    }
    // What git is asked for, and whether the search opens these or all but these
    let (which, opens): (&[&str], bool) = match how {
        _ if !how.new => (&["--cached"], true),
        _ if how.loose && how.ignored => (&["--others"], true),
        _ if how.loose => (&["--others", "--exclude-standard"], true),
        _ => (&["--others", "--ignored", "--exclude-standard"], false),
    };
    let Some(said) = names(folder, &[&["--literal-pathspecs", "ls-files", "-z"], which, &["--"], &inside].concat()) else { return BTreeSet::new() };
    files.iter().filter(|f| f.strip_prefix(folder).is_ok_and(|name| said.iter().any(|s| s == name) != opens)).cloned().collect()
}

fn names(root: &Path, args: &[&str]) -> Option<Vec<PathBuf>> {
    Some(git(root, args)?.split(|b| *b == 0).filter(|name| !name.is_empty()).map(path).collect())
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
