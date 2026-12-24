# Start here

You write things down for your coding agents: instructions, skills, settings. That works only when it arrives. Claude Code reads `CLAUDE.md`, and Codex reads `AGENTS.md`. When both files are there, Claude Code skips `AGENTS.md` and says nothing.

`gal` shows what arrives, and tells you what to do.

## Look at your project

```
cd your-project
gal scan
```

The table shows what arrives at each of your agents. Below it is what to fix, most often with a command to type. Run it again after a fix.

## Write it once

Each agent has its own files for the same things. With `.agents/rules.gal` you write them once:

```toml
[[guidance]]
say = "Use pnpm, not npm."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[end]
```

```
gal apply
```

Now your agents know the first, and none of them can read the folder `secrets` with its own tools. [What else you can write](format.md), and [what happens to your files](apply.md).

See whether it holds:

```
gal try
```

It breaks each rule on purpose, in your own agents and in a copy of your project, and shows which ones held. No model is asked. [How it works](try.md).

## What to write

Write what you decided and nobody could work out: a naming rule, a choice of library, a folder to leave alone. What an agent finds in the code by itself doesn't need a line. [Here is why](https://github.com/gal-run/gal/blob/main/research/agent-configuration/020-what-is-a-configuration-worth/README.md).

## Install

You need [Rust](https://rustup.rs) for now. In a copy of the repository:

```
cd products/gal/cli
cargo install --locked --path .
```

`gal scan` changes nothing in your project. `gal apply` writes, and shows you first what it would write with `--dry-run`. `gal try` starts your agents in an empty copy. Nothing is sent anywhere until you run `gal send`.
