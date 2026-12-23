# Start here

You write things down for your coding agents: instructions, skills, settings. That works only when it arrives. Claude Code reads `CLAUDE.md`, and Codex reads `AGENTS.md`. When both files are there, Claude Code skips `AGENTS.md` and says nothing.

`gal` shows what arrives, and tells you what to do.

## Look at your project

```
cd your-project
gal scan
```

The table shows what arrives at each of your agents. Below it is what to fix, most often with a command to type. Run it again after a fix.

## What to write

Write what you decided and nobody could work out: a naming rule, a choice of library, a folder to leave alone. What an agent finds in the code by itself doesn't need a line. [Here is why](https://github.com/gal-run/gal/blob/main/research/agent-configuration/020-what-is-a-configuration-worth/README.md).

## Install

You need [Rust](https://rustup.rs) for now. In a copy of the repository:

```
cd products/gal/cli
cargo install --locked --path .
```

`gal` changes nothing in your project. You decide which of its commands you type. It sends nothing anywhere until you run `gal send`.
