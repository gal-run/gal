# Which requests fit before the next observation?

Cloud Computing 005 · Registered design · 1 January 2027

An owner considers a finite set of distinct ready requests. Each has a finite menu of complete placements, stable through this decision. A placement consumes a fixed nonnegative integer vector over named physical constraints. A legal plan selects at most one placement for each request. Existing commitments and protection for the full period until verified return have already been deducted. A nonempty finite list of residual vectors covers the possible states. Each vector uses the same units, identities and decision interval. Requests and their placements have the same meaning in every state.

## Predictions

1. A fixed plan works in every listed state exactly when its summed cost fits the coordinate minima. Thus one packing problem suffices for the largest binding plan, even if the minimum vector never occurs.
2. If the state can be learned before choosing, the minimum of the separate optimal counts can exceed that first answer. Exhibit a family with arbitrarily large difference, a sufficient condition for equality and a case where equal counts hide a changed choice. Compare with a third quantity, the largest count possible in any state.
3. At a serial decision, charging all the costs together preserves all bounds. Reusing a stale view after another commitment or crediting an unverified return need not do so. Two local claims for the last place are a required simultaneous case. Separate a recommendation from its acceptance. No live change is part of the study.

## Fixed experiment

Enumerate each unordered pair, with repetition, of triples in {0,1,2} cubed. The axes represent two machines and a shared service. Use three menus, with costs written in that order.

| Menu | Requests in order, alternatives separated by or |
|---|---|
| Flexible | Two requests, each (1,0,1) or (0,1,1) |
| Pinned | One (1,0,1) and one (0,1,1) |
| Mixed | One (1,0,1) or (0,2,1), one (1,0,0) and one (0,1,1) |

For each case enumerate every plan, test it directly against both states and compare with the minima construction. Record the count guaranteed now, the minimum count after learning the state and the largest possible count. Also record two controls. The first keeps the machine budgets but drops the shared constraint. The second greedily takes the first placement that fits in request order against the minima. Count overstatements and missed opportunities. All outputs use integers. Enumerated frequencies have no statistical interpretation.

## Decision rule

Check the general reduction, ordering, counterexample family and debit conditions in Lean without placeholders. Produce numerical expectations independently of the reusable project. Require exact counts and feasible witnesses on every trial, including zeros. Refuse to interpret a partial, stale, contradictory or malformed inventory as proof of capacity or of a bottleneck. Require specific tests to catch optimistic substitution, shared-resource omission, stale acceptance, premature return and repeated requests in isolated copies.

Any contradiction invalidates the affected claim. Record amendments and test failures. An exact method for small batches may refuse large ones. Report its boundary, including a constructed forty-request comparison and a case deliberately outside the computation budget. Do not infer workload speed, useful service or operating precision from these examples. Use only constructed data. A consumer must establish the assumptions separately after release.
