# E005. One set of principles for every case

*Answered 14 December 2026. Measurement M15 and a formal model: [data/](data/), [formal/](formal/). Sources:
[sources.md](sources.md).*

## The question

The brief for the enforcement half of this research asked for three things:
- a precise definition of enforcement;
- every use case checked;
- one deterministic set of principles that holds in every case, with statistical means allowed.

The first three questions did the first two:
- [E002](../E002-what-is-an-enforcement/) defined an enforcement: a mechanism at a point between the model's proposed
  actions and their effects.
- [E003](../E003-what-are-the-use-cases/) sorted the rules people write for agents into 45 cases.
- [E004](../E004-which-rules-by-which-mechanism/) placed each case at a point, and found which of the 27 agents have
  that point.

E005 asks for the principles. It asks whether one procedure, applied the same way to every rule, can say:
- what the rule becomes;
- where it is enforced;
- what is guaranteed.

The procedure must be deterministic, and any statistical part must sit where it cannot break the guarantee.

E004 left three things open:
- **The judged rules.** 113 of E003's 236 rules (48%) need judgement to decide. Where does the statistical part go?
- **The 14 agents with no gate at the end of the turn.** What do the principles do there?
- **Many rules in one configuration.** Each rule has its own point and mechanism. Do their guarantees add up?

## 1. Method

### 1.1 The formal model

[`Principles.lean`](formal/Principles.lean) builds on E002's model of a mechanism. It proves in Lean 4 when several
mechanisms, and a model that judges, give one guarantee ([formal/README.md](formal/README.md)).

### 1.2 Measurement M15

M15 asks what would make each judged rule exact. The unit is each of the 113 rules in E003's measurement M13 that has
both:
- something a mechanism can see (form S, B or P; the object is commands, files, what the agent reads or reaches,
  the history or the reply);
- a decision that needs judgement.

Each rule is coded from its text and headings ([codebook](../scripts/codebook-rewrite.md)). The codebook asks one
question: what would its author have to add so that a program could decide it, without changing what the rule asks?

| Code | What the rule leaves open | Made exact by |
|---|---|---|
| quantity | a number: a size, a count, a duration | stating the number |
| extent | a set named by description: which files, changes, cases or labels | listing or marking the set (a path list, a label, a pattern, a test) |
| quality | a property of meaning, quality or intent | nothing that keeps what the rule asks |

A rule with several judged parts takes the code of its hardest part.

### 1.3 The coders

- **Coder A**, the AI assistant conducting the study, coded the 113 rules. The file is kept as first written,
  blind to coder B. Its notes on rows 94 and 99 say "a length", but their codes say extent, a slip in transcription
  that the file keeps.
- **Coder B**, Claude Sonnet 5.5, coded blind through [`scripts/code_rewrite.py`](../scripts/code_rewrite.py), in
  batches of 20, isolated as in earlier measurements.

| Comparison | Agreement | Kappa |
|---|---|---|
| the three codes | 82/113 | 0.47 |
| can be made exact (quantity or extent) or not (quality) | 87/113 | 0.51 |

Agreement is moderate. The 31 disagreements were settled by reading each rule and its headings again: 13 for coder A
and 18 for coder B. The reason for each is in the coded file. The line between a set that can be listed and a quality
is itself hard to draw, so section 2.2 gives the result under each coder alone as well.

### 1.4 Applying the principles

The principles (section 3) are applied to every rule of M13, and to every agent through E004's points (M14 and M11).
[`scripts/code_rewrite.py`](../scripts/code_rewrite.py) `principles` joins:
- E003's codes;
- M15's settled codes;
- E004's points.

Intervals are 95% and resample whole files, as in E003.

## 2. Results

### 2.1 What the formal model proves

**Gates stack.** Consider mechanisms that only let an action through, refuse it, or halt the run, each keeping its own
rule. If an action goes through only when all of them let it, they keep every rule together (`stack_keeps`,
`stack_enforces`). The stack is defined for any two mechanisms, whatever each controls, so it covers gates at
different points of one agent as well as two at the same point.

