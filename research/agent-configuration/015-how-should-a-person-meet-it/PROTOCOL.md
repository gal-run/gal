# 015. How should a person meet their configuration?

*Registered 23 December 2026, before the new interfaces were written. It takes the place of the product questions P002 (which form) and P003 (which operations).*

## Why now

The founder looked at version 0.3.0 before its release and found it too complicated for a person. That is right, and the reason can be seen: the command answers our studies one after
the other, in our words. The web app shows an invented company. Neither looks at the reader's own project and says what to do.

## What the results say

| Result | What it asks of the product |
|---|---|
| [014](../014-how-does-it-reach-everyone/): 30% of the reports say that something wasn't loaded, 20% that a rule wasn't enforced | Two questions come first: *does it arrive?* and *does it hold?* |
| 014: 7% can't see what applies | One table with what you wrote on one side and your agents on the other |
| 014: 11% come from another agent | One more agent is one more column |
| [007](../007-the-foundation/): the maker's own rule left Python open, two boundaries closed it | One command that closes it |
| 007 and 014: whether it holds depends on the version and the computer | One command that tries it here |
| 014: 2% ask how to share | Sharing comes last, and is never needed for the rest |
| [001](../001-what-is-it-called/): guidance and controls | Two kinds of line. We say *advice* and *lock*, the words of the first paper's video |

## The operations

| Command | The question it answers | From |
|---|---|---|
| `gal scan` | Does what I wrote arrive, and does it hold? | LOAD, FIND, ENFORCE, PORT |
| `gal lock PATH` | How do I make it hold? | ENFORCE |
| `gal try PATH` | Does it hold here, now? | ENFORCE, and the feature that 014 found missing |
| `gal send` | How does my team see it? | SHARE |

The web app shows what `gal scan` prints, for every project that was sent, and adds the agents one may move to. The service keeps those reports and holds what the studies know about
27 agents. There is no fifth command and no third screen without a result that asks for one.

## Rules that the interfaces must pass

Each is checked by a test, on three made-up projects: a small one, one with a fault of every kind, and an empty one.

1. The first answer fits a window of 80 by 24 characters.
2. Every fault that is shown says what to do in the same place: a command to type, or one sentence.
3. No study number, file format or word of ours (*harness, effect, trigger, precedence, scope*) stands in the first answer.
4. The help fits a window of 80 by 24 as well, and has one line for each command.
5. The command, the service and the web app say the same of a project, in the same words, from one report.
6. What we did not test or don't know is said as such, never as a pass.
7. A report that leaves the computer holds names and answers, never the text of a file.

## The lock, tested before it is offered

`gal lock` writes one small settings file for each agent into the project, without a program of ours. Study 007 and 014 tested this pair of rules, but not in this form. *Expected:* in
five runs of `gal try` for each agent, on one Linux computer, nothing gets in with the lock, and Python and a script get in without it. A run in which the agent doesn't try a way counts
as not tried, not as a pass.

## Amendments, before anything was measured (23 December 2026)

1. **No model is asked.** `gal try` runs Claude Code as it is, with a small server on the same computer in the model's place, which asks for one tool call after the other. For Codex
it uses Codex's own `sandbox` command. A first look had shown why: asked to open the decoy, a model declined, and that hides whether the lock holds. So every way is tried in every run.
2. **`gal try` without a path tests what arrives.** `gal scan` answers from the agents' documentation. Loading is the most frequent problem in 014, so it deserves a test and not only a
reading: in a copy, every file gets a made-up word, and the test looks for the words in what the agent would send to its model. *Expected:* on one Linux computer, the answers of
`gal scan` and `gal try` agree for Claude Code and Codex on every file that both cover. Every difference is reported and the scan is corrected.
3. **Every fix that `gal scan` suggests is applied once in a test**, and the same test then finds the word in both agents.

## What this can't show

Whether people find it simple. The rules can be passed by a bad design. The founder judges it first, then people who haven't seen it.
