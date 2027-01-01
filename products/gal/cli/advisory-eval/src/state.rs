use super::Answer;
use std::{
    fs,
    io::{Read, Write},
    path::Path,
};

/// State belongs to a single trusted operator, outside the repository.
/// The reservation is permanent even on a lost response. Only a complete result is renamed into place.
pub(crate) fn once(
    dir: &Path,
    key: &str,
    ask: impl FnOnce() -> Option<Answer>,
) -> Option<(Answer, bool)> {
    if !dir.is_absolute() {
        return None;
    }
    let mut builder = fs::DirBuilder::new();
    builder.recursive(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::DirBuilderExt;
        builder.mode(0o700);
    }
    builder.create(dir).ok()?;
    let final_path = dir.join(format!("{key}.json"));
    let mut opts = fs::OpenOptions::new();
    opts.write(true).create_new(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600);
    }
    let mut lock = match opts.open(dir.join(format!("{key}.held"))) {
        Ok(f) => f,
        Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {
            let mut raw = Vec::new();
            fs::File::open(final_path)
                .ok()?
                .take(8193)
                .read_to_end(&mut raw)
                .ok()?;
            if raw.len() > 8192 {
                return None;
            }
            return Some((serde_json::from_slice(&raw).ok()?, true));
        }
        Err(_) => return None,
    };
    lock.write_all(b"reserved\n").ok()?;
    lock.sync_all().ok()?;
    #[cfg(unix)]
    fs::File::open(dir).ok()?.sync_all().ok()?;
    let answer = ask()?;
    let partial = dir.join(format!("{key}.partial"));
    let mut f = opts.open(&partial).ok()?;
    f.write_all(&serde_json::to_vec(&answer).ok()?).ok()?;
    f.sync_all().ok()?;
    drop(f);
    fs::rename(partial, final_path).ok()?;
    Some((answer, false))
}
