# How GAL decides what to keep secret

**Open by default.** We publish the rules for making this decision so that anyone can challenge a decision or use
the same rules. We keep the evidence about specific secrets in a restricted register. We decide about the smallest
useful piece of work. An exception for a dataset does not extend to a whole paper, product or team.

## What a reader can expect

| Material | What we aim to publish | What needs a separate decision |
|---|---|---|
| Research | Question, method, evidence we can share, results, limits and a way to check the claim | Raw records, private annotations, unpublished inventions and material we lack rights to share |
| Software | Reusable code, interfaces, specifications, tests and safe examples | Deployment details, privileged controls and any independently qualifying confidential process |
| Hosted service | Documented requests and responses, observable behaviour, terms and portable examples | Customer information and non-public implementation details that meet an exception |
| Models | Evaluation methods, public benchmarks, limitations and reproducible examples | Particular training material, weights or methods that meet an exception |

An API contract that anyone can read is public. A published implementation is public too. Charging for calls does
not change either fact. An internal method behind an API can qualify for secrecy only if it passes the tests below.
If ordinary use reveals how it works, we cannot rely on secrecy for that knowledge.

A paper may contain a genuinely valuable unpublished method. First try to separate it. For example, publish a
benchmark with synthetic inputs and keep customer observations private. Say exactly which result the synthetic
example supports. If the missing method is essential, narrow the claim or hold the affected result for a decision.
Never claim independent reproducibility when the reader needs something we withheld.

## Decide in this order

1. **Identify the exact material and its history.** Check papers, releases, earlier revisions, talks, demos, logs,
   documentation and what a user can observe. Public knowledge stays public. Removing a link does not restore
   secrecy. An accidental disclosure still needs a response.
2. **Separate duties.** Exclude credentials, personal data the person has not chosen to publish, customer data and
   confidences, details that would help an attacker, and material we cannot redistribute. Redact or replace only
   what needs protection. These reasons survive the end of any commercial advantage.
3. **Test for a trade secret.** All of the following must be true.
   - The particular information is neither generally known nor readily obtainable by lawful means. A combination
     of public facts needs an explanation of what the combination adds.
   - Keeping it confidential creates a specific advantage. Record what a competitor would gain and how long that
     advantage is likely to last. Cost, novelty and an unfinished product are insufficient on their own.
   - The holder actually controls access. Verify the people and services with access, obligations of recipients,
     copies and safeguards. Record the evidence and resolve gaps before relying on protection.
4. **Record the decision.** The founder decides designations and releases. The private entry identifies the item,
   owner responsible for review, reason, next review date and everyone who needs access. Reference the exact files
   or external records, the rights holder and supporting evidence separately. Never put the secret itself in the
   register. Add a reader before granting access and remove access when the need ends.
5. **Publish the eligible remainder.** If no exception applies, put it on the open side. A release plan can set a
   date. Record the owner and the date and deal with unresolved decisions before then. Check the actual material,
   licences, authorisation and history immediately before release. If the material, readers, register or approval
   changes during review, review the changed facts again. Publication moves maintenance to one public source.

## Before the first disclosure

Consider a filing only for a concrete invention whose protection could justify the cost. Record the human
contributions, ownership, earlier disclosures, existing alternatives and the technical improvement. Set a decision
date before sharing the enabling detail. Decide whether to file first, publish, or protect a qualifying secret.
A filing review is a timing decision. It creates no new exception to the [values](VALUES.md#what-is-open-and-what-is-not).
An application, a granted right and a licence have different effects. Check the exact scope before publication.

## Reconsider and respond

At every reviewed batch, check the register, actual readers and possible public overlap. Revisit an entry at its
review date and earlier when its owner, access, exposure, market advantage or release milestone changes. Renew only
with fresh evidence and a new date. Otherwise record the end of the designation, preserve independent restrictions
and release eligible material through the usual review. A missed review requires a decision. It never authorises
automatic publication or indefinite renewal.

For suspected exposure, contain further distribution, protect affected people, preserve evidence privately and
reassess what remains confidential. Rotate exposed credentials. Follow [our private reporting process](SECURITY.md)
for leaks. Do not put the material in a public discussion. For an ordinary policy challenge, use the
[contribution process](CONTRIBUTING.md) with a public example or a synthetic one.

## Reuse the method

For a private review, answer these questions in a restricted record.

- Which version and portion are we judging? What is already known?
- Who holds the rights and what permissions have already been given?
- Which independent duties apply? What useful part can we share now?
- What value depends specifically on secrecy? How could someone else lawfully learn this?
- Who can actually read it, including copies held elsewhere? What evidence supports that answer?
- Who decides, when is the next review, what triggers an earlier review and what will be released?

The method follows the [core values study](research/company/001-core-values/), the
[one-source study](research/company/002-why-open-source/) and the
[trade-secret study](research/company/003-trade-secrets/). Their specifications, proofs, reference programs and
tests are open. They cannot determine commercial value, actual access or legal ownership on our behalf.

This text is available under [CC BY 4.0](LICENSE-TEXT). The [repository licences](README.md#license) explain the
terms for code, text and the brand. This policy does not restrict rights already granted.
