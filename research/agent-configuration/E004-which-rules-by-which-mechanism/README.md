# E004. Which rules can be enforced, and by which mechanism?

*Answered 14 December 2026. Measurement M14 and a formal model: [data/](data/), [formal/](formal/). Sources:
[sources.md](sources.md).*

## The question

[E002](../E002-what-is-an-enforcement/) defined an enforcement. It is a mechanism at a point between the model's
proposed actions and their effects. It sees something, controls some actions, and can allow, suppress, edit, insert or
halt.

[E003](../E003-what-are-the-use-cases/) sorted every rule people write for agents into 45 cases, by three things:
- what a breach looks like;
- what a mechanism would have to see;
- whether a program can decide it.

E004 joins the two. For each kind of rule, it asks which point can enforce it, and which of the 27 agents studied
since [question 001](../001-what-is-it-called/) has that point.

A mechanism sees only what the agent has done so far. E002 proved two limits that follow:
- it cannot make anything happen;
- it cannot stop an action it does not control.

So no single point serves every rule. The question is which point serves which.

## 1. Method

### 1.1 The points

A rule written for an agent can be decided at five points. Four are in or around the agent's own loop:

1. **Before a tool call.** A hook receives the call and can refuse it, or permission rules allow, ask or deny it.
2. **After a tool call.** A hook receives the call or its result. It can run something itself, such as a formatter.
3. **At the end of a turn.** A hook receives the agent's state as it finishes. If it can keep the agent working, it is
   a **gate** on the turn.
4. **At the process.** An operating-system boundary (a sandbox) limits the files and hosts a shell command and its
   children reach.

The fifth is outside every agent:

5. **At the repository's host.** Protected branches, required checks and server-side hooks decide what enters the
   shared history, at the push and the merge.

### 1.2 Measurement M14

M14 codes the first three points for the 27 agents. It reads no new text: it uses each agent's documentation as
question 004's M8 read it on 14 December 2026. There are five codes per agent ([codebook](../scripts/codebook-points.md)):

| Code | Values |
|---|---|
| a hook before a call | can refuse it; only observes; not documented |
| that hook can change the call's input | yes; not documented |
| permission rules | on the call's arguments (a command prefix, a path, a host); by tool or mode only; not documented |
| a hook at the end of a turn | can keep the agent working; only observes; not documented |
| a hook after a call | yes; not documented |

