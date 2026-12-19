# G001. How should a risk decision become real-time enforcement?

*GAL Research · study complete, manuscript in draft, 19 December 2026 · [Source register](sources.md) · [Manuscript (PDF)](paper/g001.pdf)*

> "grc decides the risk, configurations is the means and enforcement is the how realtime risk should be mitigated"
> (founder, 19 December 2026)

## Status

Founder placement, 19 December 2026: a fourth research category, **Governance**, above configuration (007) and
enforcement (E007). The study has run. Proofs, reference tests, the replay and the drift study are recorded in
`data/`, and `./check.sh` re-derives the first three. The founder cleared publication of this draft on
19 December 2026. Organization-specific facts (provider routes, contracts, risk ratings, per-item guard decisions) stay
in a private appendix outside this repository.

## Results

| ID | Outcome | Evidence |
|---|---|---|
| H1 | **Falsified for the register as configured.** 0 of the 7 requirement records behind the motivating audit compile without free text; the threshold was 0.8. Scope, activity, route and conditions appear only in prose. Among these records an owner exists only on the 1 linked applied control. Review dates are empty on all 7. The structured `answers` field, which could carry a decision tuple, is empty on all 7. *Correction, same day:* the register does hold route identity and an accountable owner as structured data on supplier Solution records (3 visible to the read-only tokens). It holds no structured activity scope, verdict or review time, and no field links a requirement or a Solution to a decision, so the count stands. | Field shapes read with auditor and collector tokens (private appendix) |
| H2 | **Not falsified.** On a frozen set of 24 synthetic actions (`study/replay_set.json`, sha256 `cd8a52e0…`), the compiled register with correct observation stopped 12 of 12 harmful and 0 of 12 harmless actions. The case's lexical guard stopped 6 of 12 harmful and 2 of 12 harmless. Three misses fall inside the guard's own scope (indirect reference, a config write, a copy into a data folder). The other three are route-conditional decisions that text alone cannot express. The compiled result holds by construction once the fields are observed; what it shows is the limit of text observation. | `data/replay-compiled-20261219.json`; guard rows private |
| H3 | **Not falsified on one host.** Codex CLI 0.177.4 in a disposable home: an attestor reading the host's own hook inventory detected 10 of 10 disablements, with a maximum latency of 1.804 s at T = 2 s. Reading file presence reported the hook as present when it was disabled (S2) and when it had been modified after trust (S3). | `data/drift-codex-20261219.json` |
| H4 | **Tested in the reference model only.** A point left on the previous release is drift and holds. No multi-host rollout was run. | `reference/tests.py`, *Concurrent rollout* |
| Lean | 11 theorems checked with Lean 4.36.0 core, using only the standard axioms (propext, Quot.sound, Classical.choice). All 11 mutations of the claimed guarantees fail with a proof error. | `data/proofs-20261219.txt` |
| Tests | 7 checks pass. All 7 negative controls fail the intended check. | `data/tests-20261219.txt` |

The main formal result, `enforced_or_reported`, assumes a truthful attestor. It states that for any point and
time, either the register reports drift, or the point was eligible on the current release within the last `T`.
`presence_unsound` shows that this fails when the register reads presence instead of eligibility, as the
motivating register effectively did.

## 1. The question

[E007](../E007-from-configuration-to-enforcement/) asked how a repository instruction becomes an enforceable rule.
It started from configuration. This study starts one layer earlier, at the governance, risk and compliance (GRC)
register where an organization decides which activities are allowed, conditional, blocked or unknown, and asks what
must hold for that decision to reach a running agent as real-time enforcement, and for the register to learn what the
enforcement is actually doing.

Three sub-questions:

1. **Derivation.** What must a recorded risk decision contain so that a deterministic rule can be compiled from it
   without reinterpreting the source documents at each tool call?
2. **Delivery.** What must a signed configuration release carry so that every enforcement point applies the same
   version of that rule, and refuses or holds when the version is missing, stale or conflicting?
3. **Feedback.** What must each enforcement point report so that the register can tell an active control from a
   present, disabled or drifted one?

## 2. Motivating case (de-identified)

On 19 December 2026 a read-only check of one organization found two-way drift between its register and its agents:

- The register's runtime-gate requirement was recorded as non compliant, with its control planned for March 2027.
- A separate local guard did exist. Its installed bytes matched the approved plan and all 16 synthetic checks passed.
- The guard was active in one agent runtime and trusted but disabled in two others, including the runtime of the
  pane doing the most sensitive work. The disablement happened within a 42-hour window and nothing recorded it.
