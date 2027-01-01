# Study 004 · A period without communication

1 January 2027. Local protocol before enumeration. This is a continuation of the placement, lending and observation studies. The question concerns distributed scheduling with decentralized admission.

## Question and information

A physical pool has C interchangeable places, already safe through the interval. Several independent schedulers must answer irrevocably before they can exchange messages. Each knows only its local integer demand and a prior configuration. Across all possible runs, any combination of demands through the local peaks is possible. The service requirement is tested separately on bursts of total C. Schedulers have no live global total. One job consumes one place. Each accepted job and place is unique, and no claim expires or returns within the interval.

## Predictions

1. Safe independent decisions can be represented, for the purpose of maximizing local starts, by disjoint quotas. Prove the necessity from the simultaneous maxima and the sufficiency from conservation. Two schedulers promising the same last place must fail on a simultaneous request.
2. With two schedulers and unconstrained bursts, no safe fixed split can guarantee more than half the pool, rounded down, in immediate service for total demand C. A balanced split attains that guarantee.
3. With local peaks and any number of schedulers, predict the largest number left waiting for a burst of C as the largest positive excess of min(C, sum of peaks in S) over the quota of S, for any subset S. Derive an attaining burst. The subset is a mathematical certificate for small examples, with no claim of efficient large-scale computation.
4. For a pool of forty, determine the smallest and largest common peak in 20 through 40 permitting a guarantee of at least 38 immediate starts for two schedulers under the best fixed split. Distinguish a count of opportunities from measured utilization, useful execution or latency.

## Comparisons and pass rule

Compare unrestricted local promises, fixed disjoint quotas, and immediate decisions by an ideal serialized allocator that knows both demands and has no communication cost. Use no live resources. For two schedulers enumerate capacities 1 through 8, local peaks 0 through C whose sum reaches C, all full quota splits and all demand pairs through the peaks summing to C. For three schedulers run the same design through C = 5. Separately enumerate two local deterministic response functions for capacities 1 through 3, allowing each to start any number through its own demand, including nonmonotone choices. Check safety for every demand pair, not just bursts of total C.

Require exact agreement of the formula, the exhaustive adversary and a feasible attaining witness. Check the two-scheduler formulas and capacity boundaries in Lean. Compare derived answers with code. Keep zero demand, exhausted capacity, oversubscription and simultaneous cases. Mutations that forget a peer or that allow an order to consume the same place twice must be caught. Report every failed prediction. Distinguish product assumptions from constraints on possible simultaneous demand. Cite prior work and make no claim of novelty. Only after the paper, demonstrate the interface with prior synthetic residual places. Keep any private application out of the public examples.
