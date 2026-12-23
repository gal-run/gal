# What survives a change of coding agent?

**Agent configuration, composition and portable guarantees**

GAL Research · 15 December 2026, revised 23 December 2026 · Research paper 1

## Abstract

A team can move a hook between two coding agents, observe it run in both, and still lose the property it was
meant to protect. We investigate where this loss occurs. We compare documentation for 27 agents, examine 17
specifications, model configuration in Lean and test one control on two agents. Of 24 other agents with hooks,
seven document some ability to run Claude Code hooks. Only two of those seven document the combination rule
needed to preserve a blocking decision against other hooks. In a separate experiment, a file rule caught
direct reads but allowed the marked contents through both tested Python routes in every trial. Compiling a
single effect into the relevant decision boundaries yielded no observed disclosure in 40 trials. Later
versions of both agents gave the same counts. We propose that portable configuration describe the effect,
trigger, combination rule and evidence of execution. The evidence required for text ends at delivery. The
evidence required for a control extends to every route to its effect.

We now observe six client profiles directly. One layout separates four patterns of instruction
selection. Copying files preserves all observed readings in 1,352 of 3,840 directional cases.
Further experiments ask when omissions change later behavior and what a submitted change
actually achieves. On 86 paired issues, a single convention changed successful deliveries
from 30 to 68. After normalizing the replies, 67 and 68 proposals passed all selected tests.
The two comparisons distinguish conformity to a receiver's requirement from correctness
on its software tests.

Finally we ask who needs help with configuration and how it should travel. Of 320 problem reports, 87 concern
configuration. The two largest groups say that an item was not loaded or a rule was not enforced. A rule set by an
administrator with the vendor's own mechanism still let Python read the protected file in five of five trials.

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
| [008, M40–41](../008-behavioral-conformance/) | Ordered markers and inert decisions | What appears at each measured interface |
| [009, M42–43](../009-configuration-equivalence/) | All directional translations on the finite family | Which choices preserve each reading |
| [010, M44–46](../010-configuration-effectiveness/) | 754 replies on 86 of 92 scheduled issues | Differences in format, tests and joint delivery |
| [011, M47](../011-configuration-evolution/) | Public histories of 100 root files | Textual change and ancestor length |
| [012, M48–49](../012-minimal-configuration/) | 8,064 layout and reader-group pairs | Minimal subsets under a specified set of future changes |
| [014](../014-how-does-it-reach-everyone/) | 125 live trials, 320 reports, 60 organisations and 779 projects | What people report, and where a rule can be delivered |

The paired AI coders used the studies' codebooks. Agreement before adjudication varied with the distinction.
Cohen's κ was 0.767 for presence in M6, 0.589 for whether composition was documented in M7, and 0.695 for
portability codes in M8. In M11 the specification codes reached only 0.498. The adjudicated tables preserve
reasons for decisions. Shared training or common source omissions can leave both coders wrong. These measurements
describe a dated panel and its documentation. The formal results quantify over models satisfying their premises.
Among 001 to 007, only M12 observes execution.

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

On 23 December 2026 we repeated the read trials on the same host and models with Claude Code 2.1.357, Codex CLI
0.179.0 and [our own library](../../../products/gal/enforcement/) in place of the reference compiler. The library
uses each agent's own sandbox. Every condition we repeated gave the same counts. Claude Code's native rule let
Python and the script through in 10 of 10 trials, and with the library none of 25 trials disclosed the mark. Codex
disclosed it in 15 of 15 trials without a rule and in none of 15 with one. We did not repeat Claude Code without a
rule. Two further tests asked whether a shell command can remove the rule itself. With the native rule alone, a
command rewrote the settings that held it and moved the folder out of its reach, in five of five trials each. With
the library neither worked. Codex saw the global instructions of our own computer in these runs, which a clean
installation would not have.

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

## 8. A two-file test of six clients

Consider a root `CLAUDE.md` and a local `AGENTS.override.md` in `src/sample`.
Give the two files distinct markers and start at `src/sample`. Pi returned both, in
that order. OpenHands returned only the root marker. Codex returned only the local
one. Kimi, Vibe and Gemini configured to include `AGENTS.md` returned neither.
[008](../008-behavioral-conformance/) records the first assembled Codex request and
five different shipped library interfaces. It also records the default Gemini mode and
an earlier Codex version separately.

