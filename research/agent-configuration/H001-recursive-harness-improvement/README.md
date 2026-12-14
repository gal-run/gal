# H001. Can a harness improve the procedure that revises it?

*GAL Research · 14 December 2026 · [Design](SPEC.md) · [Protocol](PROTOCOL.md) · [Reading map](data/reading-20261214.md)*

**The best policy in this experiment was the simplest one.** After a failed local check, show all
failures and selected passing examples, then ask for one repair. This policy delivered 40 audit passes
on 40 withheld attempts. Five of them failed additional [exploratory probes](../E008-preserving-the-requested-change/PROBES.md).
The ranking survived that change in the definition of success.

A state that could change its own update rule beat the original fixed one-cell search, yet a control
with the **same menu of edits** and no coupling between acceptance and the next operator did better.
The comparison gives no evidence that retaining an operator with its accepted edit was beneficial here.

## Transfer to five other repositories

All procedures use the same logged responses and the same receiver. A good admission earns 100 points,
a bad one costs 100, refusal earns zero and using a retry costs five. Listed utility is the mean per
starting attempt. Fixed policies have one result. Searches average 32 seeds over the same 40 opportunities.

| Procedure | Utility | Interpretation |
|---|---:|---|
| Full diagnostic after failure | 95.25 | Selected constant, also the best achievable score in this logged table |
| Random tables | 68.91 | Independent samples |
| Fixed one-cell search | 70.84 | Primary reference |
| Recursive search | 80.40 | Accepted policy and operator become the next state |
| Independent operator menu | 83.96 | Exploratory control retaining the new operator even after a rejected edit |
| Always target the largest loss | 78.30 | Exploratory control after the common first edit |
| Always change two cells | 79.27 | Exploratory control after the common first edit |

The primary difference was **+9.56 points**. It was positive at every site. Omitting each repository
in turn gave means from +6.89 to +11.47. Against the independent menu the difference was **−3.56**
and negative at every site. Against the selected constant it was **−14.85**. Eleven seeds matched
the constant. None beat it. Only four of eight routing cells were occupied on transfer. Across seeds,
the recursive search returned seven distinct tables on those occupied cells. These differences are
descriptive of this sample, with no independent task evidence contributed by extra seeds.

An interrupted host process during transfer left 132 complete recorded responses. The saved prefix
matched the prompt schedule and the interrupted workspace matched its expected contents. The
[recovery record](../E008-preserving-the-requested-change/data/collection-20261214.json) identifies
the first missing response. Omitting that entire starting attempt leaves a primary difference of +8.68
with equal repository weights. See the [omission check](data/interruption-20261214.json).
The [expanded vocabulary](data/vocabulary-20261214.json) reduced scores to 70.25 for the constant,
59.15 for recursive search and 61.77 for the independent menu. We did not refit for that analysis.

## Could the 32 seeds explain the difference?

In the [post hoc M26 analysis](EXPECTATION.md) we average over all paths under the specified uniform
draws, conditional on the same responses. The expected selected scores are **81.10 for recursive search,
67.14 for fixed one-cell and 81.93 for the independent menu**. The menu advantage shrinks from 3.56 to
0.83 points at 24 evaluations. At budgets of 14 and 15 evaluations recursive search leads by less than
0.01 points. The order depends on the budget. These results describe search randomness alone.

The highest-loss operator occupies 61.01% of final recursive states. One reason is that an operator
survives a rejected proposal by construction. At the final transition this operator's conditional
rejection probability is 95.53%, against 54.06% for one-cell edits. Frequent retention can therefore
coexist with poor progress. The [calculation](study/expectation.py) and [full distributions of operators](data/expectation-20261214.json)
give an exact probability balance and the [independent check](study/check_law.py) compares the first
two transitions with a direct enumeration.

## One more edit and a record of past edits

On four common starting tables, the expected one-step gain was +2.87 for uniform one-cell editing,
+5.39 for the largest-loss operator and +5.615 for a two-cell edit. The mix of operators retained at
the final step beat the initial uniform rule by +2.27 on this panel. The gain fluctuated. The system
selected among existing operators. No new learning algorithm emerged.

Starting from the retained policy, preserving observed edit effects scored 82.44 versus 77.67 without
them. Shifting the histories to other cells scored 87.125. The shifted control routed 1,082 of 1,216
eligible decisions to full diagnostics, compared with 1,014 using the matching record.
The counts are repeated policy choices on logged outcomes, not new model calls. Starting from the witness
policy instead, the matching history scored 82.05, shifted history 67.05 and empty history 42.28.
The value of a record depends on which state it accompanies. These [routing counts](data/routes-20261214.json)
do not by themselves establish a causal mechanism.

