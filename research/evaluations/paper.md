# Evaluations Research

*What can we learn from a verdict?*

Two changes were submitted for review. The same line had been added to the same function. In one project the change wrote a row to a database. In the other it wrote nothing. A reviewer who received the patch alone received exactly the same text in both cases.

Now suppose that somebody found the write and reported it at the place where it took effect. That line lay outside the patch. The author saw no comment. A second author whose change had produced no finding saw the same empty report.

In the first comparison the evaluator lost a distinction. In the second the review lost it. Whom should we ask to improve the model?

## § 1. The question left by the earlier work

In *A Query Is All You Need* we called a property physical when it could be observed in what an agent did, however its configuration was written. Two files might give the same run. One file might give different runs in different surroundings. We shall use the same method here. Hold something fixed, change one condition and say what an observer could distinguish.[^config]

Consider the instruction *Keep the decision to save a cancellation in the application*. The owner of a booking service may welcome a method which says whether an appointment is cancelled. The same owner may object to a method which writes the cancellation and decides who wins a concurrent update. A ban on all logic in a model would lose the distinction. We use these as proposed examples. Only the project can settle the convention.[^rails]

**Configuration** asks what the agent receives and what the system does with its answer. **Enforcement** asks which action the system can prevent, at which point and under what assumptions. **Governance** asks who may decide, for what scope and until when. All three questions can be answered while one remains open. How would we tell whether the system recognised this particular mistake?

We shall call an *evaluation* a procedure for answering a stated question about a specified subject from observations. A *review* presents selected evidence and findings to someone able to respond. A review can contain several evaluations. An evaluation can be made on a proposed commit, after an agent finishes, on a push or on a fixed set of past failures, without a review.

*The four domains meet at the same act. Each asks a different question of it.*

## § 2. What an observer can distinguish

Let $x$ be a case, including the state in which the work is done. Fix a question with a definite binary answer $y(x)$ on the cases in scope. Let $v(x)$ be the evidence given to the evaluator. Include in it anything the evaluator may look up. We ask when a rule $g$ could always give the right answer from this evidence.

$$\exists g\,\,\forall x,\ g(v(x))=y(x)
\quad\Longleftrightarrow\quad
v(a)=v(b)\ \Rightarrow\ y(a)=y(b)\ \text{ for all }a,b.$$

For if two views agree, applying the same rule must give the same answer. Conversely, group all cases with the same view. If their answers agree, assign that answer to the group. On a view that never occurs one may choose either answer. This proves existence. It supplies neither a practical algorithm nor the labels.

On a finite collection the least possible number of forced errors has an equally simple expression. Within each group count yes and no. A rule must choose one answer for the group. Choosing the majority loses the smaller count. Add those counts over all groups. This is the best fit *on that collection*. On unseen cases the error may be much greater.

If the pair in our opening is equally likely and the evaluator answers yes with probability $p$ on its one view, its error is $((1-p)+p)/2$, or one half. Repetition can reveal $p$ more accurately. It cannot identify the hidden caller. An evaluator allowed to abstain can escape this error by answering neither case. We must then count how often it answers.

This is a familiar limit of observation. The enforcement paper applies it to what a guard can distinguish before an act. Here it also applies to what a person can infer from a report after the act. The idea of comparing information by the decisions it permits has a long history.[^info]

*An exact answer is possible only when the observation preserves the distinction the question requires.*

## § 3. Changing the question

Study 010 asked each agent for an edit in a particular form. We counted the original records again. Of 92 issues, 86 had both the blank and the rule condition. We keep six missing pairs outside the comparison.[^ten]

Under the receiving project's convention the instruction gained 40 deliveries and lost two. On the same paired work, after reading the edit in either recognised form, the selected code tests gained three passes and lost two. In 24 of the 40 delivery wins the recorded edit itself was identical.

Why such a difference? Without the rule, 37 edits passed the normalised tests and failed delivery. With the rule there were none. The difference between the two net gains was exactly 37. A project that needed readable submissions obtained a large benefit. An author asking how much better the code became could learn very little from that benefit.

