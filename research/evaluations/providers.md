# One question, several occasions to ask it

Evaluations Research · Working paper 003 · 1 January 2027

## Abstract

A project asks whether cancellation is still coordinated by its application layer. It might ask at an agent handoff, or on the revision a reviewer will see. Its owner can choose a model service independently. What can remain the same? We separate the question, the selected evidence, the authority to submit it, and the readers of an answer. We test the first two on a released change checker and Git, then derive the requirements of a one-submission design. We measure neither model quality nor the cost of a production service.

## A. The scope of the question

[Study 002](paper.md) makes two distinctions. An appointment may know it is cancelled. Starting a write and turning a concurrent change into a conflict are different responsibilities. In the proposed convention those belong to the application. Some functions receive the operation as an argument.

We used the [registered protocol](PROVIDERS.md) and the [same twelve programs](data/placement-20261230.json). A stand-in recorded what GAL 0.10.0 asked. Group identical questions, count the smaller answer class in each group and add the counts. This is a lower bound on errors for any forced decision based on those questions alone. The [measurements](data/providers-20270101.json) give two with only the model, one with the application also changed, zero with the binding included. Zero means that this ambiguity disappears. It gives no accuracy estimate.

A declaration of the question must therefore include the evidence a project depends on, including unchanged callers. Missing, unreadable or incomplete declared context warrants an explicit unresolved result. The owner supplies the criterion, examples, allowed occasions and scope. A small pilot can use exact, reviewed paths and one existing judge sentence. Separate the pilot from automatically enforced controls so that choosing an evaluator cannot silently install a new block. Test a second use outside code review.

## B. Which edit?

In a disposable repository the saved assignment calculated a value. The [index](https://git-scm.com/docs/git-write-tree) assigned a write instead. The index tree equalled the tree of the next commit. A later tip assigned the calculation again and we removed the working file. The original commit still selected the write. The model never changed. A test triggered only by a model edit would miss that change.

Use saved bytes for manual work or agent completion. Record their content identity and reject an observed concurrent change. Use an index tree for a staged check. For a [push](https://git-scm.com/docs/githooks#_pre_push), CI, pull request or scheduled replay, require a specific base and head. The latter comparisons use the same Git operation in our experiment. We did not run a remote scheduler. Ignore a newer checkout. Never silently substitute a different revision if a ref is absent. A new branch needs an explicit baseline. A deletion of required evidence is inconclusive.

Policy and provider settings are different inputs. In a review the candidate cannot choose its own standard or expand what leaves the repository. Read the plan from the trusted base. Treat candidate blobs as data, with no checkout, tools or code execution. Limit the amount read and sent. Show paths and content identities before sending. Run the existing deterministic checks independently.

## C. A submission is a choice by the owner

For a fixed question, purpose and selection, the owner can make one of two choices. Use an endpoint of their own, including a loopback server, or opt into a managed account. [Inspect](https://inspect.aisi.org.uk/models.html) and [Promptfoo](https://www.promptfoo.dev/docs/providers/openai/) already support different providers. The [chat completion interface](https://platform.openai.com/docs/api-reference/chat/create) can carry a bounded question and a text answer. There is no need for a new inference API. Use the endpoint and model the operator selected. Different answers are allowed. A trial on one service makes no statement about the other.

A fallback across accounts contradicts the choice on the first unavailable service. Giving the repository a credential contradicts the choice on the first change of destination. Keep credentials and service addresses outside the plan, separate the two accounts and refuse redirects. Require explicit consent, an enabled event and complete evidence before a request. Missing credentials, a malformed answer, refusal or timeout supply no positive evidence. Retain the difference between skipped, insufficient evidence, unavailable, an observed concern and no observed concern. Never grant permission from a finding. Review and terminal output must be safe to read as untrusted text.

## D. A reader need not be a second judge

The [design count](data/providers-20270101.json) crosses seven events with two services. For each of fourteen choices, a terminal and a reviewer making their own calls implies twenty-eight submissions. Showing the same answer to both requires fourteen. These are counts for the design under full participation, not observed bills. A review should accept a previously produced record without a credential, compare its base and head with the current pair, and identify the rule, source location and reason. Rerendering is a read. A fresh trial is explicit.

Two workers can both observe an empty cache. An exclusive reservation made before the request excludes the second worker while the first holds the reservation. A missing reply after submission is ambiguous. Keep the reservation, report uncertainty and require a deliberate new trial after reconciliation. Scope this guarantee to a single trusted state directory on a filesystem with atomic creation. Different machines need shared state or a single submitter. No conclusion about exactly-once billing follows.

Bind reuse to the procedure, provider and requested model, rule, source evidence, revision and trial. Never cache credentials or the source. Recheck the current revision before showing a PR result. The stage may be recorded separately when two readers use the same immutable comparison. An agent changing the subject creates a new comparison.

## E. Delivery and project fit

[GitHub compares Apps with Actions](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app). A project can start with a [job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary) using read-only permissions. A service that writes its own [check runs](https://docs.github.com/en/rest/checks/runs) can use an App. Neither provider choice depends on that permission. The existing repository reader should retain its current permissions. Follow GitHub's [trusted workflow guidance](https://docs.github.com/en/actions/reference/security/secure-use) and [secret boundaries](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets). Fetch only the intended Git objects. Exclude unapproved events and reruns. Keep the existing CI verdict separate.

Existing Git and the locked HTTP, URL, serialization and digest libraries cover the primitives. An external experiment runner would add an installation to every hook. A small reusable library can bind these observations into a trial, independently of any editor, application or reader. Test that contract first. The CLI already parses judge sentences and ships as one executable. A thin adapter can map its existing rule and Git views to the library. A separate review reader can then consume the result without the provider. These are compatibility choices for a pilot. We have no evidence that a new general runner, hosted review bot, or universal interchange format would pay for itself.

## Limits and replication

Run `python3 -I provider_study.py /path/to/gal` with the Linux 0.10.0 release and compare stdout to the [dated observations](data/providers-20270101.json). The [program](provider_study.py) uses Python's standard library, Git, and the local stand-in from study 002. Verify the protocol digest first. Implementation tests must separately check every route, credential isolation, disabled events, conflicting edits, concurrent reservation, failure and stale review. [The specification](formal/Routes.lean) covers only the decisions it models.

The case convention needs confirmation from the maintainer. Before relying on the findings, compare an existing typed check and repeated model judgements on unseen, maintainer-labelled changes with identical context. Measure false alarms, missed violations, abstentions, fixes that regress, latency and cost separately. Keep the feature advisory during that trial.
