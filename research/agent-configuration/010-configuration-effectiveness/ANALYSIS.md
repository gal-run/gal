# Analysis details and deviations

The [protocol](PROTOCOL.md) and the 824 planned requests predate the live series. The following
details were specified during collection after inspection of early receipts and pooled test counts.
They are neither a blind preregistration nor a second experiment.

## Calibration

The first calibration pass pointed to an earlier dependency directory. The evaluator stopped on a
failed control. We changed its bookkeeping to retain all control results, including failures. Ten
Sphinx instances failed the expected contrast. Their original test partitions also produced setup
errors. One extension required a newer Sphinx. We preserved the preliminary controls and candidate
checks separately. We rebuilt the whole interpreter library from H002's hashed lock and checked
the interpreter and all 87 installed versions before accepting results. No upstream code, selected
test or scoring requirement changed. Every proposal was scored afresh. Checks from the preliminary
environment never determine the primary results. A separate table retains the original calibration
and the overlapping proposal scores. The preliminary and qualified checks of a proposal use the
same response. Neither caused a new inference request.

## Pairing

Within each paired comparison, positive means the first arm did better. Report the difference in
fractions of issues, the equally weighted mean of project differences and every leave-one-project-out
estimate. For the sign check, enumerate every whole-project sign assignment, including zero effects,
and count absolute differences at least as large as observed. For the bootstrap, enumerate every
multiset of projects of the original project count, weighting by the number of ordered draws. Use
the first value at or above each of the 2.5 and 97.5 percent cumulative masses. There is no simulation
seed. Both checks cover both weightings. A concentrated or degenerate distribution is plausible
with a small number of selected projects. These are sensitivity summaries. They supply neither
fresh projects nor randomized treatment exchangeability.

Use paired binary outcomes for the primary comparison and all secondary comparisons. Report
within-task patch agreement only when both patches are valid. Compare rule with blank, replica with
rule, review with rule and with replica, nested with reverse, override with rule, nested with rule,
enabled with note, note with blank, skill with blank, combined with stale, stale with rule and
enabled with rule. The last six use only the reserved subset. Partition by target name and by which
name was offered first to expose response preferences. Compare the first and second test executions
for every proposal after excluding timing only. A change in an outcome stays visible and the first
qualified run supplies the primary score.

A recognized envelope can contain a rejected edit. A correct key, a passing edit and a delivered
submission are distinct events. A passing edit requires every selected feature and regression case
to pass, exactly zero exit status, a complete test report and the expected response and task bindings.
A submitted empty array can count toward the key outcome only. The failure partitions distinguish
format, invalid or absent edits, incomplete tests, feature failures and regressions.

## Resource accounting

Record client wall time, input and output tokens, any cached input, reported reasoning tokens and
execution time in the test runner. Cached input is already included in input. Reasoning is already
included in output. Tests on different issues may overlap. The sum of their times need not equal
elapsed time. A subscription usage count is insufficient to infer a bill or a marginal token price.

## Interruption and missing outcomes

This section was added after collection stopped. The manifest, principal endpoint, stopping
conditions and complete-pair rule remain as specified in the [protocol](PROTOCOL.md).
The collector exited with status 143 after position 753 (zero-based) completed. At position
754, Replica for `pylint-dev__pylint-4970`, the initial snapshot survived. No response,
usage or client exit for that attempt was recorded. We cannot identify the source of the
termination or tell whether the service received this request.

The protocol allowed continuation after a host interruption subject to an integrity check.
We verified the executable and campaign hashes, regenerated the manifest, checked all
754 prior responses and their project, prompt, invocation, tool-use and status records,
and compared the interrupted workspace with its starting snapshot. We found no stop
marker from the original process. A separate recovery attempt at that missing position,
with the home directory read-only, returned a client error after 0.307 seconds. There was
no recorded usage or tool activity, and the project was unchanged. The cause is unknown.
The series ended there. We keep both records. Neither can be scored as a returned edit.
Token and timing totals for the measured replies exclude these attempts.

The [stop record](data/stop-20261215.json) identifies the last issue and treatment, and
commits to the observed response identifiers. We retained 85 complete issues and nine
of twelve responses on the next one. The remaining six issues contributed no replies.
One of those was the only Flask issue. All 92 base and reference controls are retained.
Each paired analysis uses only the intersection of observed arms. We show per-arm counts
separately to avoid imputing the missing arm from an available one.

### Additional sensitivity after the stop

For an endpoint on a planned pair use the singleton containing its observed score, or
the set {0,1} if it was missing. Subtract the largest possible right score from the
smallest left score to obtain the lower endpoint. Reverse these choices for the upper
endpoint. All frame weights are positive. A weighted sum of these extremes gives sharp
marginal bounds for this comparison and endpoint, since the corresponding choices can
occur together. We check attainability by a separate finite enumeration of the possible
pairs of weighted sums using rational arithmetic.

Issue weights use the original 92 or 36 issues. Equal-project weights use the original
nine or five repositories, including Flask, and each original project denominator.
A separate table reports only observed pairs, using eight or four projects. Missingness
can be related to the selected tasks. The bounds require no missing-at-random assumption.
They do not imply simultaneous attainability across endpoints or across contrasts, or
a population effect beyond the fixed frame.

### Receiver arithmetic after inspecting the final counts

We noticed that Blank consistently returned the key listed first. As a post hoc check we
stratified the absolute counts by the target's position for four comparisons. In each arm
the number delivered equals the number passing minus passing proposals with the wrong key.
Subtract this identity between arms. It separates a difference in normalized passes from
a difference in passing proposals lost at the receiver. The identity is exact for fixed
responses. It is neither a causal mediation analysis nor a prediction of responses to a
different prompt or a relaxed contract.