The earlier study of enforcement found the converse difficulty. A test for compatibility accepted all 48 constructed reversions that removed a requested feature. Adding the feature check excluded every one of them. The compatibility test answered its own question correctly.[^eight]

*Before asking how reliable a measure is, change the question while keeping the work fixed.* This is a test of whether the measure has the intended meaning. It belongs to the older problem of measurement validity.[^valid]

## § 4. Changing the evidence

In two disposable Git projects we made the appointment model call a supplied function. Each change replaced a constant answer with a call. The unchanged caller supplied either a calculation or a write. On the same input, the two earlier versions wrote no rows. After the edit, one wrote none and the other wrote one. We read the database again from a separate connection.

The Git patches compared equal byte for byte. Even the full model files agreed. With either view the minimum number of forced errors was one in two. With the callers included it was zero. A simple search for the write in these two callers also made zero errors. It would be easy to defeat that particular rule with an innocent string or an indirect call.

There are two different questions here. Did a write occur on this input? We could measure that directly. Was it appropriate for this part of the program to take responsibility for it? That requires the owner's criterion, including exceptions. If two maintainers disagree, their disagreement belongs in the evidence. A model cannot supply their agreement.

*The obstacle in the first question was missing information. The uncertainty in the second may be in the rule itself.* Either can be mistaken for a need for a more powerful judge.

## § 5. Changing the review

We passed four marked findings to the local reporter of reviewdog. One referred to the added line. Another referred to a line printed beside it. The third lay further away in the edited file. The last lay in the untouched caller. On the same patch the four filters displayed respectively one, two, three and four findings.[^dog]

We then supplied only the finding in the caller. With the filter for added lines the visible output was empty. It was also empty when we supplied no findings. From the displayed review alone the author could not distinguish these cases. The filter had done what was asked of it.

This explains why counting comments is a poor test of a reviewer. A comment could be absent because nobody evaluated the change, because the evaluator could not decide, because it found nothing, or because the display omitted the finding. A useful report can be short. The record behind it must retain which of these things happened.

An industrial study of AutoCommenter also had to distinguish a comment disappearing from an author addressing it. The investigators inspected a sample of the changes to estimate the difference. CR-Bench separately asks whether the reviewer found a known defect and whether its comments were useful. Those questions have different denominators.[^review]

*An empty review is an observation about delivery. Its meaning depends on what was evaluated and what the display retained.*

## § 6. What happened after the author read it?

Once the author acts, the object of observation changes. We need both versions. Study H002 saved an initial proposal and alternatives for the same issue. It checked the proposed delivery with mandatory tests and judged the surviving work with a separate audit. If a revision failed the mandatory checks, an admitted original could still be delivered.[^revise]

We counted the first 36 transfer issues, applying each recorded kind of review to all 36. Initially 30 deliveries passed the audit, five failed and one was withheld. With plain review, one passing delivery became a failure. With the mandatory report, the withheld proposal became a pass and one pass was lost. With the additional diagnostic, the withheld proposal became a pass and all earlier passes survived. None of the five initial failures became a pass under any of these three conditions.

The middle comparison has no net change. It has two changes of consequence. The last comparison has a net gain of one. Calling this the correction of a failed audit would be wrong. The new pass came from the withheld case.

*Count both what review repaired and what it spoiled.* Also count what was withheld. The weights a project assigns to a failure, a delay or a recovery belong to its owner. The observations can be shared before the weights are agreed.

These were alternative revisions by an agent on a fixed panel. Human authors may ignore a comment, ask for more evidence or make a different repair. No effect on a human team follows from this comparison.

## § 7. When does an answer expire?

We left the model untouched and replaced the writing caller with the calculating caller. The write ceased. The earlier answer remained correct about the earlier version. A record indexed by the model alone attributed it to the repaired version as well.

