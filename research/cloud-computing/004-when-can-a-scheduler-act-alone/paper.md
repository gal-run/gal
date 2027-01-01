# When can a scheduler act alone?

## One place, two promises

A cloud has one place left. Two schedulers saw it free. A request arrives at each before either can hear from the other. If either scheduler would promise the place when acting alone, what should happen when both requests arrive?

We first have to ask what the promise means. A proposal may fail when someone tries to claim the place. A commitment has already reserved the place for its caller. A second commitment to the same place would break at least one promise.

**Abstract.** Consider a fixed pool of interchangeable places. During an interval without coordination each scheduler must decide immediately how many local requests to admit. We show that every safe deterministic rule is dominated by one using disjoint quotas when all combinations of local demand are possible. We derive the largest number of requests that could be left waiting by a given division of capacity and construct a burst attaining it. On a pool of forty places divided between two schedulers, unrestricted concentration of demand reduces the best worst-case service to twenty. A verified upper bound of twenty-two requests per scheduler raises the guarantee to thirty-eight for a burst of forty.

[Figure 1. One pool, two bursts](data/frontier-20270101.csv)

The question belongs to distributed systems. Several computers can do the work even if one service commits the assignments. To study decentralization we must say which decisions can bind the system without consulting another party.

## Information before the decision

Let $C$ be the number of complete places available throughout one decision period. They have already passed the placement and safe-return checks of studies 001 and 002. Each place serves one job. The jobs are distinct. Each reaches exactly one scheduler. A place has one owner at a time. No place returns during the decision.

Scheduler $i$ observes its demand $d_i$ between zero and a known peak $p_i$. Its deterministic local response $f_i(d_i)$ is an integer between zero and $d_i$. The configuration is fixed before the demands arrive. The safety question covers the Cartesian product of the local ranges. The quality question will ask what happens on the subset with $\sum_i d_i=C$.

**The distinction matters.** If an external mechanism already guarantees total demand at most $C$ and places can be assigned without collisions, accepting all requests can be safe. A trace in which total demand happened to equal $C$ supplies no such guarantee for the next decision.

**The local limit.** For each scheduler take $r_i=\max_d f_i(d)$. All maxima may occur together. Hence safety in the count model requires

$$\sum_i r_i\leq C.$$

Conversely, assign disjoint sets of $r_i$ places ahead of time. Scheduler $i$ can admit $\min(d_i,r_i)$ jobs. That response is at least $f_i(d_i)$ at every local input and the combined count respects capacity. This also covers nonmonotone response functions. The numerical inequality alone cannot protect concrete place identities if two schedulers receive the same one.

The one-place question now has a precise answer. If both maxima are one, they exceed the pool. Either preassign the place, coordinate the claim before committing, or allow a refusal while ownership is uncertain.

## Which burst strands the most work?

Assume $\sum_i p_i\geq C$. For a set $S$ of schedulers let $p(S)$ and $r(S)$ be their combined peaks and quotas. For a fixed quota split, the greatest number left waiting on a burst of total $C$ is

$$W=\max_{S}\{\min(C,p(S))-r(S)\}.$$

The empty set contributes zero. The least immediate service is $C-W$.

**Upper bound.** In any burst let $S$ contain the schedulers whose demand exceeds their quotas. Every unserved request belongs to that set. The total waiting is $d(S)-r(S)$. Demand there can be no greater than its own peaks or the entire burst. Taking the largest such expression gives the bound.

**Attainment.** Choose a maximizing set and fill its queues first up to $\min(C,p(S))$. Distribute any remainder outside the set, which has enough combined peak by hypothesis. At most $r(S)$ can be served inside it. This leaves at least $W$ unserved. The preceding bound makes that count exact. The subset search is exponential in the number of schedulers. It is a small-system reference calculation.

**Two schedulers.** Write their peaks as $p,q\leq C$ and their quotas as $r,s$ with $r+s=C$. Then $W=\max(0,p-r,q-s)$. If either can receive all the demand, minimum service is $\min(r,s)$. The best guarantee is $\lfloor C/2\rfloor$, attained by splitting as evenly as possible.

More generally with $h$ schedulers each able to receive all $C$ requests, send every request to the smallest share. For any distribution, either one scheduler reaches its share or every request is served. Hence the best guarantee is $\lfloor C/h\rfloor$. This consequence assumes positive $h$ and transferable job types. The formal proof covers the two-scheduler result.

## Forty places under a local rule

Fix $C=40$. Put a common upper bound $p$ on demand at each scheduler. A burst of forty is possible for $20\leq p\leq40$. Every full split gives one scheduler at most twenty. Giving each twenty minimizes the larger excess and guarantees $60-p$ immediate starts.

[Figure 2. Guaranteed immediate starts](data/frontier-20270101.csv)

