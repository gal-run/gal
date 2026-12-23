# 025. Which file should hold the form, and is a new format needed?

*Answered 23 December 2026. The rules were written down before the measurements: [PROTOCOL.md](PROTOCOL.md) and the amendments [1](AMENDMENT-1.md), [2](AMENDMENT-2.md), [3](AMENDMENT-3.md), [4](AMENDMENT-4.md), [5](AMENDMENT-5.md) and [6](AMENDMENT-6.md). Check everything with [check.sh](check.sh).*

## In short

1. **The standard that we pursue is the meaning, and not a file format.** Two files that hold the same items are the same configuration, whatever they are written in. This is proved.
2. **No new file format is needed.** We took 877 formats through five questions, and five were left. One of them, TOML, does everything that the form asks for once it has one small rule.
3. **TOML alone isn't safe enough.** A file that was cut off is often still a good file with fewer rules. By our own test plain TOML would have lost to JSON with comments. A last line, `[end]`, repairs it: 55 of 10,470 small slips loosened a rule without notice before, and 1 of 10,726 after.
4. **Yes, guidance and controls are the architecture of the file.** When the file names its two halves, not one of 10,290 slips loosens a rule without notice. Three models wrote 121 of 123 items right in it.
5. **Texts stay in Markdown.** `AGENTS.md` and skills are guidance already. TOML is for the rest.

## The file

```toml
[[guidance]]                                      # what the model gets before it answers
say = "Use pnpm."

[[guidance]]                                      # a path rule
after = { effect = "read", target = "test/*" }
say = "The tests are slow. Run one file at a time."

[[control]]                                       # a permission
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]                                       # a program that starts by itself
just = { effect = "write", target = "*.py" }
perform = "format"

[[control]]                                       # a limit
events = 500
decide = "deny"

[end]
```

The form is called GAL, and in the product it lies in `.agents/rules.gal` ([amendment 6](AMENDMENT-6.md)). Study 030 added a third word, `[[query]]`, for what happened.

- **Guidance** is what the model gets: `say`, `set` and `replace` before it answers.
- **A control** is what the program around the model carries out: everything with `on`, a program that starts by itself, and a limit.
- A reader refuses an item under the wrong half, a control that has lost both its `on` and its condition, and a file without its last line.

It is TOML 1.0, so every reader of TOML can read it. The parts and the five words are those of [study 024](../024-one-form-for-every-file/), whose [folder.py](../024-one-form-for-every-file/form/folder.py) reads it.

## All formats

The list is the one with which GitHub recognizes files, 869 languages on 9 December 2026, and eight more that a search for configuration languages found. [study/formats.py](study/formats.py) holds the answer for each.

| Question | Leave here | For example |
|---|---:|---|
| 1. Is it for data or settings in general? | 830 | programs, pages, drawings, tables, one trade |
| 2. Can it hold names, lists, texts and numbers inside each other? | 13 | INI, .env, XML and NestedText, in which everything is a text, and Markdown, which is for texts |
| 3. Does reading it always end, without running anything? | 10 | Pkl, CUE, Dhall, Jsonnet, Nix, Starlark |
| 4. Can people write comments? | 2 | JSON, TOON |
| 5. Is it described, with a maintained reader in four languages? | 17 | JSON5, HCL, HOCON, RON, MAML |
| **Left** | **5** | **TOML, YAML, JSON with Comments, KDL, Amazon Ion** |

Question 1 is a judgement for each of the 869. "Maintained" means that one well known reader in each of Python, JavaScript, Go and Rust had a release in the last three years. XML first passed question 2. It has no numbers and no lists of its own, like two others that had left there, so we moved it before we saw a result for it.

## What a slip does

We wrote eight configurations with 35 items in each format and made every possible small slip: a character deleted, doubled or swapped with the next, a line deleted, doubled or moved, and the file cut at any place. Then we asked whether something is allowed now that was refused before, on 270 actions after nine histories. No model is involved, and nothing is a sample.

| Format | Slips | Loosened without notice | as it is | with a mark at the end |
|---|---:|---:|---:|---:|
| **Guidance and controls, in TOML** | 10,290 | 0 | | **0.000%** |
| TOML | 10,470 | 55 | 0.525% | 0.009% |
| KDL | 10,652 | 55 | 0.516% | 0.009% |
| JSON with Comments | 19,514 | 9 | 0.046% | not needed |
| Amazon Ion | 18,154 | 10 | 0.055% | not needed |
| YAML | 10,394 | 148 | 1.424% | 0.133% |
| *for comparison:* XML | 14,972 | 1 | 0.007% | not needed |
| JSON | 19,514 | 9 | 0.046% | not needed |
| JSON5 | 18,658 | 10 | 0.054% | not needed |
| HCL | 13,758 | 64 | 0.465% | 0.072% |
| HOCON | 11,763 | 19 | 0.162% | not needed |

**Why cuts are the problem.** In TOML, YAML, KDL and HCL one item can simply follow another. So the first half of a file is a good file, and the rules in the other half are gone. We proved that this is so for every format in which files can follow each other, and that a mark at the end shows every cut in every format.

**Why the halves help.** The one slip that was left in TOML deletes the line with `on`. A rule for one action then becomes a rule for something else. If the file says `[[control]]`, the reader sees that a part is missing.

## Which one?

By the registered rule, the formats with a mark are too close for the slips to decide: TOML, KDL, JSON with Comments and Ion lie within 0.1 percentage points. The next question is how many of 1,300 real instruction files can stand in the file without a changed character:

