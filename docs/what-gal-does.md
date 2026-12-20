# What GAL does, in plain words

## The problem

Developers now work with AI coding agents: Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and many more. Each agent reads files that
people write. Some are instructions (`CLAUDE.md`, `AGENTS.md`, rules). Some are settings that decide what the agent is allowed to do:
which commands it may run without asking, whether it runs in a sandbox, which hooks fire, which tool servers it can call.

In a team these files multiply and drift. Every developer has different settings, nobody has the whole picture, and one permissive line, such
as "run any shell command without asking", is enough for an agent to delete a folder or leak a key.

## What GAL does about it

1. **It shows you.** A scanner reads a repository's agent files and reports which agent reads each one, whether the file is *guidance*
   (what the model reads) or a *control* (what the program around the model enforces), and which settings are risky. On a demonstration
   repository: one with files for 8 agents, 14 files in all, is scored 57 out of 100, with three
   findings: an allow rule `Bash(*)` that permits every shell command, Codex set to never ask while unsandboxed, and a tool server that runs an
   unpinned package.
2. **It lets an organization set one approved configuration.** The `gal` command line publishes an approved set of configuration files as a
   signed release, installs it on a developer's machine (`gal install`), checks a machine's configuration (`gal status`) and puts it back
   (`gal restore`). That is the first product of GAL Runtime.

## Who needs it

- A **team lead** who wants every developer's agents to follow the same rules.
- A **security reviewer** who has to see what agents may do before approving them.
- A **developer** who wonders why their agent behaves differently on a colleague's machine.

## What is in this repository

This repository is the **open research** behind that work, not the product. It holds questions answered from primary sources, the data, and
the code that makes every number: what the layer of agent files is and what to call it ([001](../research/agent-configuration/001-what-is-it-called/)),
what its parts are ([002](../research/agent-configuration/002-what-are-the-parts/)), and later studies that measure how agents behave. Because it is
research, there is nothing to install here.

## What you can run today

- Any study's `check.sh`, which reruns its checks and compares them with the recorded results ([`first-patch.md`](process/first-patch.md)).
- The checks in `scripts/`: `check_patch.py` and `get_maintainer.py`.

The scanner described above is a separate free tool; it is waiting for review and will be published in this repository. Until it is, there is
no single thing here you can run and see GAL work, and that is the gap this page admits.

## Why a company does this

The founder's own account, with the long view (dark energy is where it started), is [`MISSION.md`](../MISSION.md).
