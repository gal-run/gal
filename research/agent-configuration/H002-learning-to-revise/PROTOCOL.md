# H002 · Learning to revise a repair harness

**Local protocol, 14 December 2026** · [Control counts](data/controls-20261214.json) · [Frame](data/frame-20261214.json)

## Question and timing

Can an update program improve the way it searches for a repair policy by choosing its own successor?
H001's joint search beat a fixed edit rule but lost to independent sampling. We therefore designate
the matched independent chooser as the **primary comparator** here. A second test takes the learned
program away from its final policy and measures whether it can improve fresh policies.

Commit this protocol, the control results and the collector locally before drawing any H002 client replies.
Implement and test the analysis while collecting the fitting data. Commit the fitted policies, update
programs and common-start policies before drawing a transfer reply or scoring an archived start.
This is an internal time ordering. No external registration or training-data secrecy is claimed.

## M27 · Sample and controls

Use the [Verified split](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified) pinned in
[the source reader](study/source.py). Start with 500 public issues. Restrict attention to bounded Python
changes in existing, non-test files, with separate maintainer test changes. Use the project caps and
filters in that reader. Prioritize solutions touching multiple files, then multiple target tests and
finally a salted SHA-256 order. These choices deliberately enrich the sample. Screen all 147 candidates.
A target must fail or error on the original and pass on the reference change. Keep at least four stable
regressions from the first twelve mapped controls. Report failures to map or reproduce separately.
No solution text, execution script or private input goes into a prompt.

Order test identifiers by salted hash. Reserve the larger half of target tests and at least half of
stable regressions for a separate audit. Split the rest between the mandatory gate and optional
diagnostics as in [tasks.py](study/tasks.py). Run each exact group separately against both reference
states, including the audit. Every regression must pass in both states. Every target must change.
Exclude the three authentication-related issue IDs listed in tasks.py from model work if qualified.
Keep selection records for all issues. Group membership and counts are frozen in the frame.
Earlier environment trials informed dependency pins and fixture loading before the final screen.

The result is 92 issues, including 35 with multi-file reference changes. Fit on 40 issues from Django
and SymPy. Select on 16 from Sphinx and Requests. Reserve all 36 from Xarray, pytest, Pylint, Seaborn
and Flask for transfer. No repository crosses these boundaries within H002. The archived panels use
these same transfer issues where eligible. This is a localized maintenance task. File names and
neighborhoods come from reference diff coordinates. Vary the padding by a fixed rule to bound prompt
size. Never infer autonomous localization or an official SWE-bench score. Public issue text, related
test variants and prior model exposure can make the nominally hidden audit predictable.

## M28 · Fixed subject calls and admission

Use Codex with the same requested model, medium effort, read-only setup and disabled tools as M20.
A fresh disposable checkout contains only the selected original source modules and the fixed AGENTS.md
obligation. The full prompt supplies numbered excerpts. The client proposes a JSON array of changes.
Record usage, wall time, prompt and reply digests, tool events and a before/after filesystem check.
Stop the affected client on isolation failure, quota or client failure. Keep interruptions visible.
If a phase cannot finish, report actual coverage and label any partial analysis exploratory. No overage.

Take one fresh initial proposal per issue. Then draw one response per arm from the same initial proposal,
in deterministic shuffled order, with separate sessions. Collect all three even after a local pass.

* **Review** shows the task, numbered original source, previous proposal and review request.
* **Gate** adds mandatory check results for that proposal.
* **Probe** also runs and shows supplemental diagnostics, including a target test where available.

Only the policy's selected arm is charged during replay. Reconstructing the entire response table costs
more and is reported separately. Collect the reply before scoring any hidden cases. Record test-group
times separately. An empty revision array retains the first proposal. The receiver checks the permitted
ranges, non-overlap, syntax, an AST change, binding to the base and exact proposed bytes, and a complete
clean result for every mandatory test. It refuses incomplete test runs. No learner may edit the checks,
the receiver or scoring. Tests use read-only snapshots in fresh networkless namespaces. The interpreter
and the tests share a process, so assume ordinary repairs, with no adversarial control of the runner.

If a revision is refused and the original was admitted, keep the original. Otherwise deliver only an
admitted candidate. Score **+1** for delivery passing the complete audit, **−1** for delivery failing
or missing any audit check, **0** for refusal. Report unresolved audits, target failures, regressions,
and loss of previously correct solutions separately. Report a stricter diagnostic adding the optional
probe to the audit and sensitivity to the penalty for incorrect work. Neither feeds routing.

