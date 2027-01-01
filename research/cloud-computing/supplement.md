# Study 001. A queue with free capacity

**Question.** Does a total of free CPU and memory tell us whether a ready operation can begin? Even with the right processors, the resources can be on different machines.

**Design.** The study varies the free CPU units and GiB of memory on each machine from zero through four. One job needs two of each together. Each row examines all $5^4$ pairs of machine states. The identical states recur under different permissions. The exercise gives no distribution for a real workload.

| Allowed | States | Cloud sum passes | Allowed sum passes | Placement exists |
|:---|---:|---:|---:|---:|
| A | 625 | 484 | 225 | 225 |
| B | 625 | 484 | 225 | 225 |
| A or B | 625 | 484 | 484 | 369 |

If only A can run the program, the cloud sum gives 259 false approvals. If either machine can run it, the allowed sum still gives 115. Changing eligibility cannot move memory between machines. These are different problems with different remedies.

**A check over time.** A waiting job needs two GiB. One is free. One more is due back. The observed free amount remains one until a fresh observation confirms the return. It then becomes two. With stale evidence the answer is unknown. A second job requesting the same two must wait after the first claim.

**How fast could the batch finish?** Each independent task occupies one worker. We tried every assignment of the tasks to two workers. An assignment fixes the completion time because all tasks are ready at the start and each gap has constant duration. All times below are in seconds.

| Task durations | Gap | Assignments | Bound | Input order | Best |
|:---|---:|---:|---:|---:|---:|
| 2, 2, 2, 3, 3 | 0 | 32 | 6 | 7 | 6 |
| 2, 2, 2, 3, 3 | 1 | 32 | 8 | 9 | 8 |
| 2, 2, 2 | 0 | 8 | 3 | 4 | 4 |

The first two assignments that attain the bounds put all the shorter tasks on one worker. The third row is important. A lower bound alone would have led us to look for a scheduling improvement which cannot exist.

**Checks.** Lean proves the implication between the placement tests and the accounting inequality. A separate Python enumeration agrees with the decisions on all 1,875 cases. Replacing the local test by an aggregate check in an isolated copy admits the opening example and fails its regression test. The results are exact for the definitions given. No confidence interval for live performance can be estimated from these cases.

# Measuring an operating cloud

**Begin at the physical boundary.** Give every consumer a place in the account, including the cloud's own services, host work, nested guests, background jobs, maintenance, redundancy and recovery. Leave an explicit remainder for unidentified use. A new kind of work belongs in the account before it has a name. External dependencies can delay work without supplying local capacity.

**Record the promise.** For every activity specify who owns it, what must finish or remain available, how to recognise success, how late it may be, what it may interrupt and how a failed attempt is recovered. Measure costs for each compatible architecture and execution mode. Record whether the work can move, divide, pause, shrink or restart. A new label establishes none of these properties.

**Keep the clocks together.** For each physical provider, record the interval, total available supply, work done, protected commitments and confirmed releases. For every consumer record readiness, location, claim, actual use, outcome and cleanup. Split the record when demand, eligibility or available supply changes. Include shared storage, links and devices in their own units. Count borrowing against an actual owner. A loan that cannot be recalled in time is unsafe.

**Test a proposed objective.** During a wait for ready work, compare busy physical CPU time with online CPU time over the same interval. For each disjoint reservation, credit useful CPU time up to the size of that reservation. Divide the sum of the credits by the sum reserved. A burst by one consumer cannot hide an idle reservation held by another. Show the whole cloud and the compatible subset. Missing coverage or a zero denominator leaves the corresponding ratio unknown.

Here we propose targets of 95% CPU use and 90% useful reservation efficiency while ready work waits. A missed safe start remains a failure at either threshold. The targets describe a question for a field trial. They confer no permission to borrow a service's recovery allowance. Low demand, incompatible resources and engineering choices need separate explanations.

**Compare outcomes.** Replay arrivals against the same service promises. Repeat under sustained demand, work arriving in bursts and the loss of an eligible machine. Compare timely completions, delays for the slowest requests, wasted reservations, retries and successful recovery. A faster batch bought by losing acknowledged work is a failed comparison. A test that has yet to observe a failure mode leaves recovery open.

# What existing systems can supply

The work of placing, running and changing a workload is already divided among several projects. We would start with their existing interfaces. The following observations concern published designs. We ran no live comparisons of these systems.

**Choosing a place.** [OpenStack Placement](https://docs.openstack.org/placement/latest/user/index.html) can return possible allocations for resource and capability requirements. Nova selects a destination. A proof that a candidate fits at one instant still leaves a race with other claimants. [OpenStack Watcher](https://docs.openstack.org/watcher/2026.1/strategies/workload_balance.html) describes moving a running guest to balance workloads. Check whether the guest can move and charge for the resources used during transfer.

**Filling unused capacity.** [HTCondor](https://htcondor.readthedocs.io/en/lts/admin-manual/ep-policy-configuration.html) can divide a machine's resources into slots sized for arriving jobs. [TARDIS](https://cobald-tardis.readthedocs.io/en/latest/adapters/site.html#openstack-site-adapter) provides an OpenStack adapter. Fayer and Whitehouse describe [using spare OpenStack capacity for grid jobs](https://indico.jlab.org/event/459/papers/11651/files/1182-Backfill.pdf) at Imperial College. Backfilling depends on how soon existing commitments require that capacity.

**Changing a running allocation.** Ordinary [Nova flavor changes](https://docs.openstack.org/nova/latest/user/resize.html) restart an instance. [Firecracker](https://github.com/firecracker-microvm/firecracker/blob/main/docs/ballooning.md) can request memory back from a cooperating guest. [Neon's autoscaler](https://github.com/neondatabase/autoscaling) coordinates VM resizing for PostgreSQL on Kubernetes. Its maintainers describe limits on support outside that setting. A live change needs evidence for the particular guest and workload.

**Lending time.** [Koordinator](https://koordinator.sh/docs/best-practices/batch-colocation-quick-start) lets lower priority work use idle resources alongside services on Kubernetes. Such work can be throttled or evicted. The cost of interruption and the delay before resources are available again belong in any comparison.

**What is left to establish?** Run the same checks with the mechanisms already available. If two different operating environments lack the same verifiable behaviour, take a minimal example to the appropriate maintainers. Independent software deserves its own home only when the remaining problem and its maintenance justify one.

**Preparation.** GAL Runtime, Cloud Computing Research, study 001. Draft for author review. An AI assistant helped with the sources, text, proofs, programs and typesetting. The repository contains the protocol, data, source keys and instructions for independent verification.
