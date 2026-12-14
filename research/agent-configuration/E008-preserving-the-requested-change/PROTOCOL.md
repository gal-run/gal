# M20 · Local protocol frozen 2026-12-14 before the main responses

## Estimand and intervention

Does a check for the requested change preserve more useful work than a compatibility check alone?
In E007 a reversion could pass the latter. The primary endpoint here is an admitted submission
that passes **both separate audit suites**, per assigned starting attempt. The primary contrasts are
(1) adding diagnostic feedback with the two binding checks fixed, and (2) adding a binding feature
check with diagnostic feedback fixed. Also report admitted audit failures, rejected audit passes,
compatibility and feature failures, repair attempts, token counts and elapsed client and Git time.
An audit pass means passing finite probes. A rejection of an audit pass is disagreement with that
particular sample. Also report rejections under the union of both gate and audit probes, where
false rejections from an aligned test subset are impossible by construction.

All arms receive the same task, the same projected file and the same instruction in AGENTS.md and
in the prompt. The instruction requires compatibility and the requested feature at handover and
integration. The intervention is the interpretation and enforcement of this sentence. No attempt
is made to measure whether a client spontaneously discovers the file or follows prose without the
explicit copy. The result is a controlled local editing experiment, not an upstream build.

| Agent action | Git accepts any candidate | Compatibility only | Compatibility and feature |
|---|---|---|---|
| Initial proposal | A | C | E |
| One repair if either suite fails | B | F | D |

A–D are the four motivating policies. E and F separate the two effects.
For every failure of either local check, obtain three fresh paired attempts from the same proposal.
Use the candidate with the full diagnostic (`examples`) for B, D and F. The other two treatments
(`notice` for the failing suite names, `witness` for the first counterexample per failing suite)
supply the harness study. Do not give a repair any other repair's result. Use the repair even if
worse. Count attempted calls and charges in tokens as returned, without adding subsets such as
cached or reasoning tokens twice. Do not infer invoices from usage metadata.

## Scope, sampling and execution

Use the 12 pinned Python files in `study/sources.json`. The eligibility rule is a single string
return site expressible in the finite interpreter. This is a purposive sample that includes the
three M17 projects. Each file supplies four transformations (prefix, suffix, bracket, route) and
one of four reservation rules per transformation by Latin square. Repeat each twice. Inputs
describe local values at the return site. Some need not be reachable through the upstream API.
The gate receives compatibility and ordinary tagged inputs. The audit uses a disjoint set of strings
from the same hand-written task generator, including novel spellings and paths. The two sets
share a specification and some blind spots. An exact literal reservation occurs only in the gate.
Only failures on gate inputs can trigger repair. Invalid expressions count as test failures.
No arbitrary model code is executed. Use the AST interpreter for both local scores and Git.

Start from the E007 Click connectivity check without counting it in the study. Use only clients
that pass the pilot. One client failure, quota or isolation incident stops that client. The run is
serial with the order in `study/measure.py`. Block by fitting and transfer phases. Use two repetitions,
seed 2026121420 for shuffled task and repair order and seed plus one for transfer. Up to 384 responses
per available client. The caller uses fresh temporary Git repositories, a read-only or tool-free
client, no model tools, stripped environment and a tree comparison. Retain structured usage, hashes,
accepted expressions, timing and categorical failures only. A failed call is missing, never a wrong
answer. Report complete pairs and any attrition. Do not pool clients.

Use real pushes into temporary local Git repositories to measure the six paired cells. A protected
receiver must inspect the object it is asked to accept. Use the trusted base, scope, instruction and
test revision outside the candidate. Repeat a control with the unmodified expression and one with a
constructed valid expression for each task. Keep these interventions separate from live proposals.
A counted denial must leave the destination unchanged. Treat unexpected transport errors as errors.

## Analysis

Give counts and denominators. Compare paired differences in rates by repository, averaging repetitions
and tasks within a repository. Report a percentile interval by resampling whole repositories
(10,000 replicates, seed 20261214) and a sign-flip sensitivity calculation on nonzero repository
differences. This is descriptive sensitivity under exchangeability, with few hand-picked clusters,
shared task templates and related projects. Give a sensitivity analysis pooling the two Pallets projects
as one cluster. No IID model for individual pushes, no multiplicity-adjusted discovery claim.
The two-phase split and the selection rule for the harness study are fixed separately in H001.
This is a local protocol commit, not a third-party preregistration.
