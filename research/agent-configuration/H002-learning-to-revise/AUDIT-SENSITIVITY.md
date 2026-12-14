# M37 · How much does the conclusion depend on individual audit labels?

**Exploratory.** In fitting, every reviewed proposal on Django issue 16263 passed the main
audit and failed an optional target. One audit label can also be reused many times. We specified
this sensitivity analysis during transfer collection, after seeing fitting and selection data and
**before scoring transfer**. The gate, selected programs, response tables and primary estimand
remain fixed.

## Count each delivered change once

Consider one panel and two policies or optimizers compared on $n$ issues across $s$ paired
evaluations. Consolidate identical delivered edits by their binding to the issue, base revision
and proposed bytes. A withheld delivery has utility zero and no label. For each delivered edit
$j$ let $y_j$ be its audit label, $+1$ or $-1$. Let $w_j$ count its deliveries under the first
procedure minus its deliveries under the second. One label applies across all occurrences,
including identical replies, fallback and repeated search seeds. Scores must agree on duplicate
bindings within a panel. Report any conflict instead of silently pooling conflicting observations.

By rearranging finite sums the observed difference in points per 100 issues is

$$
D=\frac{100}{ns}\sum_j w_j y_j .
$$

A difference between routes can therefore have no observable effect even under a completely
different audit. Under arbitrary binary labels, the sharp interval is
$[-100\sum_j|w_j|/(ns),\ 100\sum_j|w_j|/(ns)]$. Each extreme is attained by matching or
opposing the signs of all nonzero weights. A zero width identifies an exact tie for every
assignment of the binary labels to these edits.

## Bounded label changes

Flipping label $j$ adds $-2w_j y_j$ to the unnormalized numerator. To maximize over at most
$b$ flips, take up to $b$ largest positive terms. To minimize, take the most negative ones.
An exchange replacing a less helpful selected term with a more helpful unselected term preserves
the budget and weakly improves the bound. Dropping a harmful term is allowed. Thus both extrema
are sharp. We compute the full sequence of attainable extrema, including $b=0$, $b=1$ and the
least number of flips needed to attain a strictly positive or negative contrast. We repeat
the calculation allowing only positive labels to become negative, as when adding new tests.
These are ranges, without a claim that every interior value is attainable.

Apply the calculation to recursive versus independent search, to the selected constant at the
endpoint, and to both fresh-start contrasts. Use the live panel, the two archived starting
sources and the two repeat passes separately. For the observed supplemental probe and wider
checks, report the actual contrast after counting observed failures as incorrect. An unavailable
check leaves that label unchanged. Do not treat this as a procedure for changing admission.

These bounds concern evaluation of already selected rules. They condition on the original
training scores and the original admission decisions. They do not reassign training labels,
retrain the learner, estimate the frequency of test errors or identify the truth of the underlying
feature request. Binary labels need not be independently wrong, and particular new tests can
impose restrictions that narrow the intervals.
