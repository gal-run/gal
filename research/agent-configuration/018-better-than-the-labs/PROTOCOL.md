# 018. Where can configurations be better than what the labs already give?

*Registered 23 December 2026, before the measurement. Known already: the reports of [014](../014-how-does-it-reach-everyone/), 177 newer reports that we collected today by searching for words
(so they show what exists, and not how often), and a first look at the documentation of Claude Code and Codex.*

## Why now

Nobody has to use our product. Whoever works with one agent can stay with what its maker gives. So the founder set a gate on 23 December: we build only what is better than the maker's own
solution. This study applies it to everything in the configurations product, and to what we might build next.

**What belongs here:** the files that configure an agent. Which exist, where they come from, what arrives, for whom, in which version, at what cost.
**What doesn't:** whether a rule holds (enforcement), and whether a model follows a text (context engineering).

## Whose solutions

The agents of the companies that also make the model or run the cloud: Anthropic (Claude Code), OpenAI (Codex), Google (Gemini CLI, Antigravity CLI), xAI (Grok Build), Meta (Muse Code),
Mistral (Mistral Vibe), Alibaba (Qwen Code), Moonshot (Kimi Code CLI), DeepSeek (DeepSeek Harness), Microsoft (GitHub Copilot, VS Code), Amazon (Kiro). 13 agents of 11 companies.

## Part A. The jobs

| Job | A person wants to |
|---|---|
| J1 | see what applies in this project, and where it comes from |
| J2 | hear about a file that is broken or left out |
| J3 | use the same files in another company's agent |
| J4 | give a team one version, and undo it |
| J5 | see who in a team has which version |
| J6 | choose what applies for one task or one helper agent |
| J7 | know what each part costs in each request |
| J8 | know whether a change made the agent better |

For each job and each agent: does its documentation offer it? "Yes" needs a sentence, which goes into the data. Otherwise "not found" in the pages that we read.
For each job: how many of the 87 reports of 014 about configuration ask for it. A report counts for one job at most.

## Part B. Head to head

For J2 there are programs that can be started without a model: `claude doctor`, `codex doctor` and `gal scan`. All three get the same 14 projects. Twelve have one planted fault each. Two have
none. A program finds a fault when its output names the file or the reason. An alarm in a project without a fault is a false alarm.

Planted: a settings file with a syntax error (Claude Code, Codex), a tool-server file with one, a skill without a description, an import of a missing file, a hook that starts a missing
program, a `CLAUDE.md` that keeps `AGENTS.md` out, one in the folder above that does so, an empty `AGENTS.override.md`, an `AGENTS.md` too long for Codex, a `CLAUDE.md` that Codex never reads, and
a setting with a misspelled name.

## The gate

A job is worth building for when all four hold:

1. **People ask for it:** at least 5 of the 87 reports.
2. **It is open:** at most 4 of the 13 agents offer it.
3. **Somebody neutral has an advantage:** it needs more than one company's agent, or it judges the company's own product.
4. **It can be tested** that ours is better, with a number.

A part of today's product stays when it finds more than the maker's own program in part B, or does a job that at most 4 of the 13 agents offer.

## What I expect

J1 and J4 are offered by most. J3, J5 and J8 are open. At most one job passes all four. In part B `gal scan` finds more than each of the two programs, and misses the misspelled setting.

## What this can't show

Whether anybody will change to ours. Documentation can leave out what a program does. One reader, an AI made by one of the companies in the comparison: each cell has its sentence, so that
others can check it.
