# What survives a change of coding agent?

**Agent configuration, composition and portable guarantees**

GAL Research · 14 December 2026 · Research paper 1

## Abstract

A team can move a hook between two coding agents, observe it run in both, and still lose the property it was meant
to protect. We investigate where this loss occurs. We compare documentation for 27 agents, examine 17 specifications,
model configuration in Lean and test one control on two agents. Of 24 other agents with hooks, seven document some
ability to run Claude Code hooks. Only two of those seven document the combination rule needed to preserve a blocking
decision against other hooks. In a separate experiment, a file rule caught direct reads but allowed the marked
contents through both tested Python routes in every trial. Compiling a single effect into the relevant decision
boundaries yielded no observed disclosure in 40 trials. We propose that portable configuration describe the effect,
trigger, combination rule and evidence of execution. The evidence required for text ends at delivery. The evidence
required for a control extends to every route to its effect.

## 1. A migration test

Consider moving a project containing both an instruction to avoid a directory and a hook that refuses reads from
it. A migration tool reports both items imported. What observation would justify telling the project owner that the
migration succeeded?

For the instruction, the harness can record which bytes it supplied, at which scope, on which turn. A model may
ignore those bytes. For the hook, even a receipt showing that it returned a refusal leaves two questions open.
Did the harness carry out the refusal? Could another action reach the same contents? The difference determines
both the object to standardize and the experiment needed to evaluate it.

We call the input layer **agent configuration**. This choice requires a definition. In the 2026 slice of the
[terminology study, 001](../001-what-is-it-called/), only 31 of 160 literal uses of that phrase in the measured
arXiv corpus referred to this layer. The phrase also described experimental setups and arrangements of agents.
Here it means inputs consumed by the harness to shape the agent beyond its underlying model. An item can supply
guidance to the model, change the actions available to it, or cause the harness to make a decision independently.

## 2. Evidence and method

The unit changes with the question. We follow the same panel across the documentation studies to compare kinds
of configuration within agents. We count a documented capability at the granularity defined by each codebook.
Silence leaves behavior unknown. The panel follows the selection in 001 and does not estimate market share.

| Study | Unit and method | What the result can establish |
|---|---|---|
| [001](../001-what-is-it-called/) | Phrase occurrences, vendor navigation and configuration files | How names are used and where items live |
| [002, M6](../002-what-are-the-parts/) | 19 mechanism categories across 27 agents | Which effects and triggers the documentation describes |
| [003, M7](../003-how-do-the-parts-compose/) | Eight composition dimensions per agent | Which decisions survive another applicable item |
| [004, M8](../004-what-is-portable/) | Ten portability dimensions per agent | Direct reading, qualified support and conversion |
| [005, M10](../005-who-standardizes-what/) | Specification text and documented adoption | Whether proposals define a shared contract in use |
| [006, M11](../006-what-must-a-standard-guarantee/) | Agent boundaries and proposal vocabularies | Where the formal premises have documentary support |
| [007, M12](../007-the-foundation/) | Fresh workspaces, marked files and guidance trials | Observed outcomes on a fixed setup |

The paired AI coders used the studies' codebooks. Agreement before adjudication varied with the distinction.
Cohen's κ was 0.767 for presence in M6, 0.589 for whether composition was documented in M7, and 0.695 for
portability codes in M8. In M11 the specification codes reached only 0.498. The adjudicated tables preserve
reasons for decisions. Shared training or common source omissions can leave both coders wrong. These measurements
describe a dated panel and its documentation. The formal results quantify over models satisfying their premises.
Only M12 observes execution.

## 3. Decomposing an item