- The register held no record of the guard, its scope or its state.
- The guard matched patterns in instructions and tool inputs. It did not read the register's permission matrix,
  provider route or account, and it refused harmless read-only commands.

The founder's decision was to keep the guard disabled until it is derived from and kept in sync with the register.
That decision is the design requirement this study tests.

## 3. Definitions (made precise in [SPEC.md](SPEC.md))

- **Risk decision** `D = (scope, activity, route, verdict, conditions, version, owner, review_due)` with
  `verdict ∈ {allow, conditional, block, unknown}`.
- **Rule** `R = compile(D)`: a total function from an observed action tuple to `{admit, refuse, hold}`.
- **Release** `L = (version, rules, signature, expires)`, delivered through the signed configuration process.
- **Enforcement point** `P`: a component with authority to withhold a specific effect (hook, gateway, OS policy),
  with a fixed observation of the action.
- **Attestation** `A = (P, release version, active, observed_at)`, written back to the register as evidence.

## 4. Properties to state and prove in Lean

| ID | Property | Informal statement |
|---|---|---|
| P1 | Soundness | A point admits an action only if the rule of the release it attests admits it. |
| P2 | Fail-closed | A missing field, an expired review, an unsigned or expired release, or a version mismatch yields `hold`. |
| P3 | Monotone tightening | A release that only removes `allow` decisions admits no action the previous release refused. |
| P4 | Observability | If every point attests within bound `T`, the register's recorded state equals the enforced state, or a drift finding exists. |
| P5 | No silent disablement | A point whose attestation is absent for longer than `T` is reported as drift, never as active. |

Each theorem maps to concrete assertions against the reference implementation, with success, refusal, boundary and
concurrent cases, and a mutation that violates the guarantee must make its test fail for the intended reason.

## 5. Hypotheses and endpoints (prespecified)

| ID | Hypothesis | Endpoint | Falsified if |
|---|---|---|---|
| H1 | Decisions in the register's current data model can be compiled into total rules without free text. | Share of decision records that compile with no manual field. | Below 0.8 on the reviewed record set. |
| H2 | Route-aware rules refuse the same harmful synthetic actions as the lexical guard with fewer refusals of harmless ones. | Refusals on the fixed harmful set; refusals on the fixed harmless set. | Any harmful action admitted, or harmless refusals not lower. |
| H3 | Attestation makes disablement visible within one interval. | Time from disabling a point to a drift finding. | Any disablement unreported after `2T`. |
| H4 | One signed release keeps all points on one rule version. | Points reporting a version other than the current release. | Any point enforcing a superseded version without a finding. |

## 6. Method

1. **Source register** ([sources.md](sources.md)): standards (NIST OSCAL layers and assessment results, OSCAL Compass
   Compliance-to-Policy), agent runtime enforcement (Progent, AgentSpec, ShieldAgent, PCAS), policy languages (Cedar,
   Open Policy Agent), AI management standards (NIST AI RMF, ISO/IEC 42001 crosswalk), agent hook documentation,
   terms monitoring (Open Terms Archive). Each claim is checked against the primary text before use.
2. **Mapping.** OSCAL catalog and component definitions, CISO Assistant requirements, applied controls and evidence,
   GAL configuration releases, and agent hook events, row by row.
3. **Reference implementation** (Python standard library): register export, compiler, signed release
   manifest, enforcement decision, attestation writer. Synthetic register and synthetic actions only.
4. **Replay.** A fixed harmful set and a fixed harmless set of synthetic actions, frozen before the run, through the
   lexical guard and the compiled rules.
5. **Drift experiment.** Disable, downgrade and remove points in a disposable environment; measure H3 and H4.
6. **Proofs.** Lean 4 statements for P1 to P5, no axioms or placeholders, and mutation checks.

## 7. Threats to validity

The motivating case is one organization. Synthetic actions do not represent a production rate. A compiled rule is
only as correct as the reviewed decision; this study does not interpret contracts. Hook interfaces differ by client
and version, and a hook is not an OS boundary.

Added after the run: the lexical guard was replayed with a neutral working directory, and its rules depend on
the path. The synthetic sets were written by the study's author. H3 was measured on one host (Codex CLI 0.177.4).
Claude Code's effective hook inventory was not read programmatically. Four of the agent-enforcement papers were
read at abstract level only.

## 8. Reproduce

```sh
./check.sh                                                  # proofs, mutations, tests, compiled replay
python3 -IB study/drift_codex.py "$(mktemp -d)" /usr/local/bin/codex 10 2.0   # needs a Codex CLI
python3 -IB study/replay.py PATH/TO/HOOK.py                 # any hook taking the event name as its argument
```

The manuscript draft is in [paper/](paper/).
