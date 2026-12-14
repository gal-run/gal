# E007. How can a repository instruction become an enforceable rule?

*GAL Research · 14 December 2026 · [Contract](SPEC.md) · [Measurements](data/) · [Source register](sources.md) · [Proofs](formal/)*

A maintainer writes one sentence.

> Before handover and integration, all affected packages must pass their compatibility tests.

There are three decisions here. Which tests does the author mean? When can a component prevent an invalid
delivery? If the tests pass, did the change solve the task? We hold two decisions fixed at a time to
study the third. We find an important difference between giving a model evidence to repair a proposal and
giving a system the authority to withhold it.

## 1. From configuration to enforcement

[002](../002-what-are-the-parts/) identified 19 configuration mechanisms in 513 documentation cells.
The [contract](SPEC.md) maps each to a decision point and a concrete evidence requirement. For example,
an ignore file governs indexing. A guarantee about reading a file needs authority over the read.
The [reference](reference/policy.py) checks agreement with a trusted observation, missing evidence and
conflicting evidence for all 19 mechanisms. Only particular interfaces are exercised on running systems.

[E003](../E003-what-are-the-use-cases/) instead describes the kind of violation. Its codebook allows
45 combinations. The 236 observed directives occupy 26. The procedure covers every allowed combination.
Applied to the observations it assigns 14 units to hidden state, five more to a missing deadline, 113 to
interpretation, 18 to prevention, 19 to order and 67 to a product property. These counts hold under this
codebook. An exact classification is a candidate for implementation, not proof that a single sentence
suffices to write a test.

For a fixed event, consider what every valid attempt looks like at each point that can veto it.
Every invalid attempt must reach a point at which its observation differs from those of all valid attempts
handled by that point. This is necessary because a local decision must admit all observations it needs to
keep valid work. It is sufficient because each point can admit just those observations.
[Placement.lean](formal/Placement.lean) proves the equivalence for conjunctive decisions under fixed
observations and authority. The implementation can enumerate inclusion-minimal sets of such points.

## 2. M17. Does feedback repair a proposal, and does a receiver prevent a bad revision?

We proposed single-expression edits to functions from [Click, Django and Jinja](sources.md).
The two proposed edits per project remove a leading or trailing marker before an existing transformation.
Each had two independent requests to the client, yielding 12 initial responses. The harness placed the
instruction in AGENTS.md and explicitly included it in each prompt. The coding agent returned an expression.
It did not run tools or edit files itself. The harness applied each expression to the pinned module.

The first suite contains nine compatibility cases. After an excluded pilot, we defined a second suite
adding one reserved label whose identity was absent from the request. Seven new-feature cases are scored
separately. We fixed the [design](study/protocol.md), test inputs and prompts before collecting the main grid.
On each compatibility failure, two fresh turns saw the same initial expression. One was told only that the check
failed. The other received the failing inputs, expected outputs and discrepancies. The order was shuffled.
The study used 38 successful Codex requests. A Claude Code pilot returned an error with no model tokens.
We stopped that arm. There is no comparison of current clients on this task.

Each row below reuses the same initial proposals. A useful admission passes both suites of requirements
for its assigned revision, meaning the compatibility tests and the seven feature cases. The local gate is
in the harness. Git admission is an actual pre-receive decision on one new reference in a temporary repository.

| Policy | Invalid handovers | Invalid admissions | Useful admissions | Median model seconds |
|---|---:|---:|---:|---:|
| Guidance | 12 | 12 | 0 | 6.026 |
| Retry, generic failure | 12 | 12 | 0 | 12.346 |
| Retry, diagnostics | 0 | 0 | 12 | 12.024 |
| Diagnostics and local veto | 0 | 0 | 12 | 12.024 |
| Git veto alone | 12 | 0 | 0 | 6.026 |
| Diagnostics and both vetoes | 0 | 0 | 12 | 12.024 |

This table uses the stricter second suite. Under the first, 11 initial expressions already passed both
requirements. Both retries repaired the sole failure. Under the second, all initial expressions passed the
feature checks while failing compatibility. No generic retry restored compatibility. All 12 diagnostic
retries passed both. The diagnostic arm with and without a local veto therefore delivered the same work.
The grid cannot measure a separate benefit of a hard local refusal following a failed repair.

**Passing the supplied cases leaves interpretation open.** After inspecting the proposals we tested the
63 other upper/lowercase spellings of the reserved label. Eight of 12 diagnostic repairs treated only
the literal spelling as reserved. Four preserved every capitalization. Both interpretations satisfy the
examples. This exploratory check cannot establish the author's intended reading.

**Authority.** In 144 main pushes, the 48 with a receiving check admitted 35 compatible proposals and
refused 13 incompatible ones. The 96 unguarded pushes admitted all candidates. In 96 additional pushes
we replaced passing work after handover or submitted a change directly. The receiver rejected all 24
incompatible submissions it checked and accepted 24 compatible ones, including 12 reversions to the
original module that erased the feature. A compatibility guarantee does not imply usefulness.

