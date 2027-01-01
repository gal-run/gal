# Study 003 · Protocol for a finite measurement problem

1 January 2027. Local design, prior to implementation and enumeration. No external timestamp or peer review.

## Question

A workload was ready in m of n equal ticks. We retained only the range of the total of each of several bounded integer counters over n ticks. What can we establish about the number of ready ticks on which the combined value reached a threshold? Investigate complete safe starts and busy time separately. Test whether retaining source identity and splitting time can make the answer more precise.

## Model and prediction

A source i supplies from zero through c_i units per tick. Its total belongs to [l_i,u_i] within [0,n c_i]. Units add across physically disjoint sources. Fix 0 ≤ m ≤ n with n positive and 1 ≤ q ≤ C where C is the sum of the c_i. Allow every arrangement consistent with the totals. Each counted tick concerns a single unchanged resource domain and work class. No assumptions of independence or randomness.

Predict that k specified ticks can simultaneously reach q exactly when the sum of min(u_i, k c_i) is at least k q. The greatest such k up to m gives the upper endpoint. Derive the other endpoint by counting shortfalls as successes on the complementary counters, with threshold C − q + 1. Test against enumeration. If this fails, retain the counterexample and withhold the claimed rule. Compare summed counters with per-source totals and with totals in two consecutive parts. Predict neither refinement widens the interval, with a strict example for each.

## Before looking at results

- Enumerate every labelled matrix for n from one through four, capacities (1,1), (1,2), (2,2) and (1,1,1), every threshold, every event prefix length including zero, and exact row totals. Use symmetry only to select the event prefix. Separately test all counter ranges for (1,2) through n = 3.
- Record counts of point-identified, forced-zero, forced-positive and unresolved cases for exact totals. The last three are disjoint. Give each distinct input equal weight. No estimated probabilities. Compare to forgetting identity. Split the four-tick, two-source (1,2) experiment after two ticks with the whole duration selected. Compare the widths for every distinct pair of half totals and threshold.
- Require the implemented endpoints to match all enumerated extrema, the constructive witnesses to obey all caps, event counts and totals, and every reported refinement to respect inclusion. Require at least one strict refinement of each type. Check empty evidence, impossible totals, duplicate resources, competing users, simultaneous release and demand, and exact thresholds. Deliberately remove a source cap and change the complement boundary in separate copies. Their respective assertions must fail.
- Check the mathematical decision rule in Lean independently of the implementation. Record axiom dependencies. Publish the tested scope and residual assumptions. Only after the paper is built, exercise the reusable model on synthetic capacity from studies 001 and 002. Keep any operational analysis separate.

## Field interpretation

A start opportunity uses a complete residual placement after prior commitments and safety checks. CPU time, assigned work, entitlement and a successful result are different measures. For a time sample without verified readiness report unknown. If a compatible class, common time window, physical coverage or safe return bound cannot be established, make no placement inference. No operational change or recommendation to dispatch follows.
