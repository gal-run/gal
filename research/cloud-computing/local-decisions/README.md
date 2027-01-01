# Compare local and coordinated decisions

This synthetic replay combines [study 004](../004-when-can-a-scheduler-act-alone/README.md) with the [window audit](../window-audit/README.md), which uses the preceding three studies. It was built after the paper and sits outside its registered experiment. Run `sh check.sh` here. To reproduce the [example rows](data/replay-20270101.csv), use `python3 -IBS compare.py --cases`.

## What the numbers mean

Two independent sites each supply 80 units on each of two resource axes. Current protected demand is 15, growth at most five per tick and peak 20. Return takes one tick. A complete worker requires two CPU and three memory units at site A, three CPU and two memory units at B. The illustrative architectures yield 20 complete places each after protection. We count the full capacity once in a common epoch before comparing the two placements.

A scheduler holding the 20 places at one site can bind only those places in the current period. The two queues have distinct request IDs. A second, idealized allocator can bind either site's unclaimed places for the same class, with perfect information and zero coordination overhead. The two outcomes are alternatives on the same input. Neither is a live allocation or an estimate of execution speed.

The [test](compare.py) checks the two-scheduler theorem's attaining burst and the concentrated, balanced and excessive cases. It independently rejects a stale grant, a missing provider, a duplicated request and an overlapping place despite the correct total count. A deliberate duplicate-request mutation must fail. The comparison assumes that the supplied inventory covers the whole relevant scope, queues are for the current epoch and local costs have already been validated. The single-step checker has no cross-epoch history, transfer protocol, crash recovery or authority to issue a reservation.

The [code](../LICENSE) and [text](../LICENSE-TEXT) licenses follow the research domain. Draft for review.
