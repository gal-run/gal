# M34 · How much can a routing policy change?

**Exploratory.** We added this analysis after inspecting the fitting panel and before scoring the
selection or transfer panels. On 37 of 40 fitting issues the four actions gave the same measured
utility. This motivated a calculation of how much the benchmark could distinguish at the same
budget. These checks use no further model calls and cannot feed selection.

## Unrestricted schedules

Let $u_i(0)$ be the score of keeping the first proposal, after admission. Let $u_i(a)$ include
admission and fallback for one of the three possible review calls. For a batch of $n$ issues and
exactly $k$ reviews there are $\binom{n}{k}3^k$ labeled schedules. Count schedules achieving a
net utility $s$ by taking a coefficient of a Laurent polynomial.

$$
N(k,s)=[t^k z^s]\prod_{i=1}^n\left(z^{u_i(0)}+t\sum_{a=1}^3 z^{u_i(a)}\right).
$$

Expanding a factor chooses one action. Each review adds a power of $t$. Each net score is a
power of $z$. Keep equal-valued choices separate. An exact integer dynamic program maintains
counts by budget used and score, dropping states that cannot end with $k$ reviews. Normalizing
by the number of schedules gives the score distribution under a uniformly sampled subset and
independent uniform review modes. Neither the learned optimizer nor the independent rewrite
control samples schedules this way. A large point mass at the best score is a property of the
table. It cannot establish significance for a learned method.

As a second derivation, start at $\sum_i u_i(0)$. The maximum adds the $k$ largest
values of $\max_{a>0}u_i(a)-u_i(0)$. Any schedule choosing a smaller change while leaving a
larger one unused can exchange the two without spending another call. For the minimum, choose
the $k$ smallest changes using the worst available review on each issue. Both bounds hold even
when the budget forces a harmful revision.

## Controllers with the same information

The unrestricted optimum might need information a router never sees. Group issues by their
complete observable feature vector. An arbitrary deterministic mapping from a vector to an
action and a priority is a relaxation of the linear policies in the experiment. Preserve the
original hash tie order. This yields a second pair of exact extrema.

For any priority threshold at the last selected review, a feature class lies entirely above,
entirely below, or at the threshold. In the last case, its selected members form a prefix of its
hash order. Every such class must share the **same global hash cutoff**. Enumerate that cutoff.
For each class choose all members, no members or precisely the prefix up to that cutoff. The
chosen members share one review arm. Combine the class minima and maxima by a second budget
dynamic program. Retain only totals that use exactly $k$ reviews.

Conversely, give fully selected classes priority two, partially selected classes one and
unselected classes zero. Sorting the classes at priority one by the shared tie rule selects
exactly the prescribed prefixes. Hence the method is exact for arbitrary priorities and arms
by class. A linear policy may still attain a narrower interval. Neither bound can identify
the value of an unrecorded response.

[The code](study/opportunity.py) checks the distribution, endpoints and grouped extrema
against direct enumeration for small examples. [The paired diagnostic](study/support.py)
separates changes to expression syntax, numerical policy weights, actual decisions, issue
utilities and total utility. This distinction matters when different actions produce equally
good work, equally bad work or gains and losses that cancel.

## When is a behavioral copy forced?

This diagnostic was added after inspecting the first-step profiles and before scoring transfer.
The parent ranks each of eight possible coefficient edits by a scalar on each of eight fixed
menus. At the initial outer step it scores a proposed successor by the mean of those same scores
at the edits that successor recommends. The evidence used here is entirely from fitting.

If a parent-profile copy is offered, a winning successor must maximize the parent's score at every
menu. The sum of the nonnegative gaps can be zero only if each gap is zero. Thus all winning
successors copy the parent **if and only if** no offered profile differs while achieving every
pointwise maximum. This permits ties in the underlying menus. It is stronger than testing whether
each menu has a unique maximum. A behavioral copy takes the same sequence of steps from the
same start. Equal fitting scores permit retention even when the program text changes. The
[base proof](formal/Choice.lean) and [offer-specific proof](formal/Offered.lean) separate the two
statements. Later programs can rank rewrites by other quantities, so no such guarantee follows
for the entire trace.

[The enumerator](study/identity.py) reconstructs all 256 first-step offers from fitting data without
scoring extra policies. A copy was available on 30 of the 32 seeds and forced on 29. Self-selection
repeated the parent profile on 30 seeds, including 28 syntax changes. The recorded independent
draw did so on six seeds, including five syntax changes. All seeds had at least one tied maximum.
These are counts of proposed profiles, before training acceptance.

Let $c_s$ count copies among the eight offers of seed $s$. Under independently drawing one offer
per seed uniformly, the count distribution is the coefficient sequence of the following polynomial.

$$
8^{-32} \prod_{s=1}^{32} ((8-c_s)+c_s z).
$$

The expected count is $66/8=8.25$. [The integer calculation](data/identity-20261214.json) keeps
duplicates and treats the observed menus as fixed. It describes the mechanism under a specified
random choice law. It does not estimate performance or predict a new repository.
