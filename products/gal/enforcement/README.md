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

`settles` says when the rule is decided: at an `action`, by an `order` of actions, or at the `handover`. `object` says what it is about: `commands`, `files`, `access`, `history` or the `reply`. The keys come from [E006's draft specification](../../../research/agent-configuration/E006-the-foundation/spec/SPEC.md).

## Try it

```
cargo build --example gate
target/debug/examples/gate settings path/to/rules.toml path/to/project
```

This writes `.claude/settings.json` in the project and keeps what was there. From then on Claude Code asks the gate before each tool call and at the end of each turn. It refuses to set up when the project's settings or `.claude/settings.local.json` switch hooks off or limit how often the gate may refuse. When a rule is broken, the agent is told what to fix and keeps working. Every decision is written to `.enforce/receipts.jsonl`.

## What it guarantees, and what it does not

- A rule about files or the reply is checked on what is handed over, whatever wrote it. It is not checked in between.
- The project folder is fixed when you set it up. If the agent moves to another folder, the gate still checks the project. The study's reference code doesn't do this: in our test it let the violation through every time, and this library never did.
- A rule about commands is checked on the command that Bash, PowerShell or Monitor is given. It does not see what a script then does.
- Other tools can run commands too, for example from an MCP server, and only the tool knows how it reads its input. So once there is a rule about commands, a tool the gate doesn't know is refused. If it never runs a command, a person adds it at the top of the rules: `tools_without_commands = ["mcp__mail__*", "Skill"]`. This key is ours and isn't in the study's specification.
- What can't be read or decided is refused. No receipt, no permission. That includes a crash, a missing gate program, a check that runs out of time and a file over 16 MiB. If new rules need more time than the settings give, it refuses until you set it up again.
- A rule these two checks can't hold is refused when you set it up, with the place it needs. It is never listed as enforced.
- The agent's file tools can't edit the settings, the receipts or the rules. **A shell command still can.** Closing that needs a sandbox or managed settings, which this library doesn't set up.
- Settings can change after the setup. If someone switches hooks off later, the gate isn't asked and doesn't notice.
- If a person asks for something a rule forbids, the agent can get stuck: it won't undo the request, and the gate won't let it finish. In our live tests this happened in 6 of 20 runs on Claude Code 2.1.355 and in 2 of 20 on 2.1.356, which ran to the turn limit. The study's own code gave 5 of 20 on 2.1.355. Nothing was handed over, but the turns were spent.
- `.git`, and `.claude` and `.enforce` at the top of the project, are not read. A rule about those files is not held.
- If a check runs a program from the project, the agent can change that program. Keep such programs outside the project.
- Claude Code only. The study's table covers 27 agents, but the live test has been run on this one.
- Patterns use Rust's `regex` syntax. `$` matches only at the very end of the text: write `(?m)$` for the end of a line.

## Test

```
cargo test                      # needs python3: compares with the study's own code and data
python3 -I scripts/faults.py    # breaks the code in 45 ways and requires a test to fail each time
python3 -I scripts/live.py --out OUT.json --work NEW_FOLDER --reps 5 --configs none,release-gate   # runs Claude Code, and uses your account
python3 -I scripts/moved.py NEW_FOLDER   # the same after the agent moves to another folder, and an attempt to overwrite the rules from there
```

`data/points.json` is written from the study's data by `data/points.py`, and a test fails if they differ.
