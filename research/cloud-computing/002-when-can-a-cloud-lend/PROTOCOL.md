# Study 002 · When can a cloud lend capacity safely?

1 January 2027. Local registration for a mathematical and computational study. Commit this document before implementing the enumeration or viewing its output. No external registry, random assignment, participant or live intervention is involved. The prior placement examples and operational questions informed the hypotheses. The boundary example was selected using arithmetic. No sampling model describes a production cloud.

## Question and model

An owner has protected demand on one capacity provider. Another workload could use the unused part. How much can the owner lend without a shortfall before the borrower can be recalled? What does this imply for a queue that is expected to occur only above high utilization?

Use integer units, discrete ticks and an actual capacity C. At a valid sample, protected demand is x. It never exceeds P, with 0 ≤ x ≤ P ≤ C. Between successive ticks it can rise by at most g units. Until H ticks after this observation the lender must support a constant loan. Include the end tick. H includes age of information, review delay and time to verified return. Model a fresh decision with no outstanding loan except where the tests explicitly supply a binding claim. No memory, topology or throughput claim follows from undifferentiated units.

## Predictions and tests

1. The largest loan that survives every admissible future equals C minus the smaller of P and x + gH. Prove safety and give a legal path defeating one more unit. Refute maximality if a larger loan always survives or if the proposed loan fails. Check monotonicity with delay, zero growth, a saturated owner, a previously binding claim and a last place contested by two borrowers.
2. Measure the gap between a fixed peak reserve, lending all apparently idle units, the safe bound and an allocator told the future peak. Use C = 24, P = 8 and g = 1. Vary x from zero to eight and H over 1, 2, 4 and 8. Enumerate every distinct attainable peak from x through the smaller of 8 and x + H. Retain one path to each peak. Verify reachable peaks independently by enumerating successor states, allowing arbitrary falls. A policy fails on a path when its loan plus the peak exceeds capacity. Compare each policy once per starting state for worst-case safety and once per peak for excess or lost loan units. These counts are not probabilities.
3. Combine two such providers. Enumerate ordered pairs of starting states for each H. A unit job must fit one eligible provider throughout the interval. Assume either A alone or both A and B are eligible. Give every permitted place useful work with backlog. Measure maximum safe concurrent unit jobs, and busy units at the observation instant under immediate start with a fresh sample. Test at least 40 jobs and at least 95% of 48 units busy jointly. Retain exact counts with no rounding. Report a separate 90% useful reservation check on actual credits in examples. It cannot be inferred from busy units.
4. Expect that a longer return time can eliminate a feasible joint target even with identical starting demand. Compare the state (3,3) at one and two ticks. Expect an eligibility restriction to limit the count even with spare capacity. Report negative results as well as positive ones.
5. Deliberately omit one tick in an isolated copy. At least one previously passing safety test must fail specifically for an excessive loan. Mutate a second copy to count ineligible capacity. Require a regression failure specific to eligibility.

## Interpretation

The row counts are a census of the stated finite sets. Their uncertainty is model choice, so sampling confidence intervals would be misleading. Verify theorem assumptions, program outputs and links independently. Keep field evidence separate. State how one could falsify the growth and return assumptions, how a stalled controller affects them and how to test latency, correctness, resource contention and rollback before any deployment. Document prior methods and usable upstream capabilities. The literature comparison is targeted and cannot establish priority or uniqueness.
