# Amendment 1. The use cases that were missing: enforcement and context engineering

*Written on 23 December 2026, after the first run of `study/cases.py` and before any of the cases below was run.*

## What was wrong

In the first run ATIF passed all 13 cases, the form of GAL 12 and lines 11. By the rule of the protocol ATIF would have won. It won by one case, U14: another tool can read it.

The founder objected: "atif is not necessarily built for our use cases which is context engineering and enforcements, this is built for evaluations probably so don't take it for granted as good".

The objection holds:

- ATIF says itself what it is for: "benchmark evaluation, debugging, visualization, Supervised Fine-Tuning (SFT), and Reinforcement Learning (RL)". Its status is Draft.
- Most of our 13 cases test where a file lies. None tests whether a form can hold what a rule has to know, which is the reason why GAL keeps anything at all.
- U14 is a use case of somebody who compares runs. No use case of GAL needs another tool to read this list. The whole transcript, which such a tool wants, is written by the agent itself.
- U12 was called impossible for lines without a try. The lines have the words of the format, so they can be written as `[[query]]` and back.

## New cases

| | Use case | What has to hold |
|---|---|---|
| E1 | a rule asks what happened | the events of the 4,000 cases of studies 024 and 026 come back the same, so every decision is the same |
| E2 | the same, with only the fields that the form itself defines | as E1, without a part that we add under a name of our own |
| E3 | a rule changes after 10,000 steps, so everything is read again | the reading stays under 10 ms, the bound of U1 |
| E4 | a person makes a rule out of something that happened | the words of the event are the words of the rule, with no table between them |
| C1 | the agent shortens its context | that it did can be kept, so that a text which was lost is given again |
| C2 | a rule depends on how full the context is or on what the run has cost | the form has a place for the number |

C2 is there because ATIF has these numbers and GAL has no word for them.

## The rule for choosing, changed

A way that fails one of E1, E3 or C1 is out, besides those that the protocol rules out. Of the others, the one that passes the most cases of U1 to U13, E1 to E4, C1 and C2 wins. If two pass the same, the one that needs fewer readers wins. U14 is reported and doesn't count.

**This change was made with the first results in sight,** and it can turn the result around. Whoever counts U14 can do so: all results are in `data/cases.json`.

## A better reader for our own form

Still before the run, the founder added: "we probably build it better with our own .gal format".

What was slow in study 026 was the general reader for TOML. It has to be ready for everything that TOML allows. GAL writes a step always in the same way, with one word on each line:

```toml
[[query]]
by = "model"
effect = "run"
target = "make test"
allowed = true
```

So a small reader that knows only this is enough, and the file stays TOML that every other reader for TOML understands. E3 is measured with this reader too, and the two have to give the same steps.

## Expected

ATIF passes E1 and C1, fails E2 and E4, and passes C2. The form of GAL passes E3 only with the reader of its own: TOML took 19.5 ms for 10,000 events in study 026. Lines pass E1 to E4 and C1, and U12. Both fail C2. If the two are equal, the form of GAL needs one reader less.