Governance study G001 supplies a related case. On a fixed replay, a check of words and a check supplied with the governing decision and relevant observations made different refusals. Some decisions depended on the route by which an action was taken. The text alone did not specify that route.[^gov]

It follows that the scope of a result and the scope of permission to use it must both be recorded. A change of caller can invalidate an inference while the owner's policy stands. A withdrawal of permission can bar an action while the historical result remains accurate. An author can be shown a finding without allowing a machine to merge a change.

The same consideration applies to time. A local Git hook can run in a directory containing later, unstaged work. It must inspect the proposed commit if it claims to judge that commit. A pull request review should name its base, comparison point and head. If the head advances, the report still belongs to the earlier head. A new decision about the current work needs a fresh comparison.[^git]

## § 8. A measurement of a judge

So far we have had no need to assume that a model judges well. Before trusting one, give the same withheld changes to a simple program, a judge with the patch, and a judge with the relevant caller and interface. Include innocent callbacks, indirect writes, repairs and disputed examples. Settle which question the owner wants answered before inspecting the replies.

A project needs to know the proportion of cases actually assessed, the proportion of real violations missed, and the proportion of warnings confirmed. These numbers may move in opposite directions. A judge which abstains on every difficult example may look excellent on the rest.

For example, assume 1,000 changes, of which 50 violate a rule. A judge that detects 40 of these and falsely flags 5 percent of the other 950 gives an expected 47.5 false alarms. Only about 46 percent of its warnings identify violations. This is arithmetic under assumed rates. No such rate has been measured for GAL.

The machine learning question now has a precise place. Study 029 found that the apparent advantage of a model depended on the configuration. Change the judge, context or instructions one at a time. Measure the spread over fresh trials of each case, and the uncertainty over different cases separately. A replay of a stored answer adds no new trial. Where two answers are compared, reverse their order to test for position effects.[^model]

*Reliability belongs to a procedure under specified conditions.* Agreement on repeated trials can coexist with a systematically mistaken criterion.

## § 9. What could be common?

The configuration studies found a compact form for saying when a rule applies, what it concerns and what follows. It is tempting to put the whole evaluation inside that instruction. Imagine the same finding being read in a terminal, attached to a change and counted later in a regression study. Would it then be three trials?[^form]

Keep the answer attached to its question and subject. Keep each act of displaying it separately. If a person or an agent changes the work, record the new subject and the new observation. One trial can then have several readers. Several independent trials can concern one subject. One review can combine a compiler's refusal, a model's uncertainty and an owner's exception without confusing their authority.

We propose a test for exchanging records. Send a result from one tool to another and back. Can the reader still distinguish an unanswered question from a negative answer, an old revision from the present one, a repeated delivery from a fresh trial, and a hidden finding from an absent one? If the reader can, use the existing tools. If a distinction is lost, identify precisely which one before adding a field.

This is the proposed contribution of GAL. A project that has already described a rule, the place it applies and the person who decides it should be able to use that information again when it tests the rule. Existing tools can perform the scoring and carry the findings. The supplement gives an experiment that could show there is no additional advantage to a GAL integration.

## § 10. When are two evaluations equivalent?

Let the project name the cases, the question and the observations that matter to its decision. These might include a verdict, a reason, an abstention, and whether the run finished before a deadline. Count failure to run as an outcome. We call two procedures equivalent for this purpose when, for every case in scope, they give the same distribution of these observations. For a deterministic procedure this reduces to equality case by case.

Two procedures may have the same pass rate and fail on different changes. The middle comparison in § 6 is a witness. Yet the same assessment may pass through two different tools and remain equivalent for the project. If one of the tools silently omits a reason that the owner requires, equivalence ends at that point.

This gives a practical test of a proposed standard. Consider two sets of records, one from a local hook and one from a pull request. First compare the subjects, including their baselines. A staged edit and a later branch may be different subjects. Next compare the evidence and the procedure. Only then compare the outcomes. A new sample can disagree with an old one even if the procedures are equivalent. Conversely, two identical replies may be two displays of a single stored answer.

