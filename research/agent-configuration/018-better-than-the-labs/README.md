# 018. Where can configurations be better than what the labs already give?

*Rules registered in [PROTOCOL.md](PROTOCOL.md) before the measurement. Measured 23 December 2026 with Claude Code 2.1.357, codex-cli 0.179.0 and gal 0.3.0 before its release.*

## The answer

**Only in finding faults, so far. No new part passes the gate.** What people ask for, the labs already offer, at least in part. What the labs don't offer, hardly anybody asks for.

We looked at 13 agents from 11 companies, and at 87 reports from people with a configuration problem.

| Job: a person wants to | People ask | Agents that offer it | Somebody neutral has an advantage | Worth building |
|---|---|---|---|---|
| J1 see what applies, and from where | 3 of 87 | 10 of 13 | no | no |
| J2 hear about a broken or left-out file | 7 of 87 | 8 of 13 | no | no |
| J3 use the same files in another company's agent | 7 of 87 | 13 of 13 | yes | no |
| J4 give a team one version, and undo it | 3 of 87 | 6 of 13 | no | no |
| J5 see who in a team has which version | 0 of 87 | 1 of 13 | yes | no |
| J6 choose what applies for one task | 5 of 87 | 11 of 13 | no | no |
| J7 know what each part costs | 2 of 87 | 4 of 13 | no | no |
| J8 know whether a change made the agent better | 1 of 87 | 1 of 13 | yes | no |

The sentence behind each "offers it" is in [data/offered.tsv](data/offered.tsv), and the reports are in [data/asked.tsv](data/asked.tsv).

## The part that is better today

Twelve projects with one planted fault each, and two without any:

| Program | Faults found, of those that hurt its agent |
|---|---|
| `claude doctor` | 2 of 8 |
| `codex doctor` | 2 of 6 |
| `gal scan` | 11 of 12 |

- The two programs of the labs find files that can't be read. They say nothing when a good file never arrives.
- **`codex doctor` found a misspelled setting that `gal scan` missed.** It finds such a name since then, and all 12 ([amendment 1](AMENDMENT-1.md)). We built that after we had seen the fault, so 11 of 12 stays the honest comparison.
- **`gal scan` raised one false alarm**, in one of the two projects without a fault: the same skill was in both folders, and it told people to copy it. We fixed that after the count
  ([before](data/head-to-head-before.json), [after](data/head-to-head.json)). The labs' programs raised none about the project.

Read this with care. We planted the faults, and we knew what our program looks for. It shows what the labs' programs leave out. How often it happens we counted in
[study 014](../014-how-does-it-reach-everyone/data/arrives-20261223.json): in 179 of 738 public projects, a team with Claude Code and Codex loses some of its instructions. Codex itself warns in 28 of them.

## Working with several agents

I expected this to be open, and it isn't. All 13 agents read or bring in files that were made for another company's agent. Claude Code reads `AGENTS.md`, Muse Code and VS Code read
`CLAUDE.md`, and Antigravity brings in a whole Claude Code or Codex setup. Most of these bring the files over once. OpenAI's desktop app goes further, and keeps an imported setup up to date by itself.

What is left is smaller than we thought: one project whose team uses several agents at the same time, with hooks, tool servers and settings that must say the same thing everywhere.

## What it means for our product

- **`gal scan` stays**, because it finds what the makers' programs leave out.
- **Nothing new is built** for the eight jobs until more people ask, or until we can show with a number that ours is better.
- **One exception was decided afterwards.** `gal apply` writes one file into the settings of both agents, which is job J3. The founder decided it on 23 December, on the ground of studies 024 to 027 and not of this count. Whether people want it, the first users will show.
- Whether a rule holds, and whether a model follows a text, are other subjects. 25 of the 87 reports are about them, more than about any job here.

## What we expected

Right: J1 and J4 are offered by several, at most one job passes, `gal scan` finds more, and it misses the misspelled setting. J5 and J8 are open. Wrong: J3 isn't open.

## What this can't show

- People write to a maker about that maker's product. Somebody who works with several agents, or for a whole team, may complain elsewhere, so J3, J4 and J5 may be larger than they look.
- "Not found" means that we didn't find it in the pages that we read. "Offers it" says nothing about how well it works.
- We started `claude doctor` from the shell. Inside a session, `/doctor` and `/status` show more, and we didn't test them.
- Free tools by others also keep files in step between agents. The gate compares us with the labs only.
- One reader, an AI made by one of the 11 companies, chose the sentences and sorted the reports.

## Repeat it

`bash check.sh` repeats the counting. `python3 study/head_to_head.py PATH_TO_GAL OUT.json` runs the three programs again. It needs Claude Code and Codex, no sign-in, and it asks no model.
