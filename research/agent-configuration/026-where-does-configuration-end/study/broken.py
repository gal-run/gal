"""Breaks GAL's reader on purpose, one rule at a time, in a copy. Its tests have to notice each time, or they show nothing.

    python3 broken.py FOLDER_FOR_THE_BUILD
"""
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

TOP = pathlib.Path(__file__).resolve().parents[4]
# What is broken, where, and with which words.
FAULTS = [
    ("an item that can't be followed allows", "form.rs", "said().unwrap_or(Decision::Deny)", "said().unwrap_or(Decision::Allow)"),
    ("the mildest decision wins", "form.rs", "items.iter().map(vote).max()", "items.iter().map(vote).min()"),
    ("only the last part of an action counts", "form.rs", "if harness || old.goes_on { old.just }", "if harness { old.just }"),
    ("each part counts as a step", "form.rs", "old.steps + u64::from(!event.part)", "old.steps + 1"),
    ("a place is taken as it is written", "follow.rs", "let path = real(&self.at(path));", "let path = self.at(path);"),
    ("a damaged list is an empty one", "follow.rs", "new.map_err(|why| format!(\"{why}. Start a new session\"))?", "new.unwrap_or_default()"),
    ("a step that was cut is passed over", "follow.rs", "if end == text.len() {", "if end <= text.len() {"),
    ("what was known under the old rules is used for the new ones", "follow.rs", "k.of == of && k.states.len()", "k.states.len()"),
    ("what was applied isn't taken out again", "apply.rs", "        parts.take(before);\n", ""),
    ("a control without its program is dropped", "apply.rs", "if item.is_control() && !item.then.contains_key(\"perform\")", "if false"),
    ("a rule closes every folder with that name", "apply.rs", "vec![format!(\"Read(/{})\", paths(t)?)]", "vec![format!(\"Read(./{})\", paths(t)?)]"),
    ("a list that got shorter is read from its start", "follow.rs", "k.upto > size", "k.upto > size && size > 0"),
    ("only the whole line counts as a command", "follow.rs", ".filter(|t| t != line.trim())", ".filter(|_| false)"),
    ("a command opens no address", "follow.rs", ".map(|a| (\"connect\", host(a)))", ".map(|a| (\"load\", host(a)))"),
    ("a search reads nothing", "follow.rs", "\"Grep\" => self.below", "\"-\" => self.below"),
    ("a command changes no file", "follow.rs", "[files, of(&written)].concat(), true).into_iter()", "[files, of(&written)].concat(), true).into_iter().take(0)"),
    ("a command is shortened like a path", "follow.rs", "text(\"command\").map(|c| c.trim().into())", "text(\"command\").map(place)"),
    ("the pattern of a command is shortened like a path", "form.rs", ".map(|is| is || matches(&COMMANDS, glob, target, command) == Some(true))", ""),
    ("what a company switched off arrives", "apply.rs", "if ignores.rules && !carried", "if false"),
    ("gal doesn't carry the rules that a company switched off", "follow.rs", " || ignored && item.is_control()", ""),
    ("a command that isn't understood is allowed", "follow.rs", ".filter(|_| read.lost || every.len() > MANY)", ".filter(|_| false)"),
    ("only the first word after sudo is a command", "shell.rs", "k += usize::from(rest.is_empty());", "k += 0;"),
    ("a calculation hides the lines after it", "shell.rs", "let sum = chars.next_if_eq(&'(').is_some();", "let sum = false;"),
    ("a command inside a text isn't seen", "shell.rs", "if !as_it_is {", "if false {"),
    ("a cd in brackets counts after them", "shell.rs", "folders: self.scope(folders), cases: 0", "folders, cases: 0"),
    ("a cd that didn't work is taken for one that did", "shell.rs", "here.now.extend(here.failed.iter().cloned());", ""),
    ("deleting a folder deletes no file in it", "follow.rs", ".flat_map(|f| self.below(f, \"write\"))", ".flat_map(|_| [None; 0])"),
    ("a variable hides which file is deleted, and nobody asks", "follow.rs", "self.hides(w) || lies(&w.as_str())", "lies(&w.as_str())"),
    ("only earlier steps count, and not the line itself", "follow.rs", "ask(&self.known(true, &states), Some(&e));", ""),
    ("a line forgets the step before it", "follow.rs", "                ask(&on, Some(&e));\n", ""),
    ("a star over many files counts as none", "follow.rs", "Err(all) if own.contains(word) || all != **folder =>", "Err(all) if false =>"),
    ("what goes to xargs is dropped", "shell.rs", "one.words.iter().chain(words).cloned()", "one.words.iter().chain(&words[..0]).cloned()"),
    ("a key goes into a second file", "servers.rs", "if secret(name) || is_key { Err(why) }", "if false { Err(why) }"),
    ("a name can write on the screen", "apply.rs", "table::clean(row.agents[&a.id].why.as_ref()?)", "row.agents[&a.id].why.as_ref()?"),
    ("a person's own tool server is replaced", "apply.rs", "filter(|_| !tools.is_empty() && !theirs.has(&key))", "filter(|_| !tools.is_empty())"),
    ("a tool server that Codex can't have goes there half", "servers.rs", "if value.to_string().contains(\"${\")", "if false"),
    ("Codex closes any number of files", "apply.rs", "if found > MANY {", "if false {"),
    ("who doesn't have a folder changes it for all", "apply.rs", "theirs.closed.contains(&path) || ", ""),
    ("a line with several commands starts a program for each", "follow.rs", "if !last && in_line && ", "if false && "),
    ("a link beside a file is followed", "apply.rs", "let _ = fs::remove_file(&beside);\n    let done = fs::File::create_new(&beside)", "let done = fs::File::create(&beside)"),
    ("a changed record isn't noticed", "apply.rs", "self.changes.is_empty() && self.recorded", "self.changes.is_empty()"),
    ("a program that gal starts isn't guarded", "apply.rs", "items.iter().any(Item::is_control) || !wrote.follows.is_empty()", "items.iter().any(Item::is_control)"),
    ("a rule without an effect is only about files", "apply.rs", "effect.is_none_or(|e| e == \"connect\") || file", "file"),
    ("a program that a person put beside ours goes too", "apply.rs", "programs.len() == all || !programs.is_empty()", "programs.len() == all"),
    ("what the shell fills in disappears from the word", "shell.rs", "self.word.get_or_insert_default().push_str(UNKNOWN);", "self.word.get_or_insert_default();"),
    ("a program that nobody knows starts unseen", "shell.rs", "head if head.contains(['$', '*', '?'])", "head if head.contains(['*', '?'])"),
    ("a variable has the first of its values", "shell.rs", "places_of(&self.text, name) == 1", "places_of(&self.text, name) > 0"),
    ("a value counts that was given only maybe", "shell.rs", "outside && self.blocks == 0", "outside"),
    ("a letter written as a number is left out", "shell.rs", "chars.next();\n                    now.unknown();\n                }\n                '\\'' if", "chars.next();\n                }\n                '\\'' if"),
    ("what has no end is understood", "shell.rs", "open[0].quote != quote", "false"),
    ("in a loop, only the first round counts", "follow.rs", "if read.again { all.clone() }", "if false { all.clone() }"),
    ("a known address hides an unknown one", "shell.rs", "if host.contains('$') { String::new() }", "if false { String::new() }"),
    ("after cd to an unknown folder, everything lies where it lay", "follow.rs", "*unknown && !Path::new", "false && !Path::new"),
    ("a command with an unknown word is another one", "follow.rs", "runs.iter().any(|p| one.may_be(p))", "runs.iter().any(|_| false)"),
    ("a key is only known by its name", "servers.rs", "secret(name) || is_key", "secret(name)"),
    ("only one kind of shell knows braces", "shell.rs", "if self.one.other.is_empty() {\n                self.one.other = self.one.words.clone();", "if self.one.other.is_empty() {\n                return true;"),
    ("cd with two folders goes into the first", "shell.rs", "[to] if to == \"-\"", "[to, ..] if to == \"-\""),
    ("what printf makes of a text counts as it stands there", "shell.rs", "self.unsure = true;", "self.unsure = false;"),
    ("a program in the line changes nothing", "follow.rs", "[files, of(&written)].concat()", "[files].concat()"),
    ("a program that only reads changes its file", "shell.rs", "program.split(['\\n', ';']).filter(|part| !reads(part))", "program.split(['\\n', ';']).filter(|part| !reads(part) || true)"),
    ("git stash changes nothing", "shell.rs", "\"stash\" => !", "\"stash\" => false && !"),
    ("what an unknown program starts isn't seen", "shell.rs", "starts.extend((1..one.words.len()", "starts.extend((1..one.words.len().min(1)"),
    ("a command in the words of an unknown program isn't seen", "follow.rs", "one.inside().iter().chain(&one.texts())", "one.inside().iter().take(0).chain(&one.texts())"),
    ("an address in the words of an unknown program isn't seen", "follow.rs", "hosts.iter().flat_map(|h| one.mentions(h))", "hosts.iter().take(0).flat_map(|h| one.mentions(h))"),
    ("the home of another person is a folder of the project", "shell.rs", "if word.starts_with('~') && !word[1..].is_empty()", "if false && !word[1..].is_empty()"),
    ("a command in capital letters is another one", "shell.rs", "self.start(small, deep + 1);", "drop(small);"),
    ("an unknown option of a shell is passed over", "shell.rs", "self.lost |= words.iter().any(|w| w.starts_with(\"--\") && w.len() > 2", "self.lost |= words.iter().any(|w| false && w.len() > 2"),
    ("what another program made of a text reaches a shell unseen", "shell.rs", "(!all_say || self.unsure", "(self.unsure"),
    ("xargs gets its words from a file unseen", "shell.rs", "|o| o.join == Join::Pipe && o.from.is_empty()", "|_| true"),
    ("the folder of `env -C` doesn't count", "shell.rs", "values: Vec::new(), folders: folders.clone(), ..one", "values: Vec::new(), ..one"),
    ("IFS doesn't cut a value", "shell.rs", " || self.text.contains(\"IFS\")", ""),
    ("a name that the shell changes keeps its value", "shell.rs", "!CHANGING.contains(&name) && ", ""),
    ("an option that nobody knows does nothing", "shell.rs", "w.starts_with('-') && w.split('=').next().is_some_and(|n| n.contains('$'))", "w.starts_with('-') && w.split('=').next().is_some_and(|n| n.contains('\\u{0}'))"),
    ("a proxy is no other computer", "shell.rs", "w.strip_prefix(\"--\").is_some_and(|l| !CURL_FLAGS.contains(&l)", "w.strip_prefix(\"--\").is_some_and(|l| false && !CURL_FLAGS.contains(&l)"),
    ("`/dev/tcp` is a file", "shell.rs", "if let Some((_, to)) = word.split_once(\"/dev/tcp/\")", "if let Some((_, to)) = word.split_once(\"/dev/no/\")"),
    ("a pager is no command", "shell.rs", ".filter(|w| sets(w)).filter_map(|w| started(w)));", ".filter(|w| sets(w)).filter_map(|_| None::<String>));"),
    ("a word that nobody knows is never an option", "shell.rs", "self.has_odd_option() || self.words.iter().skip(1).any(|w| w.starts_with(UNKNOWN) || (w.starts_with('$') && !w.contains('/')))", "self.has_odd_option()"),
    ("what stands in two brackets is always a calculation", "shell.rs", "self.read(&text, deep + 1, scope, None);\n                            self.lost = lost;", "let _ = (lost, scope);"),
    ("a word alone in two brackets is a number", "shell.rs", "!alone && !words", "!words"),
    ("a variable that the line sets is a folder", "shell.rs", "places_of(&self.text, name) > 0", "false"),
    ("a shell with a file reads nothing else", "shell.rs", "one.listens = !given && (fed || one.perhaps", "one.listens = !given && (one.perhaps"),
    ("the name of a file is always known", "shell.rs", "&& w.contains(['$', '*', '?', '['])) && !one.flag", "&& w.is_empty()) && !one.flag"),
    ("`source` reads only its file", "shell.rs", "one.listens = true;", "one.listens = false;"),
    ("a text that perhaps nobody reads has to be a command", "shell.rs", "if perhaps {\n                        self.lost = lost;", "if false {\n                        self.lost = lost;"),
    ("a text that perhaps nobody reads makes the rest understood", "shell.rs", "if perhaps {\n                        self.lost = lost;", "if perhaps {\n                        self.lost = false;"),
    ("`[` always begins a place in a list", "shell.rs", "(starts(&name) || name.split('[')", "(name.split('[')"),
    ("only a whole word can be an address that starts a command", "shell.rs", "w.match_indices(\"ext::\").any(|(at, _)| ", "w.match_indices(\"ext::\").any(|(at, _)| at == 0 && "),
    ("every option of git before its command is known", "shell.rs", "if one.git_odd().is_some() || words", "if words"),
    ("`git --attr-source` takes no value", "shell.rs", "\"--exec-path\", \"--attr-source\",", "\"--exec-path\","),
    ("a word of git can be read in one way only", "shell.rs", "[started(w), value(w, short)", "[started(w), None.or_else(|| if started(w).is_some() { None } else { value(w, short) })"),
    ("send-email starts nothing", "shell.rs", "one.git_does() == \"send-email\" &&", "one.git_does() == \"\" &&"),
    ("`git difftool -x` starts nothing", "shell.rs", "\"rebase\" | \"difftool\" => \"x\"", "\"rebase\" => \"x\""),
    ("`git grep -O` starts nothing", "shell.rs", "\"grep\" => \"O\",\n", ""),
    ("a command in a variable counts only before the program", "shell.rs", "one.values.iter().chain(&one.words).filter(|w| sets(w))", "one.values.iter()"),
    ("sed has no short names for its options", "shell.rs", "any(|n| n.starts_with(l))).map(|l| l.len() == long.len())", "any(|n| *n == *l)).map(|l| l.len() == long.len())"),
    ("nobody goes anywhere to read", "shell.rs", "self.into.iter().chain(&self.from).filter(|w| w.starts_with(UNKNOWN)", "self.into.iter().filter(|w| w.starts_with(UNKNOWN)"),
    ("the command of a rebase is an option", "shell.rs", "value(w, short).filter(|(_, rest)| !rest.is_empty()).map(|(_, rest)| rest.to_string()), w.split", "None, w.split"),
    ("`--` is the beginning of an option of sed", "shell.rs", "filter(|l| !l.is_empty() && [", "filter(|l| ["),
    ("`+=` is a part of the name", "shell.rs", "let name = name.trim_end_matches('+').to_ascii_lowercase();", "let name = name.to_ascii_lowercase();"),
    ("settings of git in variables are harmless", "shell.rs", "[\"parameters\", \"key_\", \"value_\"]", "[\"parameters\"]"),
    ("a long option holds no command", "shell.rs", "{ &mut folders } else { &mut texts }.push(value.to_string());", "{ &mut folders } else { &mut texts }.push(String::new());"),
    ("a text that isn't quite understood is left out", "shell.rs", "!l.lost || l.commands.iter().any(|o| is_known(o.head()))", "!l.lost"),
    ("`fd -x` names no file", "shell.rs", "part.push(UNKNOWN.into());", ""),
    ("the end of `-ni.e` is an option", "shell.rs", "(\"ef\", \"i\")", "(\"ef\", \"\")"),
    ("the beginning of a long option is another one", "shell.rs", " || (l.len() > 2 && n.starts_with(l.split('=').next().unwrap_or(l)))", ""),
    ("awk only reads", "shell.rs", "let all = one.program().ends_with(\"awk\") &&", "let all = false &&"),
    ("in `((a -f ../b))`, every shell calculates", "shell.rs", "&& begins(w[1]))", "&& part(w[1].chars().next()))"),
    ("in `sed -i $A b`, the first word is one word", "shell.rs", "first.filter(|w| w.starts_with('$'))", "first.filter(|_| false)"),
    ("Gemini CLI waits for a person who isn't there", "agent.rs", "        self == Agent::Claude\n", "        matches!(self, Agent::Claude | Agent::Gemini)\n"),
    ("OpenCode never hears of a refusal", "agent.rs", "\"refuse\": reply.decision.map(|(_, why)| why)", "\"refuse\": reply.decision.map(|_| Value::Null)"),
    ("a key stands in the whole text", "everything.rs", "if n < inside || holds_key(line) {", "if n < inside || holds_key(line) && line.is_empty() {"),
    ("only the first line of a long key is left out", "everything.rs", "inside = inside.max(n + end + 1);", "inside = inside.max(n + 1).min(n + end + 1);"),
    ("a key behind another name stands in the whole text", "everything.rs", "|| NAME.captures_iter(line).filter(", "|| NAME.captures_iter(line).take(1).filter("),
    ("the word after `--password` stands in the whole text", "everything.rs", "words.windows(2).any(", "words.windows(2).take(0).any("),
    ("OpenCode puts a file there once a variable is filled in", "servers.rs", "if open && before.trim_end_matches(", "if open && before.is_empty() && before.trim_end_matches("),
    ("OpenCode fills in the name of a server", "servers.rs", "if word(agent, name)? == json!(name) { Ok(()) }", "if name.is_empty() || word(agent, name).is_ok() || !name.is_empty() { Ok(()) }"),
    ("a project pulls a private file into a question", "guide.rs", "area.filter(|a| !lies_in(a, file))", "area.filter(|a| !lies_in(a, file) && a.as_os_str().is_empty())"),
    ("a question holds a file that Claude Code's own rules refuse", "guide.rs", "!guarded(one) && !all_rules_of(root, one).into_iter().any(against)", "!guarded(one) && all_rules_of(root, one).into_iter().map(against).count() < 9999"),
    ("a pattern that GAL has no words for is taken for harmless", "guide.rs", "from.is_none_or(|f| f.starts_with(root) || root.starts_with(f))", "from.is_some_and(|f| f.starts_with(root))"),
    ("a question holds a file that a hook would have checked", "guide.rs", "!guarded(one) && ", "(true || guarded(one)) && "),
    ("a skill of the project leads to a private file", "guide.rs", "join(\"SKILL.md\"), Some(root)", "join(\"SKILL.md\"), None"),
    ("a helper of the project leads to a private file", "guide.rs", "read(&file, Some(root), DEEP)?", "read(&file, None, DEEP)?"),
    ("a changed command never arrives at OpenCode", "agent.rs", "*ours != \"command\" || tool == \"apply_patch\"", "*ours != \"command\" || !tool.is_empty()"),
    ("a rule about a server is about none of its tools", "agent.rs", "between.is_some_and(|b| more.starts_with(b))", "between.is_none()"),
    ("a server whose name begins like another one is that one", "agent.rs", "between.is_some_and(|b| more.starts_with(b))", "between.is_some()"),
    ("of two rules about one tool only one counts", "follow.rs", "all.extend(named.into_iter()", "all.extend(named.into_iter().take(0)"),
    ("a line in a patch hides where its text goes", "follow.rs", "if !line.starts_with(char::is_whitespace) {", "if !line.is_empty() {"),
    ("OpenCode reads a file of the computer into a server", "servers.rs", "if open && [", "if open && text.is_empty() && ["),
    ("the word after an unknown option of git is always its command", "shell.rs", "readings.push((at, other));", "drop(other);"),
    ("a key beside its name in a longer text stays", "everything.rs", "|| NAME.captures_iter(line).filter(", "|| NAME.captures_iter(line).take(0).filter("),
    ("Claude Code gives way after eight refusals at the end", "apply.rs", "wrote.settings.insert(GIVES_WAY.into(), json!(\"0\"));", "wrote.settings.insert(GIVES_WAY.into(), json!(\"8\"));"),
    ("nobody asks at the end", "apply.rs", ".chain(self.agent.end().filter(|_| wrote.ends))", ""),
    ("the agent asks at the end though no rule needs it", "apply.rs", ".filter(|_| wrote.ends)", ""),
    ("a text alone counts as a check at the end", "apply.rs", "i.on == item.on && i.when == item.when && i.then.contains_key(\"decide\")", "i.on == item.on"),
    ("a program that fails can let the work go", "follow.rs", "good.then(|| json!(text.trim().lines()", "Some(json!(text.trim().lines()"),
    ("the agent doesn't hear what the program said", "follow.rs", "told.replace(text.trim().into());", "told.replace(String::new());"),
    ("gal's own files break the rules about a word", "follow.rs", "if apply::OWN.iter().any(|own| form::fits(&own.replace(\"/**\", \"/*\"), name)) {", "if false {"),
    ("a file that is gone is still handed over", "follow.rs", "} else if self.root.join(name).symlink_metadata().is_ok() {", "} else {"),
    ("a project inside the project isn't looked at", "finish.rs", "if root.join(&name).symlink_metadata().is_ok_and(|m| m.is_dir()) { below(root, &name, &mut out)? } else", "if false { below(root, &name, &mut out)? } else"),
    ("new files are left out at the end", "finish.rs", "\"--others\", \"--exclude-standard\"", "\"--exclude-standard\""),
    ("git starts a program of the project", "finish.rs", "\"core.fsmonitor=false\"", "\"core.pager=cat\""),
    ("a link hands over what is there", "finish.rs", "if found.is_symlink() {", "if found.is_symlink() && fs::read(&file).is_err() {"),
    ("a file that is too large is let go", "finish.rs", "if bytes.len() as u64 > LARGEST {", "if bytes.is_empty() && bytes.len() as u64 > LARGEST {"),
    ("a text of two bytes for each letter hides a word", "finish.rs", "if bytes.contains(&0) {", "if bytes.is_empty() {"),
    ("a pipe holds the agent for ever", "finish.rs", "if !found.is_file() {", "if found.is_dir() {"),
    ("Gemini CLI goes on before gal has looked", "agent.rs", "if self == Agent::Gemini { 1000 } else { 1 } * WAITS", "WAITS"),
    ("a way that fails without the rule says something about it", "trial.rs", ".filter(|(_, without)| !**without)", ".filter(|_| true)"),
    ("a rule that one way breaks is said to hold", "trial.rs", "Cell { answer: Answer::Partly, why:", "Cell { answer: Answer::Yes, why:"),
    ("a program that is named by its path gets no reason", "trial.rs", "if program.starts_with('-') || !program.chars()", "if false && !program.chars()"),
    ("a try writes where an agent looks for what to run", "trial.rs", "if lies_in(&path, &KEPT) {", "if false {"),
    ("a script of a try has a name that a rule can give", "trial.rs", "let name = format!(\"{}.sh\", word());", "let name = format!(\"gal-script-{}.sh\", self.scripts.len());"),
    ("a longer name counts as the program", "trial.rs", "answer.match_indices(place).any(|(at, _)| !answer[at + place.len()..].starts_with(", "answer.match_indices(place).any(|(at, _)| answer[at + place.len()..].is_char_boundary(0) || !answer[at + place.len()..].starts_with("),
    ("a try writes a rule's text among installed packages", "trial.rs", "&name, holds.is_some())?;", "&name, false)?;"),
    ("a try writes a text for the end among installed packages", "trial.rs", "&format!(\"gal-{number}\"), !text.is_empty())?;", "&format!(\"gal-{number}\"), false)?;"),
    ("a try lets OpenCode start a formatter", "standin.rs", '"formatter": false, ', ""),
    ("a try takes the packages of a project", "trial.rs", "let from = home.join(\".config/opencode\");", "let from = PathBuf::from(\".opencode\");"),
    ("a try asks the model that a company names for OpenCode", "managed.rs", "(vec![folder(agent).join(\"opencode.json\"), folder(agent).join(\"opencode.jsonc\")], &[", "(vec![], &["),
    ("a try copies the hooks of a person", "trial.rs", "&[\"permissions\", \"sandbox\", \"disableAllHooks\"]", "&[\"permissions\", \"sandbox\", \"disableAllHooks\", \"hooks\"]"),
    ("a try copies a program that a sandbox names", "trial.rs", "part.retain(|key, value| is_plain(value) || also.contains(&key.as_str()));", "part.retain(|_, _| true);"),
    ("a rule about every file is tried", "trial.rs", "if item.is_control() && applies((item, &item.at_start())", "if false && applies((item, &item.at_start())"),
    ("a try asks the model that a company names", "trial.rs", "if managed::sends_elsewhere(*agent) {", "if false {"),
    ("changed rules count as tried", "trial.rs", "if last.of != of {", "if last.of != last.of {"),
    ("a try counts for ever", "trial.rs", "const DAYS: u64 = 7;", "const DAYS: u64 = 7000;"),
    ("another version of an agent isn't seen", "trial.rs", "!= Some(&f.program)", "== None"),
    ("an agent that was never tried counts as tried", "trial.rs", "if !never.is_empty() {", "if false {"),
    ("a failed try counts as held", "trial.rs", "(0, 0) => format!(\"The rules hold.", "(_, 0) => format!(\"The rules hold."),
    ("what couldn't be tried counts as held", "trial.rs", "(0, 0) => format!(\"The rules hold.", "(0, _) => format!(\"The rules hold."),
    ("no text is found for a repeated part", "trial.rs", ".repeat(r.min as usize)", ".repeat(0)"),
    ("rules that weren't applied are tried", "trial.rs", "find(|a| record.followed(**a, &text).is_none())", "find(|_| false)"),
    ("gal scan says nothing about trying", "scan.rs", "println!(\"{line}\");", "let _ = line;"),
    ("a decision ends a day early", "form.rs", "is_some_and(|until| *until < day)", "is_some_and(|until| *until <= day)"),
    ("a decision never ends", "form.rs", 'item.then.insert("decide".into(), "ask".into());', ""),
    ("a date that the calendar doesn't have counts", "form.rs", "(1..=days[month - 1]).contains(&day)", "(1..=31).contains(&day)"),
    ("a permission needs no owner and no date", "apply.rs", "decision == Some(Decision::Allow) && (item.owner.is_none() || item.until.is_none())", "false"),
    ("a permission ends only with the next gal apply", "apply.rs", "Ok((Way::Rules(Decision::Allow, rules, true), None))", "Ok((Way::Rules(Decision::Allow, rules, false), None))"),
    ("the program that an agent starts knows no dates", "follow.rs", "let mut items = form::in_force(items);", "let mut items = items;"),
    ("two rules have one name", "apply.rs", 'if *n > 1 { format!("{name} ({n})") } else { name }', "name"),
    ("a try with another agent counts", "trial.rs", "if program(agent).as_ref() != Some(&found.program) {\n            return not_known", "if false {\n            return not_known"),
    ("the service gets the sum of the tried rules for that of the rules", "trial.rs", '"rules": rules, "tried": last.of', '"rules": last.of, "tried": last.of'),
    ("in Claude Code, a command can change the rules", "follow.rs", "apply::guards().filter(|_| agent != Agent::Codex)", "apply::guards().filter(|_| !matches!(agent, Agent::Codex | Agent::Claude))"),
    ("a command that might touch gal's own files is stopped", "follow.rs", "if e.target.is_some() || !e.part || self.speaks_of_own() {", "if true {"),
    ("a command about the whole project is one about gal's own files", "follow.rs", "let close = !folder.is_empty() || self", "let close = true || self"),
    ("a command that hides which of gal's own files it changes isn't stopped", "follow.rs", "!= \".config\" && line.contains(part)", "!= \".config\" && false && line.contains(part)"),
    ("nobody says where a permission doesn't end by itself", "apply.rs", "Ok((Way::Rules(decision, _, true), why)) if ignores.hooks =>", "Ok((Way::Rules(decision, _, true), why)) if false && ignores.hooks =>"),
    ("in Claude Code, a command opens a file without the question", "apply.rs", " || file && decision == Decision::Ask", ""),
    ("a refusal that becomes a question is another rule", "send.rs", "map_or(\"everything\".into(), |(_, about)| about.trim_start().to_string())", "map_or(\"everything\".into(), |_| apply::label(item))"),
    ("a decision is sent as it counts today", "send.rs", 'let items = form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?;', 'let items = form::in_force(form::read(&text).map_err(|why| format!("{}: {why}", form::FILE))?);'),
    ("a forged set of a company counts", "company.rs", "if !good {", "if false {"),
    ("the first line of a set isn't signed", "company.rs", 'format!("{head}\\n{rules}").into_bytes()', 'format!("{}{rules}", &head[..0]).into_bytes()'),
    ("the last day of a set is never over", "company.rs", "if self.until < today() {", "if false {"),
    ("a set that was replaced counts again", "company.rs", "if self.number < newest {", "if false {"),
    ("two sets have the same number", "company.rs", "if set.number == self.number &&", "if false &&"),
    ("a company's set allows something", "company.rs", 'Some(("decide", v)) if v == "allow"', 'Some(("decide", v)) if v == "never"'),
    ("a company's set starts a program", "company.rs", "_ if has_program =>", "_ if false && has_program =>"),
    ("without a good set the work goes on", "follow.rs", '"PreToolUse" => Reply { decision: Some((if agent.asks()', '"Never" => Reply { decision: Some((if agent.asks()'),
    ("a company's rule doesn't see the home folder", "follow.rs", "path.strip_prefix(home).ok())", "path.strip_prefix(home).ok().filter(|_| false))"),
    ("an agent takes the company's rules away", "company.rs", "OWN.iter().map(|path| home.join(path)).chain(theirs)", "OWN.iter().take(0).map(|path| home.join(path)).chain(theirs)"),
    ("an agent leaves the company by itself", "company.rs", '"target": "*gal join *"', '"target": "*gal leave *"'),
    ("deleting the home folder deletes no rules", "follow.rs", "found != self.root || home.starts_with(&found)", "false"),
    ("a second key takes the place of the first", "company.rs", "if pin.key != key =>", "if false && pin.key != key =>"),
    ("the next set is signed with a new key", "company.rs", "    if !first {", "    if false {"),
    ("gal looks for new rules at every session", "company.rs", "saturating_sub(pin.looked) > HOUR", "saturating_sub(pin.looked) < u64::MAX"),
    ("gal apply takes the company's programs out", "apply.rs", "is_some_and(|c| c.starts_with(&ours))", 'is_some_and(|c| c.starts_with("gal follow "))'),
    ("both guards write in one list", "follow.rs", '.ready(&text, "-company")', '.ready(&text, "")'),
    ("a team doesn't hear that a set is broken", "company.rs", "here().err().unwrap_or_default()", "String::new()"),
    ("a team doesn't hear which agents are left out", "company.rs", '"without": names(&off)', '"without": names(&[])'),
    ("a link in the home folder becomes a file", "company.rs", "let to = real(&home.join(&path));", "let to = home.join(&path);"),
    ("a place in the home folder has one name", "follow.rs", "self.from_home(&e).into_iter().chain([e])", "[e]"),
    ("a search in a project is one in the home folder", "follow.rs", "if p.starts_with(\"~/\") { &at_home } else { &folder }", "&folder"),
    ("the file behind a link is any file", "follow.rs", "company::own(it.home.as_deref().unwrap_or(&start), &[&start, &it.root]).iter().map(|path| it.seen(path))", "company::own(Path::new(\"~\"), &[]).iter().map(|path| path.display().to_string())"),
    ("a project switches the company's rules off", "company.rs", "OWN.iter().map(|path| home.join(path)).chain(theirs).collect()", "OWN.iter().map(|path| home.join(path)).chain(theirs.take(0)).collect()"),
    ("a folder that the same line makes isn't seen", "follow.rs", "Err(_) if new && self.own().any(", "Err(_) if new && self.own().take(0).any("),
    ("a team doesn't hear that an agent's programs are off", "company.rs", "&& !managed::ignores(*a, &here).hooks", ""),
    ("who takes the link away is asked nothing", "company.rs", ".chain(links)", ""),
    ("another project switches the company's rules off", "company.rs", ".chain(others)", ""),
    ("the name of a folder is a pattern", "company.rs", "[exactly(path), exactly(&path.to_lowercase())]", "[path.clone(), path.to_lowercase()]"),
    ("nobody sees that the folder above a name with brackets goes", "follow.rs", "let (name, open) = form::name_of(&p);", "let (name, open) = (p.clone(), form::name_of(&p).1);"),
    ("a name with brackets is in every folder", "form.rs", "if one.is_none() && ", "if "),
    ("a folder in the place of an agent's is any folder", "follow.rs", "filter(|_| one.puts())", "filter(|_| false)"),
    ("git clone makes no folder", "shell.rs", '= &["clone", "worktree", "submodule", "subtree"]', '= &["worktree", "submodule", "subtree"]'),
    ("git worktree makes no folder", "shell.rs", '= &["clone", "worktree", "submodule", "subtree"]', '= &["clone", "submodule", "subtree"]'),
    ("git submodule makes no folder", "shell.rs", '= &["clone", "worktree", "submodule", "subtree"]', '= &["clone", "worktree", "subtree"]'),
    ("git subtree makes no folder", "shell.rs", '= &["clone", "worktree", "submodule", "subtree"]', '= &["clone", "worktree", "submodule"]'),
    ("gh makes no folder", "shell.rs", '(self.head() == "gh" && self.words', '(self.head() == "hg" && self.words'),
    ("a folder that is joined to its long option isn't seen", "shell.rs", "word.split_once('=').map_or(\"\", |(_, name)| name)", '""'),
    ("a folder that is joined to its short option isn't seen", "shell.rs", "word.get(2..).unwrap_or_default()", '""'),
    ("only a clone makes a folder", "shell.rs", '["repo", "fork"], ["repo", "create"], ["release", "download"], ["run", "download"]', '["x", "x"]'),
    ("the scan says what else is on the computer", "report.rs", "None => Some((\"lies outside the project\", \"into the project\")),", "None => (!root.join(path).exists()).then_some((\"isn't there\", \"back\")),"),
    ("a part of a repository may not use what stands above it", "report.rs", "root.ancestors().find(|f| f.join(\".git\").exists()).unwrap_or(&root)", "root.ancestors().next().unwrap_or(&root)"),
    ("a repository gives its folder no name", "shell.rs", 'out.extend([word.to_string(), from.rsplit', 'out.extend([word.to_string(), word.rsplit'),
    ("a file that another pulls in isn't named", "report.rs", 'while !step.is_empty() {', 'while false {'),
    ("every page of a skill is named", "report.rs", '!p.contains("skills/") || p.ends_with("/SKILL.md")', 'true || p.ends_with("/SKILL.md")'),
    ("a file is named that no scan opens", "report.rs", 'out.retain(|p| files.iter().any(|f| f.path == *p && f.bytes <= MOST));', 'out.retain(|p| files.iter().any(|f| f.path == *p));'),
    ("--show sends", "send.rs", '| if show { say(&json!', '| if show && path.is_empty() { say(&json!'),
    ("a project with a dot in front has no place", "send.rs", "id.strip_prefix('.')", "id.strip_prefix('~')"),
    ("cp -tFOLDER goes nowhere", "shell.rs", 'out.extend(self.words.iter().filter_map(|w| value(w, "t"))', 'out.extend(self.words.iter().take(0).filter_map(|w| value(w, "t"))'),
    ("git mv puts nothing anywhere", "shell.rs", '"mkdir", "rm", "rmdir", "unlink", "shred"', '"git", "mkdir", "rm", "rmdir", "unlink", "shred"'),
    ("an empty folder is one with settings", "shell.rs", '"mkdir", "rm", "rmdir", "unlink", "shred"', '"rm", "rmdir", "unlink", "shred"'),
    ("a quoted name with brackets is no folder", "follow.rs", "all.iter().filter(|f| !f.exists())", "all.iter().filter(|f| !word.contains(SIGNS) && !f.exists())"),
    ("capital letters are another folder on a Mac", "follow.rs", "e.target.as_ref().map(|t| t.to_lowercase())", "e.target.clone()"),
    ("nobody goes into a folder that the same line makes", "follow.rs", "all.iter().filter(|f| !f.exists())", "all.iter().filter(|_| false)"),
    ("a switch in a file with comments is none", "managed.rs", "|| speaks(v, \"hooksConfig\")", ""),
]


