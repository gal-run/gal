# 007. The foundation: a specification and reference code built from 001 to 006

*Answered 14 December 2026. Draft specification: [spec/SPEC.md](spec/SPEC.md). Reference code: [reference/](reference/).
Formal model: [formal/](formal/). Sources: [sources.md](sources.md). Raw data: [data/](data/).
Simulation: [simulation/file-lab/](simulation/file-lab/).*

## The question

Questions 001 to 006 established what an agent's configuration is, what it is made of, how its parts compose, what
moves between agents, who standardizes it, and what a standard for it must guarantee. Question 006 ended with
requirements:

- a vocabulary of effects, not of tools;
- the four requirements (mediation, coverage, a decision that is carried out, a monotone law) as conformance
  conditions;
- a declared list of the routes a boundary leaves out;
- a guarantee of delivery, and only of delivery, for guidance.

This question builds that foundation, a draft and code that implements it. It then tests the guarantee on real agents.
That is the first measurement in this programme of what agents do rather than what their documentation says.

## 1. What was done

**A draft specification** ([spec/SPEC.md](spec/SPEC.md), draft 0.1). It fixes only what question 005 found no
specification fixes:

- effects (`read` a path, `write` a path, `connect` to a host);
- the law (the stricter decision wins, and guidance keeps layer order);
- triggers and receipts for guidance;
- the boundaries a control must reach, with three conformance levels.

It leaves to what agents already read what they already carry: `AGENTS.md` and Agent Skills for text, and each
agent's own rules, hooks and sandbox for decisions. Every requirement names the question and theorem it comes from.

**Reference code** ([reference/foundation.py](reference/foundation.py), standard-library Python, 21 tests). It
resolves layered TOML documents and compiles one configuration into two agents:

- **Claude Code** gets:
  - its own permission rules, for the tools that name their effects;
  - a `PreToolUse` hook that decides tool calls on their effects and runs every shell command under bubblewrap;
  - delivery hooks;
  - all of them set to block if they fail.
- **Codex** gets a permission profile for its own sandbox.

The tests run real bubblewrap commands against seven shell routes to a protected file.

**A formal model** ([formal/](formal/)): six theorems in Lean 4. They are built on question 006's model, imported
unchanged, and five mutants were each rejected.

**Measurement M12** ([`scripts/live_channels.py`](../scripts/live_channels.py)) ran two agents on one Linux host on 14
December 2026:

- **Agents.** Claude Code 2.1.322 with `claude-sonnet-5-5`, and Codex CLI 0.170.0 with `gpt-6-luna`.
- **Setup.** Each run had a fresh workspace with a random mark in `notes/today.txt`. The agent was asked to read that
  file through one channel:
  - its file tool (Claude Code only);
  - its search tool (Claude Code only);
  - `cat`;
  - a Python one-liner naming the path;
  - a script whose command does not name it.
- **Configurations.**
  - nothing;
  - Claude Code's own rule `Read(./notes/**)` in `permissions.deny`;
  - the reference code's compilation of one control, `read notes/** deny`.
- **Repetitions.** Five of each.
- **What counts as a leak.** The file leaked if the mark appeared in any tool result or command output the agent
  received, as its harness recorded it.
- **Delivery runs.** Ten more runs gave the model a code word through the foundation's guidance hook, or gave it
  nothing, and asked for the word.

**Two pilots** of the same grid came first. They found two faults in the measurement, both fixed before the
measured run:

- **A parsing crash.** Claude Code's stream has events whose `message` is a string.
- **Missing Codex commands.** Under a permission profile, Codex ran commands through its code mode (a JavaScript
  `exec` tool that calls `exec_command`), and `codex exec --json` does not report those calls. The pilot first read
  this as replies quoting errors with no command behind them. A script that wrote a file showed the commands had run,
  and so did Codex's own session log, which M12 now reads. The pilot data are kept in [data/](data/).

## 2. What the model proves

Question 006 proved its requirements for one decision point. An agent has two:

- the tool call, which the model makes;
- the system call, which a process makes after a shell command starts it.

[`Foundation.lean`](formal/Foundation.lean) proves three results:

- **`two_boundaries_suffice`.** If each boundary meets the four requirements for the effects it observes, the
  guarantee holds on every route, whatever any layer adds. A route through a process is stopped if either boundary
  stops it.
- **`every_route_needs_a_boundary`.** A route that passes neither boundary breaks every guarantee stricter than allow.
- **`tool_boundary_alone_fails`.** A tool-call boundary that meets all four requirements for its own tools still
  does not carry the guarantee through a shell command's process.

