# M23 · Does the record of earlier edits add value beyond the final policy?

An exploratory extension motivated by [Self-Improvement Memory](https://arxiv.org/abs/2611.18856),
specified while M20 fitting calls were running and before fitting any policies or collecting any transfer
responses. It uses only the same logged table. It does not modify M21 or M22. It isolates one ingredient
of the Google study, observed edit effects, in a different setting. No rationales are generated. Models
and task templates stay fixed. Only the source sites change.

For each of the 32 fixed local searches in M21, keep its final **training** incumbent. A separate
record of proposals starts at the witness table with an effect estimate of zero for its action in
every cell. A single-cell edit changes the total training score by the change in that cell's contribution
because the task utility is additive. Accumulate these observed differences relative to the initial
action. Keep evidence even for rejected attempts. Check that repeated estimates agree. The record
cannot read the scores of untried edits. The retained table alone is the policy-only control.

On the two selection repositories, start once from that retained table and once from the shared witness
table. Within each start, compare three rules for proposing actions. An empty record uses the first
action in a uniform random order. The true record prioritizes alternatives with the largest recorded
effect, treating an unknown action as zero. A misplaced record uses the same rule after cyclically
shifting whole records across cells by a random nonzero offset. Resolve ties in the same random order.
Keep the starting action out of that cell's alternatives. Use common cell order and action priorities
for all six conditions (seed 20000 plus the M21 seed, offset from seed 30000 plus that seed).
Score the starting policy and then exactly one proposal per cell, taking nondecreasing selection utility.
Freeze the final policy of every condition before collecting transfer data. This separate experiment uses
the selection sites to adapt the policy. It does not use them to select another winner.

Compare the final policies once on the same five unseen repositories at the original price.
The focal contrast is true versus empty record from the retained table. Show the misplaced-record
control and both starting conditions. Report the distribution of differences by seed and repository,
the number of observations in the record, and how often a record actually changes the proposed action.
Do not treat these as independent replications of M21. Preserving edit effects under an additive scoring
model is easier than credit assignment for interacting changes in an unrestricted harness.
