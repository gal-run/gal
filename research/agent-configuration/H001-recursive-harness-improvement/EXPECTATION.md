# M26 · Does the comparison depend on the search seeds?

This is a **post hoc** question. We saw the 32-seed transfer scores, including the higher score
of the independent menu, before designing this check. The primary comparison and locks are unchanged.
We make no further model calls, alter no submission and select no new control by its test score.

## Estimand

Keep the logged response table, score, start, 24-slot budget and selection rule of M21. Replace the
particular pseudo-random streams by independent discrete uniform draws wherever the algorithms call
for a random choice. Compute the exact mean transfer score of the selected table, the distribution
over retained operators and the mean score of the last incumbent, conditional on these responses.
Include fixed one-cell, recursive, independent menu, highest loss, fixed two-cell and random tables.
Compare the recursive mean with the fixed one-cell mean and the same-menu control.
These expectations describe the specified probability laws. They do not average over new repositories,
model draws, or trials of a different harness.

## State sufficient for an exact replay

Keep the incumbent table, the current operator, and the best table seen so far. Compare proposals by
selection score and then training score. Replace the best table only on a strict improvement in that
ordering, including proposals which training rejected. This preserves the earliest visit on a tie.
The incumbent changes on a training tie. Operator retention is the only difference between the
recursive and independent-menu laws.

Collapse entries occupied in none of training, selection and transfer. Enumerate edits on all eight
entries first. Combine identical effects on the occupied entries with their multiplicities. This
preserves edits that change no score, including tied moves that can change the next operator.
The unoccupied entries contribute zero shortfall. The action currently stored there cannot affect
the number of ways to choose a different action or the subsequent distribution on occupied entries.
Report transfer scores only as readouts of the resulting probability measures.

Check total mass after every step. Cross-check the first two edits against direct enumeration without
state reduction, including selection across rejected candidates. Confirm that replacing the test values
cannot change the law of search or selection. Random search has a separate order-statistic calculation
because every draw after the initial table is independent.
