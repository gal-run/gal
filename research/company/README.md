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
stable as the company changes, is itself a research question. These studies answer it the way the rest of this
repository answers questions: a preregistration first, measurements anyone can re-run, a Lean proof of the rules
that matter, and a reference implementation tested against those proofs. They are research, not legal advice.

## Studies

| | Question | Answer | Status |
|---|---|---|---|
| [001](001-core-values/) | What are the company's core values, and where is the line between open and secret? | Open unless the item itself is a credential, unpublished personal data, customer data, attack detail, material we may not redistribute, or a registered trade secret. The values are durable; only 5 of 14 commitments are enforced. | answered, 19 Dec 2026; [`VALUES.md`](../../VALUES.md) adopted |
| [002](002-why-open-source/) | Why open source, and how without maintaining two copies? | By moving, not copying. Keeping two trees apart already costs 52,838 lines; closed projects get open forks within six months. | answered, 19 Dec 2026 |
| [003](003-trade-secrets/) | What does keeping a trade secret require, and what does publishing do to it? | Four regimes, one definition; publication ends protection. The company has secrecy measures but no register, and needs one. | answered, 19 Dec 2026 |
| [004](004-how-agents-collaborate/) | What should a forge for agent-written code take from the Linux kernel? | The record: who reviewed a change, the thread it came from, a calendar and signed merges. Our own forge keeps its reviews outside the commit; 13% of commits name their pull request. | answered, 22 Dec 2026 |
| [005](005-onboarding-and-structure/) | How should a project onboard newcomers and structure itself? | Few write everything down: of 24 projects, 79% have a contributing guide and 50% a code of conduct. Writing more goes with newcomers returning, weakly and without showing a cause. | answered, 20 Dec 2026 |
| [007](007-release-automation-tool/) | Which open-source tool should publish a release to every platform we use? | OpenPost, among the tools we could run. It sent nothing before a person published, one post to each of five stand-in platforms after, and no duplicates. | answered, 22 Dec 2026 |

## Reproduce

Each study has a `check.sh` that re-runs its Lean proofs (Lean 4.36), the mutations that must fail, its reference
tests and their negative controls, and compares them with the recorded results. Measurements that read the closed
repository name their exact commit and print only counts and paths.

## License

Text, figures and data under [CC BY 4.0](LICENSE-TEXT); code under [Apache-2.0](LICENSE).
