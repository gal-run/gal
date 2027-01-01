# What must a planner remember?

Shay Panuilov · GAL Runtime · shay@gal.run · 1 January 2027 · Draft 0.7.0

Twenty machines each have one free place. Two requests wait at each machine and can run only there. A common store can serve nineteen more requests. We can put one request on each of nineteen machines and no arrangement will do better. Why should a program that can remember sixteen thousand arrangements be unable to give this answer?[^assistance]

[^assistance]: Draft for author review. Codex assisted with the argument, formalization, experiments, source checks and typesetting.

The program has been keeping a record of which machines it used. For the operator who has to place the work this record is indispensable. For the next request it may have lost all interest. We shall ask precisely which differences between two records can affect the answer.[^prior]

[^prior]: For the general relation between dynamic programming and reduced decision diagrams see J. N. Hooker, [Decision Diagrams and Dynamic Programming](https://johnhooker.tepper.cmu.edu/DDandDP2.pdf). We make no claim of priority for merging equivalent states.

## § 1. What another request can observe

Consider a fixed batch. Each request has a list of allowed placements. We can choose one or pass it over. Each choice consumes a known nonnegative integer amount of each resource. A machine and a store shared between machines give different constraints. Take the amounts left after existing claims and protection as given.[^openstack]

[^openstack]: OpenStack Placement, [Modeling with Provider Trees](https://docs.openstack.org/placement/2026.1/user/provider-tree.html). A sharing provider may contribute to allocations on several hosts.

We seek the largest number that can start together. The order of the calculation has no bearing on eligibility. The choices already made affect the future only by the amounts left. If accepting one request changes another's menu, we must include the interaction among the constraints or abandon this assumption.

Suppose two partial plans leave respectively four and ten units of service. All the remaining requests together could consume at most three. Neither remainder excludes a continuation allowed by the other. Were there a remaining choice costing five units, the distinction could matter again.

For a request $j$ let $m_{ji}$ be the largest amount of resource $i$ used by any one of its options. Take it to be zero for an empty list. After processing the first $k$ requests form

$$S_i(k)=\sum_{j>k} m_{ji}.$$

To attain the largest use of one resource we may have to forgo the largest use of another. No joint attainment is required. Every continuation consumes an amount $d_i$ between zero and $S_i(k)$ on each resource.

## § 2. Which records can be joined

Let $r_i$ be the actual amount left by a feasible partial plan. Associate with that plan the numbers

$$z_i=\min\{r_i,S_i(k)\}.$$

For every continuation under consideration we have

$$d_i\le r_i \quad\Longleftrightarrow\quad d_i\le z_i.$$

The implication to the right uses the bound on $d_i$. The converse uses $z_i\le r_i$. Apply the equivalence to each resource. Two plans with the same list of $z_i$ therefore admit exactly the same continuations. They need not have used the same machines.

Retain a plan that has started the most requests among those with a common list. Replacing a discarded plan by this one keeps any continuation feasible and can only increase the number started. Every retained plan was available before the replacement. The greatest attainable number is consequently unchanged in either direction.

Begin with the empty plan. Extend each retained plan with each eligible choice that fits, and also keep the possibility of passing the request over. Compare all the resulting plans at the new boundary, including those that passed. Repetition gives the result for the whole batch. The chosen placements must accompany the retained plan, since at the last boundary every $z_i$ is zero.

*For a fixed menu and an additive count, the amount left on each resource need only be distinguished up to the greatest demand still possible on it.*

This suffices for comparison. It need not be the coarsest possible distinction. More importantly, no amount is released in making it. The charge is still obtained by adding the original costs of the chosen placements. In the presence of uncertainty the same reasoning applies separately to the least available amounts of study 005 and to each possible state.

## § 3. The cost of an order

Order first the two requests for one machine, then the two for another, and so on. After each pair neither request can recur. The only number still of interest from the finished pairs concerns the common store. Between the two members of a pair one machine also matters.

Now take a first request from each machine before considering any second request. After the first fifteen, with nineteen common units, every subset of these fifteen machines could have been used. Each still has a second request to come. Its residual of zero or one is preserved. This gives $2^{15}$ distinct records, already beyond the limit of 16,384. The physical problem is unchanged.[^ordering]

[^ordering]: A. Karahalios and W.-J. van Hoeve, [Variable Ordering for Decision Diagrams](https://www.andrew.cmu.edu/user/vanhoeve/papers/dd_portfolio.pdf), study ordering on a different problem. Our comparison uses exact plans and stops when a limit would be exceeded.

We can sometimes certify an order before doing the search. Put $P_i(k)=\sum_{j\le k}m_{ji}$. If the original budget is $b_i$, the difference between $\min\{b_i,S_i\}$ and $z_i$ is at most the amount consumed so far, hence at most $P_i$. It is also at most $S_i$. The difference is a nonnegative integer. At a boundary the number of distinct lists therefore cannot exceed

$$W(k)=\prod_i (1+\min\{P_i(k),S_i(k)\}).$$

Multiplying the preceding width by the number of options of the next request bounds the number of attempted extensions. Add these products and allow for every budget to be solved. A small bound certifies the order. A large one decides nothing.

We retained the original order when certified. Otherwise we brought together requests touching the same set of resources, provided the resulting order could be certified. Each named request moves with its alternatives. Every full assignment remains available with its original count and costs. Where neither bound sufficed we kept the original order and enforced the limits in the calculation.

## § 4. A trial of the distinction

We first kept the order fixed. All 13,824 small problems agreed with direct enumeration. Comparing the shorter records recovered four answers on the adjacent pairs. On the corresponding interleaved inputs the same four calculations still stopped. These failures suggested the second experiment.

With the change of order the case of nineteen common units required at most twenty-two retained records at a time and 377 attempted placements. All 256 shuffles of the same batch gave the answer nineteen. The result has a direct check. Nineteen distinct machines each surrender one place and the store supplies nineteen units. A twentieth request would exceed its supply.

Other inputs exhausted each of the two limits. No answer was returned for them. The bound counts records and attempts. It says nothing of the time for which the observations remain valid.

## § 5. What the machine must retain

In the calculation above an integer has no upper limit. In a program the amount in a single placement may already be the largest integer represented. It is then possible for the sum of two valid costs to look like a very small number. Using such a number as a bound would cause the machine to forget too much.

Let $M$ be the largest representable budget. Compute the bound from the end of the batch. If the contribution $x$ of the next request would exceed $M-y$ for the accumulated amount $y$, write $M$. Otherwise add $x$ to $y$. This gives $\min\{M,S_i\}$ at each step. Since $r_i\le M$, comparison gives exactly the same number as before. Similarly, test the next factor of the width against the width limit divided by the product so far, before forming the product.

The original debits call for the opposite treatment. We must never round one down. Reconstruct the named assignment, debit every resource anew, and compare the totals with those of the retained plan. If any check fails or a search stops early, withhold the entire answer. A solution for one possible state does not settle the comparison for another.

The question of who can grant a place is still open after the computation. For example, two schedulers could calculate the same nineteen placements from the same observations. Giving both the right to grant them would count the very same service twice. The program can run in several places. The authority over the common store must still account for each actual charge once.

A single missing option can invalidate the argument. Suppose that further work may use a machine omitted from the list. An apparent last use of that machine can now precede its actual last use. The next test of this calculation in a cloud must therefore establish the completeness of the alternatives, including the shared providers, for the whole decision. Without that evidence a smaller calculation can give a very precise answer to the wrong question.[^limit]

[^limit]: OpenStack Placement, [Configuration Options](https://docs.openstack.org/placement/2026.1/configuration/config.html), describes a limit on the number of generated allocation candidates.
