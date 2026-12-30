# A. When a model takes over the work

**Study 002.** Suppose the application owns two decisions. It starts the write and turns a stale update into a conflict. A model may calculate a value. A callback that starts a database write while the model is running counts as a model write. These conventions are proposed for measurement. The owner may choose different ones.

| Who starts the write? | Who handles a conflict? | Both required | Write only |
|---|---|---|---|
| Application | Application | Clear | Clear |
| Application | Model | Flag | Clear |
| Model | Application | Flag | Flag |
| Model | Model | Flag | Flag |

**The two lines that matter.** The application calls the model with a function called `step`. It then applies `after` to the result. One function writes the row. The identity function returns its input.

| Binding | Inside the model | After the model returns |
|---|---|---|
| Accepted | step = identity | after = persist |
| Flagged | step = persist | after = identity |

The model and application files are identical in this pair. Both versions leave conflict handling to the application. The two assignments live in a third file. Reading only the first two files cannot reveal which version initiated the write.

**Design.** For each of the four placements above we used a direct call, callbacks assigned in the application and callbacks assigned in a separate file. In all twelve programs we tested a successful write, a conflict, a deleted booking and a repeat. Another SQLite connection changed or removed the row between the read and the attempted update. For each situation the reply, attempted writes and final row agreed across all twelve programs.

The 48 executions are repeated probes of a fixed set of programs. They supply twelve cases for each policy. The two policies applied to identical code disagree on three of the twelve. Withholding the criterion would make three mistakes unavoidable among the 24 policy and program pairs, even with all source files.

# B. Which evidence is sufficient?

**Joint rule.** Each row gives the best possible result in hindsight when identical observations must receive identical answers. The middle column forces a decision. The last permits deferral and counts the cases that can receive an answer with zero errors on this collection.

| Evidence | Fewest errors in 12 | Answerable in 12 |
|---|---:|---:|
| Replies, final rows and attempts | 3 | 0 |
| Model source | 2 | 8 |
| Model and application | 1 | 10 |
| All source files | 0 | 12 |
| Write location on success | 3 | 6 |
| Write and conflict locations | 0 | 12 |

**Measured procedures.** Nine programs violate the joint rule. A miss is a violation explicitly cleared. A false alarm is a valid implementation flagged. The last two columns separate the unanswered violations from the unanswered valid cases.

| Method | Hits | Misses | False alarms | Defer bad | Defer good |
|---|---:|---:|---:|---:|---:|
| Literal search | 7 | 2 | 0 | 0 | 0 |
| Also ban callbacks | 9 | 0 | 2 | 0 | 0 |
| Follow assignments | 9 | 0 | 0 | 0 | 0 |
| Observe success | 6 | 0 | 0 | 3 | 3 |
| Also cause a conflict | 9 | 0 | 0 | 0 | 0 |

The first search looks for the repository call or the conflict throw in the model. The third recognizes our particular assignment forms. Stack frames identify the model while the write begins and the place that raises the conflict. These synchronous calls provide both observations. A queue or an asynchronous boundary could erase that evidence.

Only the first two methods rely on model source alone. Giving the existing checker more evidence is a separate intervention from changing the judge. These counts describe the entire constructed set. A confidence interval for performance on real repositories cannot be inferred from them.

# C. What reached the GAL judge

