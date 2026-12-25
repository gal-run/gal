//! A bounded, read-only walk of a folder: names and sizes only. A file is never opened, so nothing in it can be read, printed or sent anywhere.
//!
//! The bounds are fixed: depth 16, 50,000 files. The directories `node_modules`, `.git`, `dist` and `target` are not entered, nor is one that says of itself
//! that it is an installed Python or a cache. The files of a folder count before those in its subfolders, so the limit never hides what lies at the top.
//! A symlink to a file inside the folder is listed (with the size of its target); a symlink to anything outside the folder, to a directory, or that does
//! not resolve is skipped. Order is deterministic: names sorted as JavaScript sorts strings (UTF-16 code units), so the same folder always gives the same list.

use std::cmp::Ordering;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

/// Directories below this depth are not entered.
pub const MAX_DEPTH: usize = 16;
/// The walk stops after this many files.
pub const MAX_FILES: usize = 50_000;
const SKIP_DIRS: [&str; 4] = ["node_modules", ".git", "dist", "target"];
/// A folder with one of these holds what a program put there: a Python environment, or a cache (https://bford.info/cachedir).
const MADE: [&str; 2] = ["pyvenv.cfg", "CACHEDIR.TAG"];

/// Bounds of a walk.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Limits {
    pub max_depth: usize,
    pub max_files: usize,
}

impl Default for Limits {
    fn default() -> Self {
        Self { max_depth: MAX_DEPTH, max_files: MAX_FILES }
    }
}

/// A file the walk found: its path relative to the folder (`/`-separated) and its size in bytes.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Walked {
    pub path: String,
    pub bytes: u64,
}

/// What a walk found. `stopped` is true when the file limit ended it, so the list may be incomplete.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Walk {
    pub files: Vec<Walked>,
    pub stopped: bool,
}

/// Walk `root`. An error means the folder itself cannot be read; anything unreadable inside it is skipped.
pub fn walk(root: &Path, limits: Limits) -> io::Result<Walk> {
    let real = fs::canonicalize(root)?;
    if !fs::metadata(&real)?.is_dir() {
        return Err(io::Error::new(io::ErrorKind::InvalidInput, "not a folder"));
    }
    let mut walker = Walker { root: &real, limits, files: Vec::new(), stopped: false };
    walker.recurse(&real, "", 0);
    // The same order for whole paths, folder by folder.
    walker.files.sort_by_cached_key(|file| file.path.encode_utf16().map(|c| if c == u16::from(b'/') { 0 } else { c }).collect::<Vec<_>>());
    Ok(Walk { files: walker.files, stopped: walker.stopped })
}

/// JavaScript's default string order (UTF-16 code units), so the list matches the Node scanner's.
fn cmp_js(a: &str, b: &str) -> Ordering {
    a.encode_utf16().cmp(b.encode_utf16())
}

struct Walker<'a> {
    root: &'a Path,
    limits: Limits,
    files: Vec<Walked>,
    stopped: bool,
}

