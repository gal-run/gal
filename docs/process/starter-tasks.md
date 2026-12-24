# Starter tasks

Things that need doing, small enough to begin with and real enough to matter. If you do not know where to start, start here. If you
have something of your own, bring it instead: there is no list you must work from.

The tasks on this page never run out: many people can do the same one. Work that is finished once somebody has done it, such as a bug or a
missing tool, is in the issues: [issues.md](issues.md) says how to read them. `label:good-first-task` marks those that suit a first patch.

Each task says what to do and what a good result is. All go to the patch list.

## 1. Reproduce a study and record it (an hour)

Pick a project under `research/agent-configuration/` with a `check.sh` (some need only Python 3, and those with a proof
also need Lean 4; the README says which), run it on your machine, and record what happened in [`research/agent-configuration/REPRODUCTIONS.md`](../../research/agent-configuration/REPRODUCTIONS.md): the
project, the commit, your operating system and tool versions, and whether it passed. A failure with its output is worth more than a pass.
This is [first-patch.md](first-patch.md).

## 2. Check a number against its source (an hour or two)

Pick any number in a project's README. Follow it to the script and the dated data file that make it. Does the text match the data?
Does rerunning the script give the same data? If something does not match, or the trail is broken, send the correction: the text, the
script or the data, whichever is wrong, with how you know. This is the most useful kind of contribution here.

## 3. Re-check a vendor's documentation (two hours)

Question 001 coded 27 agents' configuration files from their documentation, read on 10 December 2026; question 002 read it again on
13 December. Documentation changes monthly. Pick one agent, read its current documentation, and say what changed (a new file name, a new
kind of file, a removed feature). Add a row to [`research/agent-configuration/RECHECKS.md`](../../research/agent-configuration/RECHECKS.md)
with the agent, the date, the page you read and the difference. A maintainer folds confirmed differences into the next dated data file by
running its script.

## 4. Add an agent to the sample (a day or two)

Question 001's sample is 27 agents, with the limits stated there. Choose an agent that is not in it, follow 001's method (its README
describes how a file table row is made), and send a note with the agent's instruction and settings files, each with the primary page
that says so and the date you read it.

## 5. Find a file `gal scan` gets wrong (an hour)

Run `gal scan` on a project you know. If it misses an agent's configuration file, or names the wrong agent or half for one, send the
file's path, what `gal scan` said, and the vendor's page that says what the file is. Paths only, please: do not send what is in the files, and leave out
any path you would not want published. A good patch adds a case to the tests that fails before the fix.

## 6. Improve these pages

If something in `CONTRIBUTING.md` or `docs/process/` was unclear, or wrong, or a step failed for you, send the fix. You are the best
judge of what a newcomer needs. Translations of `CONTRIBUTING.md` are welcome; a translation says which version of the English it
follows.
