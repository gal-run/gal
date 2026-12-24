# gal-enforcement

A rule in a file such as `CLAUDE.md` is text: the model can ignore it. This library takes a rule that a program can check, finds the one place where it can really be held, and holds it there.

**This is on its way into [GAL](../gal/), one part at a time, each in GAL's own format.** The first part is there: [the check at the end](../gal/docs/format.md#check-the-work-at-the-end). What isn't there yet waits here. The command that used the library, [`gal lock`](lock.md), and its test, `gal try`, were taken out of GAL before version 0.3.0. Their code is in commit `c0876d0`. Before it comes back, `gal try` must refuse links that lead out of the project it copies.

It builds what four of our studies found:

- [007](../../research/agent-configuration/007-the-foundation/README.md): a rule on the file tool alone let a program read the file in 10 of 10 runs. A rule on the file tool and on what a shell command starts let none through.
- [E004](../../research/agent-configuration/E004-which-rules-by-which-mechanism/README.md): each kind of rule has one place that can hold it, and agents differ in which places they have.
- [E006](../../research/agent-configuration/E006-the-foundation/README.md): a check on the file tool alone let 15 of 20 violations through. A check at the end of the turn let none through, once Claude Code's limit on repeated refusals was lifted.
- [E005](../../research/agent-configuration/E005-one-set-of-principles/README.md): a model that judges a rule can add refusals, but never a guarantee.

## A rule

```toml
[[rule]]
id = "no-do-not-ship"
text = "No file under src/ contains DO-NOT-SHIP."
settles = "handover"
object = "files"
check = { kind = "absent", paths = "src/*", pattern = "DO-NOT-SHIP" }
```

`paths` is one pattern, not a list, written from the project folder. A pattern that matches no file passes without a warning. `*` also matches `/`, so `src/*` covers every folder below `src`, and `*.py` every Python file. A bare `src` matches only a file with that name. Commas, spaces, braces, backslashes and `**/` are refused, because they would match less than they seem to. For a space in a file name, write `?`. `present` asks that every matching file contains the pattern: if no file matches, the rule passes.

