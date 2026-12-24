//! The decisions of a risk register: what somebody decided about a risk, who, and until when (chapter 15 of the paper on governance).
//!
//! Every such system writes them down in its own way, and all of them can give a table or JSON. So this reads both, and the plan of actions of OSCAL, by the names
//! that these systems use for the same few things. What it takes of an entry are its number, its words, its owner and its last day.

use crate::form::{is_date, today};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::fs;
use std::io::Read;
use std::path::Path;
use std::time::Duration;

/// So much of a register is read, and so many pages of one that gives it in pages.
const LARGEST: u64 = 16 << 20;
const PAGES: usize = 100;

/// Whose decision a rule carries out.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
pub struct Decided {
    pub r#ref: String,
    pub owner: Option<String>,
    pub until: Option<String>,
}

/// One entry: where it stands in the register, its words, and whose decision it is.
#[derive(Debug, PartialEq)]
pub struct Entry {
    pub number: usize,
    pub text: String,
    pub decided: Decided,
}

/// Reads a file or an address. Returns the short name of the register, the entries that count today, and how many are over.
pub fn read(from: &str) -> Result<(String, Vec<Entry>, usize), String> {
    let (name, all) = if from.contains("://") {
        let key = std::env::var("GAL_REGISTER_TOKEN").ok().filter(|t| !t.is_empty());
        pages(from, key.as_deref())?
    } else {
        let mut text = String::new();
        let wrong = |e: std::io::Error| format!("{from}: {}", e.kind());
        fs::File::open(from).map_err(wrong)?.take(LARGEST).read_to_string(&mut text).map_err(wrong)?;
        (Path::new(from).file_name().map_or(from.into(), |n| n.to_string_lossy().into_owned()), records(&text)?)
    };
    let found = all.len();
    let entries: Vec<Entry> = all.iter().enumerate().filter_map(|(n, one)| entry(n + 1, one)).collect();
    if entries.is_empty() {
        return Err(format!("{name} has {found} entries, and none that gal can read: an entry needs ref and text"));
    }
    let day = today();
    let (count, over): (Vec<Entry>, Vec<Entry>) = entries.into_iter().partition(|e| e.decided.until.as_ref().is_none_or(|until| *until >= day));
    Ok((name, count, over.len()))
}

/// The entries in a text: JSON if it begins like it, and otherwise a table with commas or semicolons.
fn records(text: &str) -> Result<Vec<Map<String, Value>>, String> {
    let text = text.trim_start_matches('\u{feff}').trim_start();
    if text.starts_with(['{', '[']) {
        let all: Value = serde_json::from_str(text).map_err(|e| format!("this isn't JSON that can be read: {e}"))?;
        return Ok(list(&all).ok_or("there is no list of entries in it")?.iter().filter_map(|one| one.as_object().cloned()).collect());
    }
    let first = text.lines().next().unwrap_or_default();
    let mut rows = table(text, if first.matches(';').count() > first.matches(',').count() { ';' } else { ',' }).into_iter();
    let names: Vec<String> = rows.next().unwrap_or_default().iter().map(|n| n.trim().to_lowercase().replace([' ', '-'], "_")).collect();
    Ok(rows.map(|row| names.iter().cloned().zip(row.into_iter().map(Value::String)).collect()).collect())
}

/// The list of entries, wherever the system puts it.
fn list(all: &Value) -> Option<&Vec<Value>> {
    const PLACES: [&str; 8] = ["plan-of-action-and-milestones", "risks", "results", "decisions", "controls", "items", "entries", "data"];
    all.as_array().or_else(|| PLACES.iter().find_map(|place| list(all.get(place)?)))
}

/// The cells of a table (RFC 4180): a cell in quotes can hold a comma, a new line, and two quotes for one.
fn table(text: &str, between: char) -> Vec<Vec<String>> {
    let (mut rows, mut row, mut cell, mut quoted) = (Vec::new(), Vec::new(), String::new(), false);
    let mut letters = text.chars().peekable();
    while let Some(c) = letters.next() {
        match c {
            '"' if quoted && letters.peek() == Some(&'"') => cell.extend(letters.next()),
            '"' if quoted || cell.is_empty() => quoted = !quoted,
            c if c == between && !quoted => row.push(std::mem::take(&mut cell)),
            '\r' if !quoted => {}
            '\n' if !quoted => {
                row.push(std::mem::take(&mut cell));
                rows.push(std::mem::take(&mut row));
            }
            c => cell.push(c),
        }
    }
    if !cell.is_empty() || !row.is_empty() {
        row.push(cell);
        rows.push(row);
    }
    rows.retain(|row| row.iter().any(|c| !c.trim().is_empty()));
    rows
}