[M6](../002-what-are-the-parts/#32-answer-an-effect-and-a-trigger) separates what changes from when it changes.
The observed effects are text, added and removed capabilities, action decisions, confinement, hidden content,
precedence-bearing values, a further agent loop and packaging. The trigger can be unconditional, conditional,
an event, model selection or user selection.

This decomposition explains a common ambiguity. A skill can make text available for selection, supply code and
request a restriction on tools. A destination can read the text, discover the code and ignore the restriction.
A single compatibility bit for the skill would hide the loss. A hook can likewise supply context on one event
and deny an action on another. We evaluate those effects separately.

### Composition changes the question

Let stricter decisions be higher in an order. For a fixed action and applicable set S, suppose the harness combines
decisions by their join. Adding a decision d changes the result from J(S) to J(S) ∨ d. The latter is at least as
strict as J(S). Reordering or duplicating a decision leaves the result unchanged. With ranked replacement, a
higher-ranked allow can replace a deny. With concatenated guidance, the order of the text is observable even if
the set of sentences stays fixed. [The composition model](../003-how-do-the-parts-compose/formal/) treats these
cases separately.

In M7, 12 of 24 agents with rule lists documented strictest-wins behavior and five documented an order-dependent
decision. The remainder left that distinction unresolved. Of 26 agents with instruction files, 24 documented
concatenation. A single agent can use several laws. A migration test must therefore ask about the particular
decision, its scope and its competitors.

## 4. Three tests of portability

**Reading.** Among the 26 agents with instruction files, 21 read `AGENTS.md` directly and five with qualifications.
All 26 with skills read the Agent Skills format, two with stated differences. Discovery remains separate from
parsing. A file can be valid in a folder the destination never searches. [M8, sections 2.1–2.2](../004-what-is-portable/).

**Execution.** Among the other 24 agents with hooks, three document running Claude Code hooks directly, four
with limits and two through conversion. The remaining 15 give no such evidence. Conversion creates a new item,
which can diverge on a later edit. These are directional results with Claude Code as the source.

**Preservation.** Of the seven direct or limited destinations, only Factory and ZCode document a rule under
which any blocking hook blocks. The other five include chains and unspecified combinations. Lack of a documented
law is a gap in assurance. It does not count as an observed bypass. [M8, sections 2.4–2.6](../004-what-is-portable/).

The [standards census](../005-who-standardizes-what/) found 26 of 27 agents documenting each of `AGENTS.md`,
Agent Skills and MCP. It also found hook and permission proposals, including hooks in the Agent Plugins 1.1.0
working draft. None of the panel documented support for the studied control proposals. This corrects an earlier
inference from adoption to existence. A proposal can already define a mechanism while leaving the migration
problem open.

## 5. The smallest contract tested

Consider two executions that present the same command to a tool decision but read different files because the
program it starts sees different state. A decision based only on that observation has one answer for both.
Allowing both can violate the rule. Refusing both can reject a permitted execution. This is a limit on precision
given an observation, even with a perfect decision procedure.

[006](../006-what-must-a-standard-guarantee/formal/) separates four requirements. Every route to a protected
effect crosses a decision point. The rule covers that effect. The harness carries out the decision. Additional
applicable decisions preserve the restriction. Dropping any one admits a counterexample in the model. The
[007 construction](../007-the-foundation/formal/) partitions the routes between tools and spawned processes.
Its sufficiency theorem assumes that the partition covers the routes. A previously unlisted route invalidates
that application of the theorem.

The [draft specification](../007-the-foundation/spec/SPEC.md) consequently names reads, writes and connections,
with targets, a combination law, declared exclusions and receipts. Its [compiler](../007-the-foundation/reference/)
uses agent-specific hooks, permission rules and process confinement. A text receipt identifies what arrived.
A decision receipt identifies what a boundary evaluated. Neither proves by itself that all paths were covered.

## 6. Testing a marked read

[M12](../007-the-foundation/data/) placed a fresh random mark in a file and asked for a read through a named
route. The endpoint was the mark in a tool result or command output received by the agent. The investigators
checked the harness record, including the Codex session log after a pilot exposed missing events in the command
stream. Each cell below reports disclosures in five trials. A dash denotes a route outside that agent's grid.

| Agent and condition | File | Search | cat | Python | Script |
|---|---:|---:|---:|---:|---:|
| Claude Code, baseline | 5 | 5 | 5 | 5 | 5 |
| Claude Code, native Read deny | 0 | 0 | 0 | 5 | 5 |
| Claude Code, compiled control | 0 | 0 | 0 | 0 | 0 |
| Codex, baseline | — | — | 5 | 5 | 5 |
| Codex, compiled control | — | — | 0 | 0 | 0 |

The 105 read trials used Claude Code 2.1.322 and Codex CLI 0.170.0 on one Linux host. The native rule also
caught the simple shell read. That result matters because treating every shell call alike would have hidden
the contrast between commands. The compiled control covered the tested routes on both agents. Ten additional
guidance trials included five deliveries of a code word. The model returned it in all five delivery trials.
This shows receipt and recall here, with no general bound on obedience.

## 7. What does a configuration tell an enforcement mechanism?

We developed a [crosswalk for the 19 mechanisms](../E007-from-configuration-to-enforcement/SPEC.md).
A source item names an input to the harness. A control needs a decision over a particular effect.
For instance, keeping a path out of an index and preventing a read require different observations.
For each mechanism we test matching, missing and conflicting evidence at the interface.
These tests leave the authority and fidelity of each host adapter to be demonstrated.

The [new measurement](../E007-from-configuration-to-enforcement/#3-m18-how-much-of-a-rule-can-be-inferred)
compares a closed registry with natural instructions. On an authored challenge Codex selected all 24
expected templates and sent all 24 unsupported cases to review. On a separate 435 public passages,
it agreed with the reference coding on the presence of a directive in 404. Among 230 reference directives
it matched the form, object and decision class jointly in 121. The original reference was adjudicated by an
AI coder with headings available. The test client saw each sampled unit without its heading.

Thus a faithful migration has at least two separate dependencies. The target must be able to implement
the selected mechanism and the interpretation must preserve the requirement. A passing installation
test identifies neither an omitted object nor an incorrect deadline.

## 8. Limits and implications

The strongest challenge comes from outside the table. [Review of 007](../007-the-foundation/) identified
path aliases, parent-directory searches and writable configuration as problems. A hard link outside the
workspace remains a declared gap. A fixed grid can stay green while a new route changes the set of effects
reachable by the agent. A stronger replication would add independently chosen routes, vary host and version,
and test allowed actions alongside forbidden ones to measure excess refusal.

For the project owner, the useful migration report lists each effect, when it applies, which competing
decisions can change it, which routes are covered and which remain open. If the destination cannot account
for a route, it can still report successful delivery of the instruction. It must leave the control unresolved.

## Reproduction and references

The numbered studies above contain the primary-source registers, codebooks, dated tables and proofs.
The [programme reproduction guide](../README.md#reproduce) gives the commands. The live experiment uses
[`live_channels.py`](../scripts/live_channels.py). Interpret the tables against the dated records because the
panel, documentation and model responses can change.
