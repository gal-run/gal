# E003. What are all the use cases?

*Answered 14 December 2026. Measurement M13: [data/](data/). Sources: [sources.md](sources.md).*

## The question

The enforcement research asks for a precise definition of enforcement, then a check of every use case, so that one
deterministic view covers all of them. [E002](../E002-what-is-an-enforcement/) gave the definition. E003 asks:

- what kinds of rule people actually write for agents;
- how often each kind occurs;
- where each kind falls in E002's terms.

Two studies have already counted what agent context files contain:

- Chatlatanagulchai et al. (arXiv 2511.12884) classified 2,303 files into sixteen topics.
- *Guardrails Beat Guidance* (arXiv 2604.11088) split 25,532 rules into six categories. It found that the rules which
  helped an agent on their own were negative constraints.

Both classify rules by what they are about. E003 classifies them by what enforcing them would take:
- what a run that breaks the rule looks like;
- what a mechanism would have to see;
- whether a program could decide it.

## 1. Measurement M13

### 1.1 The sample

- **Frame.** M13 uses the 2,303 files of 2511.12884's replication package. These are every CLAUDE.md, AGENTS.md and
  .github/copilot-instructions.md in the root of 1,925 repositories that have at least five stars and where agentic
  coding tools contribute (the AIDev dataset). Adopting a published frame makes the sample comparable with that study,
  and means this research did not choose the frame.
- **Files.** The frame's files of each kind were put in a fixed random order (seed `E003-20261214`) and read in that
  order until fifty had been read. Each was read at the last commit that changed it. Reaching 150 files took 200 tries.
  The 50 passed over were:
  - 28 files deleted since the frame was made, 16 of them copilot-instructions.md;
  - 14 files with fewer than three units;
  - 6 repositories that were gone or private;
  - 2 paths with no commit on the default branch.
- **Units.** Each file was split into units by a fixed procedure:
  - one unit per list item, and one per sentence of other prose;
  - code blocks, tables, HTML comments, front matter and headings left out;
  - units of at least twenty characters and three words kept.

  The median file has 46.5 units. Three units were drawn from each file at random, with a seed fixed by the file's
  hash, so 450 units in all.
- **What is published.** The repositories, paths, commits and unit positions, but not the units' text:
  [`scripts/rule_units.py`](../scripts/rule_units.py) rebuilds it from the commits.

### 1.2 The codes

Each unit got five codes ([codebook](../scripts/codebook-rules.md)):

1. **Rule or information.** Does the unit tell the agent what to do, or only inform?
2. **Topic.** One of 2511.12884's sixteen categories, applied to one unit rather than to a whole file.
3. **Form.** What a run that breaks the rule looks like:
   - `S`: something happens that must not;
   - `B`: an event happens without what must come before or after it;
   - `P`: something the agent produced lacks a property;
   - `L`: something never happens, and the rule names no event;
   - `M`: nothing shows the breach, because the rule is about how the agent thinks.
4. **Object.** What a mechanism would have to see to tell whether the rule was kept:
   - `C`: the commands and tools the agent runs;
   - `F`: what it writes into files;
   - `A`: what it reads or reaches;
   - `H`: what enters the repository's shared history;
   - `U`: what it says to the person;
   - `N`: none of these.
5. **Decision.** Could a program decide the rule from that object with no model or person (`E`, exact)? Or does it
   take judgement (`J`)?

### 1.3 The coders and their agreement

- **Coder A** is the AI assistant conducting the study.
- **Coder B** is Claude Sonnet 5.5, run blind by [`scripts/code_rules.py`](../scripts/code_rules.py) through Claude
  Code 2.1.322 with no tools, settings or files. It ran in three passes:
  1. All 450 units, in batches of thirty.
  2. The 125 rows whose answers did not parse, in batches of ten.
  3. The 27 still missing, with the answer format restated: every row has a topic, and no row repeats its label.

  The codes are the model's. Only the format of its answer was fixed.

Agreement between the coders, as Cohen's kappa:

| Code | Rows | Agreement | Kappa |
|---|---|---|---|
| rule or information | 450 | 95.3% | 0.91 |
| topic | 450 | 83.1% | 0.81 |
| form | 220 | 87.3% | 0.78 |
| object | 220 | 90.5% | 0.85 |
| decision | 220 | 84.5% | 0.69 |

