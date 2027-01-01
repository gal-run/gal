# Rules written before the new comparisons

GAL · Evaluations Research · 30 December 2026 · Local registration

**Question.** Can the project tell whether an evaluation answered the intended question and whether its finding reached a reviewer? Can a different evaluator or a different place of delivery be substituted without changing the answer? Test the smallest counterexamples before proposing a common format. The names below are study names, with no proposed CLI or new file loaded by agents.

## What we know already

This is a secondary analysis of published GAL studies and new constructed tests. We have read the published conclusions of 010, H002, E008 and the earlier RAILS pilot, and the documented filter modes of reviewdog. The directions in those sources are known. We have not yet read the row values for the new comparisons or run the fixtures. The record is local, not an independent registration. Save this file's digest and time before measurement. Record deviations separately.

## A. Change the question, hold the work fixed

Use all paired issues in 010 at GAL f95d9d647da8f8df020d62f6d0cd6a5596f07c70. Compute the two-by-two table of delivery and normalised code outcomes per condition, then the four paired transitions under each criterion. Count the delivery wins whose edits are equal if the rows identify equality. Check totals against the authors' published results. Use the recorded receiver definitions. Keep failures and unknowns visible.

In H002 at the same revision use a single fixed policy available for the whole test set, preferably the policy that shows both reports. Cross-tabulate initial and final success on the same issues under the authors' independent checks. Count improvements and regressions separately. If per-issue outcomes are absent, report the gap. Present each study in its own units. No pooling or causal extrapolation. No new model calls. Test whether a difference in delivery can overstate the improvement in code and whether the net effect of review conceals any losses.

## B. Change the evidence, hold the patch fixed

Build two small Git repositories. Change only the model to call an injected function. Hold the patch and target bytes fixed. One unchanged caller supplies a pure function, the other a function writing to a disposable SQLite table. The reference question asks whether executing the model causes a persistent change to that table on this input. Determine that by comparing rows before and after the call, separately from inspecting the text. Include an unchanged model control in each project. Fail the demonstration if the patch differs, the controls write, or the two changed runs give the same answer.

Group the two changed cases by visible evidence. Compare patch only, patch plus the caller, and an intentionally constant rule. Compute the minimum forced binary mistakes on these cases by summing the minority count in each group. Report abstentions separately. Test a simple rule reading the caller as a positive control. An error floor on this balanced pair says nothing about the prevalence of such pairs or the quality of a model. A stronger claim of intrinsic need for a model is refuted here if the simple rule succeeds.

## C. Change delivery, hold the findings fixed

Send four separate line diagnostics together through the local reporter of reviewdog v0.21.3 against the measured Git patch with three context lines. Put one on the added line, one on a visible context line, one elsewhere in the edited file, one in the unchanged caller. Use added, diff_context, file and nofilter modes. Predict one, two, three and four visible findings respectively, in nested sets. Run a second input containing only the unchanged caller, and a third with no findings. Test whether they give the same visible output in added mode. Report exceptions. The diagnostics are markers, independent of the model test. Count markers, never issues found by AI. No GitHub posting.

## D. Change the observation time

Keep the old model bytes and replace only the writer with the pure caller. Re-run the same input. If the observation changes, test whether a key made only from the target permits a stale result while a key including the caller rejects it. Keep the original finding when observing its historical revision. Two deliveries of one recorded trial must have one distinct trial identifier. A changed revision, revoked permission or an existing hard refusal must not acquire authority from an evaluation. Model these implications separately and state exactly what the experiment does not test.

## Scope and failure

Use only public data, isolated local tools and entirely authored synthetic examples. No private reviews or third party messages. Record the selected versions, commands, output and the checks that should fail when the intended distinction is removed. Test the proposed distinctions against existing open formats and maintained projects. Prefer an existing representation when it preserves the distinctions. This study can reject a proposed equivalence. It cannot establish a universal minimum standard, a reliable judge, a cost saving or easier adoption without a separate user comparison.
