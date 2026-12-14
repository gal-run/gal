# Why no combination of recorded replies gives the recursive policy a win

**Post hoc analysis of M39.** We developed this check after inspecting the three complete
response tables. The [planned calculation](RECOMBINATION.md) gives mean scores using a count
of higher priorities. This second calculation reranks full batches and recovers the distribution
of the paired difference, even when every issue can draw a different pass.

## Which inputs can change?

Hold the policies, issue order, budget and evaluation rule fixed. For each issue, keep the 16
observed features, the tie key and the four scores after fallback. Equal records give every
policy the same three priorities, preferred review and action scores. Replacing one by an equal
record also preserves its rank relative to every other issue. It therefore preserves every policy
score, even if the proposed source files differ.

For 32 issues this record is identical on all three passes. Each of the four remaining issues
has one record that occurs twice and another that occurs once. Let a letter be one when its
issue receives the pass listed below, zero otherwise.

| Indicator | Issue | Pass | Change from the more frequent record |
|---|---|---:|---|
| A | pytest 5840 | 3 | Probe scores +1 instead of −1 |
| B | Seaborn 3069 | 1 | Keep and probe each score +1 instead of −1 |
| C | Xarray 4094 | 1 | The edit is no longer a one-line substitution |
| D | Xarray 6938 | 1 | The edit no longer decreases the number of lines |

An issue can distinguish actions without changing from pass to pass. On Xarray 6992, for
example, gate and probe each earn +1 on every pass. Keeping the patch or requesting plain
review earns zero every time. Its contribution is included in every reranking.

## Exhaustive check

There are $2^4=16$ distinct inputs. For each, [the verifier](study/reduction.py) sorts all 36
issues under each of the 608 distinct policies using the [second scorer](study/recount.py).
It restores the original multiplicities of seeds and starts before subtracting. It computes
the value at zero and the four first differences, then verifies the resulting expression on
**all 16 inputs**. This last step matters. A priority change could have displaced a different
issue on one input, creating an interaction.

| Recursive result minus comparator | Net difference before normalization | Units | Mean per 100 |
|---|---:|---:|---:|
| Selected policy vs. independent | $-2A-2B$ | 1,152 | −0.116 |
| Selected policy vs. fixed probe | $-14-34A-36B$ | 1,152 | −3.241 |
| Fresh starts vs. independent | $1+4A+2B$ | 9,216 | +0.033 |
| Fresh starts vs. initial optimizer | $1+2A+4B$ | 9,216 | +0.033 |
| Fresh starts vs. leaving starts alone | $-8-18A-52B+D$ | 9,216 | −0.336 |

The units are 36 issues times 32 seeds or 256 common starts. Multiply the net difference by
100 and divide by the corresponding units. The sign statements hold for **every** choice of
one recorded pass per issue. The means hold for **any** joint distribution with uniform pass
marginals. In that case each letter has expectation $1/3$ and there are no interaction terms.
Independence is unnecessary for the means.

## Dependence changes the frequency of ties

With independent draws per issue the four changing issues have $3^4=81$ equiprobable pass
assignments. Each represents $3^{32}$ complete assignments. Counting pass assignments preserves
the relative frequencies of the two records for each issue. Giving the 16 inputs equal weight
would alter these frequencies.

The selected recursive policy ties independent selection for 36 of the 81 assignments. It
loses two net points in 36 and four points in nine, before normalization. It trails the fixed
probe policy in all 81. Drawing by repository gives 108 ties and 135 losses against independent
selection among the 243 assignments. The [integer frequencies](data/reduction-20261214.json)
also cover the three intact passes and all fresh-start comparisons. The program checks the
weighted total for every method against [the original calculation](data/recombination-20261214.json).

More generally let $x$ be the probability that both A and B equal one. With uniform pass
marginals, a loss occurs with probability $2/3-x$, where $0\leq x\leq1/3$. Both endpoints can
occur. Giving the two issues the same pass makes their exceptional events disjoint. Pairing
pass 3 of pytest with pass 1 of Seaborn and matching the two remaining passes bijectively
makes them coincide. Either construction preserves both marginals and the same mean gap.

These are identities on the recorded tables. They say nothing about the score of an unobserved
reply, a rerun of training, an alternative reviewer or a new issue.
