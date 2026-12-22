# How agents collaborate: what a forge should take from the Linux kernel

**004 • GAL Research, company • 20 December 2026** · [Preregistration](prereg.md) and [four amendments](prereg-amendment-1.md) · [Contract](SPEC.md) · [Proofs](formal/Forge.lean) · [Reference](reference/forge.py) · [Paper](paper/004.pdf)

When most of a project's authors are agents, what should its forge take from the way the Linux kernel collaborates (lists, patch series,
maintainers and their trees, merge windows, trailers, sign-off), what must it change, and what does each mechanism record that a
pull-request flow does not? This study measures the kernel's mainline history over the release cycles v6.15 to v7.3 and GAL VC, GAL's own
forge, against hypotheses registered before the data were read.

## Answer

**The kernel records who handled and reviewed a change, ties it to its thread, merges on a calendar and merges signed tags; GAL VC records
its review on the forge page and not in the commit.** About 59% of kernel commits carry a review, acknowledgement or test trailer; 63% to 67% link to
their thread (under any address of the archive); every cycle takes 62 to 70 days with a release candidate on a Sunday; merges into mainline
merge a signed tag. The kernel keeps no roadmap file: its plan is a calendar and an ownership file, and its work comes from many companies
(75% of commits, no company above 12%). On GAL VC, 13% of commits name a pull request and 56% of the named pull requests carry a review
card. A git store laid out as a mailing-list archive holds all 145 texts of 100 merged pull requests at 1.24 times their size.

What to take: sign-off and review trailers for **outside contributors only**, with the rule that an agent never signs off; a link from a commit to its thread
and review card; an archive laid out as a list for patches that arrive from outside; a calendar and signed batches are the founder's decision.
What not to copy: a roadmap (the kernel has none) or automated reporters as a source of work (2% of commits).

## Results

The full table is Table 3 of [the paper](paper/004.pdf), generated from [`data/`](data/); the verdicts below are by the thresholds registered before the data were read.

| Hypothesis | Result |
|---|---|
| H1a two or more sign-offs (90%) | **not supported**, 83.5% to 85.0% |
| H1b a review trailer (40%) | **supported**, 58.6% to 59.1% |
| H2 a link to lore.kernel.org (50%) | **not supported as registered**, 13.4% to 15.1%; **H2p**, any archive address, **supported** on four later cycles, 62.8% to 66.8% (amended definition) |
| H3 merges in the window (85%) | **not supported as registered**, 46.2% to 48.8% of merge commits; **H3p**, commits through the window, **supported**, 81.2% to 87.3% (amended definition) |
| H4a / H4b GAL VC names its pull request / review card | **not supported** (13.0%) / **supported** (56.4%) |
| H4p / H4q merges name a pull request / have a card | **supported**, 50 of 50 / **supported**, 30 of 50 (60%; first 50 merges after registration, read 22 December) |
| H5 coordination channels a commit can link to | **supported**, 2 of 5 |
| H6 a list store holds the pull requests | **supported**, 145 of 145 texts, 1.24 times the size |
| H7 the rules, proved | **supported**, 20 theorems, no placeholders, 7 mutations rejected; 13 tests, 7 mutants caught |
| H8 a merge into mainline merges a signed tag | **supported**, 99.8% to 100% |
| H10 to H12 a calendar | **supported**, 20 of 20 cycles in 62.4 to 69.9 days; 99.3% of release candidates on a Sunday; 100% have 7 or 8 |
| H13 automated gates feed the work (5%) | **not supported**, 2.0% |
| H14 / H15 / H16 / H17 who starts the work | **supported** (75.4%) / **supported** (largest 12.0%, ten largest 52.8%) / **not supported** (6.1%) / **supported** (82.5%) |

## What this does not show

Whether the kernel's way produces better software for agents (no controlled comparison exists); the kernel's culture and its maintainers' load; anything about a
forge other than GAL VC and the kernel's. The registered H2 and H3 did not hold as written, and the amended versions are definitions corrected after the first measurement;
they were run on cycles not read before. H4p says little by itself: the batch tool that makes the merges writes the pull
request into the subject. H4q leaves 20 of 50 merged pull requests without a review card. An internal pilot of a kernel-style maintainer workflow was found after the
design was written (see `design/contribution-ecosystem.md`); it changes no registered result.

## Layout

| Path | What |
|---|---|
| `prereg.md`, `prereg-amendment-1.md` to `-4.md` | the registration and the four dated amendments |
| `study/` | the measurement scripts and a test for each |
| `formal/Forge.lean`, `formal/check.py` | the model in Lean 4 (20 theorems) and the check that rejects seven mutations |
| `reference/` | the reference implementation and its tests |
| `design/` | the contribution ecosystem, the public intake and the note on patches by mail beside pull requests in GAL VC, written from these results |
| `data/` | the measurements, the proof and the test records |
| `paper/` | the paper, the generator of its tables and numbers, and its test and breakages |
| `sources.md` | the sources, with the date they were fetched |

## Reproduce

```sh
bash check.sh    # the proofs and their mutations, the reference tests, every script's tests, and that the paper's tables are current
```

The measurements themselves need a bare clone of `torvalds/linux` and a seat that can read GAL VC; the scripts in `study/` say how.
