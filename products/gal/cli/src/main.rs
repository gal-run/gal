//! The `gal` command: what there is to do, one line each (questions 015 and 031).

#![forbid(unsafe_code)]

const USAGE: &str = "gal: what you wrote for your coding agents. Does it arrive?

  gal scan          see what arrives and what to fix
  gal suggest       turn your lines into rules that hold
  gal apply         write once, and every agent gets it
  gal try           break each rule on purpose, and see which ones hold
  gal check         check a change against your rules, before it is merged
  gal eval          ask a model about a change when you choose
  gal review        show a saved evaluation for an exact change
  gal numbers       check the numbers in your texts against their sources
  gal time          see where the time of your agents went
  gal export        give a session to another agent, in one file
  gal ask           ask for one thing, and send only what it needs
  gal remember      note something for everyone in your group
  gal send          show your team what arrives, what holds and who decided
  gal sign          sign your rules for all computers of your company
  gal join          follow the signed rules of your company here

Start in your project's folder with: gal scan
More about it: gal scan --help";

fn main() {
    let mut args = std::env::args().skip(1);
    let command = args.next();
    let rest = args.collect();
    let code = match command.as_deref() {
        Some("scan") => gal_cli::scan::run(rest),
        Some("suggest") => gal_cli::suggest::run(rest),
        Some("apply") => gal_cli::apply::run(rest),
        Some("try") => gal_cli::trial::run(rest),
        Some("check") => gal_cli::check::run(rest),
        Some("eval") => gal_cli::evaluation::run(rest),
        Some("review") => gal_cli::evaluation::review(rest),
        Some("numbers") => gal_cli::numbers::run(rest),
        Some("time") => gal_cli::time::run(rest),
        Some("export") => gal_cli::export::run(rest),
        Some("ask") => gal_cli::ask::run(rest),
        Some("remember") => gal_cli::memory::run(rest),
        Some("send") => gal_cli::send::run(rest),
        Some("sign") => gal_cli::company::run_sign(rest),
        Some("join") => gal_cli::company::run_join(rest),
        // Agents start this one. It isn't in the help, because a person never types it.
        Some("follow") => gal_cli::follow::run(rest),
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
