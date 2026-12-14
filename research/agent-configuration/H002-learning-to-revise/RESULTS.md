# H002 results and costs

[Study overview](README.md) · [Protocol](PROTOCOL.md) · [Reproduce](REPRODUCE.md) · [Numerical record](data/results-20261214.json)

Scores give net points per 100 issues. A passing delivery earns one, an incorrect or incomplete one loses one and withholding earns zero. Tables average over the same 32 searches. Each policy spends one initial proposal per issue and one review on half of them, rounding down. The fixed alternatives give priority to refused proposals. Fixed probe won the tie on selection.

## Where the difference came from

| Policy | Calls | Pass | Fail | Incomplete | Held | Gained | Lost | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Recursive | 54 | 30.000 | 5.562 | 0.000 | 0.438 | 0.562 | 0.562 | 67.882 |
| Independent | 54 | 30.031 | 5.531 | 0.000 | 0.438 | 0.562 | 0.531 | 68.056 |
| Fresh program | 54 | 30.062 | 5.500 | 0.000 | 0.438 | 0.562 | 0.500 | 68.229 |
| Direct | 54 | 30.000 | 5.562 | 0.000 | 0.438 | 0.562 | 0.562 | 67.882 |
| Random walk | 54 | 30.000 | 5.562 | 0.000 | 0.438 | 0.562 | 0.562 | 67.882 |
| Fixed review | 54 | 29.000 | 6.000 | 0.000 | 1.000 | 0.000 | 1.000 | 63.889 |
| Fixed gate | 54 | 30.000 | 6.000 | 0.000 | 0.000 | 1.000 | 1.000 | 66.667 |
| Fixed probe | 54 | 31.000 | 5.000 | 0.000 | 0.000 | 1.000 | 0.000 | 72.222 |
| Keep | 36 | 30.000 | 5.000 | 0.000 | 1.000 | 0.000 | 0.000 | 69.444 |
| All review | 72 | 29.000 | 6.000 | 0.000 | 1.000 | 0.000 | 1.000 | 63.889 |
| All gate | 72 | 30.000 | 6.000 | 0.000 | 0.000 | 1.000 | 1.000 | 66.667 |
| All probe | 72 | 31.000 | 5.000 | 0.000 | 0.000 | 1.000 | 0.000 | 72.222 |

Gained and lost count transitions into and out of a passing delivery relative to keeping the initial proposal. Keep and the last three rows change the budget. Incomplete counts delivered work with an unfinished audit and no observed failure. A failed mandatory group cannot authorize delivery.

On this pass every incorrect delivery under the matched budgets failed a target test. None failed a designated stable regression test or had an incomplete audit. A lost solution can still be a regression in the requested behavior, as in the Seaborn example.

| Recursive vs. independent | Count |
| --- | ---: |
| Search seeds | 32 |
| Different selected rules | 3 |
| Different selected policies | 3 |
| Different routes | 3 |
| Seeds with changed scores | 1 |
| Issue and seed pairs | 1152 |
| Pairs with different actions | 49 |
| Pairs with different scores | 1 |
| Distinct issues affected | 1 |

## Fresh starts and retained programs

Every optimizer receives the same eight fresh starting policies per seed. The selected recursive optimizer scores 68.153. Differences subtract the named comparator. Matches count identical final vectors out of 256. Wins, ties and losses compare the eight-start mean per seed.

| Comparator | Score | Difference | Matches | Wins | Ties | Losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent | 68.121 | +0.033 | 232 | 2 | 29 | 1 |
| Initial optimizer | 68.099 | +0.054 | 244 | 2 | 30 | 0 |
| Untouched start | 68.793 | −0.640 | 0 | 6 | 3 | 23 |
| Fresh program | 68.077 | +0.076 | 232 | 2 | 29 | 1 |

The [path analysis](data/generations-20261214.json) follows each retained program in order. Each method has 992 slot transitions. The selection winner can differ from the last retained program.

| Search | Steps up | Flat | Steps down | Seeds up | Tied | Seeds down | Mean change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Recursive | 127 | 744 | 121 | 10 | 12 | 10 | +0.184 |
| Independent | 223 | 531 | 238 | 12 | 2 | 18 | −0.326 |

## Changing the replies

