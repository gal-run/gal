//! `gal scan [FOLDER] [--json]`. See [`gal_cli::scan`]. `scan` is the only command there is.

fn main() {
    let mut args = std::env::args().skip(1);
    let code = match args.next().as_deref() {
        Some("scan") => gal_cli::scan::run(args.collect()),
        Some("-h" | "--help") => {
            println!("{}", gal_cli::scan::USAGE);
            0
        }
        Some("-V" | "--version") => {
            println!("gal {}", env!("CARGO_PKG_VERSION"));
            0
        }
        _ => {
            eprintln!("{}", gal_cli::scan::USAGE);
            2
        }
    };
    std::process::exit(code);
}
