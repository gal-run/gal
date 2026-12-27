//! The GitHub Action of ../action, run as on a runner of GitHub's: everyone may write to /usr/local/bin there, and `sudo` asks no password.
#![cfg(target_os = "linux")]

use sha2::{Digest, Sha256};
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::Path;
use std::process::{Command, Output};

const GAL: &str = env!("CARGO_BIN_EXE_gal");

fn done(command: &mut Command) -> String {
    let out = command.output().unwrap();
    assert!(out.status.success(), "{}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr));
    String::from_utf8(out.stdout).unwrap()
}

/// Gives the sandbox what this folder holds, but its own parts.
fn share(run: &mut Command, folder: &str, own: &[&str]) {
    for path in fs::read_dir(folder).unwrap().flatten().map(|f| f.path()).filter(|p| !own.iter().any(|o| p == Path::new(o))) {
        match fs::read_link(&path) {
            Ok(to) => run.arg("--symlink").arg(to).arg(&path),
            Err(_) if fs::File::open(&path).is_ok() => run.arg("--ro-bind").arg(&path).arg(&path),
            Err(_) => run,
        };
    }
}

#[test]
#[ignore = "runs a runner in bwrap"]
fn the_action_gives_a_runner_the_companys_rules() {
    let product = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap();
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path().canonicalize().unwrap();
    let at = |folder: &str| {
        let folder = root.join(folder);
        fs::create_dir_all(&folder).unwrap();
        folder
    };
    let (release, action, work, stubs, home) = (at("release"), at("repo/action"), at("work"), at("stubs"), at("home"));

    // The release that the action downloads is this build, and a copy of the installer holds its sum.
    fs::copy(GAL, release.join("gal")).unwrap();
    fs::set_permissions(release.join("gal"), fs::Permissions::from_mode(0o755)).unwrap();
    let system = format!("{}-unknown-linux-musl", std::env::consts::ARCH);
    let file = release.join(format!("gal-{system}.tar.gz"));
    done(Command::new("tar").args(["--owner=0", "--group=0", "-I", "gzip -1", "-cf"]).arg(&file).arg("-C").arg(&release).arg("gal"));
    let sum = format!("{:x}", Sha256::digest(fs::read(&file).unwrap()));
    let installer = fs::read_to_string(product.join("release/install.sh")).unwrap();
    let ours = |line: &str| if line.trim_start().starts_with(&format!("{system})")) { format!("  {system}) sum={sum} ;;\n") } else { format!("{line}\n") };
    fs::write(at("repo/release").join("install.sh"), installer.lines().map(ours).collect::<String>()).unwrap();

    fs::write(work.join("rules.gal"), "[[control]]\non = { effect = \"read\", target = \"~/.acme-private/*\" }\ndecide = \"deny\"\n\n[end]\n").unwrap();
    let signed = done(Command::new(GAL).args(["sign", "rules.gal", "--as", "Acme", "--until", "2099-01-01"]).env_clear().env("HOME", &home).current_dir(&work));
    let public = signed.split("--key ").nth(1).and_then(|rest| rest.split_whitespace().next()).unwrap().to_string();

    // The `run:` block of the action, as a runner starts it with `shell: sh`.
    let step = fs::read_to_string(product.join("action/action.yml")).unwrap();
    let step: Vec<&str> = step.split_once("      run: |\n").unwrap().1.lines().map(|l| l.strip_prefix("        ").unwrap_or(l)).collect();
    fs::write(root.join("step.sh"), step.join("\n")).unwrap();
    // As sudo does, the stand-in masks what others may write.
    fs::write(stubs.join("sudo"), "#!/bin/sh\numask 022\nexec \"$@\"\n").unwrap();
    fs::set_permissions(stubs.join("sudo"), fs::Permissions::from_mode(0o755)).unwrap();

    let runner = |public: &str| -> Output {
        let mut run = Command::new("bwrap");
        run.args(["--unshare-user", "--uid", "0", "--gid", "0", "--die-with-parent"]);
        // A root, /usr and /etc of its own, so that they belong to its administrator.
        share(&mut run, "/", &["/usr", "/etc", "/proc", "/dev", "/tmp"]);
        run.args(["--tmpfs", "/usr"]);
        share(&mut run, "/usr", &["/usr/local", "/usr/libexec"]);
        run.args(["--tmpfs", "/etc"]);
        share(&mut run, "/etc", &["/etc/gal", "/etc/claude-code", "/etc/codex", "/etc/gemini-cli", "/etc/opencode"]);
        run.args(["--perms", "0777", "--dir", "/usr/local/bin", "--dir", "/usr/libexec", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--bind"]).arg(&root).arg(&root);
        run.args(["--", "sh", "-c", "sh -e ../step.sh && PATH=\"$(cat \"$GITHUB_PATH\"):$PATH\" gal join"]).current_dir(&work);
        run.env_clear().env("PATH", format!("{}:/usr/local/bin:/usr/bin:/bin", stubs.display())).env("HOME", &home);
        run.env("GITHUB_ACTION_PATH", &action).env("GITHUB_PATH", root.join("path"));
        run.env("GAL_RULES", "company.gal").env("GAL_KEY", public).env("GAL_FROM", format!("file://{}", release.display()));
        run.output().unwrap()
    };
    let out = runner(&public);
    let said = format!("{}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr));
    assert!(out.status.success() && said.contains("An administrator gave them to everyone on this computer."), "{said}");
    // Another signer's rules fail the step.
    let out = runner(&"A".repeat(43));
    let said = String::from_utf8_lossy(&out.stderr);
    assert!(!out.status.success() && said.contains("the signature isn't good"), "{said}");
}
