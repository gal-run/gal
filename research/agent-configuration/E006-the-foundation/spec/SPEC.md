# Agent enforcement foundation, draft 0.1

*Question E006 of the enforcement research. It builds on [question 007's configuration
foundation](../../007-the-foundation/spec/SPEC.md), which fixes controls on effects and the delivery of guidance. This
draft fixes what a rule must be, where it is enforced, and what is guaranteed. MUST, SHOULD and MAY are used as in RFC
2119. Every requirement names the question and theorem or measurement it comes from.*

## 1. Purpose

People write rules for coding agents in context files: "Never force push", "No file under src/ contains DO-NOT-SHIP",
"Prefer readability over cleverness". Questions E002 to E005 showed three things:
- such a rule is enforced only by a mechanism at a point that controls what breaks it;
- most rules that can be enforced exactly (82 of 104) are about what the agent hands over, not about any one action;
- a model that judges can add refusals but never a guarantee.

This draft makes those results a contract. An implementation that meets it can say, for each rule, either that the rule
is guaranteed and where, or why it is not.

## 2. Terms

| Term | Meaning | From |
|---|---|---|
| run | the sequence of actions that take effect | E002 |
| mechanism | what sees a proposed action, controls some actions, and can allow, refuse, rewrite, insert or halt | E002 |
| enforces | every run that takes effect keeps the rule, whatever the model proposes | E002 |
| point | where a mechanism sits: `call` (before a tool call, on its arguments), `call-hook` (a hook before the call that sees the run), `after` (a hook after a call), `end` (the end of the turn), `process` (an operating-system boundary), `host` (the repository's host) | E004, section 1.1 |
| release | the action that hands state over: the end of a turn, a push, a merge | E004 |
| gate | a mechanism that only allows, refuses or halts | E002, `Gate` |
| advisor | a part that may refuse what the gate allows, and nothing else | E002, `withAdvisor` |
| outcome | what a rule is: `exact`, `exact once stated`, `judged` or `guidance` | E005, section 2.3 |

## 3. The rule document

A rule document is a TOML file with one `[[rule]]` table per rule:

| Key | Required | Values |
|---|---|---|
| `id` | yes | unique in the document |
| `text` | yes | the rule as its author wrote it |
| `settles` | yes | `action`, `order`, `handover` or `none`: what the rule settles on (E005, principle 1) |
| `object` | yes | `commands`, `files`, `access` (what the agent reads or reaches), `history`, `reply` or `none` |
| `check` | for an exact rule | a decision a program makes: `absent` or `present` (a `pattern` in files matching `paths`, or in the reply), `command` (an `argv` that exits 0), `deny-command` (a `pattern` a shell command must not match) |
| `judge` | for a judged rule | an advisor: an `argv` that reads the rule and the workspace and exits non-zero to refuse; `on_error` is `refuse` (default) or `abstain` |

The document MAY carry the controls and guidance of question 007's document in the same file.

## 4. Outcome and placement

4.1 An implementation MUST give every rule exactly one outcome:
- `guidance` if `settles` or `object` is `none`;
- else `exact` if it has a `check`;
- else `judged` if it has a `judge`;
- else `exact once stated`.

The outcome MUST depend on the document alone (E005, section 3.3).

4.2 A rule whose outcome is `exact once stated` MUST be refused when the document is deployed. The refusal names the
rule and asks for its number or its set, a judge, or `settles = "none"` (E005, principle 2). M15 found that 58% of judged
rules can be made exact this way.

4.3 Each rule of outcome `exact` or `judged` MUST be placed at one point of the target agent, by this table (E004,
section 3.3; E005, principle 3):

| Object | Settles | Point |
|---|---|---|
| history | any | `host` |
| files, reply | handover or order | `end`; for files, `host` (the merge) if the agent has no uncapped `end` |
| commands | action | `call` |
| commands | order | `call-hook`, else `after` |
| access, files | action | `process` |
| access | order | `call-hook` |

4.4 A rule with no point in the target agent MUST be reported as unplaced, with the missing point. It MUST NOT be
reported as enforced. A placement check MUST fail if a required point is absent or protection is unknown or
absent (section 8 and E002, `uncontrolled_action_breaks`).

4.5 A rule of outcome `guidance` is delivered as question 007's guidance is: with a receipt, and with no claim that
it was followed (007, section 6). No mechanism claims it (E002, `text_alone_guarantees_only_tautologies`).

## 5. Gates

5.1 **A rule about an action** MUST be decided at a point that controls every action that can break it. The tool call
sees the commands the agent issues, not the programs they start. A rule against what a program does needs the
`process` (E002, `uncontrolled_action_breaks`; 007, `tool_boundary_alone_fails`; M12).

5.2 **A rule about what is handed over** MUST be decided at the release, on the state the release hands over: the
files in the workspace, the reply, the branch. It MUST NOT be decided on the channel that changed the state (E004,
`release_gate_enforces`; M16). When the state breaks the rule, the gate MUST refuse the release. At the end of a turn,
refusing means the agent keeps working, with the reasons.

5.3 By [the retry model](../formal/), a finite override can release a failing state. A gate at the end of the turn MUST be uncapped: it refuses again on every attempt until the state keeps the rules.
A hook that lets the turn end after a fixed number of refusals is not a gate (E002,
`anchored_to_an_uncontrolled_event`; E004, section 1.1). Some agents cap their end-of-turn hooks by default and let
the cap be lifted: Claude Code ends the turn after a `Stop` hook blocks 8 times in a row with no tool call between
them, unless `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` is `0` (E006, M16). An implementation MUST lift such a cap where the
agent allows it, and MUST protect the setting that lifts it as it protects the gate (section 8). Where the cap cannot
be lifted, the agent has no gate at the end of the turn, and rules about files are placed at the host (4.3).

5.4 A gate at the release guarantees the state at the release. It does not guarantee the states in between. A rule
that must hold at every moment is a rule about actions (E004, `between_releases_needs_every_action`), and the
implementation MUST place it by 5.1.

5.5 A gate that cannot decide (it fails, times out, or cannot read the state) MUST refuse (007, section 5.3).

## 6. The law: how mechanisms combine

6.1 Gates combine by conjunction: an action or a release goes through only if every gate that controls it allows it.
Together they enforce every rule each enforces alone (E005, `stack_keeps`).

6.2 A mechanism that rewrites an action, such as a hook that edits the call's input, MUST come before every gate that
controls the action, and each gate MUST judge the action as rewritten (E005, `edit_then_gate_keeps`). A rewrite judged
only as proposed can break another rule (E005, `unvetted_edit_breaks_the_stack`).

6.3 Actions a mechanism inserts, such as a formatter run after a call, MUST be judged as the agent's own actions are.
For rules about what is handed over, the release gate does this, because it reads the state whatever made it (5.2).

## 7. Advisors

7.1 A judged rule MAY be decided by an advisor: a model, a person, or a program that is not exact. The advisor MUST
be able only to add refusals. It never lets through what a gate refuses (E002, `advisor_may_only_tighten`). An
advisor that may loosen leaves only what text alone guarantees (E002, `advisor_that_may_loosen`).

7.2 An implementation MUST NOT report a judged rule as guaranteed. The guarantee of a point with an advisor is the
guarantee of its gates alone (E005, `advisor_adds_no_guarantee`, `guarantee_is_the_deterministic_part`).

7.3 An implementation SHOULD publish each advisor's measured rates: the share of breaches it refused, and the share
of good work it refused.

7.4 An advisor that cannot answer refuses unless the document says `on_error = "abstain"`. Abstaining weakens no
guarantee, since the advisor carries none.

## 8. Protection

8.1 The rule document, the settings that install the gates, the code that decides, and the receipts MUST be out of
the agent's reach. That means every tool, and every process the agent starts (E002, `reconfigurable_guarantees_nothing_after`; 007,
section 5.5). Managed settings, which no other scope overrides, are one way (001, `managed_setting_wins`). A point
outside the agent, such as the repository's host, is another.

