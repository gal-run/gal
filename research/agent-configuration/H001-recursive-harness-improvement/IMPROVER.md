# M22 · Does the update operator itself improve?

Exploratory addition, specified on 14 December while the M20 fitting calls were running, before
fitting any policy, collecting transfer calls or inspecting transfer scores. M21 is unchanged.

A better final repair policy can coexist with a worse next-edit operator. Following the distinction
made by [Improving the Improver](https://arxiv.org/abs/2612.14010), compare the three operators
on common starting policies at identical per-step opportunity. The protocol differs from that paper's
web search experiment. Here the state that can affect the next proposal is a single operator name,
and we can enumerate its complete one-step distribution.

Take the four constant starting tables in turn. For each, enumerate the proposal distribution exactly.
A uniform update chooses one of eight cells and a different action in that cell. A loss update first
restricts the cells to the tie set for largest aggregate training loss on that starting table.
A two-cell update chooses an unordered pair of distinct cells and independently changes both.
All remaining choices are uniform. Accept equal or higher training utility as in M21, otherwise keep the
starting table. The operator assigned to the successor cannot affect this one-step outcome, so marginalize it
out. Score each resulting table on the held-out repositories. Subtract that starting table's transfer
utility and average over proposals and then equally over the four starting tables. Enumeration is an audit
of an operator distribution, never an extra search or a source of training feedback.

Take the incumbent operator after each of the 24 M21 slots in every recursive trajectory. Report its
expected one-edit transfer gain on this common panel relative to the uniform operator, averaging over
the same 32 seeds, with the last slot as the focal exploratory contrast. Report the operator frequencies
and the separate comparison for the selected policies. Reapply without each transfer repository in turn.
Show the entire path because endpoint changes need not be monotone. Repeated slots may name an identical
operator, which necessarily earns the same score on this panel. This test can show a shift in the mix of
operators. It cannot establish that a new algorithm was invented, that long-horizon returns improve, or
that the update procedure generalizes to other task families.