We locked the policies before drawing any transfer reply. In two further passes, all four responses per issue were drawn again. Each review saw its own initial proposal. The first row is the primary comparison. The mean describes repeated measurements of the same tasks. See the [full record](data/draws-20261214.json).

| Pass | Varying | Recursive | Independent | Fixed probe | Endpoint Δ | Fresh Δ | vs. initial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 2 | 67.882 | 68.056 | 72.222 | −0.174 | +0.033 | +0.054 |
| Second | 1 | 65.451 | 65.451 | 66.667 | 0.000 | +0.011 | +0.011 |
| Third | 2 | 68.056 | 68.229 | 72.222 | −0.174 | +0.054 | +0.033 |
| Mean | 1.667 | 67.130 | 67.245 | 70.370 | −0.116 | +0.033 | +0.033 |

Varying counts issues with any difference in observed utility across actions. Endpoint and fresh differences compare recursive with independent search. The final column compares the selected recursive optimizer with the initial optimizer on common fresh starts.

| Number of passes with an action effect | Issues |
| --- | ---: |
| 0 | 33 |
| 1 | 2 |
| 2 | 0 |
| 3 | 1 |

Across-pass columns count the three pairs of passes on each of the 36 issues. The last two columns compare each arm with keeping the original within the same pass, also over 108 observations. Reply equality uses exact text digests.

| Arm | Pairs | Same prompt | Same reply | Different score | Changed vs. keep | Net vs. keep |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Start | 108 | 108 | 51 | 2 | 0 | 0 |
| Review | 108 | 51 | 79 | 0 | 1 | -2 |
| Gate | 108 | 51 | 75 | 0 | 4 | 1 |
| Probe | 108 | 49 | 74 | 4 | 4 | 5 |

## When responses vary together

Each block draws a common pass. Reviews compete for 18 slots across the entire batch. The [exact calculation](RECOMBINATION.md) preserves each issue's complete record. The columns subtract the named comparator from recursive search. The first two concern selected policies, the last three concern optimizers evaluated on fresh starts.

| Block | Assignments | Policy vs. independent | Policy vs. fixed | Optimizer vs. independent | Optimizer vs. initial | Optimizer vs. untouched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Batch | 3 | −0.116 | −3.241 | +0.033 | +0.033 | −0.336 |
| Repository | 243 | −0.116 | −3.241 | +0.033 | +0.033 | −0.336 |
| Issue | 150,094,635,296,999,121 | −0.116 | −3.241 | +0.033 | +0.033 | −0.336 |

Each repository draws one pass in the next table. Counts describe the 243 possible combinations of the same replies. They have no sampling interpretation for new issues. [Exact totals](data/recombination-20261214.json).

| Recursive contrast | Positive | Zero | Negative | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| Endpoint vs. independent | 0 | 108 | 135 | −0.347 | 0.000 |
| Endpoint vs. constant | 0 | 0 | 243 | −7.292 | −1.215 |
| Fresh vs. independent | 243 | 0 | 0 | +0.011 | +0.076 |
| Fresh vs. original | 243 | 0 | 0 | +0.011 | +0.076 |
| Fresh vs. untouched | 0 | 0 | 243 | −0.846 | −0.076 |

The [post hoc calculation](REDUCTION.md) enumerates all 16 distinct inputs to the score function. Even when each issue gets its own pass, no assignment gives the recursive policy a higher score than the independent policy. The [integer frequencies](data/reduction-20261214.json) give the full distribution.

## Changing the initial proposal

The last two sources are archived SWE-agent submissions. All reviews are fresh Codex calls. The second block uses the intersection of issues across the three sources and reallocates the budget within it. Only reviewer costs are comparable across sources. These are dependent panels with different starting work.

| Set | Source | Issues | Reviews | Keep | Recursive | Independent | Fixed probe | Endpoint Δ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eligible | Codex | 36 | 18 | 69.444 | 67.882 | 68.056 | 72.222 | −0.174 |
| Eligible | Sonnet 3.7 | 29 | 14 | 37.931 | 53.879 | 53.879 | 51.724 | 0.000 |
| Eligible | Sonnet 4 | 30 | 15 | 60.000 | 61.458 | 61.458 | 60.000 | 0.000 |
| Common | Codex | 26 | 13 | 69.231 | 69.231 | 69.231 | 69.231 | 0.000 |
| Common | Sonnet 3.7 | 26 | 13 | 38.462 | 54.567 | 54.567 | 53.846 | 0.000 |
| Common | Sonnet 4 | 26 | 13 | 61.538 | 63.221 | 63.221 | 61.538 | 0.000 |