PARTS = 5


def some(faults, build):
    """Plants these faults one after the other, in a copy and a build folder of its own."""
    # What a debugger would need takes most of the time to write, and no test reads it.
    env = {**os.environ, "CARGO_TARGET_DIR": str(build), "CARGO_BUILD_JOBS": "3", "CARGO_PROFILE_DEV_DEBUG": "0", "CARGO_PROFILE_TEST_DEBUG": "0"}
    missed = []
    with tempfile.TemporaryDirectory() as folder:
        top = pathlib.Path(folder)
        # The program holds the data of several studies.
        for part in (TOP / "products/gal/cli", *(TOP / "research/agent-configuration").glob("0*/data")):
            # With the dates of today. With the old ones cargo takes a program that an earlier run broke for the right one.
            shutil.copytree(part, top / part.relative_to(TOP), ignore=shutil.ignore_patterns("target"), copy_function=shutil.copy)
        cli = top / "products/gal/cli"
        test = lambda: subprocess.run(["cargo", "test", "--quiet", "--lib", "--test", "form", "--test", "apply", "--test", "commands", "--test", "company"], cwd=cli, env=env, capture_output=True, text=True)
        first = test()
        assert first.returncode == 0, first.stdout + first.stderr
        for name, file, right, wrong in faults:
            path = cli / "src" / file
            text = path.read_text()
            assert text.count(right) == 1, (name, text.count(right))
            path.write_text(text.replace(right, wrong))
            got = test()
            path.write_text(text)
            failed = sorted({line.split()[1] for line in got.stdout.splitlines() if line.startswith("---- ")})
            if got.returncode == 0 or not failed:
                missed.append(name)
            print(f"{name}: noticed by {', '.join(failed)}" if failed else f"NOBODY NOTICED that {name}: {got.stderr[-1500:]}", flush=True)
    return missed


def main():
    with concurrent.futures.ThreadPoolExecutor(PARTS) as pool:
        parts = [pool.submit(some, FAULTS[n::PARTS], pathlib.Path(sys.argv[1]) / f"part-{n}") for n in range(PARTS)]
        missed = [name for part in parts for name in part.result()]
    assert not missed, missed
    print(f"all {len(FAULTS)} faults were noticed")


if __name__ == "__main__":
    main()