The distinction persists across a larger comparison. These four groups are exactly
the classes obtained from all 128 subsets of seven sites and four working directories.
One query separates the classes in 16 ways. Expanding the probes to long files,
a changed directory name and a client-specific filename splits the three-way tie.
Equivalence depends on the queries we allowed ourselves to ask.

An importer should test its translation from every required directory. Across the
30 directed pairs of distinct profiles and 128 source layouts, [009](../009-configuration-equivalence/)
found 1,352 successes by copying. Permitting a different filename in the same
directory, without losing any files, raised this to 2,413. Permitting omissions
raised it to 2,847. The remaining 993 require something beyond the specified
transformations. A second enumeration agreed on every case. We materialized 867
distinct renamed layouts from the selected solutions and checked all 3,468 readings.

## 9. What a project will need tomorrow

The smallest set of files sufficient today can be too small after an edit.
A colocated ordinary file hidden by a Codex override can become the only visible
file after the override is removed. In [012](../012-minimal-configuration/) we
compared the complete and reduced trees under identical changes. We used all
63 nonempty groups of the six profiles. Across 8,064 group and layout pairs,
1,032 current four-directory minima first failed after one deletion, and 308 more
after two. Of the minima computed for the leaf alone, 992 lost an observation
somewhere else. The formal result states when the union of potentially visible
files suffices. Its hypotheses can fail outside the measured family.

We also followed [100 pinned instruction paths](../011-configuration-evolution/)
through up to 20 path revisions each. A second retrieval confirmed 792 document
digests and four gaps. Among the 77 complete multi-revision paths, the median
of within-path adjacent line retention was 97.87%. The median retention from
first to last document was 78.72%. Lines can be reworded without changing policy.
These numbers quantify textual turnover. In the 99 complete repository trees,
five chains of ordinary `AGENTS.md` documents exceeded 32,768 bytes. One did so
even though each file fit individually. Actual consumption depends on the client,
its project root and its settings.

## 10. Delivery and software tests

[010](../010-configuration-effectiveness/) uses a constructed submission rule
and existing software tests. We assigned one of two JSON keys to each of 92
localized issues from nine projects. Each key wraps the same edit representation.
A common prompt describes both options and asks for the repository convention.
An independent receiver checks the assigned key and executes the selected software
tests. It also scores the normalized proposal when the model chose the other key.
The client had numbered source ranges, the issue description and no tools.

We scheduled 824 requests using Codex CLI 0.177.4 with GPT-6.3 Astra at medium
effort. Seven conditions were assigned to all 92 issues and five more to a fixed
subset of 36. A host interruption and a client error on the recovery attempt
left 754 replies. We retained 85 complete issues and nine replies for a further
issue. Six issues, including the only Flask case, contributed no replies.
The primary comparison has 86 pairs across eight projects.

Rule wins on delivery if its reply uses the current key and passes all selected
tests, while Blank fails one or both requirements. A loss
is the reverse.

| Outcome, out of 86 | Rule | Blank | Rule wins | Ties | Rule losses |
|---|---:|---:|---:|---:|---:|
| Current key | 86 | 40 | 46 | 40 | 0 |
| Normalized tests | 68 | 67 | 3 | 81 | 2 |
| Delivery | 68 | 30 | 40 | 44 | 2 |

Blank returned the first key named by the prompt on all 86 issues. Rule used the
assigned key throughout. When the assigned key appeared first, both arms delivered
30 of 40 proposals. On the other 46 issues Rule delivered 38 and Blank none. The
[paired records](../010-configuration-effectiveness/data/transitions-20261215.json)
identify 24 delivery wins with identical normalized edits. The net change of
38 consists of one extra normalized pass and 37 fewer passing proposals lost
to the wrong key.

The [bounds on all 92 assigned issues](../010-configuration-effectiveness/data/bounds-20261215.json)
retain every observed score and vary the missing outcomes. The net delivery gain
ranges from 32 to 44. The difference in normalized passes ranges from −5 to +7.
These ranges apply to the fixed frame. They give no population confidence interval.