Paired differences across the 32 searches, recursive minus independent. Spread is the population standard deviation over the fixed seeds. The same cases recur across searches and sources.

| Starting work | Wins | Ties | Losses | Mean | Spread |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | 0 | 31 | 1 | −0.174 | 0.967 |
| Sonnet 3.7 | 1 | 30 | 1 | 0.000 | 1.724 |
| Sonnet 4 | 0 | 32 | 0 | 0.000 | 0.000 |
| Pass 2 | 0 | 32 | 0 | 0.000 | 0.000 |
| Pass 3 | 0 | 31 | 1 | −0.174 | 0.967 |

## How much can the schedule change?

Totals before normalization. The probability of reaching the maximum is for a uniform set of reviewed issues with independently uniform review modes. [Exact counts](data/opportunity-20261214.json) and [derivation](LIMITS.md).

| Panel | Issues | Varying | Reviews | Scores | Low | High | Class low | Class high | Hit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit | 40 | 3 | 20 | 6 | 29 | 34 | 29 | 34 | 20.51% |
| Selection | 16 | 0 | 8 | 1 | 8 | 8 | 8 | 8 | 100.00% |
| Primary | 36 | 2 | 18 | 4 | 23 | 26 | 23 | 26 | 22.54% |
| Sonnet 3.7 | 29 | 5 | 14 | 6 | 11 | 21 | 11 | 21 | 0.56% |
| Sonnet 4 | 30 | 1 | 15 | 2 | 18 | 20 | 18 | 20 | 50.00% |

## Changing the rule for delivery

Mean outcomes for the first pass. The last four columns show a receiver that requires the probe before delivery, with the original audit as the outcome. The additional requirement applies to the fallback too.

| Policy | Pass | Fail | Held | New pass | New fail | New held | New score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Recursive | 30.000 | 5.562 | 0.438 | 29.688 | 4.562 | 1.750 | 69.792 |
| Independent | 30.031 | 5.531 | 0.438 | 29.719 | 4.531 | 1.750 | 69.965 |
| Fresh program | 30.062 | 5.500 | 0.438 | 29.750 | 4.500 | 1.750 | 70.139 |
| Direct | 30.000 | 5.562 | 0.438 | 29.656 | 4.562 | 1.781 | 69.705 |
| Random walk | 30.000 | 5.562 | 0.438 | 29.656 | 4.562 | 1.781 | 69.705 |
| Fixed review | 29.000 | 6.000 | 1.000 | 29.000 | 5.000 | 2.000 | 66.667 |
| Fixed gate | 30.000 | 6.000 | 0.000 | 29.000 | 5.000 | 2.000 | 66.667 |
| Fixed probe | 31.000 | 5.000 | 0.000 | 31.000 | 4.000 | 1.000 | 75.000 |

## Changing the evidence used to grade a fixed delivery

The [sensitivity analysis](AUDIT-SENSITIVITY.md) assigns one label to every distinct edit, including all its repeated uses. Each row compares recursive search with a control in the first pass. Lower and upper permit one passing edit to fail. The last columns require supplemental checks while preserving admission. An unmeasured wider check leaves the original label unchanged.

| Contrast | Action changed | Delivery changed | Active edits | Audit | Lower | Upper | Probe | Wider |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Policy vs. independent | 49 | 17 | 17 | −0.174 | −0.521 | +0.174 | −0.174 | −0.174 |
| Policy vs. fixed probe | 415 | 155 | 25 | −4.340 | −8.160 | +1.042 | −6.076 | −4.340 |
| Optimizer vs. independent | 344 | 91 | 29 | +0.033 | −0.098 | +0.184 | −0.011 | +0.033 |
| Optimizer vs. initial | 106 | 23 | 25 | +0.054 | −0.011 | +0.119 | +0.011 | +0.054 |

An active edit has a different total number of deliveries under the two procedures. The [full record](data/sensitivity-20261214.json) includes all budgets with nonzero influence and results for all five panels.

## Dependence on the project mix