fn entry(number: usize, one: &Map<String, Value>) -> Option<Entry> {
    let first = |names: &[&str]| names.iter().find_map(|n| words(one.get(*n)?));
    // What was decided says more than the name of the risk. Without it, the name and what stands under it.
    let text = first(&["decision", "text", "treatment"]).or_else(|| {
        let parts: Vec<String> = [&["name", "title"][..], &["statement", "description"]].iter().filter_map(|n| first(n)).collect();
        (!parts.is_empty()).then(|| parts.join(": "))
    })?;
    let until = first(&["until", "expiry_date", "expires", "valid_until", "deadline"]).and_then(|d| d.get(..10).filter(|d| is_date(d)).map(String::from));
    let decided = Decided { r#ref: first(&["ref", "ref_id", "id", "uuid"])?, owner: first(&["owner", "owners", "approver"]), until };
    Some(Entry { number, text, decided })
}

/// A value as text on one line. A person or a group can be an object with a name, and there can be several.
fn words(value: &Value) -> Option<String> {
    let text = match value {
        Value::String(text) => text.split_whitespace().collect::<Vec<_>>().join(" "),
        Value::Number(n) => n.to_string(),
        Value::Array(all) => all.iter().filter_map(words).collect::<Vec<_>>().join(" and "),
        Value::Object(one) => ["str", "name", "email"].iter().find_map(|n| words(one.get(*n)?))?,
        _ => return None,
    };
    (!text.is_empty()).then_some(text)
}

/// The name of an address and all its pages, with the key that the register wants.
fn pages(from: &str, key: Option<&str>) -> Result<(String, Vec<Map<String, Value>>), String> {
    let agent = ureq::AgentBuilder::new().timeout(Duration::from_secs(20)).redirects(0).build();
    // What is wrong with it isn't repeated, because a key can stand in it.
    let start = agent.get(from).request_url().map_err(|_| "the register needs an address such as https://risks.example.com/decisions")?;
    if start.as_url().username() != "" || start.as_url().password().is_some() {
        return Err("a key has no place in the address, where others can see it. Put it into GAL_REGISTER_TOKEN".into());
    }
    let (mut next, mut all) = (Some(from.to_string()), Vec::new());
    for _ in 0..PAGES {
        let Some(page) = next.take() else { return Ok((start.host().into(), all)) };
        let mut request = agent.get(&page).set("Accept", "application/json");
        let at = request.request_url().map_err(|_| "the register names a next page that isn't an address")?;
        // The key goes nowhere else, whatever a page names as the next one.
        if (at.scheme(), at.host(), at.port()) != (start.scheme(), start.host(), start.port()) {
            return Err(format!("the register goes on at another address, {}", at.host()));
        }
        if let Some(key) = key {
            if at.scheme() != "https" && !["127.0.0.1", "localhost", "[::1]", "::1"].contains(&at.host()) {
                return Err("the key would travel in the open: use an https address".into());
            }
            request = request.set("Authorization", &if key.contains(' ') { key.into() } else { format!("Bearer {key}") });
        }
        let answer = match request.call() {
            Ok(answer) if answer.status() < 300 => answer,
            Ok(answer) | Err(ureq::Error::Status(_, answer)) => return Err(format!("the register at {} answers {}", at.host(), answer.status())),
            Err(_) => return Err(format!("nothing answers at {}", at.host())),
        };
        let mut text = String::new();
        answer.into_reader().take(LARGEST).read_to_string(&mut text).map_err(|e| format!("{}: {}", at.host(), e.kind()))?;
        all.extend(records(&text)?);
        next = serde_json::from_str::<Value>(&text).ok().and_then(|v| v["next"].as_str().map(String::from));
    }
    Err(format!("the register has more than {PAGES} pages"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn of(text: &str) -> Vec<(String, String, Option<String>, Option<String>)> {
        records(text).unwrap().iter().enumerate().filter_map(|(n, one)| entry(n, one)).map(|e| (e.decided.r#ref, e.text, e.decided.owner, e.decided.until)).collect()
    }

    #[test]
    fn a_table_is_read_as_people_export_it() {
        let all = of("\u{feff}Ref ID;Name;Description;Owner;Expiry date\r\nR-1;\"Keys; all\";\"Nobody reads \"\"keys\"\".\nNever.\";Dana;2027-03-01\r\n;;;;\r\nR-2;Push;;;soon\r\n");
        let some = |t: &str| Some(t.to_string());
        assert_eq!(all, [("R-1".into(), "Keys; all: Nobody reads \"keys\". Never.".into(), some("Dana"), some("2027-03-01")), ("R-2".into(), "Push".into(), None, None)]);
        assert_eq!(of("id,decision\n7,\"a, b\"\n"), [("7".into(), "a, b".into(), None, None)]);
    }

    #[test]
    fn a_list_is_found_wherever_the_system_puts_it() {
        let ciso = r#"{"count": 1, "next": null, "results": [{"id": "9a", "ref_id": "AC.7", "name": "No keys", "description": "Agents read no keys.", "owner": [{"str": "Dana", "id": 1}, {"str": "Noa", "id": 2}], "expiry_date": "2027-03-01", "eta": "2026-01-01"}]}"#;
        assert_eq!(of(ciso), [("AC.7".into(), "No keys: Agents read no keys.".into(), Some("Dana and Noa".into()), Some("2027-03-01".into()))]);
        let oscal = r#"{"plan-of-action-and-milestones": {"uuid": "x", "risks": [{"uuid": "u1", "title": "Keys", "description": "d", "statement": "Agents read no keys.", "status": "open", "deadline": "2027-03-01T00:00:00Z"}]}}"#;
        assert_eq!(of(oscal), [("u1".into(), "Keys: Agents read no keys.".into(), None, Some("2027-03-01".into()))]);
        assert!(records("{\"a\": 1}").is_err() && records("{").is_err());
    }

    /// Answers each request with the next of these, and gives back what was asked.
    fn serve(answers: Vec<(u16, String)>) -> (String, std::thread::JoinHandle<Vec<String>>) {
        use std::io::{BufRead, BufReader, Write};
        let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let at = format!("http://{}", listener.local_addr().unwrap());
        let here = at.clone();
        let all = move || {
            let one = |(code, text): (u16, String)| {
                let (mut stream, _) = listener.accept().unwrap();
                let asked: Vec<String> = BufReader::new(&stream).lines().map_while(Result::ok).take_while(|l| !l.is_empty()).collect();
                let text = text.replace("HERE", &here);
                write!(stream, "HTTP/1.1 {code} x\r\nLocation: http://127.0.0.1:1/\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{text}", text.len()).unwrap();
                asked.join("\n")
            };
            answers.into_iter().map(one).collect()
        };
        (at, std::thread::spawn(all))
    }

    #[test]
    fn all_pages_are_read_and_the_key_goes_nowhere_else() {
        let page = |id: u8, next: &str| (200, format!(r#"{{"results": [{{"ref_id": "R-{id}", "name": "n"}}], "next": {next}}}"#));
        let (at, asked) = serve(vec![page(1, "\"HERE/api?offset=1\""), page(2, "null")]);
        let (name, all) = pages(&format!("{at}/api"), Some("Token abc")).unwrap();
        assert_eq!((name.as_str(), all.len()), ("127.0.0.1", 2));
        let asked = asked.join().unwrap();
        assert!(asked[1].starts_with("GET /api?offset=1 ") && asked.iter().all(|a| a.contains("Authorization: Token abc")), "{asked:?}");
        let (at, asked) = serve(vec![page(1, "\"http://127.0.0.1:1/x\"")]);
        assert!(pages(&at, Some("abc")).unwrap_err().contains("goes on at another address"));
        assert!(asked.join().unwrap()[0].contains("Authorization: Bearer abc"));
        for (code, why) in [(302, "answers 302"), (403, "answers 403")] {
            assert!(pages(&serve(vec![(code, String::new())]).0, Some("abc")).unwrap_err().contains(why));
        }
        assert!(pages("http://risks.example.com/", Some("abc")).unwrap_err().contains("use an https address"));
        // A key in the address would stand in the project's file later.
        let said = pages("https://dana:secret@risks.example.com/", None).unwrap_err();
        assert!(said.contains("GAL_REGISTER_TOKEN") && !said.contains("secret"), "{said}");
    }
}