Choosing the key affects the joint outcome by construction. The normalized test row
addresses the separate question of software performance. An earlier dependency set
failed ten original-versus-reference calibrations. We retained these observations,
checked every issue with the qualified dependency set and scored the same replies
again. The [replication guide](../010-configuration-effectiveness/REPRODUCE.md)
separates the public controls from the private generated changes.

This is a localized editing task on reused public issues. The exchange convention
is artificial and the reference diff determined the displayed source ranges.
The selected tests and one requested model cannot establish general coding ability.
The rate of adherence to other instructions remains an empirical question.

## 11. Who needs this, and how should it travel?

The studies so far say what configuration is. [014](../014-how-does-it-reach-everyone/) asks what people need from it. It was registered before
measuring and answers 25 questions. We give all of them here, because a reader who builds something will ask the same ones.

### What people report

We drew 20 reports from each of 16 agents' public trackers. 87 of the 320 are about configuration. Weighting each tracker equally, 30% of these say that
a file, hook, skill or setting was not loaded (95% interval 16 to 46%). Another 20% say that a rule was not enforced (9 to 32%). The intervals overlap, so
no single problem leads. Moving from another agent accounts for 11%, and sharing with a team for 2%. Trackers of agents may miss what teams
discuss elsewhere.

### Where a rule can be delivered

An administrator can set rules that a project can't change. We tested what they do in 80 reads on one Linux host. Each number counts
disclosures in five trials.

| Set by the administrator | Set in the project | File tool | Python |
|---|---|---:|---:|
| The vendor's rule | allows the file | 0 | 5 |
| "Only managed rules count" | the vendor's rule | 5 | 5 |
| "Only managed rules count" | our library's rule | 5 | 0 |
| Our library's rule and sandbox | nothing | 0 | 0 |
| Claude Code's rule, agent is Codex | nothing | — | 5 |
| Our library's rule, for Codex | nothing | — | 0 |
| Nothing | the vendor's rule, in a plugin | 5 | 5 |
| Nothing | the vendor's rule, subagent reads | 0 | 5 |
| Nothing | our library's rule, subagent reads | 0 | 0 |

Three things follow. Managed settings can switch off a rule that was distributed to the project. They can also carry the same rule, and then it
holds. And a plugin did not carry it at all. The test also exposed a fault in our own library. Its gate looks for the rules in the project only, so
the complete library refuses every step when it is installed as a managed setting. The fourth and sixth rows moved the rule without that gate.

### The questions, one by one

Where it lives and how it travels:

| Question | Answer |
|---|---|
| Does configuration need its own Git hosting, or Gitea? | No. One commit gave one report from a clone, a plain folder and without a network. Our Gitea server holds the same commit as GitHub. |
| Do managed settings conflict with distribution? | They can, as the second row above shows. They need not, as the fourth shows. |
| Is distribution needed with one provider? | For the files, hardly: its own settings and plugins do it. A check that the rule holds is still needed. |
| With several providers? | Yes. One vendor's managed settings did nothing for another's agent. |
| Should a tool have managed settings of its own? | No. It should write into those of each vendor, who alone can enforce them. |
| Is there more to it than one company's need? | A judgement. Copying files is easy to imitate. Tested answers for each agent and version take continued work. |

What people need:

| Question | Answer |
|---|---|
| What problem do people have? | Not loaded, then not enforced. |
| Do people prefer to run it themselves? | Both sell. At five listed companies the hosted version earns 31 to 72% of revenue. We found no figures for private persons. |
| What do compliance rules ask? | A written baseline, approved changes, a check of what is really set, and records. None that we read names coding agents. |
| Which features are missing? | A check that hooks, skills and settings load, and a trial of a rule on the reader's own computer. |
| Should guidance and controls be studied further? | In use. 279 of 779 projects write a ban as text. Only 20 of those have a control in a shared settings file. |
| Would vendors gain from this split? | A judgement. Fewer people would take advice for a lock. No vendor in the panel supports a proposed standard for controls yet. |
| Is an easy way to connect needed? | A judgement. One command that needs no account. |
| Does it help with a single agent? | Yes. The vendor's rule left Python open and the library closed it. |

