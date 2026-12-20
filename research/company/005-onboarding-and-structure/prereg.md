# Preregistration: how a project should onboard newcomers and structure itself

Registered 20 December 2026. The commit that adds this file is the registration. No file or commit history of any project in the corpus
below was read for this study before this commit, except the Linux kernel's, which study 004 read (see the disclosure). The thresholds are
fixed here and are not changed after the data are read, except by a dated amendment that says what changed and why.
This is research, not legal advice.

## Disclosure: what was read before registering

1. **Study 004** measured the Linux kernel's history and found, among other things, that 75.4% of commits in the last cycles came from authors
   outside the committers' list, that 8,463 authors sent patches against 453 committers, and that the kernel's own newcomer path is a
   document (`Documentation/process`), a MAINTAINERS file and a list of simple problems (Kernel Janitors). The kernel is in this corpus; its
   numbers here are re-measured by the method below, on the pinned commit, not copied.
2. **GAL's own state.** On 20 December 2026 the public repository's `main` was read for what it holds a newcomer: no contributing guide, no
   code of conduct, no owners file, no Makefile and no contributor container (its one Dockerfile builds a research site). A contribution kit
   (pull requests 28, 29 and 31 on GAL VC) was written the same day. H6 is therefore **not** a test of the kit's design; it counts what
   exists.
3. **What the literature says was not read for this study.** The published work on newcomers in open-source projects will be read after this
   registration, and cited in the paper where it agrees or disagrees. No threshold below is taken from it; each is a judgement made here, and
   the paper says so beside each result.
4. A prospective outside contributor's questions to the founder started the question. They are not data and are not quoted.

## Question

What do projects that keep receiving new contributors write down for a newcomer and how do they structure themselves, how much of the
newcomers' arrival and return does that account for, and where does GAL Runtime stand?

"Onboarding artifact" means a file or folder at a project's default branch that a person meets before they send anything: the nine named
below. "Newcomer" means an author with no earlier commit in the project's history.

## Subjects

24 projects in four strata of six, named now, so the choice cannot be steered by what they show. Each is read at one pinned commit: the
last commit of its default branch dated before 21 December 2026 00:00 UTC. Read-only clones from the canonical host; history without file
contents (`--filter=blob:none`), file contents only for the files named below.

| Stratum | Projects |
|---|---|
| A. Large, foundation-governed | Linux (git.kernel.org), Kubernetes, LLVM, Rust (`rust-lang/rust`), CPython, PostgreSQL |
| B. Mid-size, community-governed | Git (git.kernel.org), Node.js, Django, Neovim, Ansible, Apache HTTP Server |
| C. One person or a small team | curl, jq, ripgrep, Vim, htop, fzf |
| D. Agent and AI tooling, new and fast-moving | llama.cpp, vLLM, LangChain, Ollama, OpenHands, aider |

A project whose repository cannot be cloned or whose default branch has no commit in the 24 months before the pin is replaced, in the order
`golang/go` (A), `ruby/ruby` (B), `tmux/tmux` (C), `huggingface/transformers` (D), and the replacement is reported. `corpus.json` holds the
host addresses.

GAL is measured separately and is not part of the corpus statistics: the public repository `gal-run/gal` at `main` `6d677fa` and with the
contents of the three open contribution pull requests applied; the closed monorepo for the presence of each artifact only (yes or no, no
paths).

## What is measured

**M1, the nine written artifacts** (a case-insensitive match on the path at the pinned commit; the first match counts):
1. *contributing*: `CONTRIBUTING*`, `HACKING*`, `CONTRIBUTE*`, `DEVELOPING*`, or a file or folder named like them under `.github/`, `docs/`, `doc/`,
   `Documentation/` (for the kernel, `Documentation/process/` counts);
