<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-dark.svg">
  <img src="logo/logo.svg" alt="Agent Configuration Research logo: a page with a folded corner whose upper lines are written text and whose lowest line is a switch" width="260">
</picture>

# The Physical Properties of Agentic Configurations

**Measures what shapes an AI coding agent besides its model, and what that layer should be called.**

[Status](#status) · [Reproduce](#reproduce) · [Questions](#the-questions-in-order) · [Layout](#layout) ·
[Contributing](#contributing)

<img src="docs/hero.svg" alt="Two bars drawn to scale: of 39 arXiv uses of agent configuration in 2025, 21% mean the configuration layer; of 160 uses in 2026, 19%" width="900">

</div>

## What is this research?

Every AI coding agent can be shaped by files and settings that people write: instruction files, skills, subagents,
commands, hooks, MCP servers, permissions, plugins. Every vendor defines them its own way, so moving from one agent to
another means rewriting them. This research (`research/agent-configuration`) asks, from the bottom up, what these things
are, what they should be called, how they compose, and whether a common standard for the whole stack is possible or
needed. When it has found enough, the foundation it points to (specifications and reference code) is built in this
repository too.

Each study links its methods, public evidence, code and sources. Where the record omits raw text or code,
the reproduction guide explains which claims can be checked from the published data.

## Four research questions

| Category | Question | Entry point |
|---|---|---|
| Configuration | What instructions, capabilities and restrictions reach the agent? | [Foundation](007-the-foundation/) and [measured behavior](008-behavioral-conformance/) |
| Enforcement | Who can check the actual result and stop a failed change? | [Keeping the requested feature](E008-preserving-the-requested-change/) |
| Recursive harness improvement | Can experience improve both the next policy and the procedure that revises it? | [H001](H001-recursive-harness-improvement/) and [H002](H002-learning-to-revise/) |
| Harness memory | Where should a shared, signed agent memory live when the code lives in one repository? | [H003](H003-where-memory-lives/) |
| Governance (draft) | How does a recorded risk decision become real-time enforcement, and how does the register learn what is enforced? | [G001](G001-from-risk-decision-to-enforcement/) |

A repository instruction can inform all three layers. An agent receives a requirement. A Git receiver checks
the proposed revision. A harness can learn how to respond to the next failed check while the receiver's rule stays fixed.

## Contents

- [What is this research?](#what-is-this-research)
- [Status](#status)
- [Papers](#papers)
- [Reproduce](#reproduce)
- [The questions, in order](#the-questions-in-order)
- [After configuration: enforcement](#after-configuration-enforcement)
- [Recursive harness improvement](#recursive-harness-improvement)
- [Method](#method)
- [How to cite](#how-to-cite)
- [Layout](#layout)
- [Related](#related)
- [Maintainers](#maintainers)
- [Contributing](#contributing)
- [License](#license)

## Status

The project covers configuration (001–012 and 014), enforcement (E001–E008), recursive harness improvement (H001–H002), harness memory (H003)
and governance (G001, draft).
The [research reports](#papers) describe the evidence for each question. Each answer is limited to
its stated documents, interfaces, versions, workloads or mathematical assumptions.

- **Question 001 is answered** (10 December 2026): [the answer](001-what-is-it-called/), its four measurements with
  their dated data files, the scripts that produced them, and every source with a citation. Its measurements are also one file a
  program can read, [the registry](001-what-is-it-called/registry.md): 27 agents, their instruction and settings files, the
  half each belongs to and the standards each reads, with a reader that lists names and never opens a file.
- **Question 002 is answered** (13 December 2026): [the parts](002-what-are-the-parts/), by what each item does to
  the agent (nine effects) and how it reaches the agent (five triggers), from one measurement of 27 agents' documentation
  coded by two coders.
- **Question 003 is answered** (14 December 2026): [how the parts compose](003-how-do-the-parts-compose/), by a join
  (an added item can only make the outcome stricter) or by rank and order (an added item can loosen it), from one
  measurement of 27 agents' documentation coded by two coders, with a formal model checked in Lean.
- **Question 004 is answered** (14 December 2026): [what is portable](004-what-is-portable/). Text for the model moves
  (every agent with the part reads `AGENTS.md` and Agent Skills); what the harness runs does not (hooks written for
  Claude Code run in 7 of the 24 other agents with hooks, and keep their documented guarantee in 2). From one
  measurement of 27 agents' documentation coded by two coders, with a formal model checked in Lean.
- **Question 005 is answered** (14 December 2026): [who standardizes what](005-who-standardizes-what/). Standards are
  adopted where programs built by different makers meet: `AGENTS.md`, Agent Skills and MCP (26 of 27 agents each), and
  protocols such as ACP (19). The controls have proposals, not standards: ten specifications and Agent Plugins' 1.1.0
  draft define hooks or permission rules, and none is supported by any of the 27 agents. They agree that a deny wins
  and name events, decisions and actions differently. From one census of 17 specifications coded by two coders. It
  also corrects one sentence each in 001 and 004.
- **Question 006 is answered** (14 December 2026): [what a standard must guarantee](006-what-must-a-standard-guarantee/).
  A control keeps its guarantee where the harness mediates every action with the effect, a rule covers it, the decision
  is carried out and the stricter decision wins; Lean proves the four sufficient and independent. A rule written in
  tool names or command text cannot be both sound and precise for an effect the shell can reach, and the 27 agents'
  documentation shows two boundaries (the tool call and the sandbox), each naming what it leaves out. A standard is
  needed for a guarantee to move between agents, and it must name effects, not tools; guidance can be given a
  guarantee of delivery only. From a formal model and one measurement coded by two coders.
- **Question 007 is answered** (14 December 2026): [the foundation](007-the-foundation/). It contains:
  - a draft specification that fixes only what no specification fixes: effects, the law, receipts, and the two
    boundaries a control must reach;
  - reference code that compiles one configuration into Claude Code's rules, hooks and bubblewrap, and into Codex's
    own sandbox;
  - a formal model, which proves that the two boundaries suffice and that the tool-call boundary alone does not.

  Measured on the two agents in 115 runs, Claude Code's own `Read` rule stopped its file tool and leaked through every
  Python one-liner and script. The foundation, compiled from one control, stopped every channel tested in both agents.
  The prototype targets two clients. Its evidence covers the routes in the experiment.
- **008–012 extend the configuration research** (15 December 2026).
  [008](008-behavioral-conformance/) records which instructions six client profiles selected.
  [009](009-configuration-equivalence/) finds that copying the files preserved every observed
  reading in 1,352 of 3,840 directional cases. Renaming raised the count to 2,413.
  [010](010-configuration-effectiveness/) records 754 of 824 planned replies before a client stop.
  The primary analysis covers 86 localized issues across eight projects.
  A short rule changed successful delivery under an assigned convention from 30 to 68.
  Ignoring the convention, 67 and 68 edits passed all selected software tests.
  [011](011-configuration-evolution/) follows 100 public paths through 792 available versions.
  [012](012-minimal-configuration/) gives the smallest subsets that preserve the measured readings.
  Of 8,064 layout and profile-group pairs, 1,340 required retaining more files when up to two future
  deletions had to be tolerated. These are finite results under the stated edit rules.
- **014** (23 December 2026) [asks what people need from configuration and how it should reach them](014-how-does-it-reach-everyone/).
  Of 320 public reports, 87 are about configuration, most often a file that wasn't loaded or a rule that wasn't enforced.
  In 80 reads, an administrator's settings could switch off a rule in the project, and could also carry a rule that held.
- The enforcement studies begin with [which enforcement, and the questions it
  asks](#after-configuration-enforcement). **Question E001 is answered** (14 December 2026), [the kinds of
  enforcement](E001-what-kinds-of-enforcement/) in computer security, control theory, law and AI agents, with one
  measurement of 200 uses of the word in arXiv abstracts on agents, coded by two coders. **Question E002 is
  answered** (14 December 2026): [what an enforcement is](E002-what-is-an-enforcement/). It is a mechanism at a point
  between the model's proposed actions and their effects: it sees, controls, can allow, suppress, edit, insert, halt
  or ask, and makes every run satisfy a rule, under three conditions: mediation, integrity and exact decisions. Lean
  proves what follows:
  - text alone guarantees only tautologies;
  - something that must happen is enforceable only when anchored to a controlled event;
  - a statistical part may only tighten.

  **Question E003 is answered** (14 December 2026): [all the use cases](E003-what-are-the-use-cases/). Every rule
  written for an agent is one of 45 cases. Each case is fixed by what a breach looks like, what a mechanism must see,
  and whether a program can decide it, and E002 settles each case. In 450 units from 150 context files drawn at
  random from a published frame, coded by two coders:
  - half the text is rules;
  - 44% of the rules can be enforced exactly, mostly rules about files, the history and commands;
  - 48% are visible but need judgement;
  - 8% name no event or concern nothing a mechanism can see.

  **Question E004 is answered** (14 December 2026): [which rules, by which
  mechanism](E004-which-rules-by-which-mechanism/). A rule about an action needs a point that controls every action
  that can break it: the tool call for the agent's commands, the process for files and hosts. A rule of order needs
  the event it names. A rule about what is handed over (the files, the reply, the history) needs only a gate at the
  release, whatever channel changed the state, which Lean proves. Of the 27 agents, 25 can refuse a tool call, but only
  13 were originally coded with an uncapped gate at the end of the turn. E006 revises the default count to 10. From one
  measurement of the 27 agents' documentation coded by two coders, and a formal model.

  **Question E005 is answered** (14 December 2026): [one set of principles](E005-one-set-of-principles/). Six steps,
  the same for every rule:
  1. find what the rule settles on;
  2. make it exact if its author can, by stating a number or a set;
  3. place it at the point that controls what breaks it;
  4. stack only gates, and judge every rewrite after it is made;
  5. let a model judge only where it can refuse;
  6. keep the mechanism out of the agent's reach.

  Lean proves that gates compose, that a rewrite judged before it is made can break another rule, and that a model in
  the loop neither weakens nor strengthens the guarantee. Of E003's 236 rules, 44% are enforced exactly as written,
  27.5% become exact once a number or a set is stated, 20% can be checked by a model that may only refuse, and 8% can
  only be read. The original count of 12 agents covering the expanded set falls to 9 with the default caps in E006. From one measurement of the
  judged rules coded by two coders (kappa 0.47), and a formal model.

  **Question E006 is answered** (14 December 2026): [the foundation](E006-the-foundation/). A draft specification
  turns E002 to E005 into requirements, each traced to its theorem or measurement:
  - a rule document from which each rule's outcome follows;
  - a placement by E004's table;
  - gates that refuse until the rule holds, refuse when they cannot decide, and are never capped;
  - models that may only add refusals;
  - protection and receipts.

  Reference code compiles it into Claude Code, with 26 tests. In a running agent, a rule about what is handed over
  held on all four channels tested (0 of 20 breaches released) when written as a gate at the release. Written at the
  tool call, it leaked on 15 of 20. Claude Code's end-of-turn hook turned out to be capped by default: in the final grid it
  released one breach in five Write-tool trials. Its documented setting
  lifts the cap, and the reference code sets it. A search found the same kind of
  default cap in Amp and Grok Build, which E004 had missed. E004 and E005 now carry the correction: their counts hold
  with the caps lifted, and with the defaults 10 agents, not 13, have a gate at the end of the turn. From one
  measurement of 80 live runs and its pilots.

- **Question E007 is answered** (14 December 2026). [From configuration to enforcement](E007-from-configuration-to-enforcement/)
  connects the 19 configuration mechanisms to observable requirements. It tests how an agent interprets repository
  instructions, how a diagnostic changes a repair and which checks a receiver must retain.

- **E008** (14 December 2026) [tests a stronger release condition](E008-preserving-the-requested-change/).
  It measures the effects of feedback and additional admission checks on the same starting proposals.
- **H001** (14 December 2026) [studies recursive harness improvement](H001-recursive-harness-improvement/).
  It compares search strategies on withheld repositories and tests update rules and edit history separately.
- **H002** (14 December 2026) [tests an optimizer on 92 software issues](H002-learning-to-revise/).
  In the first pass on 36 held-out issues, the self-selecting procedure scored 67.88 net points per 100,
  versus 68.06 for independent selection and 72.22 for a fixed review policy. Only one paired decision
  changed the score. The study also measures fresh replies, edit history and sensitivity to test labels.
- **H003** (19 December 2026) [asks where a shared agent memory should live](H003-where-memory-lives/).
  A branch of the code repository exposed the memory to four code-only service roles and was copied into main by a
  repository-wide import. One repository per memory scope, main only, isolates every scope; the move is proved to lose no changeset.

## Papers

1. [A query is all you need: the physical properties and primitives of agentic configurations](papers/guidance-and-controls.md) covers 001–029. [Its supplement](papers/agent-configuration.md) has all figures, tables and questions. [Its PDF](papers/agent-configuration.pdf) also prints
   every study, the rules that were written down before each, and every proof. A [60-second simulation](020-what-is-a-configuration-worth/simulation/) shows its equation, and
   [a shorter one](papers/simulation/line-lab/) the difference between advice and locks. [How we write a paper](papers/HOW-WE-WRITE.md) says why it looks as it does, and [its versions](papers/VERSIONS.md) what has changed.
2. [When can a coding agent hand work over?](papers/enforcement.md) covers E001–E007.
3. [Can a coding agent's harness improve its own update rule?](H002-learning-to-revise/) builds on
   the [first harness experiment](H001-recursive-harness-improvement/).

The joint study E008 extends the earlier reports with the [identification of exception rules](E008-preserving-the-requested-change/IDENTIFICATION.md)
and the [paired comparison of repair and binding checks](E008-preserving-the-requested-change/).
H001 reuses those responses and adds [exact search expectations](H001-recursive-harness-improvement/EXPECTATION.md).

## Reproduce

Check the published configuration measurements for 008–012 and the new proofs offline.
Start in `research/agent-configuration` with Python 3.12 and Lean 4.36.0 on PATH.

    bash replay-configuration.sh

For the Python checks alone use `bash replay-configuration.sh --finite`. See
[the 010 replication guide](010-configuration-effectiveness/REPRODUCE.md) for the separate
public inputs, controls and limits of replaying generated edits. These commands make no new
requests to model providers. Rechecking archived measurements and collecting new evidence are
separate procedures.

The most recent enforcement and harness studies can also be checked offline.
Start in `research/agent-configuration`. To repeat the Git transactions, see the E008 README.

    bash E008-preserving-the-requested-change/check.sh
    bash H001-recursive-harness-improvement/check.sh
    bash H002-learning-to-revise/check.sh

The earlier studies have their own dependencies.

```sh
cd research/agent-configuration
python3 scripts/term_usage.py --out /tmp/term-usage.json             # arXiv, Hacker News and GitHub (needs `gh` signed in)
python3 scripts/term_usage.py --no-github --out /tmp/term-usage.json  # without GitHub
python3 scripts/usage_table.py /tmp/term-usage.json                   # the table used in the text
```

For question 001 there are four more measurements and two videos, each rerun from the data, and a formal model:

```sh
python3 scripts/arxiv_entries.py --out /tmp/arxiv-entries.json        # M2: every arXiv entry behind six umbrella phrases
python3 scripts/code_senses.py sheet /tmp/arxiv-entries.json > /tmp/kwic.jsonl
python3 scripts/code_senses.py code /tmp/kwic.jsonl --model claude-sonnet-5-5 > /tmp/coder-b.tsv   # needs `claude` signed in
python3 scripts/code_senses.py agree 001-what-is-it-called/data/senses-coder-a-20261210.tsv /tmp/coder-b.tsv
python3 scripts/vendor_docs.py --out /tmp/vendor-docs.json            # M3: vendor documentation snapshot
CHROME=/path/to/chrome-headless-shell python3 scripts/vendor_nav.py --out /tmp/vendor-nav.json   # M3: navigation
python3 scripts/umbrella_candidates.py /tmp/vendor-nav.json > /tmp/umbrella-candidates.tsv      # M3: candidates
python3 scripts/standard_adoption.py --out /tmp/adoption.json         # M4: which agents adopt which standard
python3 scripts/agent_files.py --out /tmp/agent-files.json            # M5: each agent's instruction and settings files
python3 scripts/registry.py check                                    # 001 as one file: agents, their files, halves and standards (registry.md)
python3 scripts/readme_hero.py                                        # the README hero, from the M2 labels
001-what-is-it-called/simulation/layer-lab/render.sh                  # the video of M4 and M5 (Blender, with music)
(cd 001-what-is-it-called/formal && bin="$(sh install-lean.sh)" && export PATH="$bin:$PATH" &&
  lake exe cache get Mathlib.Data.Set.Lattice.Indexed && lake build && python3 -I check.py)   # the formal model
```

For question 002, one measurement (M6) and its coding:

```sh
python3 scripts/parts.py check                                       # 002 as one file: kinds, effects, triggers and the paths the documentation names
python3 002-what-are-the-parts/paper/make_tables.py check            # 002's paper: its table, counts and agreement, from the coded files
python3 scripts/mechanisms.py --out /tmp/m6.json --keep-text /tmp/m6-text   # M6: 19 kinds of mechanism, 27 agents
python3 scripts/code_mechanisms.py sheet /tmp/m6.json > /tmp/m6-sheet.jsonl
python3 scripts/code_mechanisms.py code /tmp/m6-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m6-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_mechanisms.py agree 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv /tmp/m6-coder-b.tsv
python3 scripts/code_mechanisms.py tally 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv   # the table in 002
```

For question 003, one measurement (M7), its coding, and a formal model:

```sh
python3 scripts/compose.py check                                     # 003 as one file: each agent's rule per dimension, its law, and whether a control holds
python3 003-how-do-the-parts-compose/paper/make_tables.py check       # 003's paper: its table, counts and agreement, from the coded files
python3 003-how-do-the-parts-compose/simulation/rule-lab/simulate.py check   # 003's simulation: 10,000 runs of the two rules, against the exact chance
python3 scripts/composition.py --out /tmp/m7.json --keep-text /tmp/m7-text   # M7: 8 dimensions of composition, 27 agents
python3 scripts/code_composition.py sheet /tmp/m7.json 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m7-sheet.jsonl
python3 scripts/code_composition.py code /tmp/m7-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m7-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_composition.py agree 003-how-do-the-parts-compose/data/composition-coded-20261214.tsv /tmp/m7-coder-b.tsv
(cd 003-how-do-the-parts-compose/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)   # the formal model (see its README for the cache)
```

For question 004, one measurement (M8), its coding, and a formal model:

```sh
python3 scripts/portable.py check                                    # 004 as one file: what each agent does with ten items written for another
python3 scripts/portability.py --out /tmp/m8.json --keep-text /tmp/m8-text   # M8: 10 items of portability, 27 agents
python3 scripts/code_portability.py sheet /tmp/m8.json 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m8-sheet.jsonl
python3 scripts/code_portability.py code /tmp/m8-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m8-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_portability.py agree 004-what-is-portable/data/portability-coder-a-20261214.tsv /tmp/m8-coder-b.tsv
(cd 004-what-is-portable/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)   # the formal model (see its README for the cache)
```

For question 005, one measurement (M10, a census of 17 specifications) and its coding; M10 reads M8's kept text to
find which agents name each candidate:

```sh
python3 scripts/standard_table.py check                              # 005 as one file: 17 specifications, what each defines and how many agents support it
python3 scripts/standards.py --out /tmp/m10.json --agents-text /tmp/m8-text --keep-text /tmp/m10-text   # M10
python3 scripts/code_standards.py sheet /tmp/m10.json > /tmp/m10-sheet.jsonl
python3 scripts/code_standards.py code /tmp/m10-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m10-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_standards.py agree 005-who-standardizes-what/data/standards-coder-a-20261214.tsv /tmp/m10-coder-b.tsv
python3 scripts/code_standards.py check 005-who-standardizes-what/data/standards-coded-20261214.tsv /tmp/m10-sheet.jsonl /tmp/m10-text
python3 scripts/code_standards.py adopt-sheet /tmp/m10.json /tmp/m8-text > /tmp/m10-adopt.jsonl
python3 scripts/code_standards.py adopt-code /tmp/m10-adopt.jsonl --model claude-sonnet-5-5 > /tmp/m10-adopt-coder-b.tsv
python3 scripts/code_standards.py adopt-agree 005-who-standardizes-what/data/adoption-coder-a-20261214.tsv /tmp/m10-adopt-coder-b.tsv
```

For question 006, one measurement (M11) that codes M8's and M10's kept text, and a formal model:

```sh
python3 scripts/reach.py check                                       # 006 as one file: whether a rule about a file or a host also holds in the shell
python3 scripts/code_mediation.py sheet agents /tmp/m8-text > /tmp/m11-agents.jsonl          # M11: 4 dimensions, 27 agents
python3 scripts/code_mediation.py sheet proposals /tmp/m10-text > /tmp/m11-proposals.jsonl   # M11: 2 dimensions, 17 specifications
python3 scripts/code_mediation.py code /tmp/m11-agents.jsonl --model claude-sonnet-5-5 > /tmp/m11-agents-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_mediation.py agree 006-what-must-a-standard-guarantee/data/mediation-agents-coder-a-20261214.tsv /tmp/m11-agents-coder-b.tsv
python3 scripts/code_mediation.py check 006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv /tmp/m11-agents.jsonl /tmp/m8-text
(cd 006-what-must-a-standard-guarantee/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)   # the formal model (see its README for the cache)
```

The specifications are coded the same way, from `/tmp/m11-proposals.jsonl` ([006's sources](006-what-must-a-standard-guarantee/sources.md)).

For question 007, the reference code's tests, the formal model, and one measurement (M12) of two agents on Linux:

```sh
(cd 007-the-foundation/reference && python3 -m unittest -v test_foundation)   # needs bubblewrap
(cd 007-the-foundation/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)   # builds 006's model first
python3 scripts/live_channels.py --out /tmp/m12.json --work /tmp/m12-work --reps 5   # needs `claude` and `codex` signed in, and bubblewrap
python3 scripts/live_channels.py summary /tmp/m12.json                              # section 3's tables
```

For question 008, one rule per client that gives every observation, as a file a program can apply. The script also checks what
009 and 012 count from the same observations, and the chain 011 found that is only too long in total:

```sh
python3 scripts/loading.py check                                     # 008 as one file: which instruction files reach six clients
```

For question 010, three of its counts as a file a program can show, checked against the study's summary:

```sh
python3 scripts/followed.py check                                    # 010 as one file: which instruction the agent followed
```

For question E001, the sources and one measurement (M9) with its coding:

```sh
python3 scripts/source_check.py E001-what-kinds-of-enforcement/sources.txt --out /tmp/sources.json --bib /tmp/e001.bib
python3 scripts/enforce_usage.py --out /tmp/m9.json                   # M9: arXiv uses of "enforce" on agents, 2025 and 2026
python3 scripts/code_enforce.py sheet /tmp/m9.json > /tmp/m9-sheet.jsonl
python3 scripts/code_enforce.py code /tmp/m9-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m9-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_enforce.py agree E001-what-kinds-of-enforcement/data/enforce-coder-a-20261214.tsv /tmp/m9-coder-b.tsv
python3 scripts/code_enforce.py share E001-what-kinds-of-enforcement/data/enforce-coded-20261214.tsv   # section 3
```

For question E002, the formal model:

```sh
(cd E002-what-is-an-enforcement/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)
```

For question E003, measurement M13 from its stored codes (a new draw reads the files as they are on the day it runs):

```sh
python3 -I scripts/code_rules.py agree E003-what-are-the-use-cases/data/rules-coder-a-20261214.tsv E003-what-are-the-use-cases/data/rules-coder-b-20261214.tsv
python3 -I scripts/code_rules.py table E003-what-are-the-use-cases/data/rules-coded-20261214.tsv
```

For question E004, measurement M14 and the formal model:

```sh
python3 -I scripts/code_points.py sheet agents /tmp/m8-text > /tmp/m14.jsonl        # M14: 5 points, 27 agents (M8's text)
python3 -I scripts/code_points.py agree E004-which-rules-by-which-mechanism/data/points-coder-a-20261214.tsv E004-which-rules-by-which-mechanism/data/points-coder-b-20261214.tsv
python3 -I scripts/code_points.py table E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv 006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv E003-what-are-the-use-cases/data/rules-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-caps-20261214.tsv
(cd E004-which-rules-by-which-mechanism/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)
```

For question E005, measurement M15 and the formal model:

```sh
python3 -I scripts/code_rewrite.py sheet E003-what-are-the-use-cases/data/rules-coded-20261214.tsv /tmp/m13-sheet.jsonl > /tmp/m15.jsonl
python3 -I scripts/code_rewrite.py agree E005-one-set-of-principles/data/rewrite-coder-a-20261214.tsv E005-one-set-of-principles/data/rewrite-coder-b-20261214.tsv
python3 -I scripts/code_rewrite.py table E005-one-set-of-principles/data/rewrite-coded-20261214.tsv
python3 -I scripts/code_rewrite.py principles E003-what-are-the-use-cases/data/rules-coded-20261214.tsv \
  E005-one-set-of-principles/data/rewrite-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv \
  006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv E004-which-rules-by-which-mechanism/data/points-caps-20261214.tsv
(cd E005-one-set-of-principles/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)
```

For question E006, see the [placement checks](E006-the-foundation/CHECKS.md) and [retry proof](E006-the-foundation/formal/).
The following commands run the reference code's tests, measurement M16, and E004's and E005's counts with the agents'
default caps:

```sh
(cd E006-the-foundation/reference && python3 -I test_enforce.py)
python3 -I scripts/live_release.py --out /tmp/m16.json --work /tmp/m16-work --reps 5   # needs `claude` signed in
python3 -I scripts/live_release.py cap --cap default --out /tmp/m16-cap.json --work /tmp/m16-cap --reps 5
python3 -I scripts/code_points.py table E004-which-rules-by-which-mechanism/data/points-coded-20261214.tsv \
  006-what-must-a-standard-guarantee/data/mediation-agents-coded-20261214.tsv \
  E003-what-are-the-use-cases/data/rules-coded-20261214.tsv E006-the-foundation/data/caps-default-20261214.tsv
```

For E007, run the proof, classification and outcome checks from the study directory.

    (cd E007-from-configuration-to-enforcement && bash check.sh)

The [full replication](E007-from-configuration-to-enforcement/#5-reproduction) also reruns the local Git decisions.

Counts change daily; compare a rerun with the dated file in `data/`, not with a number in the text.

## The questions, in order

Each question is answered from what the one before it established. A question is closed only when its answer cites
primary sources or a measurement that anyone can rerun.

| # | Question | Status |
|---|---|---|
| [001](001-what-is-it-called/) | What is it, physically, and what is it called (or what should it be called)? | answered, 10 Dec 2026 |
| [002](002-what-are-the-parts/) | What are the parts? A taxonomy of the mechanisms across agents, by what each one does to the agent | answered, 13 Dec 2026 |
| [003](003-how-do-the-parts-compose/) | How do the parts compose? Load order, precedence and conflicts, measured per agent | answered, 14 Dec 2026 |
| [004](004-what-is-portable/) | What is already portable today, and what is not? A measured compatibility matrix | answered, 14 Dec 2026 |
| [005](005-who-standardizes-what/) | Who standardizes what today (AAIF, Agent Plugins, vendors), and where are the gaps? | answered, 14 Dec 2026 |
| [006](006-what-must-a-standard-guarantee/) | Is a standard for the whole stack needed? What would it have to guarantee? | answered, 14 Dec 2026 |
| [007](007-the-foundation/) | The foundation: a specification and reference code built from 001 to 006 | answered, 14 Dec 2026 |
| [008](008-behavioral-conformance/) | Which instructions and decisions reach an observed interface? | measured, 15 Dec 2026 |
| [009](009-configuration-equivalence/) | When can a translation preserve what each directory sees? | measured, 15 Dec 2026 |
| [010](010-configuration-effectiveness/) | Does a configuration help deliver working changes? | measured, 15 Dec 2026 |
| [011](011-configuration-evolution/) | What survives edits to a real instruction file? | measured, 15 Dec 2026 |
| [012](012-minimal-configuration/) | Which files suffice now and after a move or deletion? | measured and proved within the model, 15 Dec 2026 |
| 013 | What should the command be called? | registered 22 Dec 2026 and not run: 015 and 017 answer it |
| [014](014-how-does-it-reach-everyone/) | What do people need from configuration, and how should it reach them? | answered, 23 Dec 2026 |
| [015](015-how-should-a-person-meet-it/) | How should a person meet their configuration? Four commands, tested with the real agents | answered, 23 Dec 2026 |
| [016](016-what-should-it-be-built-with/) | What should it be built with? The form, the language, the service and the web app, measured | answered, 23 Dec 2026 |
| [017](017-which-words-and-colours/) | Which words and which colours? The four names and the colours, calculated and proved | answered, 23 Dec 2026 |
| [018](018-better-than-the-labs/) | Where can configurations be better than what the labs already give? | answered, 23 Dec 2026 |
| [019](019-what-is-possible/) | What is possible at all? One law for every agent, also for one that doesn't exist yet | proved, 23 Dec 2026 |
| [020](020-what-is-a-configuration-worth/) | What is a configuration worth? P = 2^(-m), proved and tested on three models | proved and measured, 23 Dec 2026 |
| [021](021-which-forces-act/) | Which forces act on an agent? What it knows, what it can do and what it may do | proved and measured, 23 Dec 2026 |
| [022](022-how-many-bits-does-an-instruction-hold/) | How many bits does a real instruction hold? About 0.1 to 0.2 when the choice is closed | measured, 23 Dec 2026 |
| [023](023-physical-properties/) | What are the physical properties of agent configuration? Two: what goes in, and what comes of the answer. They are the ends of one question to the model, and every harness is one loop | proved and measured, 23 Dec 2026 |
| [024](024-one-form-for-every-file/) | Can one form replace every kind of configuration file? Three parts and five words cover all 549 fields of Claude Code and Codex that change the agent | measured, 23 Dec 2026 |
| [025](025-which-file-holds-the-form/) | Which file should hold the form, and is a new format needed? No. TOML does it with two halves, guidance and controls, and a last line `[end]`. The form is called GAL | proved and measured, 23 Dec 2026 |
| [026](026-where-does-configuration-end/) | Where does configuration end, and where does context begin? Context is what the configuration makes of the history at each step | proved and measured, 23 Dec 2026 |
| [027](027-what-is-possible-at-every-scale/) | How far can configuration be scaled, and what are its limits? From one bit up to any number of agents it is the same two functions | proved and measured, 23 Dec 2026 |
| [028](028-a-better-model-more-agents-or-one-line/) | What replaces one written line: a better model, or more agents? Neither did, on 694 real decisions | measured, 23 Dec 2026 |
| [029](029-is-one-model-better-than-another/) | Is one model better than another? How far it is ahead depends on the file that both of them read. A clear reversal wasn't shown | measured, 23 Dec 2026 |
| [030](030-what-an-agent-is-made-of/) | What is an agent made of, and where does each part belong? It asks the model and the world. Three words are enough, guidance, control and query, in one form and two places | proved and measured, 23 Dec 2026 |
| [031](031-an-agent-made-of-queries/) | What does an agent gain when it is made of queries? In a session of 40 requests the same Claude Code read 9.1 times less and cost a third, with the same results. In one short job it gained less | proved and measured, 24 Dec 2026 |

## After configuration: enforcement

Questions 001 to 007 are about the layer itself. The research that follows them is about enforcement: how a rule that
someone writes for an agent comes to hold on what the agent does. The configuration questions are its stepping stone.
Question 002 found that a control holds only where the harness consults it. Question 003 found that it holds against
everything else added only when it composes by a join, or sits at a rank that nothing added can outrank. The [papers](#papers) bring the results together.

### Which enforcement

*Enforcement* means many things, and they are different problems. A rule written for an agent can be:

1. **delivered**: the file that states it arrives on every machine, unmodified;
2. **loaded**: the harness reads it, at a rank that nothing else can override;
3. **followed**: the model does what the text asks, which no one can guarantee, only measure;
4. **enforced**: what the agent does satisfies the rule on every run, whatever the model generates;
5. **detected**: a breach is found afterwards, in a log, a review or an audit;
6. **upheld by people**: through policy, contract or law.

This research is about the fourth. Its working definition, which [question E002](E002-what-is-an-enforcement/) made formal:

> An **enforcement** of a rule is a mechanism outside the model that makes every run of the agent satisfy the rule,
> whatever the model generates. It blocks or changes the actions that would break the rule before they take effect.

The rule starts as text: a statement of what a person intends, which the model follows only with some probability. The
enforcement is the infrastructure that makes the rule hold: a hook, a permission, a sandbox, a check on a server.
Deciding which mechanism a rule needs may take a model reading the rule, and that is statistical. The guarantee the
mechanism gives must not be. The research looks for one deterministic account that covers every case, even where the
means are statistical.

### Enforcement and governing

GAL's *governing* is meant in Maxwell's sense ([What is GAL?](../../README.md#what-is-gal)): guidance steers, controls
regulate. Enforcement is the regulating half, made exact. A governor is the part of a machine "by means of which the
velocity of the machine is kept nearly uniform, notwithstanding variations in the driving-power or the resistance"
(Maxwell, ["On Governors"](https://doi.org/10.1098/rspl.1867.0055), 1868). An enforcement keeps what an agent does
within a rule, notwithstanding variations in what the model generates. The rule is the set point. The model's output is
the disturbance. The enforcement is the governor.

Before governors, a person watched the engine and moved the throttle by hand. Without enforcement, a person watches the
agent and repeats the rule by hand. Enforcement is what lets a rule be said once.

### The enforcement questions

| # | Question | Status |
|---|---|---|
| [E001](E001-what-kinds-of-enforcement/) | What kinds of enforcement exist? Every sense in use (in computer security, control theory, law and AI agents), each defined, and where the one pursued here sits among them | answered, 14 Dec 2026 |
| [E002](E002-what-is-an-enforcement/) | What is an enforcement, precisely? A formal definition: what it observes, when it acts, what it can do to an action, and what it guarantees | answered, 14 Dec 2026 |
| [E003](E003-what-are-the-use-cases/) | What are all the use cases? Every kind of rule people write for agents, enumerated and measured | answered, 14 Dec 2026 |
| [E004](E004-which-rules-by-which-mechanism/) | Which rules can be enforced, and by which mechanism? A mechanism that sees only what the agent has done so far cannot enforce every rule | answered, 14 Dec 2026 |
| [E005](E005-one-set-of-principles/) | One set of principles for every case: deterministic, with the statistical parts placed where they cannot break the guarantee | answered, 14 Dec 2026 |
| [E006](E006-the-foundation/) | The foundation: a specification and reference code built from E001 to E005 | answered, 14 Dec 2026 |
| [E007](E007-from-configuration-to-enforcement/) | How can a repository instruction become an enforceable rule? | answered, 14 Dec 2026 |
| [E008](E008-preserving-the-requested-change/) | Do binding checks preserve the requested feature? | answered, 14 Dec 2026 |

## Recursive harness improvement

A harness runs the agent loop. It can revise a particular answer, keep a rule that changes later answers, or
change how it proposes subsequent rules. [H001](H001-recursive-harness-improvement/) measures these levels
separately. Its [reading map](H001-recursive-harness-improvement/data/reading-20261214.md) includes primary
work from Microsoft Research, Google Cloud AI Research, Google Research, Google DeepMind and other groups.

| Question | Scope | Evidence |
|---|---|---|
| [H001](H001-recursive-harness-improvement/) | Can the update procedure improve under a fixed external gate? | Search, operator tests and edit history |
| [H002](H002-learning-to-revise/) | Do learned update rules and edit histories transfer to real multi-file repairs? | Paired searches, new replies, archived starting patches and audit sensitivity |
| H003 | What can safely change when a harness selects its own training tasks? | Open |

H002 keeps the programs that can enforce a requirement outside the learner's control. Changes to
the origin of an initial proposal test one part of transfer. A live comparison with a different
review model remains open.

## Method

Claims are labelled by the evidence behind them: a primary source that was read, a measurement that was run, or a
secondary source used only as a lead. Negative and contrary results are kept. The method follows the
[ACM SIGSOFT Empirical Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) where they apply.

For studies 008–012 the protocols, code and dated results travel together. A second
calculation can catch an implementation mistake while sharing the first measurement's
limitations. The independent rechecks are computational. Fresh retrieval, fresh client
execution, repeated scoring and reanalysis of the same rows answer different questions.
Each study identifies the kind of check performed.

## How to cite

See [`CITATION.cff`](../../CITATION.cff) at the root of the repository, or cite a question directly, for example:

> GAL. *001. What is it, and what is it called?* Agent configuration research, 10 December 2026.
> https://github.com/gal-run/gal/tree/main/research/agent-configuration/001-what-is-it-called

## Layout

| Path | What it holds |
|---|---|
| `NNN-*/README.md` | the question, the evidence, the answer, the strongest counter-evidence and what would change it |
| `NNN-*/sources.md` | every paper, specification and documentation page used, with links |
| `NNN-*/references-*.bib` | BibTeX citations for every source, under the keys used in the text |
| `NNN-*/data/` | raw measurements, as produced by the scripts |
| `NNN-*/simulation/` | short videos rendered from the question's data files, one folder each, with their pinned tools |
| `NNN-*/formal/` | the question's formal model in set theory, with its theorems checked in Lean 4 and Mathlib |
| `007-*/spec/`, `007-*/reference/` | the draft specification, and the reference code that implements it, with its tests |
| `ENNN-*/` | the enforcement questions, laid out the same way; `sources.txt` lists the identifiers that `scripts/source_check.py` resolves and turns into `references.bib` |
| `HNNN-*/` | harness studies, protocols, primary reading maps, formal models and logged comparisons |
| `scripts/` | the code that produced the measurements, the citations and the README hero |
| `docs/hero.svg` | the README hero, drawn to scale from the question 001 sense labels by `scripts/readme_hero.py` |
| `logo/` | the project mark, light and dark |

## Related

- The open standards this research measures: [AGENTS.md](https://agents.md/), [Agent Skills](https://agentskills.io/),
  the [Model Context Protocol](https://modelcontextprotocol.io/) and [Agent Plugins](https://agent-plugins.org/).
- Their steward, the [Agentic AI Foundation](https://aaif.io/projects) of the Linux Foundation.
- Every paper and documentation page used by a question is listed in its `sources.md`, for example
  [001](001-what-is-it-called/sources.md).
- The [root README](../../README.md) of this repository.

## Maintainers

Maintained by [GAL](https://gal.run) in [`gal-run/gal`](https://github.com/gal-run/gal). Ask in an issue there; name
`research/agent-configuration` in the title.

## Contributing

Questions, corrections and counter-evidence are welcome as issues in `gal-run/gal`; a counter-example to a claim is the
most useful contribution. A pull request that changes a measurement changes its script and its dated data file
together, and keeps every number in the text traceable to one of them.

## License

- Text, figures and data: [Creative Commons Attribution 4.0](LICENSE-TEXT) (CC BY 4.0). Quotations in the data (snippets
  of vendors' documentation, arXiv titles and abstracts) remain their authors'; the licence covers our selection, coding
  and text.
- Code (`scripts/`, the `.py` and `.sh` files in `NNN-*/simulation/`, and `NNN-*/formal/` except its README):
  [Apache License 2.0](LICENSE).
