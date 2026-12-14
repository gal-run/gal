# M36 · Does the conclusion survive another set of replies?

**Secondary analysis.** The main experiment compares repeated searches on one table of model
replies. Repeating a search changes the optimizer's random inputs. It does not change a model
answer. We added this check during transfer collection, after seeing the fitting and selection
tables, **before running any transfer audit**. The original primary table and decision criteria
stay fixed. The archived starts have a different target of inference and are outside this check.

## Design

After all three original panels finish, make two more passes over the 36 live transfer issues.
Use the same task order, initial prompt, reviewer order, client, effort, receipt checks and
isolated, tool-free sessions. Each pass draws all four responses anew. A review is conditional
on its own pass's initial proposal, so review prompts can differ from one pass to the next.
Keep the same lock, policies, budgets and starting policies. Every draw is retained. A client
failure, quota rejection or isolation violation ends collection. Report any incomplete pass
separately without replacing missing entries. Never select or refit a rule using any transfer pass.

## Analysis

Recompute the primary contrasts, stricter admission rule and constant comparator separately on
each pass. All 36 tasks keep their original repository labels. Rerank the 18 reviews using the
features of the actual first proposal each time. Report the signed differences in net points
per 100 issues and their unweighted averages over complete passes, including the primary pass.
Also compute the three-arm spread within each issue, change in the initial receipt, response
digest equality and changes in action utilities across passes. Report how often a given issue
can distinguish actions in zero, one, two or all three passes.

For each literal review arm, decompose within-issue score variation across passes and the
difference between repeatedly reviewing and keeping the initial proposal. The first quantity
compares different runs of the same procedure. The second compares decisions inside the same
run. Both vary with the initial proposal. These describe the logged responses and cannot
separate prompt, decoding, caching or serving effects. Do not treat passes, seeds or reviews
as new projects. The tests and training data are fixed. Repeating only the test panel measures
response sensitivity of the already selected procedures. It cannot estimate the effect of
drawing entirely new training and validation samples.