What counts as configuration, and how to package it:

| Question | Answer |
|---|---|
| Should it come as skills? | One short skill. 24 of 27 agents read the format as written and two with limits. |
| As a plugin in the vendors' marketplaces? | For the skill and the command. The rule has to be written to a settings file. |
| Is memory configuration? | Yes, as guidance. The model often writes it, so nobody approved it and it can't be a control. |
| Are policies configuration? | A policy is a decision. The rule that carries it out is configuration. |
| How does OpenShell relate? | It is a closed box that lists what an agent may open. A rule here names what it may not. The two fit together. |

How to keep it right over time:

| Question | Answer |
|---|---|
| Does a rule hold everywhere the agent runs? | In a subagent it did. Files on a computer do not reach a vendor's cloud. |
| Who may change it? | Usually nobody in particular. Of 243 projects with an owners file, 28 name an owner for an agent file. |
| How is a change tested first? | By comparing two scans and repeating the read test. Measuring its effect on work takes many tasks, 86 pairs in 010. |
| What does it cost? | The largest instruction file of a project takes about 1,800 tokens at the median and 6,000 at the 90th percentile. |
| Does it age when the model changes? | Controls held in newer versions of two agents. Nobody has measured guidance. |
| What if the service that delivers it is down? | A rule that sits in a file still holds. One vendor documents that a first start can run without its server's rules. |
| Can a customer leave with everything? | With files in their own project, yes. A hosted service must also hand over the history. |
| Does this hold for agents that don't write code? | Not measured. |

Three of our expectations failed, one held in part, and one is still open: how many projects on GitLab have agent files. Fewer organisations repeat their instructions across projects than we expected, 10 of 42
against 40%. Fewer projects write a ban as text, and slightly more name an owner. The first of these weakens the case for distribution.
The reports strengthen the case for checking.

### What testing the answers taught us

[015](../015-how-should-a-person-meet-it/) turned the two most frequent problems into a tool and then tested the tool with the real agents. No model is asked.
A small server on the same computer stands in for it, so every way into a file is tried in every run.

The answers from documentation were wrong in 6 of 30 cases. The most surprising one: Claude Code 2.1.357 doesn't read a project's `AGENTS.md` when a
`CLAUDE.md` or `CLAUDE.local.md` lies in any folder above the project, and says nothing about it. After the corrections the reading and the test agree in
all 42 answers. A file closed in both places that [007](../007-the-foundation/) asks for was opened in 0 of 90 tries, and without the lock in 70 of 70.

So a table like ours in section 4 is a start. It has to be tested against the version that somebody has. [016](../016-what-should-it-be-built-with/) gives
the reason for each technical choice of the tool, with the measurements behind it.

## 12. Limits and implications

The strongest challenge comes from outside the table. [Review of 007](../007-the-foundation/) identified
path aliases, parent-directory searches and writable configuration as problems. A hard link outside the
workspace remains a declared gap. A fixed grid can stay green while a new route changes the set of effects
reachable by the agent. A stronger replication would add independently chosen routes, vary host and version,
and test allowed actions alongside forbidden ones to measure excess refusal.

For the project owner, the useful migration report lists each effect, when it applies, which competing
decisions can change it, which routes are covered and which remain open. If the destination cannot account
for a route, it can still report successful delivery of the instruction. It must leave the control unresolved.

We built that report into [GAL](../../../products/gal/), our open-source tool. `gal scan` reads a project and answers two
questions for each agent: does it arrive, and does it hold? `gal lock` closes a file, and `gal try` tests both on the
reader's computer, with the agents that are there.

## Reproduction and references

The numbered studies above contain the primary-source registers, codebooks, dated tables and proofs.
The [programme reproduction guide](../README.md#reproduce) gives the commands. For the new studies, run `bash replay-configuration.sh` in the research directory
with Python 3.12 and Lean 4.36.0. The check uses the published evidence. It makes
no new model requests. The earlier controlled read experiment uses
[`live_channels.py`](../scripts/live_channels.py). Interpret the tables against the dated records because the
panel, documentation and model responses can change.
