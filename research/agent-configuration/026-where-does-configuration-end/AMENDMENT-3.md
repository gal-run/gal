# Amendment 3. What a review of the program found

*Written on 23 December 2026, after the program was finished and all of its tests passed.*

The founder asked for a review before anything else is built on `gal apply` and `gal follow`. We read every line of both against the paper and the studies, and asked the real Claude Code (2.1.357) and Codex (0.179.0) where the documentation left a doubt. A script took the place of the model.

Eight things were wrong. The tests had passed all the same, because nobody had asked them these questions.

| | What was wrong | What it breaks | Now |
|---|---|---|---|
| 1 | A rule on `secrets/*` closed every folder called `secrets` in Claude Code, and only the first one in Codex | one form, one meaning | it closes the place that it names, in both |
| 2 | `gal apply --import` took `Read(.env)` for the first `.env` only. Claude Code closes every `.env` in the project | what is taken over means the same | it writes one item for the place and one for every folder |
| 3 | A control whose program is missing was left out of the agents' files | what can't be known refuses (`a_strange_word_never_loosens`) | it refuses, and `gal apply` says why |
| 4 | A program that a person had put beside ours in the settings went away with ours | what a person wrote stays | only ours goes |
| 5 | When a file couldn't be written, `gal apply` said that nothing was changed, although some files were. The next run didn't know them as ours | the same | it says so, and the next run can take them back |
| 6 | `cat ~/shop/secrets/k` and `$HOME/…` weren't seen as a place in the project, and neither was anything after the 200th word of a command | a place is the same however it is written | they are seen |
| 7 | `replace` and `say` on an action didn't count for a helper that the agent had started, although `decide` did | a rule that names nobody is about the agent and its helpers | all three count |
| 8 | A program that left something running in the background could hold the agent for ever | a program has ten seconds | its answer counts as soon as it has ended |

Each has a test of its own now. For 1 and 2 the test asks Claude Code itself: 21 ways to write a rule, six files each, and what the taken-over rule closes has to be what Claude Code closes. All 21 agree.

We also broke the program on purpose in three more ways ([study/broken.py](study/broken.py)). The tests noticed these three and the seven from before.

One doubt was unfounded. A Mac doesn't tell `Secrets/KEY` from `secrets/key`, so a rule could have been passed by with other letters. The Mac gives the true name back when a place is looked up (macOS 26.5.2), and the rule holds.

**What this doesn't show.** The people who wrote the program also reviewed it. Nobody from outside has read it yet. A command can still build a name that nobody sees in its text, such as `cat sec*/k` in a variable. Only a sandbox closes a file for commands, and [the product's page on its limits](../../../products/gal/docs/limits.md) says so.
