# A. What each domain contributes

The same example connects the studies. The project allows pure calculations in a booking model. It wants the application to save a cancellation and decide what to do if another write wins.

| Earlier work | What it gives us | The evaluation question |
|---|---|---|
| Configurations, 009, 023 and 024 | Compare what arrives and what follows. State when the rule applies, its subject and its effect. | Did a judge receive the rule, caller and relevant exception? Change the file format while holding those inputs fixed. |
| Enforcement, E002, E005 and E008 | Specify what the guard observes, which effect it controls and where it can refuse. | Which violations can this observation distinguish? Which acceptable changes does it reject? Does a repair preserve the requested feature? |
| Governance, G001 | An owner chooses an action, scope, conditions and authority. A control can drift from that decision. | Whose labels count? Was the applicable rule current? Did the evidence justify this specific action at the time? |
| Machine learning, 029 | Performance depends on the model and the information given to it. | Does another grader add value on held-out changes with the same context, budget and labels? |
| Harness design, H002 and 031 | Feedback changes the next attempt. The timing and cost of evidence matter. | Did an intervention improve the next version? Which passes were lost? What did the extra attempt cost? |

**The reverse direction matters.** When a caller settles a disagreement, change evidence selection. When a repeatable pattern settles it, propose a deterministic check. When owners disagree on acceptable examples, send the question back to governance. If an instruction never arrived, repair configuration. Re-evaluate the repaired system on unseen cases.

**A non-review use.** A setup guide promises an undo operation. Let a disposable environment run the documented setup and undo steps. Compare the final files to the initial state and record unexplained leftovers. The same criterion could be assessed on a proposed commit or in a scheduled check after dependencies change. Environment and dependency versions matter even with identical prose. This is a proposed replication outside code review.

**A boundary.** Observation can change the system it measures. An offline grader shown the same saved work can be compared with another grader. A hint shown to an agent changes its next input. Measure this intervention with paired starts and a separate downstream test. The distinction applies even if the same model performs both roles.

# B. What we measured

**Study 010.** The unit is a project issue with both conditions recorded. Read each row from the blank condition to the project rule. “Neither” and “both” refer to success in the two conditions. The selected tests establish only what they check.

| Criterion | Neither | Gained | Lost | Both | Before | After |
|---|---:|---:|---:|---:|---:|---:|
| Delivery | 16 | 40 | 2 | 28 | 30 | 68 |
| Normalised tests | 16 | 3 | 2 | 65 | 67 | 68 |

Neither comparison supplies an estimate for the six unavailable pairs. The difference of the two net changes within the observed pairs is 37, the decrease in passing proposals with an unacceptable key. Matching edit identifiers account for 24 of the 40 delivery gains. The other gains cannot all be attributed to code changes.

**Study H002.** Each row uses the same 36 initial proposals. The reported alternatives use every available second call for that type of review. These differ from policies selecting only some cases for review.

| Information available for revision | Gained | Lost | Pass | Fail | Held |
|---|---:|---:|---:|---:|---:|
| Original retained | 0 | 0 | 30 | 5 | 1 |
| Plain review | 0 | 1 | 29 | 6 | 1 |
| Mandatory report | 1 | 1 | 30 | 6 | 0 |
| Mandatory and additional reports | 1 | 0 | 31 | 5 | 0 |

A loss here is a previously passing delivery that failed the audit. A gain here is the original withheld case becoming a pass. Treating all unsuccessful cases as interchangeable erases that difference. The five initial audit failures persisted.

**Controlled test.** Both projects add `return on_valid(number)` in place of `return True`. Each supplies the value 7. One caller adds a row in a disposable SQLite file. Only that project changes the count. Replacing its caller alone returns the count difference to zero.

| Local filter | Added line | Nearby line | Distant line | Caller |
|---|---|---|---|---|
| added | yes | hidden | hidden | hidden |
| diff_context | yes | yes | hidden | hidden |
| file | yes | yes | yes | hidden |
| nofilter | yes | yes | yes | yes |

All four markers are artificial. The comparison uses the local reporter and a three-line Git context. No inference about hosted comment placement, developer attention or model accuracy follows. The same outputs reproduced on a second isolated run.

# C. What existing projects already do

