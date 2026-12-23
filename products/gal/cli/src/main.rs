//! The `gal` command: four things to do, one line each (question 015).

const USAGE: &str = "gal: what you wrote for your coding agents. Does it arrive? Does it hold?

  gal scan          see what arrives, what holds and what to fix
  gal lock PATH     close a file or a folder to your agents
  gal try           test what arrives, here and now
  gal try PATH      test the lock on PATH, with a decoy
  gal send          show the report to your team, in the web app

Start in your project's folder with: gal scan
More about one of them: gal scan --help";

fn main() {
    let mut args = std::env::args().skip(1);
    let command = args.next();
    let rest = args.collect();
    let code = match command.as_deref() {
        Some("scan") => gal_cli::scan::run(rest),
        Some("lock") => gal_cli::lock::run(rest),
        Some("try") => gal_cli::attempt::run(rest),
        Some("send") => gal_cli::send::run(rest),
        None | Some("-h" | "--help" | "help") => {
            println!("{USAGE}");
            0
        }
        Some("-V" | "--version") => {
            println!("gal {}", env!("CARGO_PKG_VERSION"));
            0
        }
        Some(other) => {
            eprintln!("gal: there is no command {other:?}\n\n{USAGE}");
            2
        }
    };
    std::process::exit(code);
}