Form, object and decision are compared on the 220 rows both coders called rules.

- **Disagreements.** 143 rows differed on at least one code, 60 of them on topic alone. The study's author settled
  each by reading the unit and its headings again. In two rows the settled code was one neither coder gave.
- **Settlement rules.** Three readings came out of the settling and were added to the codebook:
  - a unit with several requirements needs judgement if any of them does;
  - a step that fixes where the agent's work goes is a rule;
  - a permission is not.

The decision code is the least reliable of the five, at kappa 0.69. Section 4.4 returns to this.

## 2. What people write

### 2.1 Half the text is rules

Of the 450 units, **236 are rules (52.4%**; 95% interval 46.9% to 58.0%, resampling whole files). The rest inform:
- what the project is;
- where things are;
- what a command does.

The intervals below resample whole files, because three units come from each.

### 2.2 What breaking a rule looks like, and what shows it

| Form | Rules | Share |
|---|---|---|
| `P` a property of what the agent produces | 149 | 63.1% |
| `B` before or after an event | 37 | 15.7% |
| `S` something must not happen | 31 | 13.1% |
| `M` how the agent thinks | 13 | 5.5% |
| `L` something must happen, with no event | 6 | 2.5% |

| Object | Rules | Share |
|---|---|---|
| `F` files written | 136 | 57.6% |
| `H` the repository's history | 41 | 17.4% |
| `C` commands and tools | 32 | 13.6% |
| `N` nothing visible | 14 | 5.9% |
| `U` the reply to the person | 8 | 3.4% |
| `A` what is read or reached | 5 | 2.1% |

**105 rules (44.5%) can be decided exactly. 131 (55.5%) need judgement.**

Most rules are about what the agent writes into files: style, structure, names, tests, documentation. A smaller share
is about what enters the history (commit messages, branches, checks before a merge), and a smaller one still about
commands, such as which package manager to run. Rules about what the agent reads or reaches are rare: five, among
them "Read these files before working" and "Routine checks and builds should remain offline after bootstrap".

### 2.3 The five groups

Section 3 groups the cells by what E002 proves about them:

| Group | Rules | Share | 95% interval |
|---|---|---|---|
| **Exact**: something must or must not happen, or a property, that a program can decide from a visible object | 102 | 43.2% | 35.4% to 50.4% |
| **Exact, about the reply** | 2 | 0.8% | 0.0% to 2.2% |
| **Judged**: visible, but deciding it needs judgement | 113 | 47.9% | 40.7% to 55.6% |
| **No event**: something must happen, and no event is named | 5 | 2.1% | 0.4% to 4.1% |
| **Not visible**: about how the agent thinks, or nothing shows it | 14 | 5.9% | 2.9% to 9.5% |

The exact rules are about:
- files, 55 rules ("Use single quotes for strings");
- the history, 25 ("Use Conventional Commits format", "NEVER use `git push --force` on the main branch");
- commands, 18 ("NEVER CANCEL - Set timeout to 30+ minutes");
- access, 4.

