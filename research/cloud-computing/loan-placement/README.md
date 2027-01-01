# How many jobs can start on two different machines?

This worked example connects [placement](../paper.md) with [safe lending](../002-when-can-a-cloud-lend/paper.md). It was developed after study 002. It is an illustration outside the registered experiment.

Suppose two physical machines have different processor architectures. We have a version of one calculation for each. The two versions require different amounts of processor time per tick and resident memory. All quantities here are hypothetical. The cost of the program on each machine would have to be measured before using this calculation on real hardware.

## A single class of waiting work

Assume a backlog of identical, indivisible jobs and no previous loans. Each job requires both resources of one eligible machine. There is no shared third bottleneck. The resources have separate hard bounds on growth and on the time to verified return. Each must last through its own horizon. If a job can only release its resources together, use the joint return bound for both.

For each machine take the largest safe CPU and memory loans from study 002. Divide each by that machine's corresponding positive per-job requirement, discarding fractions. The smaller quotient is the number of whole jobs the machine can accept. An ineligible machine contributes zero.

The total is the sum of those **job counts**. Any feasible assignment respects the local bounds. Conversely, assign as many of the requested jobs as possible to A up to its bound, then place the rest on B. If the requested count is within the sum, the remainder fits. This establishes the maximum for one class with no coupling between the machines. Several competing classes or a shared link would change the problem.

## Example

Each resource has capacity eight, protected peak six and maximum growth one unit per tick. The owner on A now needs two CPU units and four memory units. B's owner needs four CPU units and two memory units. One borrower costs (2, 3) on A and (3, 2) on B. A's CPU and B's memory can be recovered in one tick. Vary the other return times.

| Ticks to return A's memory | Ticks to return B's CPU | A only | B only | Either machine |
|---:|---:|---:|---:|---:|
| 2 | 2 | 0 | 0 | 0 |
| 1 | 2 | 1 | 0 | 1 |
| 2 | 1 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 2 |

In the first row the safe loans are (5, 2) and (2, 5). The memory shortage on A and the CPU shortage on B prevent either start. With one-tick returns the loans are (5, 3) and (3, 5). No hardware changed. The [twelve decisions](data/placements-20270101.csv) include all three eligibility sets. They count simultaneous starts. The model says nothing about equal speed across processors, subsequent progress, operator approval or the cost of achieving a faster return.

## Verification

Run `sh check.sh` here or `make check-study STUDY=loan-placement` from the GAL root. The [script](check.sh) uses Lean 4.36.0 and Python 3.12.3 with their standard libraries and a temporary directory. [Lean](Place.lean) imports the two studies. [Python](example.py) calls the existing loan calculation and repeatedly debits one complete job until the next no longer fits. The check compares the resulting table against Lean's independent quotient calculation and the dated CSV. To regenerate the CSV outside this tree, compile the three Lean files in a temporary directory as shown in the script, then pass the final proof log to `python3 -IB example.py --table` as its last argument.

| Result | Check |
|---|---|
| `boxFit` | `test_colocation` needs the CPU and memory promises on the same machine. A mutation shortens A's memory horizon and must fail for an unsafe loan. |
| `localLimit` | `test_multiple` exercises several complete claims with each resource limiting in turn. `test_eligibility` excludes an incompatible machine. |
| `capacity` | Every nonnegative requested count is attainable exactly up to the sum under the stated assumptions. The table compares the computed maxima. |
| `exampleLimit` | `test_colocation` checks each boundary and each intermediate result. |

`test_unknown` checks missing data and a zero-cost refusal before the theorem applies. The proofs use only standard Lean axioms. Resource measurements, the correctness of the eligibility decision and atomicity of concurrent reservations remain outside the example.

[Code license](../LICENSE) · [Text and data license](../LICENSE-TEXT)
