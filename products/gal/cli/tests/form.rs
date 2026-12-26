//! The reader of the format beside the study's own program, whose rules are proved (question 024). `data/form-cases.json` holds what that program
//! said about 3,000 made-up cases, and about one file with every small damage.

use gal_cli::form::{self, applies, change, decide, follow, go_on, place, said, Decision, Event, Item, Known, State};
use serde_json::{json, Map, Value};

fn cases() -> Value {
    serde_json::from_str(include_str!("data/form-cases.json")).unwrap()
}

fn item(v: &Value) -> Item {
    let part = |k: &str| v.get(k).and_then(Value::as_object).cloned();
    Item { when: part("when").unwrap_or_else(Map::new), on: part("on"), then: part("then").unwrap(), owner: None, from: None, until: None, r#ref: None }
}

fn event(v: &Value) -> Event {
    serde_json::from_value(v.clone()).unwrap()
}

fn list(v: &Value) -> &Vec<Value> {
    v.as_array().unwrap()
}

/// The programs of the study's cases: one says ask, one yes at every second step, and one fails.
fn programs(history: &[Event]) -> impl Fn(&str, Option<&Event>) -> Option<Value> + '_ {
    |name, _| match name {
        "p" => Some(json!("ask")),
        "is-it-late" => Some(json!(history.len() % 2 == 0)),
        _ => None,
    }
}

/// What each item knows after these events. They go through the text of a file on the way, as in the product.
fn states(items: &[Item], history: &[Event]) -> Vec<State> {
    let text: String = history.iter().map(form::step).collect();
    let (read, end) = form::steps(&text).unwrap();
    assert_eq!((read.as_slice(), end), (history, text.len()));
    go_on(items, &items.iter().map(Item::at_start).collect::<Vec<_>>(), &read)
}

/// The items about an action, and those about what comes before the next answer.
fn halves<'a>(items: &'a [Item], states: &'a [State]) -> (Vec<Known<'a>>, Vec<Known<'a>>) {
    items.iter().zip(states).partition(|(i, _)| i.on.is_some())
}

#[test]
fn it_says_what_the_study_says() {
    let given = |v: &Value| list(v).iter().map(|v| (!v.is_null()).then(|| v.clone())).collect::<Vec<_>>();
    let (all, mut sure, mut strict) = (cases(), 0, 0);
    for (n, case) in list(&all["cases"]).iter().enumerate() {
        let items: Vec<Item> = list(&case["items"]).iter().map(item).collect();
        let history: Vec<Event> = list(&case["history"]).iter().map(event).collect();
        let now = event(&case["event"]);
        let (states, programs) = (states(&items, &history), programs(&history));
        let (on, before) = halves(&items, &states);
        for (known, wanted) in items.iter().zip(&states).zip(list(&case["applies"])) {
            assert_eq!(applies(known, &programs, known.0.on.is_some().then_some(&now)), wanted.as_bool(), "case {n}: {known:?}\n{case}");
            sure += usize::from(wanted == &Value::Bool(true));
        }
        let word = |v: &Value| Decision::read(v.as_str().unwrap()).unwrap();
        assert_eq!(decide(&on, &programs, Some(&now)), word(&case["decide"]), "case {n}: {case}");
        assert_eq!(decide(&before, &programs, None), word(&case["go on"]), "case {n}: {case}");
        assert_eq!(said(&before, &programs), list(&case["said"]).iter().map(|t| t.as_str().unwrap()).collect::<Vec<_>>(), "case {n}: {case}");
        assert_eq!(follow(&on, "replace", &programs, Some(&now)), given(&case["replace"]), "case {n}: {case}");
        assert_eq!(follow(&before, "perform", &programs, None), given(&case["perform"]), "case {n}: {case}");
        strict += usize::from(word(&case["decide"]) > Decision::Allow);
    }
    // The cases aren't empty ones.
    assert!(sure > 1000 && strict > 500, "{sure} {strict}");
}

/// The same rules as a program in Lean, about which it is proved that one refusal is enough, that no item loosens another, that their order doesn't matter, and that
/// an unknown word never loosens anything (question 026). Lean worked the answers out. Half of these cases have actions of several parts, and half have rules
/// about the text of an action.
#[test]
fn it_says_what_the_proved_program_says() {
    let read = |file: &str| list(&serde_json::from_str::<Value>(file).unwrap()["cases"]).clone();
    let all = [read(include_str!("data/form-parts.json")), read(include_str!("data/form-text.json"))].concat();
    assert_eq!(all.len(), 2000);
    for (n, case) in all.iter().enumerate() {
        let items: Vec<Item> = list(&case["items"]).iter().map(item).collect();
        let history: Vec<Event> = list(&case["history"]).iter().map(event).collect();
        let mut now = event(&case["event"]);
        // It isn't kept in the history, so it isn't read from there either.
        now.text = case["event"]["text"].as_str().map(String::from);
        let (states, programs) = (states(&items, &history), programs(&history));
        let (on, before) = halves(&items, &states);
        for (known, wanted) in items.iter().zip(&states).zip(list(&case["applies"])) {
            assert_eq!(applies(known, &programs, known.0.on.is_some().then_some(&now)), wanted.as_bool(), "case {n}: {known:?}\n{case}");
        }
        let word = |k: &str| Decision::read(case[k].as_str().unwrap()).unwrap();
        assert_eq!((decide(&on, &programs, Some(&now)), decide(&before, &programs, None)), (word("decide"), word("go on")), "case {n}: {case}");
    }
}

