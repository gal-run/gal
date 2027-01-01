# What runs the scheduler?

Shay Panuilov · GAL Runtime · shay@gal.run · 1 January 2027 · Draft 0.6.0

A machine has one last place. Two schedulers want it. A client can ask for that place in almost any language. To learn which language the cloud relies on, we must find the part that decides what to do with the request. We shall find that even that question needs to be divided.[^help]

[^help]: Draft for author review. Codex assisted with source inspection, programming, measurements, writing and typesetting. Author approval is pending.

## § 1. What to count

In OpenStack, Nova chooses destinations and Placement records allocations. Both functions we inspected are in Python. In Kubernetes a scheduling cycle runs in Go. In Slurm a scheduling pass is written in C. Each of these answers rests on a named function, in a named version of the upstream source.[^site]

[^site]: [Nova 33.0.0](https://github.com/openstack/nova/blob/33.0.0/nova/scheduler/manager.py), [Placement 15.0.0](https://github.com/openstack/placement/blob/15.0.0/placement/handlers/allocation.py), [Kubernetes v1.34.0](https://github.com/kubernetes/kubernetes/blob/v1.34.0/pkg/scheduler/schedule_one.go) and [Slurm 25.05](https://github.com/SchedMD/slurm/blob/slurm-25-05-0-1/src/slurmctld/job_scheduler.c).

Consider next a provider that can decline another party's request. Akash evaluates a bid in Go. Golem handles the proposed agreement in Rust. Neither decision alone can establish that a particular processor will be available when the agreement takes effect. A provider may yet have to choose and protect a placement. A decentralized market and an allocator within one provider answer different questions.[^offers]

[^offers]: Akash [provider v0.10.0](https://github.com/akash-network/provider/blob/v0.10.0/bidengine/order.go) and Golem [Yagna v0.17.6](https://github.com/golemfactory/yagna/blob/v0.17.6/agent/provider/src/market/provider_market.rs).

There is a further difficulty. Counting the Kubernetes scheduler, its queueing system and two neighboring projects gives Go four observations. Counting them as one family gives it one. We therefore selected functions by responsibility, counted each once, and repeated the comparison grouping these four together and the two OpenStack components together. The source register in the supplement makes either count possible.

Of fifteen components, six of the inspected functions were written in Go, three in Python, two each in C++ and Java, and one each in C and Rust. Of eleven families, three used Go at the chosen sites, two each used Python, C++ and Java, and one each used C and Rust. These are counts of deliberately chosen examples. They give no industry proportions.

## § 2. The work that must be the same

A comparison of the time taken by two clouds would tell us very little about their languages. One might be negotiating with a provider while the other is adding two integers. We instead gave three implementations the same calculation from the preceding study.

There are two sites and a service shared between them. Each request has a small number of allowed placements. Each consumes an integer amount on each of these three axes. The problem is to count the largest group that can start together. For each attainable total we retain the greatest count known after considering the first few requests. We then try omitting the next request or giving it exactly one of its placements. After the last request the greatest retained count is the answer.[^prior]

[^prior]: Cloud Computing study 005, *A promise before the next observation*, §§ 2–4. The study derives the reduction to a single vector of budgets and supplies the checked small cases.

The three implementations store a total as a single integer. In the experiment every coordinate retained is at most forty. The number $65536a+256b+s$ therefore recovers all three coordinates without ambiguity. We check each new coordinate before storing it. Only the count is needed for this measurement. Timing a program that also produces the assignments, validates an input document or binds a resource would answer a different question.

First we required the three implementations to agree with the independent results from the previous study. For each of 1,134 pairs of circumstances and request menus, we checked the count at the separate minima and the two counts after observation, ordered from smaller to larger. All three implementations agreed. Removing the shared constraint in a separate copy caused the comparison to fail.

## § 3. What the comparison establishes

We then timed four groups of forty requests. The smallest median time on each input belonged to C++. The Go implementation took between 1.08 and 1.40 times the C++ median. The Python implementation took between 4.95 and 7.49 times the Go median. The largest difference between our inputs came from a change in the menu. Requests with more ways of using the shared service can leave many more distinct totals to consider.

We cannot attribute the whole difference to the language. We compared three particular programs and their standard containers, compilers, interpreters and memory management on one system. We made no time comparison with Rust, Java or C. The source survey answers where those languages are used. It cannot supply missing measurements.

For this project the purpose of a separate executable is to compare a scheduling decision with a proposed assignment in an independent process. A consumer should be able to send one document, obtain a result or a refusal, and terminate the comparison without acquiring authority over the cloud. We want the same small dependency set on two processor architectures.

We specified before timing that a native implementation within a factor of three of the faster native median on every input was close enough to consider the cost of building and maintaining the rest of the program. The factor is an engineering choice. It is unrelated to any measured deadline. Go met this condition. It has a standard JSON implementation and supports building Linux executables for both architectures. The ordinary JSON decoder requires explicit checks for duplicate names.[^go]

[^go]: Go's [JSON package](https://pkg.go.dev/encoding/json), [build targets](https://go.dev/doc/install/source) and [toolchain downloads](https://go.dev/dl/). A cross-build alone gives no evidence that the binary has run on that architecture.

*For the first complete implementation we select Go, subject to a separate test of the whole program.* C++ remains the measured speed reference. The added work of choosing and qualifying a JSON implementation for C++ was outside this experiment. Python remains suitable for the independent enumeration. Which implementation would be best inside a particular running scheduler is still open.

## § 4. A result that can fail

A wrong placement, a stale positive answer or a different interpretation of the same request disqualifies a program however fast its count. Before a release, restore the names of the assignments, sum their costs separately and check every one against the admissible states. Test the resulting executable, including refusal of an incomplete record. Two readers agreeing that a place is free still need an owner to make a single binding decision.

If the complete program cannot finish within the time its evidence remains valid, its result is of no use for the decision. Measure that time from the first relevant observation through validation and acceptance. A faster counting program can help only with part of it. A change in the number of states, the cost of carrying assignments or the frequency of conflicts may change our choice. The same experiment should then be repeated against the actual constraint.
