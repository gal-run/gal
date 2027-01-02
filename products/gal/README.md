# GAL

You write things down for your coding agents: instructions, rules, skills, settings. `gal` tells you whether they arrive. And with one file that you write once, they arrive at Claude Code, Codex, Gemini CLI, Antigravity CLI and OpenCode alike.

An agent may not read the file at all, and most agents don't say so. We gave the files of 738 public projects to the real Claude Code and the real Codex. In 179 of them, one of the two starts without some of what the team wrote ([study 014](../../research/agent-configuration/014-how-does-it-reach-everyone/README.md)).

```
$ gal scan
acme-shop

Does it arrive?                   Claude Code    Codex
  CLAUDE.md                       yes            no
  .claude/skills (3)              yes            no

2 to fix
  Codex doesn't read CLAUDE.md.
    mv CLAUDE.md AGENTS.md && echo '@AGENTS.md' > CLAUDE.md
  Codex doesn't read .claude/skills.
    mkdir -p .agents && ln -s ../.claude/skills .agents/skills
```

| Command | What it does |
|---|---|
| `gal scan` | shows what arrives and what to fix |
| `gal suggest` | turns lines that you wrote into [rules that hold](docs/suggest.md). With `--usual`, it shows [ready rules](docs/suggest.md#ready-rules) that fit your project, and with `--conflicts`, [lines that contradict each other](docs/suggest.md#lines-that-contradict-each-other) |
| `gal apply` | gives your agents what you wrote once, in [`.agents/rules.gal`](docs/format.md), and has [Cursor's finished work](docs/apply.md#cursor) checked |
| `gal try` | breaks each rule on purpose, and shows which ones hold. With `--past`, it shows what they would have stopped in your last days |
| `gal check` | checks a change against your rules [before it is merged](docs/check.md) |
| `gal eval` | previews a rule and its files, then [asks your chosen service when you opt in](docs/eval.md) |
| `gal review` | [reads a saved answer](docs/eval.md#use-the-result) for the exact change, without another model call |
| `gal numbers` | checks [the numbers in your texts against their sources](docs/numbers.md) |
| `gal time` | shows [where the time of your agents went, and their tokens](docs/time.md) |
| `gal export` | writes your rules and what happened in a session into [one file](docs/format.md#what-happened), for another agent or computer |
| `gal ask` | asks Claude Code for one thing, and sends only what it needs |
| `gal remember` | notes something for [everyone in your group](docs/remember.md), and for nobody else |
| `gal send` | shows your team what arrives, what holds and who decided, in the web app |
| `gal sign` | signs your rules for [all computers of a company](docs/company.md) |
| `gal join` | follows the signed rules of your company on a computer |

**[Start here](docs/start.md)**, then: [scan](docs/scan.md) · [write once](docs/format.md) · [suggest](docs/suggest.md) · [apply](docs/apply.md) · [try](docs/try.md) · [check](docs/check.md) · [numbers](docs/numbers.md) · [time](docs/time.md) · [your risk register](docs/register.md) · [ask](docs/ask.md) · [memory](docs/remember.md) · [send](docs/send.md) · [for a company](docs/company.md) · [for your team](docs/service.md) · [sign in](docs/team.md) · [on a server](docs/server.md) · [what it can't do](docs/limits.md)

The same guides with a menu and a search: [gal.run/docs](https://gal.run/docs).

```
curl -fsSL https://raw.githubusercontent.com/gal-run/gal/main/products/gal/release/install.sh | sh
```

## The parts

| Folder | What it is |
|---|---|
| [`cli/`](cli/) | the `gal` command (Rust) |
| [`services/configurations-api/`](services/configurations-api/) | what arrives, in every project of a team (Go) |
| [`services/enforcements-api/`](services/enforcements-api/) | which rules hold, on every computer (Go) |
| [`services/governance-api/`](services/governance-api/) | who decided each rule, until when, and what changed (Go) |
| [`services/compliance-api/`](services/compliance-api/) | whether the decisions of your risk register hold, as evidence in OSCAL (Go) |
| [`services/accounts-api/`](services/accounts-api/) | signs people in with GitHub, and gives each team only its own (Go) |
| [`services/repositories-api/`](services/repositories-api/) | reads the files for agents in the repositories that a team connects at GitHub (Go) |
| [`web/`](web/) | shows them, compares 27 agents and holds the documentation (Next.js) |
| [`plugin/`](plugin/) | a skill with which Claude Code, Codex and Gemini CLI use `gal` for you, and the script that makes [the plugin](https://github.com/gal-run/plugin) |
| [`release/`](release/) | builds the ready programs, and installs them |
| [`docs/`](docs/) | how to use all of it |

With Rust 1.88, Go 1.26 and Node 24:

```
make run      # then open http://127.0.0.1:3000
make test
```

## Why it is built this way

Every part comes from a study with its own protocol, data and limits. The [main paper](../../research/agent-configuration/papers/agent-configuration.md) puts them together, and [question 015](../../research/agent-configuration/015-how-should-a-person-meet-it/) says why the report looks as it does. [Question 018](../../research/agent-configuration/018-better-than-the-labs/) compares it with the makers' own programs: `gal scan` finds 12 of 12 planted faults, the last one after we had seen that it missed it, `claude doctor` 2 of the 8 that hurt Claude Code, and `codex doctor` 2 of the 6 that hurt Codex. [Question 016](../../research/agent-configuration/016-what-should-it-be-built-with/) says why it is a command in Rust, a service in Go and a web app in Next.js, and where other choices would do as well.

`gal apply` carries your rules to the agents, and `gal try` breaks each one on purpose to show whether it holds. A try knows only its own ways: an agent that looks for a way around a rule may find another. The library that our enforcement studies used had a rule format of its own. Its ideas are in GAL now, and its code is in [version 0.3.0](https://github.com/gal-run/gal/tree/cc446669b445e3f5bf71564ba357581ee3d9d129/products/enforcement).

What changed in each version: [`CHANGELOG.md`](CHANGELOG.md). Tested on Linux (x86_64) and on a Mac with Apple silicon.

Code: Apache-2.0 ([`LICENSE`](../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../LICENSE-TEXT)).
