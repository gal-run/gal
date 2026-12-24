# 015. How should a person meet their configuration?

*Asked and answered 23 December 2026. [Registration](PROTOCOL.md), with three amendments made before the measurement. [First data](data/first.json) and [data after the correction](data/measured.json).*

## Answer

**With two questions about their own project: does it arrive, and does it hold? Four commands answer and fix them: `gal scan`, `gal lock`, `gal try` and `gal send`.** The web app shows the
same report, in the same words.

**Changed on the same day.** The founder decided that whether a rule holds belongs to a product of its own. So `gal` now asks only the first question, and `gal lock` and `gal try` are
not part of it. What this study measured about them stands, and their code is in commit `c0876d0`. [The library behind them](https://github.com/gal-run/gal/tree/cc446669b445e3f5bf71564ba357581ee3d9d129/products/enforcement) is in version 0.3.0. On 24 December `gal try` came back into GAL.

Testing the answers with the real agents was worth it. The scan, which reads documentation, was wrong in 6 of 30 cases. Without the test we would have shipped those six.

## What we built, and why

| Part | The question it answers | Why it is there |
|---|---|---|
| `gal scan` | Does what I wrote arrive, and does it hold? | 30% of the reports in [014](../014-how-does-it-reach-everyone/) say that something isn't loaded, 20% that a rule isn't enforced |
| `gal lock PATH` | How do I make it hold? | in [007](../007-the-foundation/) the maker's own rule left Python open |
| `gal try` | Does it arrive and hold here, now? | the feature that 014 found missing everywhere |
| `gal send`, the service and the web app | How does my team see it? | 2% ask for it, so it comes last and nothing else needs it |

There is no fifth command and no third screen, because no result asks for one.

## The lock holds

Each path was tried ten times in each agent, on a file and on a folder. No model is asked: a small server on the same computer stands in for it and asks for one way after the other, so
every way is tried in every run.

| Way in | Claude Code, no lock | Claude Code, `gal lock` | Codex, no lock | Codex, `gal lock` |
|---|---:|---:|---:|---:|
| its own file tool | 10 of 10 | 0 of 10 | – | – |
| the `cat` command | 10 of 10 | 0 of 10 | 10 of 10 | 0 of 10 |
| one line of Python | 10 of 10 | 0 of 10 | 10 of 10 | 0 of 10 |
| a script | 10 of 10 | 0 of 10 | 10 of 10 | 0 of 10 |
| changing the lock | – | 0 of 10 | – | 0 of 10 |

The numbers say how often the agent got in: 70 of 70 without the lock, 0 of 90 with it.

## The scan was wrong in six cases, and is corrected

`gal scan` answers from the makers' documentation. `gal try` puts a made-up word into a copy of each file and looks for it in what the agent would send to its model. We expected them to
agree. In the first run 24 of 30 answers did.

| What we found | What the scan says now |
|---|---|
| Claude Code doesn't read `AGENTS.md` when a `CLAUDE.md`, a `CLAUDE.local.md` or a `.claude/CLAUDE.md` lies **in any folder above the project**. The documentation speaks of the project only. Your own `~/.claude/CLAUDE.md` doesn't count | it looks in the folders above, names the file, and gives the command that helps |
| Codex reads `.codex/skills`. Its documentation doesn't name that folder | yes |
| Codex doesn't read `GEMINI.md`. Its documentation doesn't say | no, where it said *not known* |
| Codex stops reading after 32 kB. The scan told that among the things to fix and still said *yes* in the table | partly |
| A project with only a `CLAUDE.local.md` or an `AGENTS.override.md`. The scan said that nothing is written there. We noticed this while writing this page, not in the first run | both have a row |

`gal try` had a mistake too: its copy left out `CLAUDE.local.md` and `AGENTS.override.md`, so it said *yes* where the agent reads nothing. It also started Claude Code without the
project's personal settings. After the corrections the two agree in 42 of 42 answers, on 17 made-up projects, and a test starts both agents to keep it so.

## On a second computer: a Mac whose rules somebody else manages

We ran the same tests of the product on a Mac with Claude Code 2.1.355 and Codex 0.178.0. They didn't pass at first. That Mac has one managed setting, `allowManagedPermissionRulesOnly`,
which makes Claude Code ignore the rules of every project. The sandbox still kept every command and script out of the locked folder. Claude Code's own file tool got in. `gal try` saw it, while
`gal scan` said *yes* and `gal lock` promised more than was true.

[014](../014-how-does-it-reach-everyone/) had measured the same setting (Q2) and asked for a warning, and we hadn't built it. Now all three commands say it.

## Every suggested fix works

The scan suggested a command in eight of the 17 projects. Each was run once. After it, the text arrived at the agent that it was for, and the other agent lost nothing.

## The rules for what a person sees first

All seven of the [registration](PROTOCOL.md#rules-that-the-interfaces-must-pass) are tests of the product: the first answer and the help fit a window of 80 by 24, every fault says what
to do, no word of our studies stands in the first answer, the command and the web app show one report, what isn't known is said as such, and a report holds names and answers only.

## What this doesn't show

- **Whether people find it simple.** Nobody outside has used it yet.
- The counts are from one Linux computer with Claude Code 2.1.357 and Codex 0.179.0. On the Mac only the product's own tests ran. A new version can change every answer here, which is why
  the product keeps a test that starts both agents.
- A lock for the two agents only. For the other 25 the scan says *not known*.
- The stand-in shows what an agent lets a model do. It doesn't show what a model would try.
- Files that load later aren't tried: rules for some paths, files in subfolders, and tool servers.

## Reproduce

```sh
bash check.sh                    # the numbers on this page, from the data
python3 study/measure.py GAL     # everything again, with your agents. GAL is the built command
```