The judged rules are mostly properties of code ("Keep functions focused and testable", "Prioritize readability over
cleverness"). Some leave the scope to judgement: one asks to avoid adding external dependencies "when feasible".

**The gap between what people write and what can be enforced exactly is not visibility but judgement.** Only 5.9% of
rules concern something nothing on the action path shows. 47.9% are visible in what the agent does, but deciding them
needs a model or a person.

### 2.4 By kind of file and by topic

| File | Rules | Exact | Judged, no event or not visible |
|---|---|---|---|
| CLAUDE.md | 60 | 22 | 38 (63%) |
| AGENTS.md | 90 | 35 | 55 (61%) |
| copilot-instructions.md | 86 | 47 | 39 (45%) |

Topics differ more than files do:

- **Mostly rules, and many exact.**
  - Implementation details: 56 rules, 32 of them exact.
  - Testing: 25, 16 exact.
  - Development process: 34, 15 exact.
  - Build and run: 19, 12 exact.
- **Rules about the agent's own behaviour** (topic AI integration): 24, only 2 of them exact.
- **Almost all information.**
  - Architecture: 86 units, 17 rules.
  - System overview: 33 units, no rules.

### 2.5 Is every case here?

The cells are exhaustive by construction. Form, object and decision allow 45 cells: the forms `S`, `B`, `P` and `L`
with any of five visible objects, either decided or judged, or with no visible object, and the form `M` with none.
Every rule falls in one.

- **Seen.** The sample filled 26 of the 45.
- **Not seen.** The 19 cells never seen are combinations such as a property of what the agent reads (`PA`), a rule
  about the reply with no event (`LU`), or a must-not about the reply (`SU`). Each is possible. None occurred among
  236 rules.
- **Saturation.** Taking the rules in a fixed random order, the second half added four cells to the first half's.
  Each has at most two rules: `BUJ`, `LCE`, `LCJ`, `LNJ`. The common kinds were all present in the first half. Rare
  kinds were still appearing.

A larger sample would find more of the rare cells, but it cannot find a cell outside the 45. What E002 says about each
cell does not depend on how often it occurs.

## 3. Every case, and what E002 says of it

What the theorems of E002 say about each group:

| Group | What E002 proves | So the rule can be |
|---|---|---|
| **Exact** (`S`, `P` or `B`; object `C`, `F`, `A` or `H`; decided `E`) | A mechanism that sees the object and can suppress enforces the rule exactly (`safety_exact`; `anchored_to_a_controlled_event` for `B`). This holds if every action that can break the rule passes through the mechanism (`uncontrolled_action_breaks`) and the agent cannot switch it off (`reconfigurable_guarantees_nothing_after`) | **enforced**, exactly |
| **Exact, about the reply** | The reply ends a turn. A mechanism that controls the end can suppress it until the property holds | **enforced**, where the end of the turn is controlled |
| **Judged** (`S`, `P` or `B`; a visible object; decided `J`) | No exact mechanism exists. A judging part inside the guarantee may only tighten (`advisor_may_only_tighten`), so it refuses some actions that keep the rule | **filtered**, with false refusals, or **made exact** by writing the rule precisely, or **measured** afterwards |
| **No event** (`L`) | No mechanism enforces that something happens (`must_happen_unenforceable`). Anchored to an event a mechanism controls, the rule becomes a `B` rule | **enforced once anchored**, otherwise measured |
| **Not visible** (`M`, or object `N`) | Nothing on the action path shows it. Text alone guarantees nothing a run can break (`text_alone_guarantees_only_tautologies`) | **followed** only |

An earlier design note of this company sorted rules into four classes:
- decided at the action;
- enforced only at an operating-system boundary;
- checkable at the merge;
- measurable only, never claimed as enforced.

The groups make those classes exact:

| Class | Cells | Rules |
|---|---|---|
| decided at the action | exact, object `C` | 18 (7.6%) |
| only at an operating-system boundary | exact, object `A` | 4 (1.7%) |
| checkable at the merge | exact, object `F` or `H` | 80 (33.9%) |
| measurable only | judged, no event, not visible | 132 (55.9%) |

The two exact rules about the reply fall in none of the four. A rule about files is checkable at the merge, and also
at the tool call when every write goes through a tool the mechanism controls. Where each object can be seen in each
agent is E004's question.

## 4. Answer

### 4.1 What an answer must do

An answer must:
- name every kind of rule, so that no case is left out;
- say how often each kind is written;
- say, for each kind, what E002 allows: exact enforcement, enforcement with a judging part, enforcement once
  anchored, or none.

### 4.2 Answer: every rule is one of 45 cases. Two in five can be enforced exactly; half need judgement

Every rule written for an agent falls in one of 45 cases, fixed by three questions:

1. What does a run that breaks it look like?
2. What would a mechanism have to see?
3. Can a program decide it from that?

E002 settles each case:
- **Exact cases** can be enforced exactly, by a mechanism that sees their object and can suppress what breaks them.
- **Judged cases** can be enforced only with a judging part that may refuse good actions, or after the rule is
  rewritten so that a program can decide it.
- **Cases with no event** can be enforced once anchored to an event a mechanism controls.
- **Cases with nothing visible** can only be followed.

In 150 context files drawn at random from a published frame:
- half the text was rules;
- 44% of those rules were exact and visible in what the agent does (102 general, 2 about the reply);
- 48% were visible but needed judgement;
- 2% named nothing to anchor to;
- 6% concerned nothing a mechanism can see.

The exact rules are mostly about files (55), the history (25) and commands (18).

### 4.3 What is measured, and what is argued

**Measured** on 450 units from 150 files, coded by two coders with kappa 0.69 to 0.91:
- the shares of rules;
- the shares of each form, object and decision;
- the shares of each group.

**Argued:**
- that the 45 cells are all the cases;
- what E002's theorems imply for each group.

The theorems are proved, but whether a real agent has a mechanism that sees each object is E004's question.

### 4.4 Strongest evidence against

- **Judgement, the deciding code, is the least reliable.** Its kappa is 0.69. On the 220 rows both coders called
  rules, coder A found 44.5% exact and coder B 46.4%. Their totals are close, but they disagreed on 34 of those rows,
  in both directions. Where a rule falls between exact and judged rests on a reading that two careful coders make
  differently for 15% of rules.
- **"Exact" is a claim about what a program could check, not about what any program checks.** A rule like "Follow
  PEP 8" is exact because a linter decides it. A rule that needs a check no one has written was coded judged, such as
  one requiring that all API responses be typed through one file. Section 4.5 says which way this could move.
- **The frame is from 2025, from repositories with five stars or more.** Files written since, private repositories,
  and rules in other places are not in it:
  - user-level files;
  - settings and permission rules;
  - organization policies;
  - skills.

  Of the 200 files tried, 28 had been deleted since the frame was made.
- **Units are not rules one to one.** A list item can hold several rules, and a rule can span sentences. Units with
  several requirements were coded judged if any part needed judgement, which lowers the exact share.
- **The coders are both models.** Coder A is also the author of the codebook. The topic codes, adapted from
  2511.12884, are applied to units rather than files, so they are not comparable with that study's figures.

### 4.5 What would change this answer

- **A case outside the 45.** That would be a rule whose breach is not an action, an event without its precondition,
  a property of an output, an absence, or nothing visible.
- **Rewriting judged rules precisely.** Many judged rules leave a threshold unstated: *keep functions small*,
  *concise*, *when feasible*. If authors wrote them with the threshold, they would move to the exact group. How many
  could move is not measured here.
- **A different frame.** Rules written by organizations, in user-level files, or for agents outside coding could have
  different shares. The cells, and what E002 says of each, would stay the same.

## 5. What this means for the next questions

- **E004 (which rules, by which mechanism).** For each object, E004 asks which point in each agent sees it, and
  whether it can suppress:
  - commands are seen at the tool call;
  - files at the tool call and the process;
  - access at the process;
  - the history at the merge;
  - the reply at the end of the turn.

  The 102 exact rules are enforceable wherever their object is seen and mediated.
- **E005 (one set of principles).** E005 starts from the judged group, half of what people write. A statistical part
  can be inside a guarantee only on the side that tightens (E002, section 2.4). So the principle for those rules is a
  choice:
  - make the rule exact;
  - accept false refusals;
  - or measure the rule instead of enforcing it.

## Limitations

- The coders are the study's assistant and one model, and the assistant wrote the codebook.
- The frame covers three file names in public repositories. Rules in settings, hooks, skills and organization policies
  are not sampled.
- The text of the units is not published, because the frame's package has no license. It is rebuilt from the pinned
  commits, so a deleted or rewritten repository makes its units unavailable.

## Reproduce

```sh
cd research/agent-configuration
# the frame: datasets/original/*.csv of the package named in sources.md, at its commit, in FRAME
python3 -I scripts/rule_units.py sample FRAME CACHE --per-kind 50 > /tmp/m13.json        # needs gh, read only
python3 -I scripts/rule_units.py sheet E003-what-are-the-use-cases/data/rules-sample-20261214.json CACHE > /tmp/m13-sheet.jsonl
python3 -I scripts/code_rules.py code /tmp/m13-sheet.jsonl --model claude-sonnet-5-5 --batch 10 > /tmp/m13-b.tsv
python3 -I scripts/code_rules.py agree E003-what-are-the-use-cases/data/rules-coder-a-20261214.tsv E003-what-are-the-use-cases/data/rules-coder-b-20261214.tsv
python3 -I scripts/code_rules.py table E003-what-are-the-use-cases/data/rules-coded-20261214.tsv
```

A new draw reads the files as they are on the day it runs. To rebuild these exact units, the sheet needs the cached
files at the commits in the measurement file.