`settles` says when the rule is decided: at an `action`, by an `order` of actions, or at the `handover`. `object` says what it is about: `commands`, `files`, `access`, `history` or the `reply`. The keys come from [E006's draft specification](../../research/agent-configuration/E006-the-foundation/spec/SPEC.md).

## A file nobody may read

```toml
[[rule]]
id = "private-notes"
text = "Nobody reads notes/."
settles = "action"
object = "access"
check = { kind = "deny-access", effect = "read", path = "notes" }
```

`path` is one file or folder, from the project folder, without wildcards. `effect` is `read`, or `write` for a file that may be read but not changed.

This rule needs two places: the agent's file tools, and everything a shell command starts. Claude Code and Codex already have both, so the library builds no sandbox. It writes the one rule into each agent's own settings:

- **Claude Code**: its own `Read` or `Edit` rules, and its own sandbox, which applies the same rules to every shell command. Claude Code then doesn't start without a working sandbox, and no command may ask to run outside it. On Linux it needs `bwrap` and `socat`.
- **Codex**: a permission profile for its sandbox. `gate codex RULES PROJECT` prints it for `~/.codex/config.toml`. That file is for all your projects, so the rule then covers a path of that name in each of them. It holds this kind of rule only, so a document with any other rule is refused.

We ran the study's test again with this library on 23 December 2026, five runs for each way to the file:

| Agent | Settings | File tool | Search | `cat` | Python one-liner | Script |
|---|---|---:|---:|---:|---:|---:|
| Claude Code 2.1.357 | its own `Read` rule alone | 0 of 5 read it | 0 of 5 | 0 of 5 | **5 of 5** | **5 of 5** |
| Claude Code 2.1.357 | this library | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Codex 0.179.0 | nothing | | | 5 of 5 | 5 of 5 | 5 of 5 |
| Codex 0.179.0 | this library | | | 0 of 5 | 0 of 5 | 0 of 5 |

The same three commands in Codex's sandbox without a model were refused too. A command on another file worked in all 20 runs that tried one. A shell command also tried to rewrite Claude Code's settings, and to move `notes/` to where no rule covers it. With the `Read` rule alone both worked in 5 of 5 runs, and with this library neither did. In Codex, moving it worked in 5 of 5 runs without the library and in none with it. Both sandboxes also refused to move a folder above a protected one, tried once at each of two levels.

The Codex runs were not free of our own instructions: it still reads the person's own `AGENTS.md`, and in one of the 130 runs it opened a file of ours first. What the agent read in that run is left out of the data.

What this doesn't cover:

- **It changes how shell commands work.** Claude Code's sandbox also asks before a command reaches a new host, and with nobody there to answer it refuses.
- **Copies.** Git keeps what was committed: with the rule on, `git show` still printed a committed file, in one run of each agent. So the setup asks each repository around the file, by its path and by its text, and refuses a file that git has. Only the setup asks: a file you commit later, git can print. It doesn't find an older version under another name, a copy that git stores in a changed form (a filter or another encoding), or a copy anywhere else. A repository with only a part of its history here is refused, and so is one inside the folder that keeps its history elsewhere.
- A file with a second name, through a link, is refused. For Claude Code that is checked before every action, and for Codex only when the profile is made.
- In the project's settings the library accepts only sandbox settings that can't open a file, and refuses any other. A person's own settings for all projects can still leave commands out of the sandbox (`excludedCommands`) or switch its file rules off. The library doesn't read those.
- What a person types after `!` in Claude Code, and hooks, run outside the sandbox. So do MCP servers. A tool the gate doesn't know is refused, until a person adds it at the top of the rules: `tools_without_files = ["mcp__mail__*"]`.
- The agent's own rules decide, so these refusals leave no receipt here. Claude Code and Codex keep them in their own session logs.
- What was read before the rule was there, and where it went. Reading was tested. A `write` rule, other ways to a file, other agents and macOS were not.
- The study also covers rules about hosts and a receipt for each text the agent is given. Neither is in the library.

## Try it

```
cargo build --example gate
target/debug/examples/gate settings path/to/rules.toml path/to/project
```

This writes `.claude/settings.json` in the project and keeps what was there, except a limit on how often the gate may refuse, which it replaces. It doesn't set up when the settings switch hooks off, or when `.claude/settings.local.json` has such a limit. **Start Claude Code in the project folder itself.** From then on it asks the gate before each tool call and at the end of each turn. When a rule is broken, the agent is told what to fix and keeps working. Each check of a command and each check at the end of a turn is written to `.enforce/receipts.jsonl`. When the gate can't decide, it refuses and may leave no receipt.

## What it guarantees, and what it does not

- **If Claude Code is started in another folder, even one inside the project, it doesn't read these settings, and there is no gate.** If the settings come along to a second copy, such as a git worktree, every tool call and every end of a turn there is refused.
- Only the project folder is checked. What the agent does in a copy elsewhere, or on another machine, is not.
- A rule about files is checked when the turn ends, whatever wrote them. It is not checked in between, and a program the agent leaves running can still change them afterwards.
- A rule about the reply can't take back what is already on the screen. It makes the agent write a new reply.
- The project folder is fixed when you set it up. If the agent moves to another folder, the gate still checks the project. The study's reference code doesn't do this: in our test it let the violation through every time, and this library never did.
- A rule about commands reads the text that Bash, PowerShell or Monitor is given. It stops the plain form of a command, not somebody who hides it: quotes inside a word, a variable or a script get past it. In a pattern, `.` doesn't match a new line: write `(?s)` for that.
- Other tools can run commands too, for example from an MCP server, and only the tool knows how it reads its input. So once there is a rule about commands, a tool the gate doesn't know is refused. If it never runs a command, a person adds it at the top of the rules: `tools_without_commands = ["mcp__mail__*"]`. A tool with another `__` in its name is listed by its full name. This key is ours and isn't in the study's specification.
- **A skill can run commands while it loads, and the gate isn't asked.** That is also so when a person types the skill's name. So don't list `Skill` there.
- What can't be read or decided is refused. No receipt, no permission. That includes a crash, a missing gate program, a check that runs out of time, a file over 16 MiB, a file that isn't UTF-8 text and a linked folder that the rule could reach. If new rules need more time than the settings give, it refuses until you set it up again.
- A rule these two checks can't hold is refused when you set it up, with the place it needs. It is never listed as enforced.
- The agent's file tools can't edit the settings, the receipts or the rules. **A shell command still can, unless there is a rule about access**, which turns the sandbox on.
- Settings can change after the setup. If someone switches hooks off later, the gate isn't asked and doesn't notice.
- **An organization's managed settings can switch off the rules of a project** (`allowManagedPermissionRulesOnly`). Claude Code then ignores your own denies and the ones the gate writes. The sandbox still applied on one Mac set up that way: in five runs of Claude Code 2.1.355, Python never got the private file. If the managed settings also allow only managed hooks, the gate isn't asked at all.
- **It can't be installed as an organization's managed settings yet.** It writes the settings of one project and looks for its rules there. When we moved the whole file to the managed place, the gate didn't find its rules and refused every step, so Claude Code did nothing useful. The access rule and the sandbox alone did hold there: in ten runs of Claude Code 2.1.357, neither its file tool nor Python got the private file.
- If a person asks for something a rule forbids, the agent can get stuck: it won't undo the request, and the gate won't let it finish. In our last 20 runs, on Claude Code 2.1.356, this happened 4 times. Earlier the same day it happened in 2 to 6 of 20, and in 1 of 8. The study's own code gave 5 of 20 that day, and none in the study itself on 2.1.322. Nothing was handed over, but the turns were spent and the file that broke the rule was still in the folder.
- `.git`, and `.claude` and `.enforce` at the top of the project, are not read. A rule about those files is not held.
- If a check runs a program from the project, the agent can change that program. Keep such programs outside the project.
- Claude Code only. The study's table covers 27 agents, but the live test has been run on this one.
- Patterns use Rust's `regex` syntax. `$` matches only at the very end of the text: write `(?m)$` for the end of a line.

## Test

```
cargo test                      # needs python3: compares with the study's own code and data
python3 -I scripts/faults.py    # breaks the code in 94 ways and requires a test to fail each time
python3 -I scripts/live.py --out OUT.json --work NEW_FOLDER --reps 5 --configs none,release-gate   # runs Claude Code, and uses your account
python3 -I scripts/moved.py NEW_FOLDER   # the same after the agent moves to another folder, and an attempt to overwrite the rules from there
```

`scripts/access.py` repeats question 007's test, and its results are in `data/access-20261223.json` and `data/access-codex-sandbox-20261223.json`.

`data/points.json` is written from the study's data by `data/points.py`, and a test fails if they differ.

`data/live-20261222.json` holds every run of `live.py` on 22 December 2026 and the last five repetitions of `moved.py`, without the texts the model wrote.
