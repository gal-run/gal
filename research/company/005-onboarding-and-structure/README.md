# 005: how a project should onboard newcomers and structure itself

**Question.** What do projects that keep receiving new contributors write down for a newcomer and how do they structure themselves; how much
of the newcomers' arrival and return does that account for; and where does GAL Runtime stand?

**Status.** Preregistered, measured and sensitivity-checked on 20 December 2026. The paper is [`paper/005.pdf`](paper/005.pdf) (source `paper/005.tex`; its tables and every number in its prose are generated from `data/` by `paper/make_tables.py`, and `bash check.sh` checks that they are current).

## What was found (24 projects, four strata, each at one pinned commit)

| Hypothesis | Verdict by the registered thresholds | Numbers |
|---|---|---|
| H1, the written minimum is near-universal | **not supported** | README and licence 96%; a contributing guide 79%; code of conduct 50%; owners file 46%; environment spec 58% |
| H2, writing it down goes with return | supported, barely (no cause claimed) | Spearman 0.415, 22 projects, 95% bootstrap interval 0.017 to 0.739 |
| H3, a newcomer rarely stays | supported | median return 0.30 |
| H4, work concentrates | supported | 23 of 24 projects |
| H5, new and fast-moving projects write less down | **not supported** | medians 4.5 and 3.5 |
| H6, where GAL stands | (a) and (b) supported | the public `main`: 1 of 9; with the three open contribution pull requests: 5 of 9, the corpus median being 4; the closed monorepo: 4 of 9, no licence file at its root |

After the registered count, the contribution guide gained one sentence saying what a first patch is; the same count then gives 6 of 9
(`data/gal-after-guide-20261220.json`). It is reported beside the registered count, not in place of it.

Amendment 1 adds three sensitivity analyses, written after the registered counts were seen: with deeper-lying artifacts counted, H5 turns
supported and H2 strengthens (rho 0.493); with the two committer-authored projects left out, or addresses folded, no verdict changes.
`data/results-sensitivity-20261220.json`.

## What this does not show

- **No cause.** Older and larger projects write more down and also differ in everything else.
- **24 projects chosen by one person by a stated rule** is a sample of convenience, not a random sample.
- **PostgreSQL and the Apache HTTP Server** record the committer as the git author, so for them the newcomer measures describe committers.
- The registered patterns undercount artifacts that sit deeper in a tree (the kernel's code of conduct is at `Documentation/process/`).
- GAL with its open pull requests has 5 of the 9: governance, templates, architecture and the first-contribution phrase are missing, and the phrase is the one a sentence in the contribution guide would fix.

## Layout

| Path | What |
|---|---|
| `prereg.md`, `corpus.json`, `prereg-amendment-1.md` | the registration, the 24 projects and their hosts, the amendment |
| `study/` | `measure_flow.py` (newcomers), `measure_artifacts.py` (the nine artifacts and layout), `run_corpus.py`, `analyse.py` (H1 to H5 and the variants), `sensitivity.py`, `measure_gal.py` (H6), `clone_corpus.sh`, and a test for each |
| `study/mutants/` | deliberate breakages of each script that a test must catch (`bash check.sh mutants`) |
| `data/` | per-project counts and ratios, the verdicts, the sensitivity results, GAL's count; no names or addresses of people |
| `sources.md` | what was read, after registration, and at what depth |
| `paper/` | the paper (`005.tex`, `005.pdf`), the generator of its tables and numbers, and its test; build with `tectonic -X compile 005.tex` |

## Reproduce

```sh
bash check.sh            # every test, then the verdicts recomputed from data/ (Python 3 only)
bash check.sh mutants    # and the breakages
bash study/clone_corpus.sh OUT   # the clones (commit history only, 1.5 GB), then
python3 -I study/run_corpus.py OUT data/projects-20261220.json
```

There is no formal model: this study makes no claim about a rule that a proof would cover, so the series' Lean part does not apply.