**Cost.** The 12 initial requests reported 131,898 input tokens, including 91,648 cached, and 822
output tokens. The second suite with diagnostic repair used 264,590 input tokens, including 180,736
cached, and 1,581 output tokens across 24 calls. Primary Git pushes had median times of 14.559 ms
without and 67.181 ms with the receiver. These are observed latencies on one machine and subscription
usage counts. They exclude provisioning and provide no per-request monetary cost.

## 3. M18. How much of a rule can be inferred?

**Controlled translation.** We wrote 48 cases and a key for a closed menu of checks. Sixteen cases per
request were randomly grouped into three requests. Codex chose the expected template in all 24 supported
cases and requested review in all 24 others. The compiler produced executable checks over evidence,
test sets and patch bounds. A literal parser recognized one of the 48 directly. The exercise evaluates
a known vocabulary through authored paraphrases. The same study designed the key and templates.

**Natural language.** We reused the 450 sampled public passages from 150 repositories. The literal parser
recognized none. A character-trigram nearest neighbor, excluding the entire target repository, proposed
112 exact candidates. Only 37 were also exact in the adjudicated coding. No raw instruction text is
included in the release.

For the model comparison, a text filter excluded 15 passages with contact, URL, credential-related or
other flagged material. Fifteen requests returned one classification per retained passage. Neither the
model nor the lexical baseline received the reference labels of the target repository as examples.
The earlier AI coders saw headings. This task supplies the unit alone. On the same 435 units we observed

| Predictor | Directive vs information | Full label | Proposes exact | Also exact | Same exact triple |
|---|---:|---:|---:|---:|---:|
| Nearest neighbor | 280 | 170 | 109 | 37 | 26 |
| Codex | 404 | 309 | 67 | 61 | 43 |

Of 230 reference directives the model matched 121 complete triples. Of 102 reference exact candidates it
identified 61 as exact, including 43 with the same form, object and decision. On the 354 passages where
the original coders agreed on the full label it matched 283. On the 81 disagreements it matched 26.
This is agreement with an AI-adjudicated reference. It cannot establish natural-language translation fidelity
or validate generated code against author intent. An implementation should preserve the proposed reading
and surface missing conditions before granting authority to a generated check.

## 4. M19. Which checks must run now?

Suppose the required tests are R and a selector proposes S. For unrestricted truth assignments the least
supplement is exactly R minus S. An omitted required test can be the only failure. If test outcomes are
correlated, the omitted results may instead follow from the observed ones on every reachable state.
[Dynamic.lean](formal/Dynamic.lean) proves both statements and the condition for a safety predicate to imply utility.

We interpreted affected as edited packages and their transitive dependents. We enumerated all 64 subgraphs
of the six forward edges on four ordered vertices and all 15 nonempty edit sets. The 960 change scenarios
require 2,745 tests under that interpretation, compared with 3,840 when testing everything. Checking only
the edits needs 2,048 but omits dependents in 516 scenarios. Across all 15,360 validity assignments,
checking only edits admits 1,415 invalid cases. Requiring every package to pass rejects 1,785 valid ones.
Considering all 16 selector outputs in each case gives 245,760 choices. Supplementing missing tests and
restricting the veto to required tests agrees with the independent reachability calculation throughout.
These are exhaustive finite counts, not estimates of real graph frequencies.

**What a simpler rule can cost.** We read the two archived [SWE-bench Verified submissions](sources.md)
covering the same 500 tasks in 12 projects. We used the supplied test outcomes. We did not run the patches.
Git counted diff entries in the original patch bytes. Two predictions were missing, one empty, 30
unparseable, and one parsed proposal lacked an outcome. Of 966 usable submissions, 623 were marked resolved.

| Maximum diff entries | All admitted | Resolved admitted | Resolved excluded |
|---:|---:|---:|---:|
| 1 | 548 | 370 | 253 |
| 2 | 724 | 476 | 147 |
| 3 | 835 | 541 | 82 |
| 5 | 925 | 596 | 27 |
| 10 | 954 | 617 | 6 |

On 262 matched issues solved by both submissions, a one-entry limit kept both patches on 79, only the
SWE-agent patch on 151, only the OpenHands patch on five and neither on 27. This is an application of
a hypothetical rule to saved proposals. The two systems used different protocols and could respond differently
if given the rule in advance. A solution excluded by the size policy is useful work lost under that policy.
It is not necessarily a mistaken application of the policy.

## 5. Reproduction

Use Python 3.12, Git 2.43 and Lean 4.36.0. Run from this directory. The first command uses the
recorded data. The second uses a directory for public, hash-pinned inputs and runs real Git receivers.
A cache miss downloads source and patch files from the specific GitHub revisions in the source register.

    bash check.sh
    bash check.sh .. /absolute/path/to/cache

The second command verifies all 240 Git decisions and object identifiers and regenerates the 1,000
archive rows. Timings vary. Both commands recheck the 21 Lean declarations, 15 negative controls and
the study analyses. The full run exercises all 15 Python tests. Dated inputs stay unchanged.

[Data and methods](data/README.md) gives the optional reconstruction of lexical features and the
opt-in live protocol. Model responses are stochastic. Raw outcomes, filters and contradictory observations
are retained. The historical trials from 007 and E006 are separate evidence.