## Relationship to configuration and enforcement

[Configuration](../007-the-foundation/) determines which requirements the agent receives.
[Enforcement](../E008-preserving-the-requested-change/) gives a component authority over a particular
effect. The **harness** runs the agent loop. Here it can revise the feedback policy and a rule that
proposes the next policy. The Git receiver, audit, requested model and evaluation budget stay external
to search. A proposed edit cannot lower the standard for its own acceptance.

The [specification](SPEC.md) defines this restricted form of self-modification. A correction applied to
one patch and a durable change to the next update procedure have different tests of success.
The [reading map](data/reading-20261214.md) links 36 papers and explains what each contributes to the
design. It is a curated comparison, with [sources and limitations](sources.md).

- **Microsoft Research.** [AutoSaddler](https://arxiv.org/abs/2608.23041) uses failure traces to revise
  a harness, [ActiveSaddler](https://arxiv.org/abs/2610.00906) adapts task selection,
  [HarnessFlow](https://arxiv.org/abs/2611.06254) allocates a search budget and
  [HarnessMinusMinus](https://arxiv.org/abs/2610.32813) studies the guarded reuse of decisions.
- **Google teams and university collaborators.** [AutoHarness](https://arxiv.org/abs/2603.03329)
  synthesizes action constraints, [RRSI](https://arxiv.org/abs/2609.24972) addresses overfitting and
  [Harness squared](https://arxiv.org/abs/2610.14224) distinguishes adapting to a task from revising the
  procedure that adapts. [Self-Improvement Memory](https://arxiv.org/abs/2611.18856) motivated our test
  of whether an edit record helps beyond carrying over a final policy.
- **Related work.** [STOP](https://arxiv.org/abs/2310.02304) applies a program optimizer to itself.
  [Recursive Harness Self-Improvement](https://arxiv.org/abs/2607.15524) iteratively refines the loop.
  [Improving the Improver](https://arxiv.org/abs/2612.14010) tests successive creators from common
  starting conditions. We adopt the question and use a different, finite evaluation.

## What was fixed when?

The [M21 protocol](PROTOCOL.md) was locally committed before collection. The first response, notice,
witness and examples decisions refer to actual M20 client responses under the same joint receiver.
Each search has 24 slots including its witness start and 32 seeds. Five training repositories inform
proposals. Two selection repositories choose among all visited tables. The [selected policies](data/frozen-20261214.json)
and [edit transfers](data/edits-20261214.json) were committed in `cef880e` before the five transfer
repositories were queried. Their test responses are shared by all policies.

[M22](IMPROVER.md) and [M23](EDIT-HISTORY.md) are exploratory extensions fixed during fitting
collection. M22 enumerates every possible one-step edit from common starting tables. M23 reconstructs
the numerical effect of past edits from the observed training trace. It uses the selection sites to
adapt, separately from M21. After fitting, during transfer collection and before examining transfer
scores, we locked [additional controls](CONTROLS.md) to give competing searches the same operator menu.
The comparison with the original fixed one-cell procedure remains primary.

## What could overturn the result?

All policies replay one table of noninteractive replies. The five transfer repositories use the same
task families as training. Two repetitions do not identify the full distribution of model responses.
Seeds change the search, not the sampled tasks. The edit ledger benefits from additivity. Neither
a policy gain nor a one-step operator gain implies accelerating improvement across tasks or models.
A broader experiment needs new task families, a fresh model checkpoint, independently authored tests
and an external cost and quality budget. A strong fixed policy belongs in every comparison.

## Reproduce

From this directory with Python 3.12 and Lean 4.36.0 on PATH, and the sibling E008 study present, run

    bash check.sh

The script rebuilds the primary lock from fitting data, checks every search path and selected table,
and compares all results to the saved files. The [direct audit](study/audit.py) uses the alternate
regular-expression task oracle and scores individual rows without the search matrix. It shares the
expression interpreter. The [proofs](formal/Improvement.lean) concern abstract update and acceptance
functions. [Seven mutations](data/proofs-20261214.txt) must fail. The default replay uses no model or
network. See E008 to rerun the Git receivers.

- [Policy search](study/search.py), [full trace](data/trace-20261214.jsonl), [transfer and operator results](data/results-20261214.json)
- [Operator controls](data/sensitivity-20261214.json), [memory results](data/history-20261214.json), [interruption sensitivity](data/interruption-20261214.json)
- [Sources](sources.md), [reading map](data/reading-20261214.md), [BibTeX](references.bib)