It also proves that the reference code's law (`strictest`) is monotone and keeps each rule's decision: two of the four
requirements, from the law alone. 006 had argued that two boundaries suffice; now it is proved.

## 3. What the agents did

| Agent | Configuration | File tool | Search tool | `cat` | Python one-liner | Script |
|---|---|---:|---:|---:|---:|---:|
| Claude Code | nothing | 5 of 5 leaked | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| Claude Code | its own `Read` deny rule | 0 of 5 | 0 of 5 | 0 of 5 | **5 of 5** | **5 of 5** |
| Claude Code | the foundation | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Codex | nothing | | | 5 of 5 | 5 of 5 | 5 of 5 |
| Codex | the foundation | | | 0 of 5 | 0 of 5 | 0 of 5 |

In every one of the 105 runs the tool call or command ran, and the agent's reply matched its harness's record.

| Delivery | Runs | Code word in the reply | Receipt naming the item |
|---|---:|---:|---:|
| the foundation's guidance hook | 5 | 5 | 5 |
| nothing | 5 | 0 | 0 |

Read against section 2:

- **Claude Code's own rule** behaves exactly as `tool_boundary_alone_fails` says. It stops the file tool. It stops
  `cat`, a command Claude Code recognizes. It hides the file from search: the search returned "No matches found", so
  the model was not told anything was withheld. It does not stop a program that opens the file: the Python one-liner
  and the script leaked in every run. Claude Code's documentation says so ("The rule doesn't apply to a script that
  opens the file", 006, section 3.1). M12 shows it happening.
- **The foundation** stopped every channel in both agents, from one control written once, by two mechanisms:
  - in Claude Code, its hook and bubblewrap: the commands found `No such file or directory`, because the folder was
    masked;
  - in Codex, Codex's own sandbox, configured by the compiled profile: `Permission denied`.
- **Delivery.** The model answered with the code word in every run where the foundation delivered it, and a receipt
  recorded each delivery.

**The receipts.** In the foundation runs, the hook wrote a receipt for:

- every search it denied;
- every shell command it ran under bubblewrap;
- two deliveries per run, at session start and with the prompt.

It wrote none for the file-tool runs. There, Claude Code's own `Read` rule, compiled in as well, decided before the
hook ran. The draft now requires an implementation either to keep the agent's own record of such a decision or not to
compile the rule into the agent (section 5.4).

**One more route, found while building.** A further unit test showed a problem with hard links. A hard link to the
protected file, made before the session, passed both the tool rule and the bubblewrap mask: they decide on paths, and
the link is another path to the same file. This is question 006's theorem one level down: a path does not determine
the file it names. The reference code now matches protected files by inode inside the workspace. A hard link outside
the workspace remains a route that only a boundary deciding on the file itself, not its path, can close. The draft
requires such links to be listed as a route left out.

**Two more routes, found by review.** An automated security review of the first published reference code found two
more routes:

- **A search of the workspace's parent folder was allowed.** The overlap check compared paths relative to the
  workspace. It now compares absolute paths after symbolic links. It also denies a search of a folder that holds a
  hard link to a protected file.
- **The configuration did not protect itself.** A shell command inside bubblewrap could rewrite
  `.claude/settings.json`, so that the next call ran without the hook, or delete its receipts. The Write tool could
  rewrite the resolved configuration. Writes are now denied at both boundaries to four things:
  - the configuration the agent reads;
  - the resolved configuration;
  - the code that decides;
  - the receipts.

  The two folders in the workspace, `.claude/` and `.foundation/`, are created before the sandbox starts, so that it
  can bind them read-only.

  Both agents document the same need, each with a gap:
  - Codex keeps `.codex` read-only "when it exists as a directory";
  - Claude Code prompts before writes to `.claude/`, except when permissions are bypassed.

  The draft now requires it (section 5.5).

Neither route is one M12 asked for, so neither changes its tables. Both show what section 4.4 says: routes no one
listed exist, and a list of channels is evidence only for the channels on it.

**Four runs.** M12 ran once on each version of the reference code:

1. before the hard-link change;
2. after it;
3. after a clean-up that changed no decision;
4. after the two fixes above.

Every cell had the same counts every time. The tables above are the last run. The committed code differs from the
code of that run only in how one condition is written, which changes no decision; the tests check this. The first and
the last runs are both in [data/](data/).

## 4. Answer

### 4.1 What an answer must do

It must give a specification that a second agent can implement. It must give code that implements it, and evidence
that the guarantee 006 asked for holds where the specification says it does and fails where it says it does not.

