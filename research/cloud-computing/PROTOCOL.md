# Study 001 · When can work begin?

Local design record, 1 January 2027. This is an exhaustive study of constructed cases. A prior operational example motivated the questions about compatible machines and gaps between tasks. We selected the examples with the expected arithmetic in mind. No observations of customers, machines or live traffic enter the experiment. The digest records the protocol used for the run. It carries no external timestamp.

## Placement

A machine has an integer number of free CPU units and GiB of free memory. Both coordinates range from zero through four inclusive, independently. Use two machines, called A and B. A job requires two units of each resource on the same machine. Assume all earlier work is protected, there is no additional overhead, the job is ready and the snapshot is complete. The allowed sets are A alone, B alone, or both. These can stand for processor compatibility, attached storage, data boundaries or any other hard requirement.

Enumerate the Cartesian product exactly once per allowed set. Compare three tests in order. Can the whole cloud supply the summed request? Can the eligible machines supply the summed request? Does one eligible machine fit the request? Record all three counts, the two successive losses and every input with its answers. Expect both losses to occur somewhere. Reject any reversal of the implications. Check that exchanging machine names and their eligibility together preserves every answer. These are counts of states. There is no assumed distribution of demand.

A second job competes for a last place. It can use only resources left after the first claim. Check that reporting the same physical machine twice never creates a second place. Treat ambiguous reports as unknown. In a separate time example, hold capacity through requested shrinkage until its release is confirmed. Try outstanding, confirmed and stale evidence. Hard constraints always take priority.

## Completion

Start with five independent, indivisible tasks with lengths 2, 2, 2, 3 and 3 seconds in that order. Use two identical workers. Compare zero and one second of turnover. Charge for reuse on the same worker only. Use the first available worker in input order, then enumerate every assignment to the two workers. Order within a worker cannot affect the last finish under these assumptions. Retain a witness. Compare with the lower bound given by total service plus unavoidable gaps and the longest task. Expect an attainable bound and a worse result in input order. Repeat with three tasks of two seconds and zero gap as a counterexample to universal equality.

## What would change our conclusions?

One placement accepted locally and refused by either sum contradicts the predicted implication. A valid schedule below the bound refutes the accounting or an assumption. Equality in the counterexample refutes the proposed separation. Failure to detect an intentionally weakened placement test invalidates the checks. The study estimates neither real speedup nor stability under load.
