# A promise before the next observation

Shay Panuilov · GAL Runtime · shay@gal.run · 1 January 2027 · Draft 0.5.0

Two machines have room between them for one more job. We know that the job can run on either machine. We know also that one machine is free. A message telling us *which* machine is free will arrive in a moment. Can we promise the job a place now?

An operator who may name the machine after the message can answer yes. An operator who must name it now can be wrong whichever machine is named. Both know exactly how many jobs will fit. The difference lies in what they are asked to promise.

We shall ask how much of a distributed system's work we can assign in advance, with the place included in each promise. We shall also ask what has to happen between finding an assignment and making it binding.[^help]

[^help]: Draft for author review. Codex assisted with research, writing, proofs, tests and typesetting. The author has yet to approve this text.

## § 1. The unit of an assignment

Take a short list of requests ready together. Give each a name and write down every way of carrying it out that is allowed during the decision. Such a way may use several providers at once. We call the complete choice a placement. Some requests have no placement. A plan names at most one placement for each request. A request left out of the plan waits.

For each constraint $i$ write the cost of the chosen placements in its own units. A processor on one machine, a processor on another and a shared storage service can supply three constraints. Count a service used by both machines under the same name. A guest's view of a processor adds no second processor. A quota can impose a further restriction, even if it describes no additional hardware.[^tree]

