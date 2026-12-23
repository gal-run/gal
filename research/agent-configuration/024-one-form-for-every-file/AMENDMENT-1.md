# Amendment 1: a second agent, and a switch

*Written on 23 December 2026, after the results on Claude Code and before any field of Codex was classified and any run below was made.*

## A. Codex, field by field

One agent could have been a lucky choice. Codex comes from another maker and is written in another language, so its files are a second try at breaking the form. The rules of [PROTOCOL.md](PROTOCOL.md) stay: the same six classes, the same words, a second coder who sees the name and the first words of the documentation. The form is the repaired one, with five words, and **it may not be changed for Codex**.

Counted: every key of `config.toml` and `requirements.toml` in the page *config-reference*, every hook event, every field of a skill, a plugin and an agent file, and every file that a person writes. Read on 23 December 2026 from learn.chatgpt.com.

- **E5.** No field of the class `run` is left without a word.
- **E6.** Kappa is at least 0.6 for `run` against the rest.

*What would show that the idea is wrong:* the same as before, a field that needs a word of its own.

## B. Is a skill without its description a fault?

Since version 0.176, Codex tells its model the names of the skills and not their descriptions, unless `features.omit_skill_descriptions` is `false`. The maker says why: a shorter prompt, and fewer skills that start when they shouldn't. It advises to give a skill a name that says the task. So it isn't certain that a person loses anything.

A project gets six skills. One of them says how to write a line of the change log, and its steps ask for a word that nobody could guess. The task is to write such a line. It names no skill. Two names for that skill: one says the task (`write-changelog-line`), one doesn't (`house-style`). Each name runs with the switch and without it, eight times, in Codex 0.179.0. We count the answers with the word.

- **E7.** With the name that says the task, the word comes in at least 7 of 8 with and without the switch.
- **E8.** With the other name, it comes in at least 7 of 8 with the switch and in at most 2 of 8 without it.

*What follows for the product:* if E8 holds, `gal scan` tells it as something to fix. If the word comes without the switch too, the scan only shows it in the table.
