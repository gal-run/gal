# M39 · When the same issues compete for review

**Exploratory analysis.** Planned after inspecting the primary and archived panels, during the
second live pass and before scoring that pass. It uses only the three sets of replies in
[M36](REPEATED-RESPONSES.md). The policies, estimator and status of the primary test stay fixed.
There are no new model calls.

A batch has 18 review slots. If one initial proposal fails its gate on another pass, the router
can spend a review on it, displacing a different issue. Averaging the observed scores gives the
exact mean when an entire pass is drawn uniformly. What does that mean become if different
repositories or different issues receive different draws? In all cases, each issue keeps one
**complete record** from a single pass. Its initial reply, observed features, conditional revisions
and test outcomes travel together. Never graft a revision onto another proposal.

## Three ways to construct a batch

Partition the 36 issues into one block, five repository blocks or 36 individual blocks. Draw
one pass independently and uniformly for each block. Use the same assignment for every policy
and rerank all 36 issues together with the original priorities, tie order and budget. Evaluate
the expected score of the recursive, independent and fixed probe policies and of the resulting
policies from all four common-start comparisons. Report the recursive contrasts against
independent and fixed probe for the endpoint and against independent, initial and untouched
for fresh starts. Also count positive, zero and negative contrasts over the 243 repository
assignments. Each contrast first averages over the original common seeds and starts.

These three assumptions preserve each issue's empirical distribution over responses. They change
which other issues receive a response from the same pass. The exercise does not infer a response
distribution for new problems or estimate a confidence interval. Assignment counts are a property
of a finite table. The number of actual replies stays fixed.

## Exact calculation

Write $B(i)$ for the block containing issue $i$, and let the number of blocks be $m$. With a
policy fixed, condition on observing pass $p$ for that block. Order candidates by decreasing
review priority with the original hash breaking ties. Let $a$ be the number of issues in the
same block ahead of $i$ in pass $p$. For every other block $b$ and pass $q$, let $h_b(q)$ count
members of that block ahead of this particular issue and pass. The number of assignments in
which $i$ has this pass and receives one of the $k$ reviews is

$$
C_{ip} = \sum_{r=0}^{k-1-a} [z^r] \prod_{b\ne B(i)}
                    \left(\sum_{q=1}^3 z^{h_b(q)}\right).
$$

An empty sum gives zero. Each term in the expansion chooses one pass per other block. Its
exponent is the number ahead of $i$ outside its block. Adding $a$ and comparing with $k$ therefore
counts precisely the assignments in which $i$ gets a review. Summing $C_{ip}$ over issues and
passes gives $k3^m$, since each assignment selects exactly $k$ issues.

Let $u_{ip}$ denote the score of keeping that proposal, and $g_{ip}$ the difference between the
policy's preferred review and keeping it on the same record. The expected net per 100 is

$$
\frac{100}{36}\left(\frac{1}{3}\sum_{i,p} u_{ip}
                  +\frac{1}{3^m}\sum_{i,p} C_{ip} g_{ip}\right).
$$

This follows by summing the selected gains over the assignments and dividing by their count.
No step treats priority, gate status and utility on the same issue as independent. Evaluate
the integer counts before averaging over the frozen policies. Cross-check them by direct
enumeration for the batch and repository cases and on small synthetic instances with ties.
The issue case has $3^{36}=150{,}094{,}635{,}296{,}999{,}121$ equally weighted assignments.

An expectation may change when the block structure changes even if no new patch is evaluated.
That difference measures competition for review under the specified construction. It does
not show which construction best represents future use.