| Site | Issues | Within site | Omit | Omit and rerank | Reranked vs. fixed probe |
| --- | ---: | ---: | ---: | ---: | ---: |
| mwaskom/seaborn | 2 | −3.125 | 0.000 | 0.000 | −1.287 |
| pallets/flask | 1 | 0.000 | −0.179 | −0.179 | −4.464 |
| pydata/xarray | 20 | 0.000 | −0.391 | −0.391 | −7.031 |
| pylint-dev/pylint | 6 | 0.000 | −0.208 | −0.208 | −5.208 |
| pytest-dev/pytest | 7 | 0.000 | −0.216 | −0.216 | −5.388 |

The first three contrasts compare recursive and independent selection. Omit keeps the routes of the remaining issues fixed. Reranking reallocates the remaining review slots. Signs are unchanged under all five penalties for failing delivery in [the record](data/results-20261214.json). With a difference in only one repository, all 32 sign assignments give the same absolute contrast.

## Reusing edit history

Expected changes per 100 issues after forcing one edit, averaged over all menus and 32 histories. Final uses the last training policy. Reset restores the common starting policy. Rotated averages the 15 nonidentity shifts of feature names. See [the derivation](EDIT-HISTORY.md) and [exact numerators](data/memory-20261214.json).

| Panel | History | Final | Rotated | Empty | Reset | Rotated | Empty |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit | Direct | 0.000 | 0.000 | 0.000 | +0.973 | +0.705 | +0.677 |
| Fit | Random walk | −0.114 | −0.136 | −0.139 | +0.980 | +0.704 | +0.677 |
| Primary | Direct | +0.002 | +0.011 | +0.010 | −1.350 | −1.361 | −1.331 |
| Primary | Random walk | +0.006 | −0.002 | −0.002 | −1.265 | −1.349 | −1.331 |
| Sonnet 3.7 | Direct | +0.005 | −0.015 | −0.005 | +0.798 | +0.907 | +0.862 |
| Sonnet 3.7 | Random walk | −0.008 | +0.009 | +0.006 | +0.689 | +0.913 | +0.862 |
| Sonnet 4 | Direct | +0.039 | +0.041 | +0.036 | +0.432 | +0.445 | +0.417 |
| Sonnet 4 | Random walk | −0.018 | −0.026 | −0.030 | +0.431 | +0.446 | +0.417 |

## Presenting the same patch in different ways

For the [paired experiment](REPRESENTATION.md), a plain reviewer saw an initial patch in each of three forms, in a separate session every time. The first comparison changes only explicit final line endings. All versions produce identical files. Retain counts empty arrays. Same counts unchanged candidate bytes. Stable includes fallbacks to the same delivery or refusal. Rejected counts review replies failing admission. Net is the sum of the signed outcomes. See the [measurements](data/presentation-20261214.json).

| Representation | Retain | Same | Stable | Rejected | Held | Pass | Fail | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 29 | 29 | 29 | 1 | 1 | 30 | 5 | 25 |
| Final newline | 18 | 24 | 24 | 1 | 1 | 30 | 5 | 25 |
| Archive format | 17 | 22 | 22 | 1 | 1 | 29 | 6 | 23 |

Paired comparisons give counts of issues with more, equal or fewer explicit retentions. The two rightmost columns give the difference in retention in percentage points and in net points per 100. The repeat control measures ordinary variation between two replies to identical prompts.

| Issues | Pair | n | More | Equal | Fewer | Retention Δ | Score Δ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | Final newline vs. Original | 36 | 0 | 25 | 11 | −30.556 | 0.000 |
| All | Archive format vs. Original | 36 | 0 | 24 | 12 | −33.333 | −5.556 |
| All | Archive format vs. Final newline | 36 | 1 | 33 | 2 | −2.778 | −5.556 |
| Identical prompts | Archive format vs. Final newline | 19 | 0 | 18 | 1 | −5.263 | −10.526 |
| Different ranges | Archive format vs. Final newline | 17 | 1 | 15 | 1 | 0.000 | 0.000 |

Two exploratory controls check repeated prompts and order. The first row compares a new review with its earlier plain review on the primary pass, using the same prompt. Exact reply digests matched 27 times. The last two rows compare explicit newline against original, separating cases where each came first. The last column sums the score changes before normalization.