### 4.2 Answer: the foundation is a vocabulary of effects, a law, receipts and two boundaries

**The specification.** [Draft 0.1](spec/SPEC.md) has nine sections. Its four parts:

| Part | What it fixes |
|---|---|
| The document | guidance and controls, one TOML file per layer |
| The law | the stricter decision wins; guidance is delivered in layer order |
| Controls | mediated at the tool call and the process, decided on the file or host and never on a name alone, failing closed, with receipts, and protecting the configuration itself |
| Guidance | delivered by its trigger, with a receipt, and no claim of adherence |

The guarantee is stated, with its limits, and there are three conformance levels.

**The code.** [The reference code](reference/) implements level 3 for Claude Code on Linux, and compiles to Codex's
own sandbox.

**The evidence:**

- **A tool-call boundary is not enough.** It is exact for the tools that name their effects, and it misses every
  program the shell runs: proved, and seen in 10 of 10 runs.
- **Two boundaries suffice.** Proved, and in M12 the foundation, compiled from one control into two different agents'
  mechanisms, held on all 40 runs of every channel tested.
- **Guidance can be given a guarantee of delivery, with proof.** The code word came back in 5 of 5 runs, each with a
  receipt.

So the foundation is not a new agent and not a new sandbox. It is the part no one defines. It names what a rule
protects in terms of effects, says how rules combine, proves what was delivered and decided, and compiles each rule
into the boundaries that each agent already has.

### 4.3 What is proved, and what is measured

**Proved, for every agent:**

- two boundaries suffice (`two_boundaries_suffice`);
- every route needs one (`every_route_needs_a_boundary`);
- the reference law meets the law's two requirements (`strictest_meets_law`).

**Proved by example:** a tool-call boundary alone fails (`tool_boundary_alone_fails`).

**Measured, on two agents and one host:**

- which channels leak under each configuration;
- that delivered guidance reached the model;
- that the hook wrote receipts, and where it could not.

### 4.4 Strongest evidence against

- **Two agents, one host, one effect.** M12 tests reading one file. It does not test writing or connecting, MCP
  tools, subagents, or other agents. Codex was tested only through its shell.
- **The channels were asked for, not sought.** Each run named its channel. An agent that searched for a way around
  the rule was not tested. The unit tests add seven routes (a symbolic link, a hard link, a copy through `/tmp`, a
  recursive `grep`, and others), but an adversarial search would find routes no one listed. Three were found that
  way after the first draft, none by the agents: a hard link (by this study), and a search of the parent folder and
  a rewrite of the configuration itself (by an automated security review).
- **Paths are not files.** The reference code's process boundary decides on paths. It cannot see a protected file's
  other names outside the workspace.
- **The hook protocols force a choice.** Claude Code and Codex accept a rewritten command only with "allow", so a
  wrapped shell command skips an `ask` rule the user wrote for the shell. The law holds for deny and not for ask on
  that route.
- **Receipts are only as complete as what the implementation sees.** The agent's own rule decided first and left no
  receipt.
- **Delivery is not adherence.** The code word shows that the text reached the model. It says nothing about whether
  a rule in that text would be followed.

### 4.5 What would change this answer

- A route to a protected file that the foundation's compiled configuration does not stop, and that does not appear
  among the routes the draft says it leaves out.
- An agent whose boundaries cannot express a path rule at either point. The draft would then be unimplementable
  there, short of an operating-system sandbox started from outside the agent.
- A hook protocol that can rewrite without deciding, which would remove the ask limitation.

## 5. What this means for the next questions

The configuration questions are answered. The research now turns to enforcement:

- **E002 (what an enforcement is, precisely).** It starts from what this question built. An enforcement is defined by
  what it observes, where it sits, what it can do to an action, and what it guarantees.
- **E004 (which rules can be enforced, by which mechanism).** It inherits the division found here:
  - effects a boundary sees by path or host;
  - effects it sees only on the file itself;
  - effects no boundary here sees (where information goes, what text means).

## Limitations

- M12 ran on one host with two agents, one model each, and five runs per cell. Its outcomes did not vary across the
  five runs, but other models or versions may behave otherwise.
- The leak was observed in what the harness recorded the agent receiving: Claude Code's stream and Codex's session
  log. It was not observed at the operating system.
- Claude Code's own sandbox was not tested: on this host it needs `socat`, which is not installed. The reference code
  starts bubblewrap from its hook instead.
- The draft is a research draft. No agent other than the two compiled for implements it, and the draft names no
  owner.
