<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-dark.svg">
  <img src="logo/logo.svg" alt="Company Research logo: a circle divided by a vertical line, a wide open part on the left and a narrow filled part on the right" width="160">
</picture>

# Company Research

**Studies how GAL Runtime itself should work: its values, what it publishes, and what it keeps secret.**

[Studies](#studies) · [Reproduce](#reproduce) · [License](#license)

</div>

## What is Company Research?

GAL Runtime publishes its research and keeps a few things closed. Deciding which is which, and keeping that decision
stable as the company changes, is itself a research question. The studies record their questions and methods,
report what they found and explain how to check it. Some use Lean to prove rules and test a reference implementation.
The market study tests its measurements against examples and reports the uncertainty in its sample.

## Studies

| | Question | Answer | Status |
|---|---|---|---|
| [001](001-core-values/) | What are the company's core values, and where is the line between open and secret? | Open unless the item itself is a credential, unpublished personal data, customer data, attack detail, material we may not redistribute, or a registered trade secret. The values are durable; only 5 of 14 commitments are enforced. | answered, 19 Dec 2026; [`VALUES.md`](../../VALUES.md) adopted |
| [002](002-why-open-source/) | Why open source, and how without maintaining two copies? | By moving, not copying. Keeping two trees apart already costs 52,838 lines; closed projects get open forks within six months. | answered, 19 Dec 2026 |
| [003](003-trade-secrets/) | What does keeping a trade secret require, and what does publishing do to it? | Four regimes, one definition; publication ends protection. The company has secrecy measures but no register, and needs one. | answered, 19 Dec 2026 |
| [004](004-how-agents-collaborate/) | What should a forge for agent-written code take from the Linux kernel? | The record: who reviewed a change, the thread it came from, a calendar and signed merges. Our own forge keeps its reviews outside the commit; 13% of commits name their pull request. | answered, 22 Dec 2026 |
| [005](005-onboarding-and-structure/) | How should a project onboard newcomers and structure itself? | Few write everything down: of 24 projects, 79% have a contributing guide and 50% a code of conduct. Writing more goes with newcomers returning, weakly and without showing a cause. | answered, 20 Dec 2026 |
| [007](007-release-automation-tool/) | Which open-source tool should publish a release to every platform we use? | OpenPost, among the tools we could run. It sent nothing before a person published, one post to each of five stand-in platforms after, and no duplicates. | answered, 22 Dec 2026 |
| [008](008-who-pays-for-configurations/) | What problem do teams have with coding-agent instructions, and what could hosting cost? | Most projects with agent files already reach multiple readers on paper. Comparable monthly prices suggest $19 for one person and $50 for a team. Willingness to pay remains unmeasured. | answered, 23 Dec 2026 · corrected 30 Dec |

## Reproduce

Run `bash check.sh` in a study directory. For formal studies it checks the Lean proofs, deliberate violations
and reference tests against the recorded results. Study 008 checks the collector, counter, prices and reported
numbers offline. Its reproduction notes describe a separate replay of the project sample.

## License

Text, figures and data under [CC BY 4.0](LICENSE-TEXT); code under [Apache-2.0](LICENSE).
