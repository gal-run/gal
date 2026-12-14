# Additional checks proposed during fitting collection

This note supplements [the protocol](PROTOCOL.md). These are secondary diagnostics. Initial client
requests had started, the procedure and scoring code were committed, and **no client proposal had
been scored on an audit** when we designed these checks. The primary comparison stays unchanged.

## M32 · New regression test functions

A pass on the frozen audit may reflect similarities between parameterizations. Draw up to 24 fresh
PASS_TO_PASS cases per transfer issue in an independent hash order. Ignore all test functions in the
original target or mapped regression pool. Keep one case per remaining function, identifying functions
by the pytest ID before its parameter suffix. The five transfer projects all use pytest-style IDs.
Discard cases without a pass on both original and reference states. Rerun the surviving group against
both states. If either fails, the issue has no extended audit. Evaluate every distinct locally admitted,
primary-audit-passing proposal in the three transfer panels on this supplemental group when available.
Freeze the controls before any transfer response. Report coverage and newly exposed failures separately.
The unit for coverage is a test identifier in one issue snapshot. A shared repository may reuse a
test across snapshots. This adds regression coverage only. The maintainers still wrote the tests.

## Alternative decisions on the same responses

Compare an additional mandatory probe with using the probe for information only. For this one
counterfactual, both the proposed revision and any fallback need to pass the gate **and** the probe.
Keep the same requests, routes, weights and audit. This is distinct from counting probe failures as
incorrect deliveries. Show how often the stricter admission rule helps, harms or abstains. It neither
alters the real gate nor measures the effect of telling the agent beforehand that the rule changed.

Calculate the greatest net score available within the fixed logged responses and call budget. For each
issue compute the gain from the best of the three possible revisions relative to its initial choice.
Take exactly the budgeted number of largest gains, even if a gain is negative. This oracle uses hidden
outcomes and cannot be deployed. Also show universal revision with each arm, an unequal-cost diagnostic.

## Robustness of inference

Report the arithmetic mean over the frozen seeds, seed wins, ties and losses, and differences within
each held-out repository. Remove each site in turn with routes fixed and with the half-budget reassigned
on the remaining sites. For a scale check, enumerate all sign flips of the site contributions. A fixed
budget couples sites and a five-site sample gives very coarse resolution. Treat these fractions as
descriptive, without a population significance claim.

For the token sensitivity take the smallest observed second-call token total (input including cached
input plus output) across all matched routes and seeds in a cohort. Apply that common cap to each
ranked sequence. Stop before the first second call whose measured size would exceed the cap. This
sensitivity uses future lengths, leaves slack and can reduce the number of calls. It is an accounting
exercise. Do not claim equal latency, equal token counts or a deployable token limiter.

## Why a program might copy itself

When the parent ranker is the initial empirical-advantage leaf, the successor descriptor is the
average of the very scores the parent maximizes on each menu. Quantify how often an exact action
profile is available among its children, how often all maximizers are unique, how often the chosen
rule changes tree but keeps the same choices, and how often it disagrees. The Lean result in
[Choice.lean](formal/Choice.lean) requires these explicit conditions. It need not apply to other rules.
