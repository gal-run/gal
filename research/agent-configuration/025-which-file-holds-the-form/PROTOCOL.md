# 025. Which file should hold the form, and is TOML the standard?

*Registered 23 December 2026, before anything below was measured.*

The founder asked: "complete the research on .toml and the relation to our research, is it the actual standard we're pursuing in terms of format?"

[Study 024](../024-one-form-for-every-file/) gave the *meaning* of a configuration one form: items with *when*, *on* and *then*. Its examples are written in TOML, and nobody asked why. This study separates the two questions: what a configuration says, and which characters are in the file.

## Candidates

TOML, JSON and YAML, because the 27 agents of study 002 keep their settings in these. Markdown for texts, because `AGENTS.md` and Agent Skills use it. We don't invent a format of our own: a new one would need a reader in every language.

## What a file has to do

Each requirement comes from the form or from its proofs, and not from taste.

- **R1. Hold every item.** Write an item, read it back, and get the same item.
- **R2. One reading.** Two programs that read the same file get the same items. Otherwise two agents have two configurations.
- **R3. No silent loss.** The form promises that a reader never allows more than the writer meant (Theorem 5 of the paper). A file breaks this promise before the form sees anything if a slip or a cut leaves a valid file with fewer rules.
- **R4. Texts as they are.** People have instruction files. They must fit without being rewritten.
- **R5. People and models can write it.** Comments are allowed, and a model that is asked for a rule writes the right one.
- **R6. Agents read it already.** Counted, not decisive: today's habit isn't a reason for tomorrow.

## Measurements

- **M1, slips.** Eight configurations, written in the usual style of each format. We make every possible slip of these kinds, one at a time: delete a character, double a character, swap two neighbours, delete a line, double a line, move a line by two spaces, and cut the file at any place. Each result is one of: *refused* by the reader of the format; *named* by the form (`left_out`); *same* meaning; *words*, only the content of a text, a name or a path differs, which no format can notice; *changed* without notice. For the last two we test with a fixed set of actions whether something is allowed now that was refused or asked before: *looser*. This needs no model and no chance.
- **M2, readers.** The same eight files, and a list of texts with known traps for each format, go to readers in Python, JavaScript, Go and Rust. We report every text on which two of them differ. The list of traps isn't a sample, so we give no rate.
- **M3, real texts.** The instruction files of the public projects of study 014. How many can stand in a file of each format without a changed character, and come back the same?
- **M4, models.** Three models write a configuration from a description, and change an existing one, in each format, with a short explanation of the form. We count the items with the right meaning. 72 requests, 24 for each format. No request is repeated because its answer was wrong.
- **M5, agents.** From the data of study 002: which format do 27 agents use for settings?

## How we decide

A format that fails R1 or R2 is out. Of the rest, the one with the smallest share of slips that are *changed and looser* wins, if models write at least 95% of the items correctly in it and it allows comments. If the winner still loses rules without notice, we look for the smallest rule that stops this, and prove it.

**TOML is the wrong choice** if another format with comments has fewer slips that are changed and looser, or if models write less than 95% of its items correctly.

## What I expect

I know the formats, so these aren't blind guesses. One fact was seen before this was written: Python's YAML reader takes the word `on`, one of our three parts, for the value *true*.

- **E1.** All three hold every item.
- **E2.** YAML readers differ on our own files, because of `on`. TOML and JSON readers agree on them.
- **E3.** JSON has the smallest share of slips that are changed and looser, then TOML, then YAML.
- **E4.** A cut JSON file is always refused. A cut TOML file isn't, when the cut falls between two items.
- **E5.** At least 95% of the real texts fit into TOML unchanged, and almost none into JSON.
- **E6.** Models write at least 95% of the items correctly in each format. An earlier benchmark ([StructEval](https://arxiv.org/abs/2505.20139)) found that models did badly at writing TOML, so this can fail.

## What it can't show

Whether people find a format easy: nobody outside our team is asked here. Which format another maker will take.
