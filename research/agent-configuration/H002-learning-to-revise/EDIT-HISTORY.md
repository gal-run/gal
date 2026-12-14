# M35 · Does a record of edit effects transfer?

This exploratory question follows [H001 M23](../H001-recursive-harness-improvement/EDIT-HISTORY.md)
and [Self-Improvement Memory](https://arxiv.org/abs/2611.18856v2). The latter records richer explanations
and experience. Here we isolate one ingredient, a numerical record of how edits affected fitting utility.
We specified this extension after seeing fitting and selection results, while collecting the transfer
panel, **before scoring a single transfer response**. It has its own [locked probability tables](data/memory-lock-20261214.jsonl).
The original policy selection, gates and primary contrasts are unchanged.

## Evidence and intervention

Use two source histories separately. The direct learner continues with a fixed empirical-advantage
ranker. The random walk shares its first slot and thereafter uses a random score. For each of the
32 seeds, reconstruct all 256 attempted coefficient edits in that search, including rejected edits.
The utility change is the trial batch score minus the score immediately before that trial. The
incumbent, its score and every recorded acceptance must agree with the published trace. We use the
final training incumbent. Selection outcomes are unnecessary.

Group each edit by arm, feature and direction, giving 96 types. Pool magnitudes. If $n_j$ proposed
edits of type $j$ had net changes summing to $d_j$, score that type by $d_j/(n_j+1)$. Unknown
types receive zero. The record is a marginal description of edits made in different states.
For example, a favorable coefficient change can displace useful work elsewhere in the batch.
It is unsafe to treat the estimate as the causal effect of the next edit.

Offer eight independent signed coefficient edits, using the same primitive space as the original
policy search. Compare the following decisions from two starts, the final policy and a reset to
the common initial policy.

- **Aligned** chooses the largest recorded score, breaking ties by order of appearance.
- **Rotated** does the same after cyclically shifting the 16 feature labels. Keep the arm and direction
  fixed. Average exactly over all 15 nonzero shifts.
- **Empty** assigns every candidate the same score, hence takes the first offer.

Apply one edit unconditionally. No transfer feedback, acceptance step, adaptation or further inference
is available to this choice. Score the resulting router with exactly the same number of review calls
as before. Each policy in a cohort has the same initial replies and the same response table. Report
mean changes in score per 100 issues for each source and start. Use the fitting panel as a reference
and the three transfer panels separately. The archived panels vary the producer of the initial work.
They cannot tell us what would happen if an entirely different model performed all reviews.

## Exact averaging

Each signed type has three equally likely step magnitudes. Suppose a type has $\ell$ lower-ranked types
and $q$ tied types including itself. Its selection probability on a fresh menu is

$$
\frac{(\ell+q)^8-\ell^8}{q\,96^8}.
$$

The numerator counts menus with a maximum at that score. Symmetry assigns the earliest maximum equally
among the tied types. Magnitude stays uniform because the ranking ignores it. Average the resulting
probabilities over rotations for the misplaced history. The common denominator in the score calculation
includes the three magnitudes, 15 rotations and 32 source seeds. Use integers for the weighted totals.
The [implementation](study/memory.py) checks the probability law by explicit enumeration for small
menus and recomputes shifted ranks independently.

These probabilities describe one more move under fixed sampling assumptions. They do not model a
sequence of decisions informed by new target outcomes or the value of full textual memory.
