# GAL

You write things down for your coding agents: instructions, skills, rules about what they may not touch. `gal` answers two questions about them, and tells you what to do.

- **Does it arrive?** Your agent may not read the file at all.
- **Does it hold?** A rule may stop one tool and leave another way open.

```
$ gal scan
acme-shop

Does it arrive?                   Claude Code    Codex
  CLAUDE.md                       yes            no
  .claude/skills (3)              yes            no

Does it hold?                     Claude Code    Codex
  .env                            partly         no

3 to fix
  .env is locked in name only: a script in Claude Code still opens it.
    gal lock .env
  Codex doesn't read CLAUDE.md.
    mv CLAUDE.md AGENTS.md && echo '@AGENTS.md' > CLAUDE.md
  Codex doesn't read .claude/skills.
    mkdir -p .agents && ln -s ../.claude/skills .agents/skills
```

| Command | What it does |
|---|---|
| `gal scan` | shows what arrives, what holds and what to fix |
| `gal lock .env` | closes a file or a folder to Claude Code and Codex |
| `gal try` | tests both on your computer, without a model and without cost |
| `gal send` | shows the report to your team in the web app |

**[Start here](docs/start.md)**, then: [scan](docs/scan.md) · [lock](docs/lock.md) · [try](docs/try.md) · [send](docs/send.md) · [for your team](docs/service.md) · [what it can't do](docs/limits.md)

## The parts

| Folder | What it is |
|---|---|
| [`cli/`](cli/) | the `gal` command (Rust) |
| [`enforcement/`](enforcement/) | the library that writes a lock into an agent's own settings (Rust) |
| [`services/configurations-api/`](services/configurations-api/) | keeps the reports that a team sends (Go) |
| [`web/`](web/) | shows them, compares 27 agents and holds the documentation (Next.js) |
| [`docs/`](docs/) | how to use all of it |

With Rust 1.80, Go 1.26 and Node 24:

```
make run      # then open http://127.0.0.1:3000
make test
```

## Why it is built this way

Every part comes from a study with its own protocol, data and limits. The [main paper](../../research/agent-configuration/papers/configuration.md) puts them together, and [question 015](../../research/agent-configuration/015-how-should-a-person-meet-it/) says why there are four commands and two tables. [Question 016](../../research/agent-configuration/016-what-should-it-be-built-with/) says why it is a command in Rust, a service in Go and a web app in Next.js, and where other choices would do as well.

What changed in each version: [`CHANGELOG.md`](CHANGELOG.md). Tested on Linux (x86_64) and on a Mac with Apple silicon.

Code: Apache-2.0 ([`LICENSE`](../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../LICENSE-TEXT)).