## 9. Receipts

9.1 Every decision at a gate MUST leave a receipt: the time, the document's hash, the point, the decision, and the rules
that refused. Receipts are where the guarantee can be checked after the fact (007, section 5.4).

## 10. What the guarantee is

For an agent and a rule document that meet sections 3 to 9:
- every exact rule placed at a point holds at that point, in every run, whatever the model proposes and whatever
  channel it uses: for actions at every action, and for what is handed over at every release;
- all such rules hold together;
- judged rules are refused at the rate their advisors achieve, with no guarantee;
- guidance is delivered, with no claim that it is followed;
- rules with no point are listed as such.

## 11. Conformance

| Level | The implementation |
|---|---|
| 1, placement | gives each rule its outcome and point (section 4), and refuses rules not yet exact |
| 2, gates | also meets sections 5, 6, 7 and 9 for every point it places a rule at |
| 3, protected | also meets section 8 on every channel, tools and processes |

The [reference hooks](../reference/enforce.py) exercise call and release decisions in a controlled workspace.
The [placement checker](../CHECKS.md) rejects missing points and requires an external assessment of protection.
These are research examples. No level of end-to-end conformance is certified. In particular a process boundary
must explicitly cover this document, hook, settings and receipts. Installing the configuration example from 007
alone does not establish that coverage.
