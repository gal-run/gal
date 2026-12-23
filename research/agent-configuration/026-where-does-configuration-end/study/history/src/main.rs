//! Reads the same history from JSON lines and from TOML, and says how long each took.
use serde::Deserialize;
use std::time::Instant;

#[derive(Debug, PartialEq, Deserialize)]
struct Event {
    by: String,
    effect: Option<String>,
    target: Option<String>,
    allowed: bool,
}

#[derive(Deserialize)]
struct File {
    #[serde(default)]
    event: Vec<Event>,
}

fn middle(mut run: impl FnMut()) -> f64 {
    let mut times: Vec<f64> = (0..15)
        .map(|_| {
            let start = Instant::now();
            run();
            start.elapsed().as_secs_f64() * 1000.0
        })
        .collect();
    times.sort_by(f64::total_cmp);
    times[7]
}

fn main() {
    let mut names = std::env::args().skip(1);
    let mut text = || std::fs::read_to_string(names.next().expect("two files")).expect("a file that can be read");
    let (lines, table) = (text(), text());
    let json = || lines.lines().map(|l| serde_json::from_str(l).unwrap()).collect::<Vec<Event>>();
    let toml = || toml::from_str::<File>(&table).unwrap().event;
    assert_eq!(json(), toml(), "the two forms have to say the same");
    let (j, t) = (middle(|| drop(json())), middle(|| drop(toml())));
    println!("{{\"json_ms\": {j:.3}, \"toml_ms\": {t:.3}}}");
}