For a guarantee of thirty-eight, either side may receive at most twenty-two. At twenty-three a burst of twenty-three and seventeen starts only thirty-seven. A perfectly informed allocator can start all forty in this model. We gave it free communication and perfect assignment to isolate the cost of local information. Actual latency and failures remain unmeasured. Thirty-eight places is a count of immediate decisions. It is a different quantity from 95% physical utilization.

**Finite checks.** We enumerated all full splits with peaks permitting a burst of capacity for two schedulers through capacity eight and three through capacity five. Every constructed worst case matched an independent enumeration of all eligible bursts. Shortfall means some full burst left work waiting.

| Schedulers | Peak and quota cases | Bursts checked | Cases with shortfall |
|---|---:|---:|---:|
| Two | 1,154 | 3,662 | 1,110 |
| Three | 6,075 | 40,179 | 6,020 |

Each case receives one count. These frequencies do not predict a deployed workload. The forty-place comparison separately checks every full split for each possible common peak in the specified range.

## Where a real system coordinates

**Compare the decisions.** [Omega](https://research.google/pubs/omega-flexible-scalable-schedulers-for-large-compute-clusters/) allows parallel scheduling with shared state and optimistic concurrency control. [Sparrow](https://people.csail.mit.edu/matei/papers/2013/sosp_sparrow.pdf) explores decentralized scheduling with sampling and late binding. Both suggest a question to ask of any design. At what instant, and by whom, is an offer made exclusive? Neither system is represented by the one-period local rule in its entirety.

The requirement that independent decisions preserve a common invariant is closely related to [invariant confluence](https://www.vldb.org/pvldb/vol8/p185-bailis.pdf). [Balegas and colleagues](https://arxiv.org/abs/1503.09052) describe numeric invariants with distributed rights. Our contribution here is a finite capacity exercise and a checkable shortfall witness. We make no claim to have invented escrow or proved a general impossibility for distributed schedulers.

**First comparison for an operating cloud.** Keep the current placement service as the reference. [Nova's documented scheduling flow](https://docs.openstack.org/nova/latest/reference/scheduling.html) separates candidate selection from resource claims and allows a claim to fail after another process consumes capacity. [Placement](https://docs.openstack.org/api-ref/placement/) documents provider and consumer generations. Verify the deployed versions and what a successful claim covers before interpreting any event as exclusive.

Record request eligibility, physical place identity, the decision owner, the accepted claim, any failed attempts and the instant of verified return. Match clocks and preserve the service and recovery obligations through that instant. Replay fixed quotas and the actual claim path on the same requests. Separate time blocked by incompatible resources, local ownership and coordination. A machine may be busy on another obligation while a scheduler records an unused quota.

**Limits.** We have not modelled ownership transfers in flight, duplicate requests after a restart, partitions that outlast the protected horizon, distributed transactions, queue fairness or a service deadline. A transfer requires evidence that the old owner has lost the right to spend. A timeout by itself provides none. The experiment authorizes no change to the operating system.

## Verification and sources

**Protocol.** We fixed the question, finite cases, baseline and pass rules in a local record before running the enumeration. There was no independent registration. The formal specification covers simultaneous maxima, domination by quotas, conservation, the last-place conflict, the two-scheduler bound, an attaining burst and the forty-place boundary. The argument for larger sets is mathematical, with finite checks for three schedulers. Neither the implementation nor a running service has a formal proof here.

**Independent local rules.** For capacities one, two and three we tested all pairs of deterministic functions taking local demand to a count no greater than that demand. For each pair we tested all simultaneous inputs against the sum of the two maxima. At capacity three, 236 pairs were safe and 340 were unsafe. This design includes rules that accept less when demand rises. The two deliberate errors ignored a peer and admitted one extra right. Both caused the expected test failure.

**Research sources**

- M. Schwarzkopf, A. Konwinski, M. Abd-El-Malek and J. Wilkes. [Omega. Flexible, scalable schedulers for large compute clusters](https://research.google/pubs/omega-flexible-scalable-schedulers-for-large-compute-clusters/). EuroSys, 2013.
- K. Ousterhout, P. Wendell, M. Zaharia and I. Stoica. [Sparrow. Distributed, low latency scheduling](https://people.csail.mit.edu/matei/papers/2013/sosp_sparrow.pdf). SOSP, 2013.
- P. Bailis and colleagues. [Coordination Avoidance in Database Systems](https://www.vldb.org/pvldb/vol8/p185-bailis.pdf). Proceedings of the VLDB Endowment, vol. 8.
- V. Balegas and colleagues. [Extending Eventually Consistent Cloud Databases for Enforcing Numeric Invariants](https://arxiv.org/abs/1503.09052). Research preprint, 2015.

**Reproduction.** The accompanying source contains the local protocol, Lean specification, Python enumeration, tests and dated tables. Figures use the forty-place table. All examples are constructed. This draft received AI assistance in research, writing, typesetting, code and proofs. It awaits author review.
