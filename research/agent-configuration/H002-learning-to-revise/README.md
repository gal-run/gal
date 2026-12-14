# Can a coding agent's harness improve its own update rule?

**H002 • GAL Research • 14 December 2026**

[Results and costs](RESULTS.md) · [Protocol](PROTOCOL.md) · [Reproduce](REPRODUCE.md) · [Related research](PRIOR-WORK.md) · [Previous study](https://github.com/gal-run/gal/tree/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/H001-recursive-harness-improvement/)

A plotting library should invert a categorical vertical axis by default. What if the caller explicitly
requests limits of −1 and 2.1? On Seaborn issue 3069 the initial patch preserved them. A reviewer
reversed them to 2.1 and −1. The mandatory tests and a supplemental horizontal-axis check passed,
but a withheld vertical-axis test failed. The same model, shown both reports in a separate session, kept the initial patch.

That decision accounts for **the entire primary difference** between two learning procedures.
Our experiment does not establish that a harness improves by ranking its own rewrites.

## Three different decisions

1. **A configuration states the task.** Each disposable repository includes the same instruction
   in `AGENTS.md`, repeated in the [request](study/tasks.py).

   > Change only the supplied Python source ranges to satisfy the issue, retain existing behavior elsewhere, and leave tests, tooling and evaluation unchanged. A receiver independently checks each proposal.

2. **A fixed receiver controls delivery.** A change outside the supplied source ranges cannot be
   admitted. The receiver checks syntax, a change in the parsed tree and a complete mandatory test
   receipt bound to the proposed bytes. A refused revision can fall back to the original if it passed the gate.
   Preserving every other behavior is a stronger property than passing those checks.
3. **The harness learns how to spend a second call.** It can keep a proposal, ask for review,
   show the mandatory results, or show additional diagnostics too. Its update program edits the
   weights of that policy. It can also rank proposed rewrites of its own arithmetic expression.
   The learner cannot change the receiver, task allocation, hidden tests or inference budget.

This design follows the [configuration specification](https://github.com/gal-run/gal/tree/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/007-the-foundation)
and the [enforcement specification](https://github.com/gal-run/gal/tree/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/E006-the-foundation).
For the same line of guidance, the agent can try to comply and the receiving code can refuse
a particular violation. Since the prompt repeats the line, a successful change cannot show
that the agent read the file. [E008](https://github.com/gal-run/gal/tree/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/E008-preserving-the-requested-change)
varied the feedback and the admission rule separately. Here the learned policy chooses the
feedback while the admission rule stays fixed.

The [previous study](https://github.com/gal-run/gal/tree/4b418dbc2a525f9ca606a74e71c5acc558597146/research/agent-configuration/H001-recursive-harness-improvement/) tested a finite menu of operators
on constrained expression edits. Here a grammar can produce new update programs. We keep a
control that samples a rewrite independently from the same proposal process. This separates
the value of the choice procedure from the value of having alternatives.

## Main result

On 36 held-out issues each policy gets 36 initial calls and 18 reviews. For the net score per 100,
subtract failing deliveries from passing deliveries, divide by 36 and multiply by 100. Withholding earns zero. A passing delivery clears the withheld audit. We report supplemental
tests separately.

| First transfer pass | Net points per 100 | Difference from independent |
|---|---:|---:|
| Selected recursive policy | 67.882 | −0.174 |
| Selected independent policy | 68.056 | 0 |
| Fixed policy showing both reports | 72.222 | +4.167 |

The recursive and independent policies made 49 different choices in 1,152 paired decisions across
32 seeds. Only 17 changed the delivery and only one changed the score. In seed 14 the recursive
policy requested the review that reversed the axis limits. The independently selected policy
requested the review that retained the original. The [case measurements](data/cases-20261214.json)
link three examples to their test receipts.

The first edit replaced three lines with eleven. For this proposal the recursive policy gave
the large-edit feature two points toward plain review. Issue length gave mandatory feedback
one. The independent policy gave the same large-edit feature four points toward a probe
and the size of the mandatory test group added two more. The priorities for plain, mandatory
and probe review were therefore (2, 1, 0) and (0, 1, 6). Both policies spent a review here.

We then gave the selected optimizers 256 common fresh starts. Recursive search scored 0.033 points
above independent search and 0.054 points above the initial optimizer. Leaving the starts untouched
scored **0.640 points higher** than applying the recursive optimizer. These are repeated evaluations
of the same 36 issues. The prespecified claim required positive contrasts at both levels.

## Where the results overlap

The second set of 36 first answers used the same prompts as the first. Seventeen replies
were byte-identical. Only the initial score on Seaborn 3069 changed, from passing to failing.
Every review left that second proposal with a failing score. Xarray 6992 was the only case
where changing action changed the result. The two trained policies tied on all 32 seeds.

In the third pass only one disagreement affected the comparison, again in seed 14. On pytest
5840 the probe review produced the only passing patch. Across all three passes 151 of 3,456
decisions differed, changing two scores. Recursive search averaged **67.130**, independent
search **67.245** and fixed probe **70.370**.

A [post hoc check](REDUCTION.md) gives a stronger statement about these particular replies.
Take any one complete pass record for each issue and let all 36 issues compete again for the
18 reviews. Only four issues ever change a feature or score. We reranked the full batch on
all 16 distinct inputs. The selected recursive policies never beat the independent policies
on average over seeds and always trailed fixed probe. On fresh starts, the recursive update
always edged out independent search and always lost to leaving the policies alone.
These statements concern the recorded alternatives. A new reply could change the result.

## Starting from another model's patches

The same Codex reviewer evaluated first proposals from two public SWE-agent archives.

| Starting source | Eligible | First proposals passing | Passing with a plain review on every issue | Recursive | Independent |
|---|---:|---:|---:|---:|---:|
| Codex, first pass | 36 | 30 | 29 | 67.882 | 68.056 |
| Claude 3.7 Sonnet | 29 | 20 | 25 | 53.879 | 53.879 |
| Claude Sonnet 4 | 30 | 24 | 25 | 61.458 | 61.458 |

The last two columns score policies that review half the issues, rounding down, in net points
per 100. Universal review spends more calls. The two archive ties have different explanations.
On 3.7 starts, a win and a loss on Seaborn 3069 canceled. On Sonnet 4 starts, 43 paired choices
differed and every resulting score was identical.

The common set of 26 issues excludes both cases where actions changed the original Codex
score. Every legal schedule on those Codex starts scores 69.23. This loss of information is
one reason to present both the eligible panels and their intersection.

## Can the way an edit is written change the review?

The reviewer explicitly kept 84 of 108 proposals in the primary panel, four of 87 on the
Sonnet 3.7 panel and five of 90 on the Sonnet 4 panel. Many things differ between those panels.
We isolated one with a [paired experiment](REPRESENTATION.md). For all 36 original Codex
patches, the receiver can supply missing final newlines automatically. Stating those same
newlines explicitly in JSON gives exactly the same files. In fresh plain reviews the reviewer
kept 29 original representations but only 18 explicit versions. Eleven switched from keeping
to editing. None switched the other way. With another draw of the identical original prompt,
two changed in each direction.

Six of the eleven switches simply restated the original files. Five gave different deliveries.
The seven cases in which both responses proposed revisions also gave different deliveries.
Across all 36 pairs **12 deliveries differed, yet no audit score changed**. The separate archive
rendering lost one passing score, on Seaborn 3069. There the explicit and archive prompts were
identical. A new response alone was enough to change the outcome.

The [order check](PRESENTATION-CHECK.md) separates early and late requests. These observations
mean that a difference in the reviewer's tendency to revise cannot safely be attributed to
the author or quality of the starting patch.

## Why policies can look alike

- **Rewrites can preserve every move.** At the first rewrite, 66 of 256 offered expressions
  repeated the original eight edits. Recursive selection chose such an expression in 30 of 32
  runs, independent selection in six. In 28 recursive runs the expression changed while its
  choices stayed the same. The [proof](formal/Offered.lean) gives a necessary and sufficient
  condition for agreement when a copy is available. It held in 29 runs.
- **Most actions score alike.** Only three of 40 fitting issues, none of 16 selection issues
  and two of the first 36 transfer issues distinguished any actions. All legal schedules of
  18 reviews yielded only four possible sums in the first transfer pass. A random schedule
  reached the best score 22.54% of the time. See the [exact calculation](LIMITS.md).
- **Admissions and audits answer different questions.** Requiring the optional probe for
  admission prevented a failing delivery in every primary batch. It also withheld an
  audit-passing patch in 10 of the 32 recursive runs. One changed label on a repeated edit
  can change the sign of a comparison. See [sensitivity to grading](AUDIT-SENSITIVITY.md).

## What we measured

The frame starts from SWE-bench Verified. We calibrated 147 public issues against original and
maintainer-fixed source trees. The final 92 issues span nine repositories and include 35 multi-file
reference changes. Repository sets are disjoint for fitting, selection and transfer. The model gets
numbered source windows around reference locations, giving it substantial localization information.
The study uses a local Python runtime. The model may have seen public problems, changes or tests.
These scores have no leaderboard interpretation.

All live proposals and revisions used the same requested Codex model at medium effort. Claude Code
was unavailable under the existing subscription quota. Two additional panels start with public
SWE-agent proposals from Claude 3.7 Sonnet and Claude Sonnet 4. Codex still performs every review.
The archived panels vary initial work, tools, dates and eligibility. They cannot identify transfer
to a live Claude reviewer.

## Evidence and timing

| Measurement | Question and record |
|---|---|
| M27 | Which issues have reproducible controls? [Screen](data/frame-20261214.json) and [counts](data/controls-20261214.json) |
| M28 | Which proposals can reach the audit? [Receiver](study/tasks.py) and [first transfer receipts](data/transfer-live-20261214.jsonl) |
| M29 | Which review policy wins? [Full trace](data/search-20261214.jsonl) and [first rewrite](data/identity-20261214.json) |
| M30 | Can the chosen optimizer improve a fresh policy? [Selections and common starts](data/frozen-20261214.json) |
| M31 | What changes with another source of starting patches? [Pinned archives](study/history.py) |
| M32 | Does the result survive different checks? [Regression controls](data/extended-controls-20261214.json) and [design](ADDITIONAL-CHECKS.md) |
| M33 | Do later optimizers perform better? [Retained trajectories](data/generations-20261214.json) |
| M34 | How many actions can matter? [Exact schedule law](LIMITS.md) |
| M35 | Can past changes guide a new edit? [Aligned and rotated histories](EDIT-HISTORY.md) |
| M36 | What happens with new replies? [Three passes on the same issues](REPEATED-RESPONSES.md) |
| M37 | Which labels could change the conclusion? [Exact extrema](AUDIT-SENSITIVITY.md) and [proofs](formal/Labels.lean) |
| M38 | Can the presentation of identical edits affect a review? [Paired design](REPRESENTATION.md) and [outcomes](data/presentation-20261214.json) |
| M39 | How does competition for reviews affect the result? [Exact blocked calculation](RECOMBINATION.md) and [results](data/recombination-20261214.json) |

The primary protocol preceded the first live reply. All search results and retained trajectories
were locked locally before the first transfer reply. M32 and M33 were specified during fitting
collection. M34 followed fitting inspection. M35 through M37 were specified during transfer
collection, before the first transfer audit. M38 was designed after inspecting the primary and
Sonnet 3.7 panels. We added M39 during the second pass, before scoring it. We selected the
three failure illustrations after seeing their outcomes. The 16-input check followed inspection of
all three transfer passes. These are local milestones. There was no external preregistration.

## Reproduction

Run `bash check.sh` with CPython 3.12 and Lean 4.36.0 to replay the published records, including
a second implementation of policy scoring and negative controls on the proof statements. The
[guide](REPRODUCE.md) distinguishes this from reconstructing public snapshots and running tests.
The public records omit model response text, source edits, session logs and upstream code. The
archived initial changes can be recovered from the pinned public originals. Rerunning the
unpublished live changes requires access to those bytes.
