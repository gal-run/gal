use std::io::{Read, Write};
use std::net::TcpListener;
use std::thread::{spawn, JoinHandle};

/// A server that takes so many reports, says yes to each, and gives them back.
pub fn takes(n: usize) -> (String, JoinHandle<Vec<String>>) {
    says(n, "HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n".into())
}

/// The same with an answer of your own.
pub fn says(n: usize, answer: String) -> (String, JoinHandle<Vec<String>>) {
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let to = format!("http://{}", server.local_addr().unwrap());
    let one = move || {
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
    (to, spawn(move || (0..n).map(|_| one()).collect()))
}