[^tree]: OpenStack Placement, [Modeling with Provider Trees](https://docs.openstack.org/placement/2026.1/user/provider-tree.html). A single allocation request may involve a sharing provider and providers from a tree.

Take the costs to be known, nonnegative integers, additive within each constraint. A placement may have different costs on different architectures. Express an exclusive device as a constraint of size one. If use varies in a known way over time, the same device in two disjoint intervals can give two constraints. Otherwise charge the whole period of possible overlap. Nothing in the calculation can infer a safe duration from a mean.

Let $C_i$ be the available supply before charges. Let $H_i$ be the obligations we must still honor and $P_{wi}$ the protection required in circumstance $w$ for the other users of the system. Include the work of keeping the service running and recovering it. Include in $H_i$ any old loan whose return we cannot yet establish. The same obligation must occur only once. The remainder is

$$b_{wi}=C_i-H_i-P_{wi}.$$

A negative remainder calls the baseline into question. We make no new offer from it. We require a nonempty finite list of possible circumstances. The list must cover the period of the promise, including the time until control can be recovered. A bound that errs on the safe side can support a conservative offer. It need not give the true maximum.

## § 2. The least room

Write $d_i(x)$ for the total cost of a plan $x$ and $v(x)$ for the number of requests it serves. For each separate constraint take

$$m_i=\min_w b_{wi}.$$

We do not suppose there is a circumstance in which all these minima occur together. In the opening example the two minima are both zero. Both machines are never occupied together.

If a plan will do in every circumstance, fix $i$ and consider a circumstance attaining its minimum. Then $d_i(x)\leq m_i$. Conversely each $m_i$ is at most the room in any circumstance. Therefore

$$\bigl(\forall w,\,\forall i,\ d_i(x)\leq b_{wi}\bigr)
\quad\Longleftrightarrow\quad
\forall i,\ d_i(x)\leq m_i.$$

*One ordinary placement calculation at the separate minima gives the largest number of requests we can assign in advance.*

The point is that the plan is held fixed while we change the circumstance. Adding room across machines before the comparison would discard the name of the machine. Adding the same storage budget once for each machine would create a second copy of that budget.

## § 3. What a message can change

Write $F(b)$ for the maximum of $v(x)$ over the plans fitting $b$. The empty plan is permitted. With no change in requests, costs or time available for work, compare

$$B=F(m),\qquad A=\min_w F(b_w),\qquad U=\max_w F(b_w).$$

Every plan counted at the minima is available in each circumstance. Thus $B\leq A\leq U$. If one circumstance has the least room on every axis, $B=A$. More generally equality holds exactly when some plan of size $A$ fits all the circumstances. The argument is a finite instance of the distinction between fixed and adjustable decisions in robust optimization.[^adjust]

[^adjust]: A. Ben-Tal, A. Goryashko, E. Guslitzer and A. Nemirovski, [Adjustable robust solutions of uncertain linear programs](https://doi.org/10.1007/s10107-003-0454-y), Mathematical Programming 99 (2004), 351–376.

Take $n$ requests, each of which can run on either machine. In one circumstance all $n$ places are at the first machine, in the other all are at the second. We have $B=0$ and $A=U=n$. Hence we cannot bound the loss from naming the machine early by any constant independent of the batch. Measuring the total more accurately would not help.

If the message distinguishes only some circumstances, divide the list into the groups the message distinguishes. Take the coordinate minima within each group, solve once for that group and take the least of the resulting counts. Splitting any group can only raise its minima. This gives a test of what information is worth obtaining. A message can also arrive too late. The comparison assumes the choice can still be made in time.

## § 4. Finding the plan

Start with the zero vector and the empty plan. Take the requests one at a time. For every vector retained so far try omitting the next request and try each of its placements separately. Discard any total exceeding the room. For each surviving total keep a plan of greatest count among those giving that total.

This calculation loses no attainable maximum. All future costs are nonnegative, so no continuation repairs an excess. At the same stage two plans with equal totals admit the same extensions because they face the same remaining requests. Appending the same extension preserves the order of their counts. Induction on the number of requests now gives the result. A kept plan also tells us how to check the answer by addition.

A local preference can do worse. Give each machine one place and let a shared service accept one user. A flexible request can take the first place and the service, or two places on the second machine and the service. Another request needs just the first place. A third needs the second place and the service. Taking the flexible request immediately leaves the other two waiting. Taking the latter two serves both. This comparison optimizes the count once. It says nothing about whether repeatedly making that choice would be fair.

## § 5. Making a promise

Two schedulers can compute the same correct assignment for the last place. Suppose each promises it to a different request. The calculation just given has been used correctly twice and the place has been promised twice. Optimistic schedulers therefore need a further decision at the owner of the resource.[^omega]

[^omega]: M. Schwarzkopf, A. Konwinski, M. Abd-El-Malek and J. Wilkes, [Omega](https://research.google/pubs/omega-flexible-scalable-schedulers-for-large-compute-clusters/), EuroSys 2013. The paper examines shared state and optimistic concurrency among schedulers.

Let a single decision cover all affected constraints, request identities and promises. At that decision the owner verifies that the plan still refers to eligible work and unchanged obligations, or calculates again. For each circumstance and each constraint the test is

$$d_i(x)\leq b_{wi}
\quad\Longleftrightarrow\quad
P_{wi}+H_i+d_i(x)\leq C_i.$$

After recording the additional debit everywhere together, the right side is precisely the invariant we began with. By induction every accepted decision preserves it. A local copy can apply this reasoning only to resources already set aside for its exclusive use. Such rights can leave work waiting elsewhere.[^escrow]

[^escrow]: V. Balegas and colleagues, [Extending Eventually Consistent Cloud Databases for Enforcing Numeric Invariants](https://arxiv.org/abs/1503.09052), 2015. See also Cloud Computing study 004 on the cost of independent decisions.

A missed reply gives no evidence that the debit failed. A stop request gives no evidence that the resource has returned. Keep the charge until the owner can establish its disposition. In particular, an old receipt for a previous use of the same place cannot pay the present debt. A version for one consumer alone cannot certify every other resource or the service's obligations.[^nova]

[^nova]: OpenStack, [Nova scheduling](https://docs.openstack.org/nova/2026.1/reference/scheduling.html) and [Placement API](https://docs.openstack.org/api-ref/placement/). Candidate selection, a claim and a successful build are distinct events.

## § 6. Where the conclusion ends

We checked all plans in the small experiment described in the supplement. In seventy cases the two separate maxima were equal and no common plan attained them. The count had no uncertainty at all. The decision still did.

A missing alternative can hide a feasible plan. An unrecorded obligation can make a proposed placement unsafe. An unforeseen change of eligibility, a delay beyond the protected interval or an interaction between jobs not captured by an additive constraint invalidates the corresponding comparison. If responses must survive these changes, require bounds that include them or withhold the offer.

The experiment can be contradicted by producing a larger legal common plan than the computed maximum, or a circumstance in which the proposed plan fails. A different test must be made on a running cloud. There one must establish that the owner of each obligation can observe it, keep it and eventually account for its return.
