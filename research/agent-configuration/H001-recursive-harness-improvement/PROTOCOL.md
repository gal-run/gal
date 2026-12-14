# M21 · Local protocol frozen 2026-12-14 before M20 collection

Question: does letting a repair harness change its own next search step improve accepted,
audit-passing work on unseen repositories at a matched search budget? This is bounded self-modification
in a finite policy language. It does not train weights or permit any change to the task, tests, scorer,
receiver or optimizer's acceptance rule. Each candidate is a complete routing table plus a rule for
editing its successor. A one-turn correction with no state carried forward is a comparator.

## Data and firewall

Use the M20 table of fresh initial responses and three separate logged repairs from each failed initial.
If both local checks pass, the only possible action is to submit the initial. Otherwise select among
the initial, a notice, a witness or the examples repair, using only the transformation family
and whether more than two local inputs failed. These eight decision cells are fixed. Never use a
repository name, audit result or repair answer at routing time. Apply the same compatibility and
feature gate to every selected proposal. The evaluation oracle checks disjoint audit inputs.

| Phase | Repositories | Use |
|---|---|---|
| Training | attrs, click, django, jinja, requests | Propose and score policies |
| Selection | httpx, pydantic | Select from the policies visited on training |
| Transfer | boltons, cpython, mkdocs, pelican, sphinx | Score frozen policies once |

All three M17 projects are in training. Use both repetitions. The repository split keeps the
Pallets projects together. The same four task templates cross the split, so transfer concerns new
source sites only. Freeze a digest of all selected policies before collecting any transfer responses.
If incomplete, report missing coverage and avoid filling in unobserved outcomes. No repeated querying
of a live model during policy search. Per-policy cost is replay accounting. Also report the actual
cost of collecting the full table.

## Budget, state and comparison

Utility units per initial attempt are +100 for admission with passing audits, -100 for admission
with a failed audit, zero for refusal, less 5 for using a repair. This choice is illustrative.
Also present raw components, token counts and sensitivity to repair prices 0 and 20. Reprice the
same frozen policies without selecting again.

Initialize every search at the constant witness policy with a uniform one-cell mutation operator.
Evaluate 24 candidate slots total, including the initial policy, per seed from 0 through 31.
Compare three searches. Random search draws independent tables. Fixed local search mutates one cell
of its best-so-far table uniformly. Recursive search uses its incumbent's operator (uniform one cell,
a cell with largest aggregate training loss, or two distinct random cells), then independently chooses
a successor operator uniformly. Each edited action changes to a different action uniformly. Accept a
successor with equal or higher training utility. Break worst-cell ties uniformly. Repeated candidates
consume slots. Selection chooses the highest selection-set utility among all visited slots, breaking ties
by training utility, then earlier slot. Compare to all four constant policies and the best constant
chosen with the same selection rule. Count operator changes and distinct action tables. A diagnostic
upper bound may use an audit oracle per attempt and must be labelled unavailable.

The primary difference is recursive minus fixed local search on transfer utility, averaged over seeds.
Also compare with random search and the selected constant. Report all repository differences averaged
over seeds, leave-one-repository-out means and the distribution across seeds. Seeds describe search
variability on the same logged outcomes. They are not independent experiments on novel repositories.
Do not select the best test seed. No claim of unbounded recursive improvement, cross-model transfer,
or an unbiased estimate of live deployment cost. The local protocol is not externally registered.
