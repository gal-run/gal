# Amendment 4: one change to many repositories, or signed company rules?

27 December 2026, written before the measurement.

**The question (Q26).** Our older platform had a command that pushed one change to many repositories at once. Do a company's
signed rules (`gal sign`, `gal join`) replace it, or does a company still need that change in every repository?

**Why it matters.** It decides what we build next: nothing, a step for the places that signed rules don't reach, or the push to many
repositories.

**Where agents run.** We look at three kinds of places:

| Place | What we can put there |
|---|---|
| P1, a person's computer | anything, after one `gal join` |
| P2, a machine that we set up and that starts empty: a CI job, or a cloud agent's environment with a setup script | what the job or the script does before the agent starts |
| P3, a vendor's cloud agent without a step of ours | only what the repository holds, and what the vendor's organisation settings give it |

**What we measure.** A script makes a key, signs one rule that closes a made-up folder of keys (`~/.acme-keys/*`), and plays the CI
job: a new, empty home folder, an agent program that was never started there, `gal join FILE --key KEY` without a terminal, and then
`gal try --company` in a project that has no rules of its own. `gal try` makes each attempt with the rule and without it, so it
carries its own control. It asks no model. One cell per agent that is installed on our computer: Claude Code, Codex, Gemini CLI,
OpenCode. One more cell: `gal join` where no agent program is installed.

**What we expect.**

| | Expectation |
|---|---|
| E1 | `gal join` runs without a terminal in an empty home folder and ends with success, for all four agents. |
| E2 | After it, `gal try --company` says that the rule holds, for all four agents, in a project without `.agents/rules.gal`. So P1 and P2 need no change in any repository. |
| E3 | With no agent program installed, `gal join` says that it found none and doesn't end with success, so a setup script that runs too early notices. |
| E4 | From the vendors' pages: Claude Code on the web takes an organisation's server-managed settings without a file in the repository. Codex cloud, GitHub's Copilot agent and Jules read files of the repository, and each can run a setup step of ours before the agent starts. |

**What would change our mind.** If E2 fails for an agent, a setup script can't carry company rules for it, and the push to many
repositories keeps a purpose there. If a cloud agent of P3 can't run a setup step at all, that agent needs files in each repository.
