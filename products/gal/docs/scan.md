# gal scan

Shows what you wrote for your agents, and whether it arrives.

```
gal scan                      this folder
gal scan path/to/project      another one
gal scan --for "Gemini CLI"   add an agent that you may move to
gal scan --all                every file and everything to fix
gal scan --check              for a pipeline: exit code 1 when there is something to fix
gal scan --json               for a program
gal scan --gal                everything that decides what Claude Code does here, as one text
```

## What the answers mean

| Answer | Does it arrive? |
|---|---|
| **yes** | the agent reads this file |
| **partly** | it reads some of it, or some of the files, or only its name in another file, or only when you start it in that folder |
| **no** | it doesn't read it |
| **not known** | the agent's documentation doesn't say |

Below the table you read why an answer is *partly*. If there are several reasons, `--all` lists them. A limit that you can't change, such as one that the agent's maker set, isn't counted among the things to fix.

The answers come from your files and from each agent's documentation. For Claude Code and Codex we also started both agents on the files of 782 public projects and corrected what the documentation leaves out. The scan and the agents agree in 1,719 of 1,728 answers. That was about the files at the top of a project. For an `AGENTS.md` in a subfolder we started both agents on 21 made-up projects, and Claude Code on 186 public ones, with 1,574 such files. 445 of them didn't arrive. The scan names the reason for each, and warned about none that did arrive.

## Which agents are yours

Those that have files in the project, those that are installed on your computer, and those you name with `--for`. It knows 27 agents. Two of them have a new name since then, and it knows the old one too: Cursor is Grok Build now, and Windsurf is Devin Desktop.

## What it looks for

- A setting in the project's files that lets an agent work without asking: `Bash` in Claude Code's `permissions.allow`, `enableAllProjectMcpServers` or `disableAllHooks`; Codex's `approval_policy = "never"` or a sandbox that is switched off; `run_shell_command` in Gemini CLI's `tools.allowed`. Settings in your own home folder aren't checked, and neither is `bypassPermissions`, which Claude Code ignores in a project's file.
- A key that is written into a file that your agents read. You get the file and the line or the name, never the key. These two stay on your computer: `gal send` doesn't send them.
- A settings file that can't be read. Then nothing in it counts, and most agents say little about it.
- A setting whose name is close to a documented one, such as `permision`. It does nothing, and Claude Code doesn't tell you.
- `.agents/rules.gal`, when it can't be read, or when you changed it and didn't run [`gal apply`](apply.md).
- Rules that Claude Code has and Codex doesn't get.
- A skill without a name or a description, which an agent can't choose.
- Skills that Codex knows by name only. Since version 0.176 it doesn't tell its model what they are for. You get the line that changes this in the project. Or give each skill a name that says the task, such as `write-changelog-line`.
- A file that another file pulls in, and a program that a hook starts, when they aren't there.
- Instructions that one of your agents never gets.
- A `CLAUDE.md` in a folder above your project. Claude Code then doesn't read your `AGENTS.md`, and doesn't tell you.
- An `AGENTS.md` in a subfolder, such as `web/AGENTS.md`. Claude Code reads it when it opens a file there, but not if a `CLAUDE.md` lies at the top of the project, even one that holds only `@AGENTS.md`. You get the command that repairs it. If a file at the top names `web/AGENTS.md`, the model can open it, and the answer is *partly*. If `web/CLAUDE.md` is there too, you have said what Claude Code should know there, and there is nothing to fix. Codex reads it only when you start it in that folder.
- A file that is too long for an agent, and a file that hides another one. Codex reads 32 KiB. For a longer file you get the line that raises its limit in the project. Codex heeds it only in a project that you trust.

### Is this still right?

A line stays when the file that it names goes. If git says that a file or a folder was deleted or got another name, you see it at the end:

```
Is this still right?
  AGENTS.md, line 12, names docs/setup.md
    docs/install.md since 2026-03-03 (1a2b3c4)
  AGENTS.md, line 31, names src/limit.js
    deleted on 2026-02-02 (5d6e7f8)
```

This is a question and no fault, so `--check` doesn't count it. The line may be right: it can speak of a file that a program makes, or of another repository. A line that says itself that something was removed isn't shown. Nothing of this goes to a server with [`gal send`](send.md).

## How far it looks

It looks at the names of up to 50,000 files, at most 16 folders deep, and says so when there are more. It leaves out `node_modules`, `.git`, `dist`, `target`, an installed Python and caches.

## The whole agent in one text

What decides an agent's next step is spread over many files: instructions, rules, skills, helpers, settings, permissions, hooks, tool servers, and the session itself. `gal scan --gal` prints all of it for Claude Code in [one form](format.md), with the file that each part comes from:

```toml
# CLAUDE.md
[[guidance]]
say = "Use pnpm."

# .claude/skills/deploy/SKILL.md
[[guidance]]
say = "Skill deploy: how we put a version online"

[[guidance]]
after = { effect = "load", target = "deploy" }
say = "Run the tests first."

# .claude/settings.json
[[control]]
on = { effect = "run" }
decide = { program = "./guard.sh" }

# The last session of Claude Code here
[[query]]
by = "model"
effect = "read"
target = "src/price.js"
allowed = true
```

Guidance is what the model gets, controls are what happens to its answers, and queries are what happened. It is a text to read. Claude Code goes on using its own files, and nothing is changed.

- You see the last 20 steps, and with `--all` every one. A long result is cut.
- It also holds what you wrote for all your projects, in `~/.claude`, and your company's settings, if they are in a file.
- Values of variables stay out, and so does a text that looks like a key. A session can hold other private things. Look at it before you give it to anyone.
- What the model gets next is worked out from all of this. `gal ask --show "…"` prints it for a request.

## Which files it opens

```
gal scan --needs
```

It prints their names as JSON. Whoever has only these files, and the names and sizes of all others, gets the same report. So a service can look at a repository [without fetching its code](team.md#connect-your-repositories). A file can pull in another one, as `@docs/style.md` does in `CLAUDE.md`. Fetch what is named, and ask again until nothing is new.

After [`gal suggest --worth`](suggest.md#which-lines-an-agent-needs), it also reads the end of your agents' newest lists of sessions on this computer, for the model that they run.

## In a pipeline

```
gal scan --check
```

A pipeline has no agents installed. Name them, so that the answer is the same everywhere: `gal scan --check --for claude --for codex`.