## M29 · Program search at matched budgets

An issue has one default (keep the original) and three possible second calls. Every primary policy
spends precisely the floor of half the cohort size in second calls. Within a cohort, rank by maximum
linear action score, tie by salted issue hash. Ties among actions prefer probe, gate, then review.
The features are binary functions of issue length, shown context, module counts, proposal validity and
edit size, and the mandatory checks available before choosing. No repository ID, issue ID as a feature,
supplemental result, revision or audit result may enter the router. Identifiers only break ties.

A program ranks candidate coefficient edits. Its grammar permits new arithmetic expressions over
edit descriptors, with addition, subtraction, multiplication, minimum and maximum and bounded depth.
Use a bank of eight random signed coefficient edits at each inner step. Descriptors include alignment
with empirical fitting advantage, feature support, edit size, direction and a random tie input.
Apply the program's highest-ranked edit, retaining an equal or better fitting score. Do eight steps
from the common anchor that prioritizes refused work and otherwise defaults to probe. Share the
edit banks across all updater trials of a seed. The fitting objective is the sum of the utilities above.

For 32 fixed seeds use 32 program slots each, including the common initial program that ranks by
empirical advantage. Each later slot offers eight rewrites of the incumbent expression. Allow new
subtrees, wrapping, replacement and pruning. Each proposed program has a footprint on the inner edit
banks. Compute its descriptors from the edits it would choose, their disagreement with the incumbent
and the change in program size. **Recursive** uses the incumbent program to rank these proposed
successors. **Independent** chooses uniformly with the same random instructions and incumbent
acceptance rule. Both actually evaluate one proposed updater per slot. Accept equal or better fitting
utility. Retain rejected slots in the selection pool. Compare also fresh independent programs,
direct policy search with a fixed ranker at the same evaluation budget and fixed-arm policies.
Select the best of the three constant arms using the same selection set, prioritizing refused work.
Show all three constants, no revision and a costlier universal review separately.

Use the same count of training evaluations and selection readouts for matched searches.
Selection maximizes selection utility, then fitting utility, then chooses the earliest slot.
No choosing a seed on transfer. Compare counts of calls, reported input and output tokens, cached
input and observed latency. Equal call budgets do not fix token lengths or wall time. Report a
common realized-token cap sensitivity in addition to the call comparison.

## M30 · Test the update procedure separately

For each fitted program rerun eight steps from each of eight fresh perturbed policies with fresh
banks, shared across methods. Update only on fitting outcomes. Freeze these policies too. Score the
transfer gain relative to the identical untouched starting policy and compare with both the independent
program and the initial ranker. This separates a fortunate endpoint from an update rule that can
improve another policy. A positive endpoint contrast alone is insufficient.

The primary statistic is recursive minus independent mean transfer utility per issue over the seeds.
To claim an improvement in the improvement procedure require a positive endpoint contrast and positive
common-start contrasts with **both** controls. To recommend practical substitution also require gains
over the selected constant. Report per-repository contributions, leave-one-repository-out sensitivity,
route disagreements and seed dispersion. These are descriptive checks on a fixed logged panel. The
seeds are repeated searches on the same issues. They do not increase the effective number of repositories.

## M31 · Change the source of starting proposals

Use the pinned SWE-agent [Claude 3.7](https://github.com/SWE-bench/experiments/tree/05ad61feb9c9f334dc340baea7c4f31cf7854274/evaluation/verified/20250225_sweagent_claude-3-7-sonnet)
and [Claude 4](https://github.com/SWE-bench/experiments/tree/ba40c77a1291be4e95eb24305ec7c180b816bbca/evaluation/verified/20250522_sweagent_claude-4-sonnet-20250514)
submissions as starting proposals. Require exact context and exact textual round-trip through the
same scope check. Freeze all exclusions before local scoring. Scores from the upstream leaderboard
are unused. The two panels have 29 and 30 starts respectively. Use fresh Codex revisions and the same
frozen policies, reporting each panel separately and the intersection as a sensitivity. Only the
reviewer's tokens and time are comparable. A different initial model, agent, date, tools and eligibility
filter all change together. A live Claude Code replay is conditional on available subscription quota.
No renewed attempt before the existing rejection resets. Do not represent archived starts as live
Claude reviewers or as evidence isolating an effect of model identity.
