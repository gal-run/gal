# Starter tasks

Things that need doing, small enough to begin with and real enough to matter. If you do not know where to start, start here. If you
have something of your own, bring it instead: there is no list you must work from.

Each task says what to do, what a good result is, and where to send it. All go to the patch list.

## 1. Reproduce a study and record it (an hour)

Pick a project under `research/agent-configuration/` with a `check.sh` (008, 009, 010, 011, G001 and H003 need only Python 3; 012, E007, E008, H001 and H002 also need Lean 4), run it on your machine,
and record what happened in [`research/agent-configuration/REPRODUCTIONS.md`](../../research/agent-configuration/REPRODUCTIONS.md): the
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

## 4. Be an independent coder for question 002 (a day)

Question 002 coded 513 pairs of an agent and a kind of mechanism. Both coders were AI runs, with 91.0% agreement on whether a mechanism is
documented or not, and the study lists that among its limits. An independent human coder is the missing piece. Read the codebook
(`research/agent-configuration/scripts/codebook-mechanisms.md`), draw a random sample of 40 pairs yourself and say how you drew it, code
them from the codebook and the kept snippets in the project's data alone, without looking at the existing codes, and send your codes as a
TSV next to the others, named `mechanisms-coder-c-<date>.tsv`. A maintainer computes the agreement.

## 5. Add an agent to the sample (a day or two)

Question 001's sample is 27 agents, with the limits stated there. Choose an agent that is not in it, follow 001's method (its README
describes how a file table row is made), and send a note with the agent's instruction and settings files, each with the primary page
that says so and the date you read it.

## 6. Write a small tool (a few hours)

The repository's checks are in `scripts/`. One that does not exist yet: a checker that every relative link in the Markdown files
resolves to a file or a heading. Standard library only, with tests that build their own fixtures. Send it as a patch.

## 7. Try the checks on another system (an hour)

The checks (`scripts/check_hidden_text.py`, `scripts/check_patch.py`, `scripts/get_maintainer.py`) are written for Linux and macOS. Run
them and their tests on Windows, or on a Python version we have not tried, and report what breaks, with the output.

## 8. Try the product on another system (an hour)

[`products/gal`](../../products/gal/) has been tested on Linux x86_64 only. Build it on macOS, Windows or Linux on ARM, run `make test`, and
send what happened: your system and tool versions, whether it passed, and the output if it did not. A fix is welcome as a second patch.

## 9. Find a file `gal scan` gets wrong (an hour)

Run `gal scan` on a project you know. If it misses an agent's configuration file, or names the wrong agent or half for one, send the
file's path, what `gal scan` said, and the vendor's page that says what the file is. Paths only, please: do not send what is in the files, and leave out
any path you would not want published. A good patch adds a case to the tests that fails before the fix.

## 10. Bring a study's result into the product (several days)

The product takes in one study at a time, and only what the study found. 001 is in it and a maintainer is working on 002. Studies
[003](../../research/agent-configuration/003-how-do-the-parts-compose/) to [012](../../research/agent-configuration/012-minimal-configuration/) are not started. Pick one
and send a plan to the list before any code: which result, what `gal scan` or the web app would show that it does not show now, and
which of the study's data files it reads. If a study gives the product nothing to show, saying so with the reason is a good result too.

## 11. Improve these pages

If something in `CONTRIBUTING.md` or `docs/process/` was unclear, or wrong, or a step failed for you, send the fix. You are the best
judge of what a newcomer needs. Translations of `CONTRIBUTING.md` are welcome; a translation says which version of the English it
follows.