| | TOML | YAML | KDL | Amazon Ion | JSON |
|---|---:|---:|---:|---:|---:|
| of 1,300 texts | 1,297 | 1,297 | 1,289 | 1,016 | 114 |

So TOML wins. The three texts that it changes have the line ends of Windows. Two more facts point the same way:

- **A name that is written twice.** `decide = "deny"` and then `decide = "allow"`: all four TOML readers refuse the file. All four JSON readers and all four readers of JSON with comments take the last one and say nothing. KDL's description asks for that.
- **YAML has no single meaning.** Our word `on` is *true* for one of five readers. Of our eight files, written as people write YAML, the five readers agree on none.

TOML has a trap too. Version 1.1 came out in December 2025, and only one of our four readers takes its new spellings. So the file is TOML 1.0.

## Can models write it?

Claude Opus 5.6, Claude Haiku 5.5 and GPT-6.3 Astra wrote four configurations from a description and changed the same four in another request. 120 requests, and none was repeated because its answer was wrong.

| Items right, of 123 | All | Opus | Haiku | Astra |
|---|---:|---:|---:|---:|
| Guidance and controls, by reader | 121 | 41 | 39 | 41 |
| Guidance and controls, by place | 121 | 41 | 39 | 41 |
| TOML, one kind of item | 122 | 41 | 40 | 41 |
| JSON | 123 | 41 | 41 | 41 |
| YAML | 116 | 41 | 34 | 41 |

An earlier benchmark found that models did badly at [writing TOML](https://arxiv.org/abs/2505.20139). These three don't.

## Where is the line between guidance and controls?

We tried two. *By place*: a control is an item with `on`. *By reader*: guidance is what the model gets, and everything else is a control. They differ for a limit and for a program that starts by itself, such as a formatter after a change. By place these two would stand under *guidance*, although nobody tells the model anything. In the documentation of Claude Code that concerns at least 16 fields. One model put the formatter under `[[control]]` even when we had told it the other line.

Both have no slip that loosens, 0.48% and 0.50% that change something else, and 121 of 123 items right. By the rule that we had registered for this case, the line by reader wins. It is also the line of [study 001](../001-what-is-it-called/): the model reads the guidance, and the harness carries out the controls.

Sorting the items into two lists loses nothing. That is proved for every line that keeps items of the same kind together.

## Would a new format be better?

- **N1, for safety:** not needed. One rule brings the cuts that loosen to none.
- **N2, for the meaning:** not needed. A configuration can move from any format that holds it to any other and back, and nothing changes. So the format isn't a part of what a configuration is.
- **N3, what is left to win:** 51 of 10,290 slips, 0.50%, still change something without notice, and none of them loosens a rule. 40 of the 51 misspell the name of a setting. No format can see that, and a list of the known settings can. The other 11 delete a whole line.

Something larger lies outside every format. 463 of the 10,290 slips (4.5%) misspell a path or a name inside a rule, so that it guards the wrong place. The file is right in every format. Only a comparison with the project can show it, for example that no file matches `secret/*`.

What had to be invented is the meaning: two halves, *when* and *on*, and five words. For the characters in the file, the world already has what we need.

## What is proved

[formal/Files.lean](formal/Files.lean):

| Theorem | In words |
|---|---|
| `moving_loses_nothing`, `the_file_is_no_matter` | a configuration is the same in every format that can hold it |
| `sees_cuts_iff`, `what_can_follow_hides_a_cut` | a reader sees every cut exactly when no good file is the beginning of another |
| `a_mark_shows_every_cut`, `the_mark_changes_nothing` | the last line shows every cut and costs nothing |
| `two_halves_lose_nothing`, `a_named_half_shows_the_loss` | naming the halves changes no meaning and shows a lost part |

## What agents use today

Settings of the 27 agents of study 002: 16 use JSON, 5 TOML and 4 YAML. One uses two of them, and for three the documentation names no file of these kinds. OpenAI's Codex is among the five with TOML. Tom Preston-Werner, one of the founders of GitHub, wrote [TOML](https://toml.io) in 2013. This count didn't decide anything.

## The expectations

- **E1, all three hold every item:** yes. All others too.
- **E2, YAML readers differ on our files, TOML and JSON readers agree:** yes.
- **E3, JSON has the fewest slips that loosen, then TOML, then YAML:** yes, before the mark.
- **E4, a cut JSON file is always refused, a cut TOML file isn't:** yes.
- **E5, 95% of the texts fit into TOML and almost none into JSON:** 99.8% and 8.8%.
- **E6, models write 95% of the items in each format:** no. TOML 99.2%, JSON 100%, YAML 94.3%.
- **G1 to G3, about the halves:** yes.

## What was changed on the way

- **The measure, after its first run.** It had counted a rule that lost its `on` line as looser, although such a rule stops the agent. We corrected it for all formats alike and ran it again. Before, TOML had 71, JSON 10 and YAML 149 slips that loosen, and now 55, 9 and 148. The order is the same.
- **A crash.** In some formats a slip turns a number into a text, and the loop of study 024 stops at that. We count it as refused.
- **The comparison of readers** had taken *nan* and *NaN* for two values.

## What this doesn't show

- Whether people find the file easy. Nobody outside our team was asked.
- The eight configurations are ours. A `when` line that is deleted under an `allow` would loosen a rule, and none of the eight has that.
- Only the slips of one person's hand were made, one at a time. Somebody who means harm can write a good file.
- Four readers were compared for TOML, JSON, YAML and JSON with Comments, and one for each of the others.
- Which format another maker will take.
