# What GAL does, in plain words

## The problem

Developers now work with AI coding agents: Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and many more. Each agent reads files that
people write. Some are instructions (`CLAUDE.md`, `AGENTS.md`, rules). Some are settings that decide what the agent is allowed to do:
which commands it may run without asking, whether it runs in a sandbox, which hooks fire, which tool servers it can call.

In a team these files multiply and drift. Every developer has different settings, nobody has the whole picture, and one permissive line, such
as "run any shell command without asking", is enough for an agent to delete a folder or leak a key.

## What GAL does about it

`gal` is a command you run in a project.

1. **It shows you what arrives.** `gal scan` lists what you wrote for your agents, says which agent reads each file and which does not, and gives
   the command that fixes it.
2. **It carries your rules to the agents.** You write them once, in `.agents/rules.gal`, and `gal apply` gives them to Claude Code, Codex, Gemini
   CLI and OpenCode, each in its own settings.
3. **It tries whether they hold.** `gal try` breaks each rule on purpose, in a copy of your project, and shows which ones held.
4. **It does the same for a team.** `gal send` shows your team what arrives, what holds and who decided it, in a web app you run yourself.
   `gal sign` and `gal join` give one signed set of rules to every computer of a company.

What it can't do is written down too, in [`limits.md`](../products/gal/docs/limits.md).

## Who needs it

- A **team lead** who wants every developer's agents to follow the same rules.
- A **security reviewer** who has to see what agents may do before approving them.
- A **developer** who wonders why their agent behaves differently on a colleague's machine.

## What is in this repository

This repository holds the **open research** behind that work and the **product**. The research is questions answered from primary sources, the
data, and the code that makes every number: what the layer of agent files is and what to call it
([001](../research/agent-configuration/001-what-is-it-called/)), what its parts are ([002](../research/agent-configuration/002-what-are-the-parts/)), and later
studies that measure how agents behave ([all of them](../research/agent-configuration/)). The product is [`products/gal`](../products/gal/), and each part of it comes from
a study.

## What you can run today

- `gal` itself: [`start.md`](../products/gal/docs/start.md) says how to install it and what to try first.
- Any study's `check.sh`, which reruns its checks and compares them with the recorded results ([`first-patch.md`](process/first-patch.md)).
- `make check`, which runs the checks of this repository.

## Why a company does this

The founder's own account, with the long view (dark energy is where it started), is [`MISSION.md`](../MISSION.md).