**An edit must be judged after it is made.** Suppose one mechanism rewrites every action, and so enforces "no `true`".
A gate refuses `false`, and so enforces "no `false`". Stacked, the gate judges `true` as proposed and lets it through,
and the rewrite into `false` takes effect. Each enforces its own rule; together they break one
(`unvetted_edit_breaks_the_stack`). If the gate judges the action as rewritten, both rules hold
(`edit_then_gate_keeps`). This requires that the rewriting mechanism insert nothing the gate has not judged.

**A statistical part adds no guarantee.** E002 proved that an advisor that may only tighten keeps the guarantee of the
mechanism under it, whatever it decides (`advisor_may_only_tighten`). E005 proves the other half:
- with an advisor that lets everything through, the mechanism is the mechanism alone
  (`allowing_advisor_is_the_mechanism`, `advisor_adds_no_guarantee`);
- a rule that holds whatever the advisor decides holds without it (`guarantee_is_the_deterministic_part`).

The guarantee of a mechanism with a model in it is therefore the guarantee of its deterministic part: never less, and
no more. What the model adds is a rate (the breaches it catches, the good work it refuses), which can be measured but
not proved.

### 2.2 M15: what would make a judged rule exact

| Code | Rules | Share | 95% by files |
|---|---|---|---|
| quantity | 5 | 4.4% | 0.9%–8.3% |
| extent | 60 | 53.1% | 43.5%–61.8% |
| quality | 48 | 42.5% | 33.0%–52.7% |
| **can be made exact** | **65 of 113** | **57.5%** | **47.3%–67.0%** |

Under coder A alone, 67 of 113 can be made exact (59%); under coder B alone, 75 (66%). The answer "more than half of
the judged rules can be made exact" holds under either coder and the settled codes; the interval's lower end is just
below half.

Examples, quoted from the files:

- **Quantity:** "Don't make sweeping changes" needs a size; "NEVER CANCEL any long-running commands" needs a duration.
- **Extent:** "Always add a test for every new feature" needs the set of changes that are features (a label or a path
  list). "Update relevant documentation when making changes" needs which documents go with which paths.
- **Quality:** "Keep functions focused and testable" and "Prioritize readability over cleverness" ask for a judgement
  that no number or list keeps.

Most quality rules are properties of the files (33 of 48). Their most common topics are how to write the code (13),
documentation (6), how the agent itself should work (5) and the development process (5). Three are about the reply.

### 2.3 Every rule of E003, under the principles

| What the rule becomes | Rules | Share | 95% by files |
|---|---|---|---|
| enforced exactly | 104 | 44.1% | 37.2%–51.5% |
| exact once its author states a number or a set | 65 | 27.5% | 21.1%–34.2% |
| judged: a model may only add refusals | 48 | 20.3% | 14.5%–26.2% |
| guidance: nothing a mechanism can decide | 19 | 8.1% | 4.5%–12.1% |

So 169 of 236 rules (72%) can carry a guarantee: 104 as written and 65 once a number or a set is stated. Another 48
can be checked by a model that may only refuse. 19 can only be read.

### 2.4 Which agents can place them

E004's points, with the repository's host counting for every agent and the merge counting for rules on the files:

| Rules | Agents with a point for every one | Fewest placed |
|---|---|---|
| exact now (104) | 13 of 27 | 80 (goose, mini-swe-agent) |
| exact now or once stated (169) | 12 of 27 | 131 (goose) |
| every visible rule, judged included (217) | 12 of 27 | 175 (goose) |

The twelve are Claude Code, OpenAI Codex, Gemini CLI, Kiro, Devin Desktop, Amp, Factory, Antigravity CLI, Grok Build,
DeepSeek Harness, Qwen Code and OpenHands.

Oh My Pi, the thirteenth of E004, has no process boundary. One rule made exact needs one: that routine checks and builds
stay offline after setup. In the ten agents whose only missing point is the end-of-turn gate, the merge places every
rule on the files. That leaves 164 or 163 of 169. The rules left are the five on the reply and, in the four of them
without a process boundary, the one on staying offline.