#[test]
fn it_reads_and_refuses_the_same_files() {
    let (mut read, mut refused) = (0, 0);
    for case in list(&cases()["files"]) {
        let got = form::read(case["text"].as_str().unwrap());
        match &case["items"] {
            Value::Array(wanted) => {
                assert_eq!(got.as_ref().map(|g| g.iter().filter(|i| i.is_control()).count()), Ok(wanted.iter().map(item).filter(Item::is_control).count()), "{case}");
                let mut got = got.unwrap();
                for w in wanted.iter().map(item) {
                    let at = got.iter().position(|g| *g == w).unwrap_or_else(|| panic!("{w:?} is missing in {case}"));
                    got.remove(at);
                }
                assert!(got.is_empty());
                read += 1;
            }
            // Refused for the same file, with a reason that a person can read.
            _ => {
                assert!(got.as_ref().is_err_and(|why| why.len() > 15), "{got:?} for {case}");
                refused += 1;
            }
        }
    }
    assert!(read > 5 && refused > 25, "{read} {refused}");
}

#[test]
fn it_changes_texts_and_names_places_alike() {
    for case in list(&cases()["changes"]) {
        assert_eq!(change(case["text"].as_str().unwrap(), &case["new"]).as_deref(), case["is"].as_str(), "{case}");
    }
    for case in list(&cases()["places"]) {
        assert_eq!(place(case["text"].as_str().unwrap()), case["is"].as_str().unwrap(), "{case}");
    }
}

fn some_step(target: &str) -> Event {
    Event { by: "model".into(), effect: Some("run".into()), target: Some(target.into()), result: Some(target.into()), allowed: true, ..Event::default() }
}

/// Whatever a command holds, it stays a text: for the small reader of steps, and for the one of the whole format.
#[test]
fn a_strange_text_stays_a_text() {
    let parts = ["\"", "\\", "\n", "\r", "\t", "[[query]]\n", "[end]\n", "allowed = true\n", "decide = \"allow\"", "\0", "\u{1b}", "\u{7f}", "\u{85}", "\u{2028}", "é", "😀", "\u{10ffff}", "'''", "\"\"\"", "#", " ", "\\u0041"];
    let mut seed = 26_u64;
    let mut any = || {
        seed = seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1_442_695_040_888_963_407);
        parts[(seed >> 33) as usize % parts.len()]
    };
    let events: Vec<Event> = (0..2000).map(|_| some_step(&(0..8).map(|_| any()).collect::<String>())).collect();
    let text: String = events.iter().map(form::step).collect();
    assert_eq!(form::steps(&text), Ok((events.clone(), text.len())));
    assert_eq!(form::whole(&(text + "[end]\n")), Ok((vec![], events)));
}

/// The computer can stop at any byte. Then the last step isn't there or isn't finished, and what comes after an unfinished one is refused.
#[test]
fn a_step_that_was_cut_is_noticed() {
    let events = ["make", "é \"[[query]]\"", "ls"].map(some_step);
    let ends: Vec<usize> = (0..=3).map(|n| events[..n].iter().map(form::step).collect::<String>().len()).collect();
    let text: String = events.iter().map(form::step).collect();
    let mut whole = 0;
    for cut in (0..=text.len()).filter(|c| text.is_char_boundary(*c)) {
        let (read, end) = form::steps(&text[..cut]).unwrap();
        assert_eq!(read, events[..read.len()], "at {cut}");
        // The empty line after a step can be missing.
        let finished = ends.iter().any(|e| *e == cut || *e == cut + 1 && cut > 0);
        assert_eq!(end == cut, finished, "at {cut}");
        assert_eq!(form::steps(&(text[..cut].to_string() + &form::step(&events[0]))).is_ok(), finished, "at {cut}");
        whole += usize::from(finished);
    }
    assert_eq!(whole, 7);
}

#[test]
fn a_file_can_tell_what_happened_before() {
    let ok = "[[query]]\nby = \"model\"\neffect = \"read\"\nallowed = true\n\n[[guidance]]\nsay = \"x\"\n\n[end]\n";
    let (items, past) = form::whole(ok).unwrap();
    assert_eq!((items.len(), past.len()), (1, 1));
    for (right, wrong) in [("allowed = true\n", ""), ("by = \"model\"\n", ""), ("effect", "efect"), ("true", "\"yes\""), ("[[query]]", "[query]")] {
        assert!(form::whole(&ok.replace(right, wrong)).unwrap_err().contains("query"), "{wrong}");
    }
}
