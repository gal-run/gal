//! Reads the same steps from the four forms, and says how long each took: readers GAL_FILE LINES_FILE ATIF_FILE
use gal_cli::form::{steps, whole, Event};
use serde::Deserialize;
use std::time::Instant;

/// The fields of ATIF 2.0 that hold what a rule asks for. Everything else in a line is skipped.
#[derive(Deserialize)]
struct Row {
    trajectory_id: Option<String>,
    event: Option<Happened>,
}

#[derive(Deserialize)]
struct Happened {
    action: Action,
}

#[derive(Deserialize)]
struct Action {
    name: String,
    approval: Approval,
    canonical: Canonical,
}

#[derive(Deserialize)]
struct Approval {
    decision: String,
}

#[derive(Deserialize)]
struct Canonical {
    file_read: Option<Place>,
    file_write: Option<Place>,
    shell_command: Option<Place>,
}

#[derive(Deserialize)]
struct Place {
    #[serde(alias = "command")]
    path: String,
}

fn atif(text: &str) -> Vec<Event> {
    let rows = text.lines().map(|l| serde_json::from_str::<Row>(l).unwrap());
    let step = |r: Row| {
        let a = r.event?.action;
        let place = a.canonical.file_read.or(a.canonical.file_write).or(a.canonical.shell_command)?;
        let by = if r.trajectory_id? == "main" { "model" } else { "sub" };
        Some(Event { by: by.into(), effect: Some(a.name), target: Some(place.path), allowed: a.approval.decision == "approved", ..Event::default() })
    };
    rows.filter_map(step).collect()
}

fn middle(run: impl Fn() -> Vec<Event>) -> f64 {
    let mut times: Vec<f64> = (0..15)
        .map(|_| {
            let start = Instant::now();
            let steps = run();
            let time = start.elapsed().as_secs_f64() * 1000.0;
            drop(steps);
            time
        })
        .collect();
    times.sort_by(f64::total_cmp);
    times[7]
}

fn main() {
    let texts: Vec<String> = std::env::args().skip(1).map(|f| std::fs::read_to_string(f).expect("a file that can be read")).collect();
    let [ours, lines, other] = texts.as_slice() else { panic!("three files") };
    let closed = format!("{ours}[end]\n");
    let small = || steps(ours).unwrap().0;
    let toml = || whole(&closed).unwrap().1;
    let json = || lines.lines().map(|l| serde_json::from_str(l).unwrap()).collect::<Vec<Event>>();
    let atif = || atif(other);
    assert!(small() == toml() && small() == json() && small() == atif(), "the forms have to say the same");
    println!("{{\"gal_ms\": {:.3}, \"toml_ms\": {:.3}, \"lines_ms\": {:.3}, \"atif_ms\": {:.3}}}", middle(small), middle(toml), middle(json), middle(atif));
}