| Check | Issues | More retentions | Equal | Fewer | Net change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original again | 36 | 2 | 32 | 2 | 2 |
| Original shown first | 18 | 0 | 15 | 3 | 0 |
| Explicit shown first | 18 | 0 | 10 | 8 | 0 |

At fixed response positions, 411,600 of 788,889,024 conditional assignments of the two labels give an absolute difference of 11 retentions. The [post hoc derivation](PRESENTATION-CHECK.md) states what stays fixed and why this count has no population significance interpretation.

## Inference and time

Observed calls, tokens and seconds for constructing the response tables. Input includes cached tokens. Cost of obtaining the original archived patch is unknown. Median and 95th percentile refer to individual live calls. The elapsed column sums measured client durations. Records include startup and concurrent host activity.

| Panel | Calls | Archived | Input | Cached | Output | Elapsed | Median | p95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit | 160 | 0 | 2,206,947 | 1,320,960 | 24,314 | 1,245.4 | 6.122 | 14.789 |
| Selection | 64 | 0 | 883,716 | 536,576 | 9,712 | 491.0 | 5.782 | 16.012 |
| Primary | 144 | 0 | 1,984,299 | 1,296,896 | 14,857 | 960.2 | 5.500 | 14.492 |
| Sonnet 3.7 | 87 | 29 | 1,206,504 | 796,928 | 15,081 | 690.4 | 6.833 | 13.944 |
| Sonnet 4 | 90 | 30 | 1,238,925 | 832,000 | 13,671 | 688.5 | 6.571 | 12.452 |
| Pass 2 | 144 | 0 | 1,984,485 | 1,381,376 | 16,211 | 982.0 | 5.461 | 16.121 |
| Pass 3 | 144 | 0 | 1,984,524 | 1,368,576 | 15,581 | 976.2 | 5.582 | 14.391 |
| Presentation | 108 | 0 | 1,484,579 | 1,037,312 | 13,113 | 759.1 | 5.718 | 15.367 |
| Total | 941 | 59 | 12,973,979 | 8,570,624 | 122,540 | 6,792.9 |  |  |

All calls reported zero tool events and unchanged workspace snapshots. Mean costs for the 54-call primary routes are below. The last two columns stop each route before the first review that exceeds a common realized token budget of 250,549 for second calls. Future lengths would be unknown online.

| Policy | Tokens | Cached | Output | Client s | Checks s | Capped reviews | Capped score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Recursive | 758,950 | 486,816 | 7,269 | 387.758 | 75.990 | 16.312 | 67.882 |
| Independent | 759,000 | 486,816 | 7,307 | 388.741 | 76.408 | 16.281 | 68.056 |
| Fresh program | 759,281 | 487,056 | 7,285 | 388.461 | 76.717 | 16.219 | 68.229 |
| Direct | 759,081 | 486,576 | 7,297 | 388.518 | 76.384 | 16.250 | 67.882 |
| Random walk | 758,441 | 486,176 | 7,245 | 387.320 | 75.789 | 16.344 | 67.882 |
| Fixed review | 752,637 | 485,376 | 6,437 | 364.689 | 59.594 | 17.000 | 63.889 |
| Fixed gate | 755,091 | 482,816 | 6,910 | 375.608 | 63.336 | 17.000 | 66.667 |
| Fixed probe | 756,327 | 493,056 | 6,813 | 382.609 | 87.005 | 17.000 | 72.222 |

## Verification on a second installation

| Panel | Distinct valid proposals | Groups | Case outcomes | Group differences |
| --- | ---: | ---: | ---: | ---: |
| Fit | 69 | 207 | 924 | 0 |
| Selection | 26 | 78 | 294 | 0 |
| Primary | 59 | 177 | 732 | 0 |
| Sonnet 3.7 | 95 | 285 | 1098 | 0 |
| Sonnet 4 | 95 | 285 | 1078 | 0 |
| Pass 2 | 57 | 171 | 701 | 0 |
| Pass 3 | 56 | 168 | 688 | 0 |
| Presentation | 58 | 174 | 700 | 0 |
| Total | 515 | 1545 | 6215 | 0 |

We additionally reproduced 4,241 regression outcomes in 263 wider groups. The [reproduction guide](REPRODUCE.md) separates direct execution from verifying published records. Distinct proposals are counted within each issue and panel. The same result can be reused for multiple actions. These figures count checks on the same underlying tasks, without adding independent issues.
