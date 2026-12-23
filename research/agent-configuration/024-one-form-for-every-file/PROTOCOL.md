# 024. Can one form replace every kind of configuration file?

*Registered 23 December 2026, before any field was classified.*

The founder asked for "a unified architecture of format which support every possible functionallity which exists today and might exist in the future", "instead of skills, plugins, agents, settings, mcps", and that "we need to research about every type of it such as
.MD files, and all the other types of files to unify the architecture".

[Study 023](../023-physical-properties/) proved that items with three parts, *when, on, then*, can say what every finite agent does. A proof covers its model. This study takes the files of a real agent and tries to break the form.

## What is counted

Claude Code, because it documents the most kinds of files (study 002), and because its documentation names every file and every field. Read on 23 December 2026 from code.claude.com:

- every file type that a person writes, in the table "file reference" of the page *claude-directory*;
- every key of the page *settings-reference* that has its own heading;
- every field in the front matter of skills, commands, agents, output styles and rules;
- every hook event with its own heading on the page *hooks*;
- the fields of an MCP server, a language server, a monitor and a plugin manifest.

## How a field is classified

1. **What does it change?** `run`: what goes into the model or what comes of an action, now or later. `layers`: which files count, and in which rank. `runner`: how the program itself is started, signed in, updated or paid. `person`: only what a person sees or hears. `label`: a name, a licence, a
   comment. `gone`: the documentation says that it has no effect or is deprecated.
2. For `run`: **which word says it?** With the form of study 023 as it stands (`say`, `set`, `stop`, `decide`, `replace`, `perform`, and the conditions in `when` and `on`), or not at all. If not at all, what is missing?

I classify every field. A second coder, another model that sees only the name, the first sentence of the documentation and the rules above, classifies question 1 again. We report the agreement and Cohen's kappa for `run` against the rest.

## What I expect

I have read the list of names, so these aren't blind guesses.

- **E1.** The form of study 023 fails: at least one field changes the run and can't be said. I suspect everything that shortens the conversation, programs that start by themselves, and rules about what a person does.
- **E2.** After the repair, no field of the class `run` is left without a word, and the repair doesn't need more words than there are today.
- **E3.** Fewer than two thirds of the fields change the run at all.
- **E4.** Kappa is at least 0.6.

*What would show that the idea is wrong:* a field that changes the run and needs a word of its own that nothing else uses. Then the kinds of files aren't one thing.

## Does it work today?

A folder in this form is given to the real Claude Code and the real Codex. Only what an agent demonstrably does counts as working today.