**For evaluations.** [Inspect AI](https://inspect.aisi.org.uk/scorers.html) separates tasks, scorers and aggregate measures. Its [logs](https://inspect.aisi.org.uk/eval-logs.html) support inspecting individual trials. Start there when the unit is a multi-step agent run and the question depends on its trajectory or final state. [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) supports both exact assertions and model-graded rubrics. Start there when a team already compares prompts and providers in CI. Under either approach test that re-scoring saved work preserves the original trial identity and records a separate grading attempt.

**For review.** [PR-Agent](https://github.com/The-PR-Agent/pr-agent) can review a pull request and respond to requests about it. Compare it as a complete reviewer before adding a second one. [reviewdog](https://github.com/reviewdog/reviewdog/tree/v0.21.3) can place diagnostics from existing tools. Use it for delivery when the finding already exists. The controlled experiment measured only this project's local reporter.

**For exchange.** [SARIF support in GitHub](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support) supplies rule identifiers, locations and fingerprints for matching findings across runs. [OpenTelemetry's evaluation event](https://github.com/open-telemetry/semantic-conventions-genai/blob/753c589d59b8e5d3224059f5579ed4d460d3da5d/docs/gen-ai/registry/events/gen_ai.evaluation.result.md) carries a named measure, a value or label, an explanation and an association with the evaluated response. The convention is in development. [W3C PROV](https://www.w3.org/TR/prov-dm/) describes the relationships among entities, activities and responsible agents.

These representations answer overlapping questions. A finding fingerprint may persist over several revisions. A new trial on the same revision needs its own identity. An owner approving a release is making a different decision again. Retain original identifiers and link them. First test ordinary extension fields and references in the existing tools.

**What GAL could contribute.** The [existing judge](https://github.com/gal-run/gal/blob/v0.9.3/products/gal/docs/format.md#when-no-pattern-can-say-it) and [change check](https://github.com/gal-run/gal/blob/v0.9.3/products/gal/docs/check.md) give GAL a place to obtain the rule and the change. The proposed addition is the ability to follow one project criterion from the configuration that supplied it, through the evidence and decision, to what the next revision did. A team should keep its evaluator and reporter when they already work.

The project comparisons above are based on documentation, except for the measured reviewdog filters. No head-to-head ranking, integration cost advantage or exclusive capability has been established.

# D. A test before choosing a format

Put two tools on either side of a round trip. Start with a fixed record, transfer it and reconstruct the meaning at the other end. Let an independent reader answer the questions below without the original system. A link to inaccessible evidence must be identified as unavailable.

| Change only this | What must remain distinguishable |
|---|---|
| Same patch, different caller | Which evidence the grader saw, which version ran and whether a write occurred |
| Same edit, different criterion | A delivery failure and a passing code test |
| Same trial, second display | One trial and two deliveries, even on retry |
| Same change, a fresh draw | Two trials, even when the answers match |
| Different reporting filter | A finding outside the diff and a completely empty finding set |
| Permission withdrawn | A historically valid result and the current authority to act on it |
| Repair or changed PR head | An old finding, the current version and the result of the next assessment |

**A candidate record.** Identify the question and revision of the rule, subject and baseline, selected evidence and omissions, evaluator version, trial, result and uncertainty. Record whether an answer was reused. Reference the project decision separately. A delivery adds destination, finding identity, visible or omitted status and time. A repair adds a new subject and its relation to the original. Require consent for external grading. Use references to private material wherever possible.

A negative assessment, an inconclusive assessment, a missing evaluator and a skipped run must remain distinguishable. Record a failing hard check separately. For a concurrent update, reconcile the new head before acting. A check just before posting cannot guarantee atomicity at a remote host. Test retries and stale deliveries there before trusting an integration.

**Decision rule for the next study.** Start with native records alone. Then add only references between them. Require correct reconstruction on every paired case above. Drop any proposed GAL field whose removal loses no tested distinction. Keep the smallest passing approach. If neither passes, publish the first counterexample before designing a new format.

**Test adoption separately.** Give independent maintainers the same tasks with the existing tools and with the proposed GAL connection, alternating order. Measure time to first correct setup, wrong-revision reports, missed findings, repeated configuration and repair time after a rule change. Fix a worthwhile improvement and error limits with them before collecting data. A convenience claim fails if the gain vanishes or costs unacceptable errors.

# E. Reproduction and limits

**Why we asked.** In an earlier RAILS pilot we tested a pure cancellation predicate and a constructed change that moved a write and conflict handling into the model through a callback. The unmodified base and both variants passed lint, 132 tests, type checking and the build. Only the project owner can decide which examples should be accepted. This motivated our narrower question about an observable write.

In a separate disposable Git project a pre-commit check using GAL 0.9.3 saw an unstaged change and missed the staged version. A copy of the index exposed the staged version to the same fixed grader. A cached response also survived a change to the fixed grader. This was a test of input selection and reuse. No language model was called. The pilot evidence is supplied separately from the new experiments.

**Study 001.** The local protocol was recorded on 30 December 2026 before the new measurements. The authors' prior conclusions and documented tool behaviour were already known. The secondary analysis reads published rows at GAL revision f95d9d6. The synthetic projects were created from scratch. Neither set estimates how often this issue arises in production.

The source folder includes the protocol, dated records, Python programs and Lean proof. Run the recount against the GAL source tree. The fixture uses Git, SQLite, Python 3.12 and reviewdog 0.21.3 on Linux. It uses the local reporter without credentials. The proof checks the condition in § 2, the effect of refining a view and the implications of hiding an observation. It also models freshness, authority and repeated use of an identifier. Deliberately dropping the caller from the reuse check caused the test to fail after the repair.

The proof assumes that a case has a definite answer, inputs are correctly identified, and the stated observation is all that the evaluator has. Our tests do not establish a judgement standard for architecture, production performance, independence of repeated model draws or exactly-once delivery on a remote host.

**Authorship and status.** This is an unpublished working draft for the author's review. OpenAI Codex assisted with research, source comparison, programming, proof construction, analysis, writing and typesetting. The experiment used no private correspondence or hosted reviewer. The proposed exchange and adoption studies have yet to run.
