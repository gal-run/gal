<img src="../../logo/logo.svg" alt="GAL" width="56">

# Cloud Computing Research

We study when work can start, what limits its progress and how much waiting a different allocation could remove across an entire cloud.

Our distributed systems work asks which decisions each scheduler can safely make alone. We separate the location of work from the authority to commit resources.

[Whitepaper 0.7.0](007-what-must-a-planner-remember/retention.pdf) · [Source register for 006](006-what-runs-the-scheduler/data/sources-20270101.md) · [Changelog](CHANGELOG.md)

## Study 007. What must a planner remember?

Twenty machines have one place each and a common service can accept nineteen requests. Why should an exact planner ever have to stop on this batch? The [paper](007-what-must-a-planner-remember/paper.md) shows which resource totals can be compared as equal and how to bound the effect of calculation order. The [study](007-what-must-a-planner-remember/README.md) preserves the original failures, follow-up, proofs and 13,824 directly enumerated cases. The [Go implementation](../../products/gal-capacity/CHECKS.md) separately checks the named placements and refusals.

## Study 006. What runs the scheduler?

We examined one decision function in each of 15 systems or components, including Akash and Golem. We then gave Go, C++ and Python the same assignment problem. The [paper](006-what-runs-the-scheduler/paper.md) explains what the timing measures and why we chose Go for [GAL Capacity](../../products/gal-capacity/README.md). The [experiment](006-what-runs-the-scheduler/README.md) includes four workload shapes, release-specific links and all the measured times.

## Study 005. A promise before the next observation

Two machines have one free place between them. What can we bind without knowing which one is free? The [paper](005-which-requests-fit/decision.pdf) derives a maximum assignment across uncertain states, including shared constraints. The [study files](005-which-requests-fit/README.md) contain the specification, proof and 1,134 test cases.

## Study 004. When can a scheduler act alone?

Two schedulers can each see a place free. Only one can promise it to a caller. The [paper](004-when-can-a-scheduler-act-alone/paper.md) bounds how much work can start without communicating. With forty places and two schedulers, even the best fixed split guarantees only twenty immediate starts if all forty requests can arrive together on either side. The [worked example](local-decisions/README.md) tests that boundary with explicit place identities on two different machines.

## Study 003. When could waiting work have started?

Each of two machines can supply one worker on two of four ticks. A job needs both workers at once. The same totals can describe two opportunities or none. The [paper](003-when-can-work-start/paper.md) determines the least and greatest number of selected ticks reaching a threshold under the stated counter model. It includes a construction for each endpoint. The [data](003-when-can-work-start/data/) cover every small case in the [design](003-when-can-work-start/PROTOCOL.md).

The [window audit](window-audit/README.md) combines the first three studies. It distinguishes waiting, missing evidence and an observed opportunity across two architectures. Its examples are synthetic. [Whitepaper 0.3.0](003-when-can-work-start/windows.pdf) · [Reproduce](003-when-can-work-start/README.md)

## Study 002. When can a cloud lend capacity safely?

Two owners observe the same idle capacity. One can recover a loan in a tick. The other needs two. When can each offer enough to start forty jobs while keeping 95% of capacity busy? On a constructed pair of machines, the first can do both in 28 of 81 starting states. The second cannot do both in any of them.

The [paper](002-when-can-a-cloud-lend/paper.md) derives the largest safe loan from the possible growth of demand and the time to verified return. The [supplement](002-when-can-a-cloud-lend/supplement.md) compares four policies and separates busy time from useful results. The [protocol](002-when-can-a-cloud-lend/PROTOCOL.md), [proofs](002-when-can-a-cloud-lend/Lending.lean) and [data](002-when-can-a-cloud-lend/data/) cover the mathematical study. Operational validation remains open. [PDF and reproduction](002-when-can-a-cloud-lend/README.md).

## Study 001. When can work begin?

[Whitepaper 0.1.0](cloud-computing.pdf) · [Text](paper.md) · [Supplement](supplement.md) · [Reproduce](REPRODUCE.md) · [Sources](references.bib)

A request needs two processors and two GiB of memory together. Two machines have enough in total. Does either have room? When both machines are eligible, 484 of the 625 constructed states pass the sum test. Only 369 admit the request. When eligibility changes, the answer can change even if no resource moves.

The same distinction appears over time. A bound on when a batch could finish needs a schedule that attains it. For a service with no last request we measure the commitments it can meet over a stated interval.

Read [the protocol](PROTOCOL.md), inspect [every placement](data/cases-20270101.csv) and the [schedules](data/results-20270101.json), or check [the proofs](formal/Capacity.lean). The results describe synthetic examples. They make no estimate of utilization or savings on a live cloud.

## A worked example combining the studies

[How many jobs can start on two different machines?](loan-placement/README.md) connects the two models. The same calculation can require different amounts of CPU and memory on different architectures. Apply each resource's return time, then count complete jobs that fit at an eligible place. The example includes a proof for one class of jobs and a check using both studies' code.

## Scope

Every operation that occupies a resource or has a claim on it belongs here. That includes running the infrastructure, continuing to serve existing requests and retaining the ability to recover. The test for a new workload starts with what it promises and which physical resources it can use. A catalog of names can never complete the definition.

The [field protocol](supplement.md#measuring-an-operating-cloud) separates the study from the proposed measurements. The [comparison with existing systems](supplement.md#what-existing-systems-can-supply) identifies where to test a maintained project first.

## Reproduce the seven studies

From this directory use Python 3.12, Lean 4.36.0, Go 1.26.12 and GNU C++ 13.3.0. No cloud account or network access is required. The separately versioned Go project has its own checks.

```sh
set -eu
log=$(mktemp)
lean -DwarningAsError=true formal/Capacity.lean > "$log"
python3 -IB reproduce.py "$log"
python3 -IB test_study.py
sh 002-when-can-a-cloud-lend/check.sh
sh loan-placement/check.sh
sh 003-when-can-work-start/check.sh
sh window-audit/check.sh
sh 004-when-can-a-scheduler-act-alone/check.sh
sh local-decisions/check.sh
sh 005-which-requests-fit/check.sh
sh 006-what-runs-the-scheduler/check.sh
sh 007-what-must-a-planner-remember/check.sh
```

## Status

Draft for author review, 1 January 2027. An AI assistant helped with research, drafting, models, tests and typesetting. This domain has no runtime component.

## License

GAL Runtime. Code is under [Apache-2.0](LICENSE). Text, figures and data are under [CC BY 4.0](LICENSE-TEXT).
