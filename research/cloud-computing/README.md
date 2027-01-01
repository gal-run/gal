<img src="../../logo/logo.svg" alt="GAL" width="56">

# Cloud Computing Research

We study when work can start, what limits its progress and how much waiting a different allocation could remove across an entire cloud.

[Whitepaper 0.3.0](003-when-can-work-start/windows.pdf) · [Evidence and reproduction](003-when-can-work-start/README.md) · [Changelog](CHANGELOG.md)

## Study 003. When could waiting work have started?

Each of two machines can supply one worker on two of four ticks. A job needs both workers at once. The same totals can describe two opportunities or none. The [paper](003-when-can-work-start/paper.md) determines the least and greatest number of selected ticks reaching a threshold under the stated counter model. It includes a construction for each endpoint. The [data](003-when-can-work-start/data/) cover every small case in the [design](003-when-can-work-start/PROTOCOL.md).

The [window audit](window-audit/README.md) combines all three studies. It distinguishes waiting, missing evidence and an observed opportunity across two architectures. Its examples are synthetic.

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

## Reproduce the three studies

From this directory with Python 3.12 and Lean 4.36.0 on the path, run the following. The model uses the standard libraries. No cloud account or network access is required.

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
```

## Status

Draft for author review, 1 January 2027. An AI assistant helped with research, drafting, models, tests and typesetting. This domain has no runtime component.

## License

GAL Runtime. Code is under [Apache-2.0](LICENSE). Text, figures and data are under [CC BY 4.0](LICENSE-TEXT).
