# Open issues

What is broken and what needs doing. This page is a copy, made by `scripts/issues_page.py` from the issues that live in git:
[issues.md](issues.md) says how to pull them, how to report a bug and how to take one.

## Good for a first patch

### There is no check that a link in a Markdown file leads to something

`0040a05` · checks · opened on 24 December 2026

The checks in `scripts/` look for hidden text and at the form of a patch. None checks that a relative link in a Markdown file leads to a file that is there, or to a heading that is there. On 24 December 2026 a quick look found no link to a missing file. Links to headings were not checked.

Write `scripts/check_links.py`, with the standard library only, and `scripts/test_check_links.py`, which builds its own files. Links inside code are not links.

Done when `make check` runs it, and it passes.

### The checks have not been tried on Windows

`6160d62` · checks · opened on 24 December 2026

The checks in `scripts/` are written for Linux and macOS. Nobody has run them on Windows.

Try it: run `python -I scripts/check_hidden_text.py`, `python -I scripts/check_patch.py --help` and each `scripts/test_*.py`.

A good result is a message to the list with your Windows and Python versions, and what breaks, with the output.

Done when they pass on Windows, or `docs/process/checklist.md` says that they need Linux or macOS.

### gal has not been tried on Linux on ARM

`8147ec8` · product · opened on 24 December 2026

`gal` was tested on Linux (x86_64) and on a Mac with Apple silicon. Nobody has built it on Linux on ARM, such as a Raspberry Pi or an ARM server.

Try it: in `products/gal`, run `make test`. It needs Rust 1.88, Go 1.26 and Node 24.

A good result is a message to the list with your system, the tool versions, and what passed or failed, with the output.

Done when `limits.md` and the changelog can name Linux on ARM, or say what doesn't work there.

### gal has not been tried on Windows

`b81e0ab` · product · opened on 24 December 2026

`products/gal/docs/limits.md` says that `gal` was tested on Linux (x86_64) and on a Mac with Apple silicon, and not on Windows.

Try it: in `products/gal/cli`, run `cargo build --locked` and `cargo test --locked`. Then run `gal scan` in a project of yours.

A good result is a message to the list with your Windows version, the output of `rustc --version`, and what passed or failed, with the output. A fix is welcome as a second patch.

Done when the tests pass on Windows, or `limits.md` says what doesn't work there.

### Nobody outside GAL has recorded a reproduction yet

`3aa3b26` · research · opened on 24 December 2026

`research/agent-configuration/REPRODUCTIONS.md` is empty. The studies pass their own checks on our computers, and that says little about yours.

Follow `docs/process/first-patch.md`: run one study's `check.sh`, and add one line with what happened. It takes about an hour. A failure with its output is worth more than a pass.

Done when the table has its first line from somebody outside GAL.

## The others

### gal apply carries rules to four agents only

`2362ec0` · product · opened on 24 December 2026

`gal apply` writes for Claude Code, Codex, Gemini CLI and OpenCode. Every other agent that `gal scan` knows gets `AGENTS.md` and your skills, but not your controls (`products/gal/docs/limits.md`).

Pick one agent that you use. Before any code, send a plan to the list: which of the agent's own settings can say which item of `.agents/rules.gal`, with the page of its documentation, and what it can't say.

A good patch comes with tests against the real agent, like those in `products/gal/cli/tests`, and a new column in the table of `products/gal/docs/apply.md`.

Done when a fifth agent gets its controls from `gal apply`, and `gal try` shows that they hold.

### gal join doesn't see an agent's settings when they are kept elsewhere

`55ec2be` · bug · product · opened on 24 December 2026

`gal join` writes a company's rules into the home folder. With `CLAUDE_CONFIG_DIR` or `CODEX_HOME`, an agent keeps its settings in another folder, and then the rules don't reach it (`products/gal/docs/limits.md`).

To see it: set `CODEX_HOME` to an empty folder, run `gal join` as `products/gal/docs/company.md` shows, and look at where the rules went.

`gal scan` and `gal try` already read both variables (`report.rs`, `guide.rs`, `trial.rs` in `products/gal/cli/src`).

Done when `gal join` writes where the agent reads, with a test for each variable, and the line in `limits.md` is gone.

### Codex sometimes doesn't start when a rule closes a pattern such as \*.pem

`8d8dfb1` · bug · product · opened on 24 December 2026

With a rule that closes a pattern such as `*.pem`, Codex's own sandbox sometimes stops at the start with `failed to enumerate unreadable glob paths`. We saw it once in 18 runs of the same test, with Codex 0.179.0. Starting it again helps (`products/gal/docs/limits.md`).

We don't know the cause. A good result is a way to make it happen more often, or the reason in Codex's source.

Done when the cause is known, and `gal apply` avoids it or Codex has a report of it.

### Question 002 has no coding by a person

`21c0623` · research · opened on 24 December 2026

Question 002 coded 513 pairs of an agent and a kind of mechanism. Both coders were AI runs, with 91.0% agreement on whether a mechanism is documented. The study lists that among its limits.

Read the codebook, `research/agent-configuration/scripts/codebook-mechanisms.md`. Draw a random sample of 40 pairs yourself, and say how you drew it. Code them from the codebook and the kept snippets in the study's data alone, without looking at the existing codes. Send them as a TSV next to the others, named `mechanisms-coder-c-DATE.tsv`. It takes about a day.

Done when a maintainer has computed the agreement and the study says what it is.