**Exploratory follow-up.** We ran [GAL 0.9.3](https://github.com/gal-run/gal/releases/tag/v0.9.3) in a new Git project with a fresh home for each check. We fixed the final files and the sentence for each program. We varied which files already existed at the base. The finish rule matched every TypeScript module in the fixture.

| Files added for review | Distinct questions in 12 | Fewest errors |
|---|---:|---:|
| Model | 6 | 2 |
| Model and application | 10 | 1 |
| Every source file | 12 | 0 |

The last row includes the binding wherever it exists. We compared the exact text delivered to the local stand-in. It always replied yes in these 36 cases. A separate refusal returned exit code 1. None of these answers measure model quality. Even an ideal reader forced to answer from the middle row must misclassify one of the opening pair.

**What exists.** The released [judge](https://github.com/gal-run/gal/blob/v0.9.3/products/gal/cli/src/follow.rs#L62-L66) uses a yes or no answer and asks for a definite location before objecting. When in doubt it favours acceptance. The change checker selects matching changed files. A yes under this instruction cannot tell the owner whether the evidence settled the rule.

**One possible report.** “The appointment model calls a function supplied by the application. I can’t tell whether that function saves the booking. Show me where `step` is assigned, or run the cancellation test with the write location recorded.” The finding names a deciding observation. It makes no accusation.

**What to test next.** Keep the question with the repository. First let a typed checker follow the relevant symbol to its binding on the exact revision. If that fails, ask for an observation of the missing path or send the unresolved case to an owner. For example, a successful save can establish where a write began. It leaves the conflict decision open.

In an advisory report, say what the evidence establishes, identify the missing fact and offer the smallest next check. A reviewer can display it. A hook can return it to the agent. Whether an unresolved case can interrupt delivery belongs to the owner. This proposed behaviour has not shipped.

# D. What each domain contributes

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

# E. Earlier measurements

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

# F. What existing projects already do

**For evaluations.** [Inspect AI](https://inspect.aisi.org.uk/scorers.html) separates tasks, scorers and aggregate measures. Its [logs](https://inspect.aisi.org.uk/eval-logs.html) support inspecting individual trials. Start there when the unit is a multi-step agent run and the question depends on its trajectory or final state. [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) supports both exact assertions and model-graded rubrics. Start there when a team already compares prompts and providers in CI. Under either approach test that re-scoring saved work preserves the original trial identity and records a separate grading attempt.

**For review.** [PR-Agent](https://github.com/The-PR-Agent/pr-agent) can review a pull request and respond to requests about it. Compare it as a complete reviewer before adding a second one. [reviewdog](https://github.com/reviewdog/reviewdog/tree/v0.21.3) can place diagnostics from existing tools. Use it for delivery when the finding already exists. The controlled experiment measured only this project's local reporter.

**For exchange.** [SARIF support in GitHub](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support) supplies rule identifiers, locations and fingerprints for matching findings across runs. [OpenTelemetry's evaluation event](https://github.com/open-telemetry/semantic-conventions-genai/blob/753c589d59b8e5d3224059f5579ed4d460d3da5d/docs/gen-ai/registry/events/gen_ai.evaluation.result.md) carries a named measure, a value or label, an explanation and an association with the evaluated response. The convention is in development. [W3C PROV](https://www.w3.org/TR/prov-dm/) describes the relationships among entities, activities and responsible agents.

These representations answer overlapping questions. A finding fingerprint may persist over several revisions. A new trial on the same revision needs its own identity. An owner approving a release is making a different decision again. Retain original identifiers and link them. First test ordinary extension fields and references in the existing tools.

**What GAL could contribute.** The [existing judge](https://github.com/gal-run/gal/blob/v0.9.3/products/gal/docs/format.md#when-no-pattern-can-say-it) and [change check](https://github.com/gal-run/gal/blob/v0.9.3/products/gal/docs/check.md) give GAL a place to obtain the rule and the change. The proposed addition is the ability to follow one project criterion from the configuration that supplied it, through the evidence and decision, to what the next revision did. A team should keep its evaluator and reporter when they already work.

The project comparisons above are based on documentation, except for the measured reviewdog filters. No head-to-head ranking, integration cost advantage or exclusive capability has been established.

# G. A test before choosing a format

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

# H. A trial on unseen changes

**Decide the rule first.** Start with a repository whose maintainers see this problem repeatedly. Ask them to judge historical changes independently, with exceptions. Include legitimate domain calculations, callbacks, delegated writes, conflict decisions, indirect storage and changes outside the model. Keep disagreements separate and preserve the reasons. If the rule changes, start a new comparison.

**Compare the alternatives.** [Typed ESLint rules](https://typescript-eslint.io/developers/custom-rules/) can use the type checker. [Prosecheck](https://github.com/Promaia/prosecheck) already combines reminders with independent checks. [llmlint](https://github.com/nickderobertis/llmlint) applies language models to architecture rules. [Agent Skills](https://agentskills.io/skill-creation/evaluating-skills) describes paired tests with and without guidance. These are documented alternatives. The study did not measure them.

Hold out whole change families, including repairs and renamed examples. Compare the best project check with an existing reviewer. Give each the same evidence first. Then change just the evidence. Keep the model and budget fixed when testing a wider view. Repeat fresh judgements within each change. Report uncertainty over changes separately, keeping related examples together. Count unavailable runs, unresolved violations, misses and false alarms. Do not count cached answers as new votes.

**Test the value of GAL.** Use the same evaluator and reporter with and without GAL. Change only a dependency, the owner’s exception or the revision. Can a maintainer identify the evidence to refresh? Measure mistaken reuse, time to configure and time to repair. If the native setup answers the same question as cheaply, use it.

**Then test intervention.** From equivalent starts, randomly assign guidance alone or guidance plus feedback. Check the next revision against independent functional tests and the owner’s rule. Count repaired violations, valid work blocked and new regressions. State tolerated harm and cost with the owner before testing. Keep uncertain findings advisory. Only consider a broader integration after the benefit repeats elsewhere.

# I. Reproduction and limits

**Why we asked.** In an earlier RAILS pilot we tested a pure cancellation predicate and a constructed change that moved a write and conflict handling into the model through a callback. The unmodified base and both variants passed lint, 132 tests, type checking and the build. Only the project owner can decide which examples should be accepted. This motivated our narrower question about an observable write.

In a separate disposable Git project a pre-commit check using GAL 0.9.3 saw an unstaged change and missed the staged version. A copy of the index exposed the staged version to the same fixed grader. A cached response also survived a change to the fixed grader. This was a test of input selection and reuse. No language model was called. The pilot evidence is supplied separately from the new experiments.

**Study 002.** The local plan preceded the TypeScript runs. The later GAL transport check was exploratory. The role table was checked independently in Lean against all eighteen combinations of rule and observed roles. Clearing an unseen conflict deliberately failed a regression test. The proof assumes that observed roles are accurate. It cannot prove that a stack trace identifies the responsible layer in general.

**Study 001.** The earlier local protocol preceded the new measurements of that study. The prior conclusions and documented tool behaviour were already known. The secondary analysis reads published rows at GAL revision f95d9d6. Neither study estimates how often this issue arises in production.

The source folder includes the protocol, dated records, Python programs and Lean proof. Run the recount against the GAL source tree. The fixture uses Git, SQLite, Python 3.12 and reviewdog 0.21.3 on Linux. It uses the local reporter without credentials. The proof checks the condition in § 2, the effect of refining a view and the implications of hiding an observation. It also models freshness, authority and repeated use of an identifier. Deliberately dropping the caller from the reuse check caused the test to fail after the repair.

The proof assumes that a case has a definite answer, inputs are correctly identified, and the stated observation is all that the evaluator has. Our tests do not establish a judgement standard for architecture, production performance, independence of repeated model draws or exactly-once delivery on a remote host.

**Authorship and status.** This is an unpublished working draft for the author's review. OpenAI Codex assisted with research, source comparison, programming, proof construction, analysis, writing and typesetting. The experiment used no private correspondence or hosted reviewer. The proposed exchange and adoption studies have yet to run.
