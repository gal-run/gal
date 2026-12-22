# Amendment 1 to the preregistration of study 005

Written 20 December 2026, **after** the registered run (commit `02786b9`). It adds three sensitivity analyses. It changes no threshold, no
hypothesis and no registered verdict: the verdicts in `data/results-20261220.json` stay the primary result, and wherever a sensitivity
analysis gives a different verdict the paper says so beside it.

## What was seen, and why this amendment exists

The registered run gave: H1 not supported, H2 supported (rho 0.415, interval 0.017 to 0.739), H3 supported, H4 supported, H5 not supported.
Reading the per-project counts to check the data, not to choose an analysis, showed two things that are limits of the measurement:

1. **The registered patterns look at the root, `.github/` and one level of `docs/`, `doc/`, `Documentation/`.** The kernel keeps its code of
   conduct at `Documentation/process/code-of-conduct.rst` and its security-reporting page at `Documentation/process/security-bugs.rst`, one
   level further down, so it counts 4 of 9. The preregistration anticipated this ("a measurement error, not a result; it is corrected by
   amendment and reported").
2. **PostgreSQL and the Apache HTTP Server record the committer as the git author** (the patch's author is named in the message). For them
   M3 measures committers: PostgreSQL has 30 authors in the last year and none new; the Apache server has 34 new authors in the last year
   and none in the year before. They stay in the registered results.

## What is added

- **S1, deeper.** For *contributing*, *conduct*, *owners*, *governance*, *security* and *architecture*, a file or folder whose name matches the
  same pattern at **any depth up to three path parts** (at most two folders), outside folders named `vendor`, `third_party`,
  `node_modules`, `testdata`, `test`, `tests`, `examples`, `fixtures`, `deps`. A project counts an artifact if the registered rule **or** this one
  finds it. *Environment*, *templates* and the first-contribution phrase are not widened: a Makefile in any folder is not an environment
  spec, and the phrase is read in the registered guide only. H1 and H2 (and the others through the count) are recomputed.
- **S2, committers left out.** H2, H3 and H4 recomputed without PostgreSQL and the Apache HTTP Server.
- **S3, addresses folded.** H2, H3 and H4 recomputed with each author address folded to the part before `@` (the sensitivity the
  preregistration promised).

The rule for S1 was written after seeing the registered counts; the paper says so, and reports S1 as an exploration of how much the
registered rule undercounts, not as a corrected result. The code is `study/sensitivity.py` and `analyse.py --variants`, with tests and
deliberate breakages like the rest.
