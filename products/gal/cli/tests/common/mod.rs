#![allow(dead_code)] // Not every test needs all of it.

use std::io::{Read, Write};
use std::net::TcpListener;
use std::thread::{spawn, JoinHandle};
use std::time::{SystemTime, UNIX_EPOCH};

/// A server that takes so many reports, says yes to each, and gives them back.
pub fn takes(n: usize) -> (String, JoinHandle<Vec<String>>) {
    says(n, "HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n".into())
}

/// The same with an answer of your own.
pub fn says(n: usize, answer: String) -> (String, JoinHandle<Vec<String>>) {
    answers(vec![answer; n])
}

/// And with one for each report.
pub fn answers(all: Vec<String>) -> (String, JoinHandle<Vec<String>>) {
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let to = format!("http://{}", server.local_addr().unwrap());
    let one = move |answer: String| {
        let (mut stream, _) = server.accept().unwrap();
        let (mut all, mut part) = (Vec::new(), [0; 4096]);
        loop {
            let n = stream.read(&mut part).unwrap();
            all.extend(&part[..n]);
            let text = String::from_utf8_lossy(&all).into_owned();
            let length = text.lines().find_map(|l| l.to_lowercase().strip_prefix("content-length: ").and_then(|n| n.parse::<usize>().ok()));
            if text.split_once("\r\n\r\n").is_some_and(|(_, body)| body.len() >= length.unwrap_or(0)) {
                stream.write_all(answer.as_bytes()).unwrap();
                return text;
            }
        }
    };
    (to, spawn(move || all.into_iter().map(one).collect()))
}

/// A time so many seconds ago, as the agents write it.
pub fn at(ago: i64) -> String {
    let t = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs() as i64 - ago;
    let (mut year, mut month, mut day) = (1970, 1, t / 86_400 + 1);
    let long = |y: i64, m: i64| match m {
        2 => 28 + i64::from(y % 4 == 0),
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    };
    while day > long(year, month) {
        day -= long(year, month);
        month += 1;
        if month > 12 {
            (year, month) = (year + 1, 1);
        }
    }
    let s = t % 86_400;
    format!("{year}-{month:02}-{day:02}T{:02}:{:02}:{:02}.123Z", s / 3600, s / 60 % 60, s % 60)
}