impl Walker<'_> {
    /// Record one file, or stop the walk when the limit is reached. Returns false when it stopped.
    fn push(&mut self, path: String, bytes: u64) -> bool {
        if self.files.len() >= self.limits.max_files {
            self.stopped = true;
            return false;
        }
        self.files.push(Walked { path, bytes });
        true
    }

    fn recurse(&mut self, dir: &Path, rel_dir: &str, depth: usize) {
        let Ok(read) = fs::read_dir(dir) else { return };
        let mut entries: Vec<(String, fs::DirEntry)> =
            read.filter_map(Result::ok).filter_map(|e| e.file_name().into_string().ok().map(|n| (n, e))).collect();
        if depth > 0 && entries.iter().any(|(name, _)| MADE.contains(&name.as_str())) {
            return;
        }
        entries.sort_by(|a, b| cmp_js(&a.0, &b.0));
        let (folders, files): (Vec<_>, Vec<_>) = entries.into_iter().partition(|(_, entry)| entry.file_type().is_ok_and(|kind| kind.is_dir()));
        for (name, entry) in files.into_iter().chain(folders) {
            if self.stopped {
                return;
            }
            let rel = if rel_dir.is_empty() { name.clone() } else { format!("{rel_dir}/{name}") };
            let abs: PathBuf = dir.join(&name);
            let Ok(kind) = entry.file_type() else { continue };
            if kind.is_symlink() {
                // Only a link to a file inside the folder is listed; the link itself is never followed into a directory.
                let Ok(target) = fs::canonicalize(&abs) else { continue };
                let Ok(meta) = fs::metadata(&target) else { continue };
                if target.starts_with(self.root) && meta.is_file() && !self.push(rel, meta.len()) {
                    return;
                }
            } else if kind.is_dir() {
                if !SKIP_DIRS.contains(&name.as_str()) && depth < self.limits.max_depth {
                    self.recurse(&abs, &rel, depth + 1);
                }
            } else if kind.is_file() {
                let Ok(meta) = fs::symlink_metadata(&abs) else { continue };
                if !self.push(rel, meta.len()) {
                    return;
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::unix::fs::{symlink, PermissionsExt};
    use tempfile::TempDir;

    fn tree(files: &[&str]) -> TempDir {
        let dir = tempfile::tempdir().unwrap();
        for rel in files {
            let abs = dir.path().join(rel);
            fs::create_dir_all(abs.parent().unwrap()).unwrap();
            fs::write(abs, rel.as_bytes()).unwrap();
        }
        dir
    }

    fn paths(w: &Walk) -> Vec<&str> {
        w.files.iter().map(|f| f.path.as_str()).collect()
    }

    #[test]
    fn it_lists_files_in_a_stable_order_with_their_sizes() {
        let dir = tree(&["b.md", "a/z.md", "a/B.md", "A.md"]);
        let w = walk(dir.path(), Limits::default()).unwrap();
        assert_eq!(paths(&w), vec!["A.md", "a/B.md", "a/z.md", "b.md"], "UTF-16 order: capitals first");
        assert_eq!(w.files[0].bytes, "A.md".len() as u64);
        assert!(!w.stopped);
    }

    #[test]
    fn it_never_opens_a_file() {
        let dir = tree(&["CLAUDE.md"]);
        let path = dir.path().join("CLAUDE.md");
        fs::set_permissions(&path, fs::Permissions::from_mode(0o000)).unwrap();
        let w = walk(dir.path(), Limits::default()).unwrap();
        assert_eq!(paths(&w), vec!["CLAUDE.md"], "a file nobody can read is still listed, because only its name and size are used");
        fs::set_permissions(&path, fs::Permissions::from_mode(0o644)).unwrap();
    }

    #[test]
    fn it_skips_the_directories_it_is_told_to_skip() {
        let dir = tree(&["node_modules/x/CLAUDE.md", ".git/CLAUDE.md", "dist/CLAUDE.md", "target/CLAUDE.md", "src/CLAUDE.md"]);
        assert_eq!(paths(&walk(dir.path(), Limits::default()).unwrap()), vec!["src/CLAUDE.md"]);
    }

    #[test]
    fn it_skips_an_installed_python_and_a_cache() {
        let dir = tree(&["env/pyvenv.cfg", "env/lib/a.py", ".cache/CACHEDIR.TAG", ".cache/b", "web/AGENTS.md"]);
        assert_eq!(paths(&walk(dir.path(), Limits::default()).unwrap()), vec!["web/AGENTS.md"]);
        let env = walk(&dir.path().join("env"), Limits::default()).unwrap();
        assert_eq!(paths(&env), vec!["lib/a.py", "pyvenv.cfg"], "who asks for that folder gets it");
    }

    #[test]
    fn the_limit_never_hides_a_file_behind_a_folder() {
        let dir = tree(&[".tool/a", ".tool/b", ".tool/c", "AGENTS.md", "web/AGENTS.md"]);
        let w = walk(dir.path(), Limits { max_depth: 8, max_files: 3 }).unwrap();
        assert_eq!(paths(&w), vec![".tool/a", ".tool/b", "AGENTS.md"]);
        assert!(w.stopped);
    }

    #[test]
    fn whole_paths_have_the_order_of_their_names() {
        let dir = tree(&["a/z", "a.b", "a-b/c", "B/a/x", "B/a.x"]);
        assert_eq!(paths(&walk(dir.path(), Limits::default()).unwrap()), vec!["B/a/x", "B/a.x", "a/z", "a-b/c", "a.b"]);
    }

    #[test]
    fn it_stops_at_the_depth_limit() {
        let dir = tree(&["top.md", "d1/d2/d3/deep.md", "d1/d2/mid.md", "d1/one.md"]);
        let w = walk(dir.path(), Limits { max_depth: 1, max_files: 100 }).unwrap();
        assert_eq!(paths(&w), vec!["d1/one.md", "top.md"], "d1 is entered (depth 0 < 1); d1/d2 is not (depth 1 is not < 1)");
        let w = walk(dir.path(), Limits { max_depth: 2, max_files: 100 }).unwrap();
        assert_eq!(paths(&w), vec!["d1/d2/mid.md", "d1/one.md", "top.md"], "one more level reaches d1/d2 and still not d1/d2/d3");
    }

    #[test]
    fn it_says_when_the_file_limit_ended_the_walk() {
        let dir = tree(&["a.md", "b.md", "c.md"]);
        let w = walk(dir.path(), Limits { max_depth: 8, max_files: 2 }).unwrap();
        assert_eq!(paths(&w), vec!["a.md", "b.md"]);
        assert!(w.stopped);
        assert!(!walk(dir.path(), Limits { max_depth: 8, max_files: 3 }).unwrap().stopped, "exactly the limit is not a stop");
    }

    #[test]
    fn a_link_to_a_file_inside_the_folder_is_listed_and_anything_else_is_not() {
        let outside = tree(&["secret.md"]);
        let dir = tree(&["AGENTS.md", "real/dir/x.md"]);
        symlink("AGENTS.md", dir.path().join("CLAUDE.md")).unwrap();
        symlink(outside.path().join("secret.md"), dir.path().join("OUTSIDE.md")).unwrap();
        symlink("real/dir", dir.path().join("linked-dir")).unwrap();
        symlink("missing.md", dir.path().join("BROKEN.md")).unwrap();
        let w = walk(dir.path(), Limits::default()).unwrap();
        assert_eq!(paths(&w), vec!["AGENTS.md", "CLAUDE.md", "real/dir/x.md"]);
        assert_eq!(w.files[1].bytes, w.files[0].bytes, "a link shows the size of its target");
    }

    #[test]
    fn a_folder_that_cannot_be_read_is_an_error_and_a_file_is_not_a_folder() {
        assert!(walk(Path::new("/definitely/not/here"), Limits::default()).is_err());
        let dir = tree(&["a.md"]);
        assert!(walk(&dir.path().join("a.md"), Limits::default()).is_err());
    }
}
