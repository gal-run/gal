# M25 · What does a diagnostic tell the next agent?

This is a retrospective configuration analysis of M20. It asks which labeled observations distinguish
possible meanings of “reserved”. The model did not receive a menu of rules or an adaptive test oracle.
The calculation does not estimate the model's beliefs. It uses no new model calls.

## A restricted language

Choose one name from `root`, `admin`, `public` and `staff`, a literal name or a path beginning with
that name and a slash, and case-sensitive or case-insensitive matching. This yields sixteen policies.
M20 uses four of them. The larger cross-product is an analyst-defined sensitivity family containing
the actual rule for every task. The initial public example is compatible with every policy.
A labeled pair excludes a policy exactly when the expected string under that policy differs from the
given one. Reconstruct the pairs from each actual prompt. Ignore suite names, status, message ordering,
the prior answer and hints about how test inputs were selected. Count only eligible repairs.
The reported candidate sets condition on these pairs alone.

## Why the order of the questions matters

For a fixed return site and transformation, a tagged payload addresses at most one of eight pairs of
policies (name and form). Two policies within each pair disagree about case sensitivity. A lowercase
query asks about the pair. A mixed-case spelling can isolate only the insensitive member. An unrelated
query leaves every candidate tied. The original and changed outputs differ on the constructed probes
at each site.

Any fixed set must include a spelling that separates each pair internally. That takes eight probes.
The sensitive members of the eight pairs are still indistinguishable until all but at most one have
a lowercase probe. Seven more suffice and are necessary. An adaptive strategy asks about pairs using
lowercase names until it gets a match or has excluded seven pairs, then distinguishes the two
remaining policies with one case variation. No adaptive strategy can guarantee fewer than eight.
Along a path of negative answers each query discards at most two policies, so seven can leave two.

[identify.py](study/identify.py) constructs witnesses for every task. On their common masks it also
enumerates all fixed panels and solves the binary decision-tree recurrence by exact memoization.
The [results](data/identification-20261214.json) include the response-stage counts and actual prompt
coverage. If the vocabulary of possible names is unbounded, this finite query bound does not apply.
It also assumes truthful responses and knowledge of the candidate library.

[Delivery.lean](formal/Delivery.lean) includes the two additional identification lemmas. The first
characterizes a separating panel for an arbitrary set of pairs. Each pair needs a mixed-case probe
and at most one pair can lack a lowercase probe. The second bounds the number of hypotheses distinguishable
at a given depth when some branch at each split excludes at most two candidates. The executable study
verifies the correspondence between the abstract masks and the constructed strings at all source sites.