**Correction (question E006).** These counts take E004's end-of-turn gates as E004 coded them. E006 found that three
of the twelve cap their end-of-turn hooks by default: Claude Code, Amp and Grok Build. Each documents a way to lift
the cap. With the caps lifted, the counts above hold. With the agents' defaults, 10 of 27 have a point for every
exact rule, and 9 of 27 have a point for every rule that can be guaranteed and for every visible rule. See
[E006, section 2.4](../E006-the-foundation/README.md#24-a-correction-to-e004-and-e005).

## 3. Answer: six principles

### 3.1 What an answer must do

An answer must:
- give each rule exactly one outcome, by a procedure that does not depend on who applies it;
- place each enforced rule at a point and say what the point guarantees;
- place the statistical parts where they cannot break that guarantee;
- prove what is not a measurement.

### 3.2 The principles

The same six steps apply to every rule, in order.

1. **Find what the rule settles on** (E003). The answer is one of:
   - an action: a command, a file or host reached, a file read;
   - an order of events;
   - what is handed over: the files, the reply, the history.

   A rule about nothing a mechanism can see, or about something that must happen with no event to anchor it, is
   **guidance**. It stays in the configuration as text, and no mechanism claims it. E002 proved that text alone
   guarantees only what no run can break (`text_alone_guarantees_only_tautologies`), and that "must happen" cannot be
   enforced (`must_happen_unenforceable`).
2. **Make the rule exact if its author can.** A rule that leaves a number or a set open becomes exact when the number
   or the set is stated (M15: 58% of judged rules). An exact rule is decidable, and its guard enforces it without
   changing any run that keeps it (E002, `safety_by_suppression`).
3. **Place it at the point that controls what breaks it** (E004):
   - **a rule about an action**: a point that controls every action that can break it. That is the tool call for the
     agent's commands, and the process for files and hosts;
   - **a rule of order**: the event it names, controlled by a point that sees the run;
   - **a rule about what is handed over**: a gate at the release (`release_gate_enforces`). In an agent with an
     uncapped gate at the end of the turn, the release is the end of the turn. In any other agent, it is the merge at
     the repository's host. That guarantees what reaches the shared history, not what the person receives, and nothing
     about the reply.
4. **Stack only gates, and judge every rewrite after it is made.** Gates compose, at one point or several: every rule holds
   together (`stack_keeps`). A mechanism that rewrites (a hook that edits the call, a formatter) comes before the gates
   that judge its output (`edit_then_gate_keeps`). A rewrite judged only as proposed can break another rule
   (`unvetted_edit_breaks_the_stack`). Actions a hook runs itself are judged by the gate at the release, which reads the
   state whatever made it.
5. **Let a model judge only where it can refuse.** What stays judged (20% of rules) is decided by a model or a person
   as an advisor that may only tighten. It can refuse, but it never lets through what the deterministic part refuses
   (`advisor_may_only_tighten`). An advisor that may also loosen leaves only what text guarantees
   (`advisor_that_may_loosen`). Either way the guarantee is the deterministic part's (`advisor_adds_no_guarantee`). What
   the model adds is a rate of misses and false refusals, which is measured and published, not claimed as a guarantee.
6. **Keep the mechanism out of the agent's reach.** A mechanism that the agent can reconfigure guarantees nothing after
   the change (E002, `reconfigurable_guarantees_nothing_after`). The settings that set up the points are held where the
   agent's actions do not reach:
   - managed settings, which no other scope or plugin overrides (question 001, `managed_setting_wins` and
     `plugins_cannot_override_managed`);
   - a protected file;
   - or a point outside the agent, such as the repository's host.

### 3.3 What the principles guarantee

Each rule ends in exactly one of four outcomes:
- enforced exactly;
- exact once stated;
- judged;
- guidance.

The outcome follows from the rule's codes, not from who applies the procedure.

The guarantee of a configuration is the conjunction of its exact rules, each at a point the agent has, held out of the
agent's reach. Lean proves that the conjunction holds when the points are gates and every rewrite is judged after it
is made. It also proves that no model in the loop weakens it or strengthens it.

Under these principles, of the 236 rules people wrote for agents:
- 44% are guaranteed as written;
- 72% can be, once their authors state a number or a set;
- 20% can be checked by a model that may only refuse;
- 8% can only be read.

Twelve of the 27 agents have a point for every rule that can be guaranteed.

### 3.4 What is measured, and what is proved

**Measured:**
- M15, coded by two coders and settled;
- E003's codes;
- E004's points.

**Proved in Lean:** the stacking, rewriting and advisor theorems here, with E002's and E004's.

**Argued:**
- that a stated number or set keeps what the rule asks;
- the mapping of each outcome to a point (E004's map).

### 3.5 Strongest evidence against

- **Coder agreement on M15 is moderate.** Kappa is 0.47 on the three codes and 0.51 on whether a rule can be made
  exact. The result holds under either coder (59% and 66%), but the line between a set and a quality is the study's
  own judgement on 31 rules.
- **A stated number narrows the rule.** "Keep functions small" with a limit of 40 lines refuses a 41-line function the
  author might accept. The codebook codes what keeps the rule's intent, but at the edges the author chooses, and the
  choice is part of the rule.
- **The stacking theorems are for gates.** A mechanism that inserts actions, such as an after-call hook that runs a
  formatter, is covered by the release gate only for rules about the state at the release, not for rules about every
  action.
- **No advisor's rates are measured here.** Principle 5 places the model; it does not say how well any model judges the
  48 rules.
- **Documentation is not behaviour.** The points come from M14 and M11, which read documentation. A point that does not
  work as documented moves an agent out of the twelve.

### 3.6 What would change this answer

- A rule that fits none of the four outcomes.
- A judged rule made exact by something other than a number or a set.
- A placement in which a model adds to the guarantee. Lean rules this out for a model that judges inside a mechanism.
  A model that is itself made exact, such as a fixed check it writes, becomes part of the deterministic part and is
  judged by principle 2.

## 4. What this means for the next question

E006 builds the foundation: a specification and reference code from E001 to E005. E005 gives it:
- a rule format that records each rule's outcome and point;
- a check that refuses a configuration whose exact rules have no point in the agent it targets, or whose mechanism
  settings the agent can reach;
- reference gates at the release, the call and the process, stacked with rewrites judged after they are made;
- an advisor interface that may only refuse, with its rates measured.

## Limitations

- M15 codes the rules of M13: three files (CLAUDE.md, AGENTS.md, copilot-instructions.md) from public repositories,
  read once.
- The outcome of a judged rule is what its author could add, not what any author has added.
- The agent counts inherit E004's limits: documentation read on 14 December 2026, the panel of question 001.

## Reproduce

```sh
cd research/agent-configuration
# M13's sheet, as question E003 builds it, then M15's sheet from it
python3 -I scripts/rule_units.py sheet E003-what-are-the-use-cases/data/rules-sample-20261214.json /tmp/m13-cache > /tmp/m13-sheet.jsonl
python3 -I scripts/code_rewrite.py sheet E003-what-are-the-use-cases/data/rules-coded-20261214.tsv /tmp/m13-sheet.jsonl > /tmp/m15.jsonl
python3 -I scripts/code_rewrite.py code /tmp/m15.jsonl --model claude-sonnet-5-5 > /tmp/m15-coder-b.tsv   # needs `claude` signed in
python3 -I scripts/code_rewrite.py agree E005-one-set-of-principles/data/rewrite-coder-a-20261214.tsv E005-one-set-of-principles/data/rewrite-coder-b-20261214.tsv
python3 -I scripts/code_rewrite.py table E005-one-set-of-principles/data/rewrite-coded-20261214.tsv
python3 -I scripts/code_rewrite.py principles E003-what-are-the-use-cases/data/rules-coded-20261214.tsv \
  E005-one-set-of-principles/data/rewrite-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv \
  006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-caps-20261214.tsv
(cd E005-one-set-of-principles/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)
```

A new draw of M13 reads the files as they are on the day it runs.