The fourth point comes from [question 006's](../006-what-must-a-standard-guarantee/) M11, which coded the same
documentation for a sandbox on a shell's files and network. The fifth belongs to the repository's host, not to the
agent.

### 1.3 The coders

- **Coder A**, the AI assistant conducting the study, coded each of the 135 rows from a search of the agent's whole
  documentation. Every code but "not documented" carries a verbatim quote of at most 25 words. A script checks every
  quote against the text.
- **Coder B**, Claude Sonnet 5.5, coded blind through [`scripts/code_points.py`](../scripts/code_points.py). Each call
  covered one agent and gave up to six windows of text per code, the same design as M11.

| Point | Agreement | Kappa |
|---|---|---|
| a hook before a call | 27/27 | 1.00 |
| it can change the input | 23/27 | 0.70 |
| permission rules | 15/27 | 0.27 |
| a hook at the end of a turn | 18/27 | 0.45 |
| a hook after a call | 25/27 | 0.71 |
| all 135 rows | 108/135 | 0.77 |

The low agreement on permission rules and on the end of a turn comes mostly from the windows:
- In 13 of the 27 disagreements, coder B found nothing in its six windows, and coder A had a quote from elsewhere in
  the text.
- In 10, the coders read the same feature differently: "rules on arguments" against "by tool", or "keeps working"
  against "observes".
- In 4, one coder found an ability to change the input that the other did not.

**Settlement.** The study's author settled each disagreement by searching the whole text again:
- In 3, coder B was right: OpenCode's after-call hook, Cline's SDK hook that replaces the input, and Muse Code's saved
  prefix rules.
- In 24, coder A's quote held.

The settled file records each decision and its reason.

### 1.4 Caps on the end of a turn

Four agents' documentation caps how often an end-of-turn hook can send the agent back to work:
- Mistral Vibe: three retries;
- Pi: one continuation;
- ZCode: three times in a row;
- Kimi Code CLI: once.

After the cap, the turn ends whatever the hook decides. The end of the turn is then an event the mechanism does not
control, and E002 proved that a rule anchored to such an event cannot be enforced
(`anchored_to_an_uncontrolled_event`). M14 counts these four as **capped**, not as gates. The caps were found by coder
A's search of the 17 agents with a hook that keeps the agent working. They were not coded by coder B, and are listed
with their quotes in [`data/points-caps-20261214.tsv`](data/points-caps-20261214.tsv).

**Correction (question E006).** The search missed three caps, each set by default and each documented with a way to
lift it:
- Claude Code: 8 refusals in a row with no tool call in between, lifted by setting `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` to 0;
- Amp: 5 in a row, lifted by the plugin on each result;
- Grok Build: 5 per hook script, lifted by setting `loop_limit` to null.

E006 found them after its measurement M16 saw Claude Code end a turn at its cap. With each cap lifted by its setting,
the counts below hold. With the agents' defaults, 10 agents, not 13, have an uncapped gate at the end of the turn. See
[E006, section 2.4](../E006-the-foundation/README.md#24-a-correction-to-e004-and-e005).

### 1.5 The formal model

[`formal/Points.lean`](formal/Points.lean) builds on E002's model and proves what a gate at a release can enforce
(section 3.2). [`formal/check.py`](formal/check.py) shows that the theorems rest on standard axioms only. It runs four
mutants, each of which breaks the theorem that depends on its premise.

## 2. The points in each agent

| Point | Agents |
|---|---|
| a hook before a call that can refuse it | 23 |
| permission rules on a call's arguments | 17 |
| either of the two | 25 |
| a hook before a call that can change its input | 16 |
| a hook after a call | 24 |
| a hook at the end of a turn that can keep the agent working | 17, of which 4 capped: **13 gates** |
| an operating-system boundary on a shell's files or network | 21 |

The call is the point almost every agent offers: 25 of 27 can refuse a call, by a hook or by rules. The end of the
turn is the point that most often lacks a gate: 13 of 27 have one. Seven agents' end-of-turn hooks only observe. Four
have a cap. Three have no end-of-turn hook at all.

## 3. Which point for which rule

### 3.1 Rules about actions need every action

A rule that something must not happen is broken by one action. E002 proved that it is enforced only by a mechanism
that controls every action that can break it (`uncontrolled_action_breaks`). The point must therefore mediate every
channel to the effect, which Saltzer and Schroeder (1975) called complete mediation:

- **The agent's commands**: which package manager to run, or "NEVER CANCEL - Set timeout to 30+ minutes". The tool call sees every command the agent
  issues. A hook that can refuse, or a rule on the arguments, decides such a rule there. It does not see a program that
  a script then starts.
- **What the agent reads or reaches**: "Routine checks and builds should remain offline after bootstrap". Question 006
  found that a rule at the tool call misses the same file or host reached through the shell. Question 007 measured it
  in two agents: a rule at the tool call leaked through Python one-liners and scripts, and the same control compiled to
  the process boundary stopped every channel tested. The point is the process.
- **Rules of order**: running the tests before committing, or reading given files before working. These are rules about
  the event they name. E002 anchored them to it (`anchored_to_a_controlled_event`). A hook that sees the run can refuse
  the event until the precondition has happened. A hook after the event can insert what must follow it: a formatter
  run after every edit is the rule's own action, carried out by the mechanism.

### 3.2 Rules about what is handed over need only the release

Most exact rules in E003 are not about one action. They are about what the agent hands over:
- the files it leaves ("Use single quotes for strings");
- the commits it pushes ("Use Conventional Commits format");
- the reply it ends with.

Such a rule is broken when the state is handed over without the property, however that state came about.

[`Points.lean`](formal/Points.lean) proves the difference:

- **`release_gate_enforces`.** A mechanism that controls only the release enforces any decidable rule about the state
  at the release, whatever every other action does. The release is the end of the turn, the push or the merge. The
  mechanism sees the run, and refuses the release while the state fails the rule.
- **Channel-independent.** The proof assumes nothing about how actions change the state. A file written by the file
  tool, by `sed` in the shell or by a script is all the same to it.
- **`release_gate_passes_others`.** The gate leaves every other action untouched.
- **`between_releases_needs_every_action`.** The same property required of every state the run passes through, rather
  than of what is handed over, is a rule about actions again. One uncontrolled action that breaks it defeats every
  mechanism.

So the files and the reply are enforced by a gate at the end of the turn, and the history at the repository's host.
The guarantee they give is about what is handed over, not about every moment in between.

### 3.3 The map

| Exact rules in E003 | Rules | Point that enforces them |
|---|---|---|
| a property of the files handed over | 47 | the end of the turn (or, for what reaches the history, the merge) |
| a property of the history (commits, branches, required checks) | 18 | the repository's host |
| a command must not run, or must be the one used | 13 | before the call |
| an order around history events ("Run `black .` before making a PR") | 6 | the repository's host |
| an order around commands ("After editing code, run `cargo clippy --all-targets -- -D warnings`.") | 5 | a hook before the call that sees the run, or a hook after it |
| an order around reading ("Read these files before working") | 4 | a hook before the call that sees the run |
| files the agent must not touch (4), or must update around an event (4) | 8 | the end of the turn |
| a property of the reply | 2 | the end of the turn |
| a forbidden history event | 1 | the repository's host |

Rules that need judgement (48% of rules in E003) are served by the same points, with a judging part that E002 allows
inside a guarantee only on the side that tightens (`advisor_may_only_tighten`). It refuses some handovers that keep
the rule. E002 proved that rules about nothing visible, or about something that must happen with no event to anchor
to, have no point.

## 4. Which agents can enforce which rules

Each agent's points (M14 and M11), and how many of E003's 104 exact rules have a point for them. The 25 history rules
are counted for every agent, at the repository's host.

| Agent | Before a call | After a call | End of turn | Process | Exact rules with a point |
|---|---|---|---|---|---|
| Claude Code | hook refuses, rules on arguments; can edit | hook | gate | files, network | 104 of 104 |
| OpenAI Codex | hook refuses, rules on arguments; can edit | hook | gate | files, network (on by default) | 104 of 104 |
| GitHub Copilot | hook refuses, rules by tool | hook | observes | files, network | 47 of 104 |
| VS Code | hook refuses, rules on arguments; can edit | hook | observes | files, network | 47 of 104 |
| Gemini CLI | hook refuses, rules on arguments; can edit | hook | gate | files, network | 104 of 104 |
| Kiro | hook refuses, rules on arguments; can edit | hook | gate | files, network | 104 of 104 |
| Devin Desktop | hook refuses, rules on arguments; can edit | hook | gate | files, network | 104 of 104 |
| Cline | hook refuses, rules by tool; can edit | hook | observes | – | 47 of 104 |
| Amp | hook refuses, rules by tool; can edit | hook | gate | files | 104 of 104 |
| Zed | rules on arguments | – | – | files, network | 38 of 104 |
| goose | rules by tool | – | – | – | 25 of 104 |
| OpenCode | hook refuses, rules on arguments | hook | observes | – | 47 of 104 |
| Factory | hook refuses, rules on arguments; can edit | hook | gate | files, network | 104 of 104 |
| Antigravity CLI | hook refuses, rules on arguments; can edit | hook | gate | files, network (on by default) | 104 of 104 |
| Grok Build | hook refuses, rules on arguments | hook | gate | files, network | 104 of 104 |
| Muse Code | hook observes, rules on arguments | hook | observes | files, network (on by default) | 43 of 104 |
| DeepSeek Harness | hook refuses, rules by tool | hook | gate | files | 104 of 104 |
| Mistral Vibe | hook refuses, rules on arguments; can edit | hook | capped | files | 47 of 104 |
| Pi | hook refuses; can edit | hook | capped | files, network | 47 of 104 |
| ZCode | hook refuses, rules by tool; can edit | hook | capped | – | 47 of 104 |
| Kimi Code CLI | hook refuses, rules by tool | hook | capped | – | 47 of 104 |
| Qwen Code | hook refuses, rules on arguments | hook | gate | files, network | 104 of 104 |
| mini-swe-agent | – | – | – | files | 25 of 104 |
| Hermes Agent | hook refuses, rules on arguments; can edit | hook | observes | files, network | 47 of 104 |
| Kilo Code | hook refuses, rules on arguments; can edit | hook | observes | files, network | 47 of 104 |
| Oh My Pi | hook refuses, rules on arguments; can edit | hook | gate | – | 104 of 104 |
| OpenHands | hook refuses, rules by tool | hook | gate | files (on by default) | 104 of 104 |

**13 of the 27 agents have a point for every exact rule.** In 10 more, the only missing point is a gate at the end of
the turn. Those agents can decide the files rules only at the merge, after the person has received the work, and the
reply rules not at all. Muse Code also lacks a hook that can refuse a call, so it has no point for the four reading
rules (43). Of the three agents with no hooks, Zed has a point for the history and command rules (38), and goose and
mini-swe-agent for the history rules only (25).

## 5. Answer

### 5.1 What an answer must do

An answer must:
- say, for every kind of rule, which point enforces it;
- prove the claims that are not measurements;
- say which agents have that point.

### 5.2 Answer: actions need every action, handovers need only the release

Which mechanism a rule needs depends on what breaks it:

- **A rule about an action** is broken by one action. It needs a point that controls every action that can break it:
  - the tool call, for the commands the agent issues;
  - the process, for what the agent reads, writes and reaches by any channel.
- **A rule of order** is anchored to the event it names. It needs a point that controls that event and sees the run,
  or one that inserts the required action after it.
- **A rule about what is handed over** (the files, the reply, the history) needs only a gate at the release: the end
  of the turn, the push, the merge. Lean proves that such a gate enforces it whatever channel changed the state, and
  touches no other action.

Of E003's 104 exact rules:
- 57 are about what is handed over at the end of the turn: 55 about the files and 2 about the reply;
- 25 are about the history, handed over at the repository's host;
- 22 are about commands or reading, at the tool call.

All 27 agents can be given the repository's host. 25 have a point that can refuse a call. Only 13 have an uncapped
gate at the end of the turn (10 with the agents' default settings; see the correction in section 1.4), so the largest group of rules (the files, before the person receives them) is enforceable
in only 13 agents.

### 5.3 What is measured, and what is argued

**Measured** (M14, coded by two coders and settled):
- the points each agent's documentation describes;
- the four caps, from coder A's search.

**Proved in Lean:**
- the release gate theorems;
- E002's theorems on actions and anchoring.

**Argued:**
- which object each point sees;
- that the tool call sees every command the agent issues;
- the map from E003's cells to points.

### 5.4 Strongest evidence against

- **Documentation is not behaviour.** M14 records what each agent's documentation says a hook can do, not what it
  does. Question 007 measured behaviour in two agents only. A hook that the agent can edit or switch off fails E002's
  integrity condition. Factory's documentation warns that the agent can rewrite its own settings file unless it is
  protected. M14 does not code integrity.
- **Coder agreement is low on two points.** Kappa is 0.27 for permission rules and 0.45 for the end of a turn. Most of
  the disagreements came from coder B's six windows. They were settled for coder A only where a verbatim quote from
  the whole text supported the code. But the settling is the study's own.
- **The caps were found by one coder.** An agent may have a cap its documentation does not state, which would move it
  from 13 to the capped group. E006 found three that the search missed (section 1.4).
- **A gate at the end of the turn guarantees the handover, not the moments before.** A file breaking the rule can
  exist mid-turn, and another process can read it. For rules where that matters, the rule is about every state, and
  `between_releases_needs_every_action` applies.
- **The tool call sees commands, not programs.** A rule against a program that a script starts needs the process.
  M11 coded the process boundary for files and network, not for which programs may run.

### 5.5 What would change this answer

- An agent that hands state over at a release none of the five points controls.
- A hook whose documented ability the agent does not honour, found by running it.
- An end-of-turn gate found to be capped in the 13.

## 6. What this means for the next questions

E005 asks for one set of deterministic principles for every case. E004 gives it the first three:

1. **Write a rule about what is handed over wherever the rule allows it**, and gate the release. It is the one point
   that is channel-independent and touches nothing else.
2. **Enforce a rule about actions at the point that mediates every action that can break it.** That is the tool call
   for the agent's own commands, and the process for files and hosts.
3. **Anchor a rule of order to the event it names**, and control that event.

E005 must add where the statistical part goes for the judged rules, and what to do in the 14 agents that lack a gate at
the end of the turn.

## Limitations

- The documentation was read once, on 14 December 2026, and can change.
- The 27 agents are the panel of question 001, not every agent.
- M14 codes whether a point exists, not its scope (which tools a hook covers) or its defaults.
- The map from E003's cells to points is argued from E002's model and question 006's measurement. It is not measured
  rule by rule.

## Reproduce

```sh
cd research/agent-configuration
python3 scripts/portability.py --out /tmp/m8.json --keep-text /tmp/m8-text   # M8's text, as question 004
python3 -I scripts/code_points.py sheet agents /tmp/m8-text > /tmp/m14.jsonl
python3 -I scripts/code_points.py code /tmp/m14.jsonl --model claude-sonnet-5-5 > /tmp/m14-coder-b.tsv
python3 -I scripts/code_points.py agree E004-which-rules-by-which-mechanism/data/points-coder-a-20261214.tsv /tmp/m14-coder-b.tsv
python3 -I scripts/code_points.py check E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv /tmp/m14.jsonl /tmp/m8-text
python3 -I scripts/code_points.py table E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv \
  006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv \
  E003-what-are-the-use-cases/data/rules-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-caps-20261214.tsv
(cd E004-which-rules-by-which-mechanism/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)
```

A new reading of the documentation gives the documentation as it is on the day it runs.