For a finite deterministic test, a single differing required observation refutes equivalence on that test. For a statistical procedure, specify tolerances, uncertainty and sample size before observing the outcomes. Neither a small trial with no detectable difference nor a successful replay proves equality for future work.

This definition is deliberately relative to an observer. An author may need the responsible line and a repair. An auditor may also need the decision under which the rule was active. A system may preserve the former and lose the latter. In asking whether a common record is sufficient we must therefore say for whom.

## § 11. Where the argument ends

The proof concerns a fixed question with defined answers. It cannot prove that a convention is wise or that two people mean the same thing by it. Seeing more evidence enlarges the set of available decision rules. A particular model under a limited budget may perform worse. A list of visible inputs may still omit a decisive dependency.

If someone distinguishes our two cases from their identical patches alone, look first for an extra observation. If a simple project check performs as well as a judge at lower cost, keep the check. If existing records survive the exchange test without extra information, adopt them. If the integration costs more work than it saves, the proposed convenience has failed its test.

We began with a missing line. Before we ask for a more capable reviewer, we can now ask in which observation that line disappeared.

[^config]: GAL, [A Query Is All You Need](https://gal.run/research/configurations), § 1 and study 023. The definition here is relative to a question and cases in scope.
[^rails]: [RAILS architecture](https://github.com/Clear-Web-IL/rails/blob/72e668e03c8c73d7b5d7ac9bd026a3d23d131d60/ARCHITECTURE.md) and its [cancellation use case](https://github.com/Clear-Web-IL/rails/blob/72e668e03c8c73d7b5d7ac9bd026a3d23d131d60/src/application/use-cases/appointments/cancel-appointment.use-case.ts). The experiment uses a separate synthetic program.
[^info]: D. Blackwell, [Equivalent Comparisons of Experiments](https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-24/issue-2/Equivalent-Comparisons-of-Experiments/10.1214/aoms/1177729032.full), 1953. Our elementary case concerns deterministic observations. See also GAL, [E002](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/E002-what-is-an-enforcement).
[^ten]: GAL, [study 010, recorded pairs](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/010-configuration-effectiveness). Both conditions used the same issue and assigned convention.
[^eight]: GAL, [E008, compatibility and the requested change](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/E008-preserving-the-requested-change). The reversions were constructed controls.
[^valid]: A. Z. Jacobs and H. Wallach, [Measurement and Fairness](https://arxiv.org/abs/1912.05511), 2021. We apply their distinction between the intended property and its operational measure.
[^dog]: [reviewdog 0.21.3](https://github.com/reviewdog/reviewdog/tree/v0.21.3), local reporter. No live comments were posted. The supplement gives the inputs.
[^review]: M. Vijayvergiya et al., [AutoCommenter](https://arxiv.org/abs/2405.13565), 2024, § 5.1. K. Pereira et al., [CR-Bench-v2](https://arxiv.org/abs/2611.02566), 2026, preprint. Its assessment uses model judges.
[^revise]: GAL, [H002, first transfer panel](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/H002-learning-to-revise). We compare the three full-coverage alternatives, each with one original and one further call per issue.
[^gov]: GAL, [G001, replay and drift](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/G001-from-risk-decision-to-enforcement), especially H2 and H3.
[^git]: [Git hooks](https://git-scm.com/docs/githooks), [the Git index](https://git-scm.com/docs/git-checkout-index) and [GitHub review comments](https://docs.github.com/en/rest/pulls/comments). A check completed before publication cannot prevent every concurrent update.
[^model]: GAL, [029, comparing models](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/029-is-one-model-better-than-another). L. Zheng et al., [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685), 2023. Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), 2026.
[^form]: GAL, [study 024, a common form](https://github.com/gal-run/gal/tree/v0.9.3/research/agent-configuration/024-one-form-for-every-file). A trial identifies an assessment, independently of the number of places it appears.
