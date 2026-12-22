# gal-enforcement

A rule in a file such as `CLAUDE.md` is text: the model can ignore it. This library takes a rule that a program can check, finds the one place where it can really be held, and holds it there. It is a library for the `gal` command, not a command of its own yet.

It builds what three of our studies found:

- [E004](../../../research/agent-configuration/E004-which-rules-by-which-mechanism/README.md): each kind of rule has one place that can hold it, and agents differ in which places they have.
- [E006](../../../research/agent-configuration/E006-the-foundation/README.md): a check on the file tool alone let 15 of 20 violations through. A check at the end of the turn let none through, once Claude Code's limit on repeated refusals was lifted.
- [E005](../../../research/agent-configuration/E005-one-set-of-principles/README.md): a model that judges a rule can add refusals, but never a guarantee.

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

`settles` says when the rule is decided: at an `action`, by an `order` of actions, or at the `handover`. `object` says what it is about: `commands`, `files`, `access`, `history` or the `reply`. The keys come from [E006's draft specification](../../../research/agent-configuration/E006-the-foundation/spec/SPEC.md).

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
- The agent's file tools can't edit the settings, the receipts or the rules. **A shell command still can.** Closing that needs a sandbox or managed settings, which this library doesn't set up.
- Settings can change after the setup. If someone switches hooks off later, the gate isn't asked and doesn't notice.
- If a person asks for something a rule forbids, the agent can get stuck: it won't undo the request, and the gate won't let it finish. In our last 20 runs, on Claude Code 2.1.356, this happened 4 times. Earlier the same day it happened in 2 to 6 of 20, and in 1 of 8. The study's own code gave 5 of 20 that day, and none in the study itself on 2.1.322. Nothing was handed over, but the turns were spent and the file that broke the rule was still in the folder.
- `.git`, and `.claude` and `.enforce` at the top of the project, are not read. A rule about those files is not held.
- If a check runs a program from the project, the agent can change that program. Keep such programs outside the project.
- Claude Code only. The study's table covers 27 agents, but the live test has been run on this one.
- Patterns use Rust's `regex` syntax. `$` matches only at the very end of the text: write `(?m)$` for the end of a line.

## Test

```
cargo test                      # needs python3: compares with the study's own code and data
python3 -I scripts/faults.py    # breaks the code in 58 ways and requires a test to fail each time
python3 -I scripts/live.py --out OUT.json --work NEW_FOLDER --reps 5 --configs none,release-gate   # runs Claude Code, and uses your account
python3 -I scripts/moved.py NEW_FOLDER   # the same after the agent moves to another folder, and an attempt to overwrite the rules from there
```

`data/points.json` is written from the study's data by `data/points.py`, and a test fails if they differ.

`data/live-20261222.json` holds every run of `live.py` on 22 December 2026 and the last five repetitions of `moved.py`, without the texts the model wrote.
