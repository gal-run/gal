# Start here

You write things down for your coding agents: instructions, skills, rules about what they may not touch. Two questions decide whether that works.

- **Does it arrive?** Your agent may not read the file at all. Claude Code reads `CLAUDE.md`, and Codex reads `AGENTS.md`.
- **Does it hold?** A rule may stop one tool and leave another way open. The usual rule on a file still lets a script read it.

`gal` answers both, and tells you what to do.

## Three steps

```
cd your-project
gal scan
```

The first table shows what arrives at each of your agents, the second what holds. Below them is what to fix, most often with a command to type.

```
gal lock .env
gal try .env
```

The first command closes a file to your agents. The second one tests it, with a decoy in place of your file.

## Two words

**Advice** is text that an agent reads, such as `AGENTS.md` or a skill. It can follow it or not.

**A lock** is a setting that the agent's program keeps, whatever the model decides.

Write advice for how you want the work done. Use a lock for what must never happen.

## Install

You need [Rust](https://rustup.rs) for now. In a copy of the repository:

```
cd products/gal/cli
cargo install --locked --path .
```

`gal` changes nothing in your project until you run `gal lock` or type a command that it suggests. It sends nothing anywhere until you run `gal send`.