2. *conduct*: `CODE_OF_CONDUCT*` or `CONDUCT*`, at the root or under `.github/`, `docs/`;
3. *owners*: `MAINTAINERS*`, `OWNERS*`, `CODEOWNERS`, at the root, `.github/` or `docs/` (`AUTHORS` and `CREDITS` name people, not ownership, and do not count);
4. *governance*: `GOVERNANCE*`, `CHARTER*`, `STEERING*`, or a `governance/` folder;
5. *environment*: `Makefile`, `GNUmakefile`, `justfile`, `Taskfile*`, `Dockerfile*`, `.devcontainer/`, `flake.nix`, `shell.nix`, at the root;
6. *templates*: an issue or pull-request template under `.github/` or `.gitlab/`;
7. *architecture*: `ARCHITECTURE*`, `DESIGN*`, or a file or folder under `docs/`, `doc/`, `Documentation/` named `architecture`, `design` or `internals`;
8. *security*: `SECURITY*` at the root or under `.github/`, `docs/`;
9. *first-contribution phrase*: the file matched by (1), or its first file when a folder matched, contains one of "first contribution", "first patch", "first pull request", "getting started", "good first issue", "newcomer", "new contributor".

`README*` and `LICENSE*`/`COPYING*` at the root are recorded separately (H1) and are not among the nine. The *count* of a project is
the number of the nine present (0 to 9).

**M2, structure (descriptive).** Entries at the root; files; the share of files whose path has a `test` or `tests` folder; the share under a
`docs`, `doc` or `Documentation` folder.

**M3, newcomer flow** from the default branch's history, non-merge commits, by author address after the project's `.mailmap` (`%aE`),
excluding bots (an author name ending `[bot]` or an address containing `bot@`, `dependabot`, `renovate`, `github-actions`). The window is
the 24 months ending at the pin.
- *M3a, arrival:* of the distinct authors in the last 12 months, the share with no commit before that window.
- *M3b, return:* of the newcomers whose first commit falls in months 13 to 24 before the pin (so each has at least 12 months to return), the share who make a second commit within 12 months of the first.
- *M3c, speed:* the median days from a returning newcomer's first to second commit.
- *M3d, concentration:* the share of the last 12 months' commits made by the most active 10% of authors.

## Hypotheses and thresholds

**H1 (the written minimum is near-universal).** `README` and a licence in at least 95% of the 24; a contributing guide in at least 85%; a code
of conduct, an owners file and an environment spec each in at least 60%. Supported if all four hold.

**H2 (writing it down goes with return).** Spearman's rank correlation between a project's count of artifacts (M1) and its return rate
(M3b), over the projects with at least 20 newcomers in the return window, is at least +0.40 (about p < 0.05 at 24 projects). Not supported
below that. The 95% bootstrap interval (10,000 resamples, seed 5) is reported either way. **This does not show cause**: older and larger projects
write more down and also differ in everything else; the paper says what the number cannot say.

**H3 (a newcomer rarely stays).** The median of M3b over the corpus is at most 0.40.

**H4 (work concentrates).** In at least 90% of the projects, M3d is at least 0.50.

**H5 (the new and fast-moving write less down).** The median count of stratum D is at least 2 below the median count of stratum A.

**H6 (where GAL stands).** (a) `gal-run/gal` at `main` `6d677fa` has at most 4 of the nine artifacts; (b) with the three open contribution pull
requests applied it has at least the corpus median; (c) the closed monorepo is reported, artifact by artifact, as present or not.
This is a count, and it is done last, after the corpus numbers are fixed.

## Method

One script for each measure, standard library only, run on the pinned commits; each has a test with a fixture repository built in a
temporary directory and a deliberate breakage that the test must catch (study 004's convention). The output is counts and ratios per
project in `data/`, with the pinned commit of each. Anyone can re-run it: `check.sh`.

## What would change the conclusion

- A project that keeps an owners or contributing file somewhere the patterns do not look (the paper lists every project where M1 found
  fewer than the project's own documentation links to) is a measurement error, not a result; it is corrected by amendment and reported.
- Authors change addresses and some projects squash many people's work into one author: M3a and M3b are estimates, and the paper says by how
  much a plausible error moves them (rerun with addresses folded to the part before `@`, as a sensitivity check).
- Twenty-four projects chosen by one person is a sample of convenience with a stated rule, not a random sample; no result here is
  claimed to hold for all projects.
