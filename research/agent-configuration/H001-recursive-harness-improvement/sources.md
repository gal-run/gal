# Selection and interpretation of the literature

The [reading map](data/reading-20261214.md) is a curated comparison. It is meant to identify competing
explanations and useful controls. It cannot estimate prevalence or identify a first inventor.

On 14 December 2026 we looked for primary work in the Microsoft Research publication directory and on arXiv.
We added a targeted search for work by Google Research, Google Cloud AI Research and Google DeepMind,
including program search, environment design and the use of edit histories. We checked the affiliations
printed on each paper or in the publisher record. Institutional links provide provenance, not a ranking.
The search combined *agent harness*, *recursive self-improvement*, *harness optimization*, *self-harness*,
*improving the improver*, *harness evolution* and *agent design*. We also looked up named antecedents
in code generation, workflow search and feedback, and followed the distinction between optimizing a
harness and improving the optimizer in [Lee et al.](https://arxiv.org/abs/2607.15524).
The cutoff for first posting was 14 December. The paper must describe a change to the loop or a procedure
to evaluate that change, or serve as a boundary case needed to distinguish feedback, persistent state,
fixed versus changing model weights, and changes to search. We excluded product announcements and
secondary summaries from the count. We did not require positive results. This is a purposive selection
by one analyst, without a registered systematic search, duplicate screening or an independent coder.

The unit is a versionless arXiv ID or the DOI for FunSearch in Nature. We resolved each ID with the common
[source checker](../scripts/source_check.py), retained the [records](data/sources-checked-20261214.json)
and generated [BibTeX](references.bib). A Microsoft Research page is an additional primary link and
does not create another entry or imply that every author works at Microsoft.
For example, [HarnessMM](https://arxiv.org/abs/2610.32813v1) and
[HarnessMinusMinus](https://arxiv.org/abs/2610.32813) share a record. The institutional title for
[Retrospective Harness Optimization](https://www.microsoft.com/en-us/research/publication/retrospective-harness-optimization-improving-llm-agents-via-self-preference-over-trajectory-rollouts/)
also differs from its [current title](https://arxiv.org/abs/2606.05922).

## How to read the sections

The [reading notes](study/reading.psv) group papers by the reason for inclusion.
They do not partition all contributions in a paper.

- **Interface** identifies a system boundary, implementation choice or connection to weight updates.
- **Feedback** changes a proposed output or records experience for another trial.
- **Search** gives background on program optimization with an external scorer.
- **Policy** revises durable instructions, workflows, a controller or executable behavior.
- **Updater** changes what is proposed or evaluated next, or how such proposals are generated.
- **Evaluation** explicitly distinguishes levels of change, examines the improver or tests joint evolution.

The distinction is a reading aid. A search paper can change several components. We read the primary
abstracts for scope and consulted the methods for the closest comparisons, including
[HarnessFlow](https://arxiv.org/pdf/2611.06254), [AutoSaddler](https://arxiv.org/pdf/2608.23041),
[Self-Harness](https://arxiv.org/pdf/2606.09498), [Harness squared](https://arxiv.org/pdf/2610.14224),
[Mixture of Self-Improving Branches](https://arxiv.org/pdf/2609.37834),
[Improving the Improver](https://arxiv.org/pdf/2612.14010) and
[RSI-Compass](https://arxiv.org/pdf/2612.18769). The table describes mechanisms the authors report.
We did not reproduce their experiments or combine scores from different tasks.

## Reproduction

`python3 -I -B study/reading.py` joins the annotations to the frozen records and verifies coverage,
uniqueness, dates and the allowed source domain. The test in `check.sh` compares the result byte for byte.
To refresh an identifier list from the project root, use the command below with fresh output paths.
Registry titles and authors may change between versions.

```sh
q=H001-recursive-harness-improvement
python3 -I -B scripts/source_check.py "$q/sources.txt" --out /tmp/h001-records.json --bib /tmp/h001.bib
```

## Google papers and version control

The [PDF inventory](data/pdf-versions-20261214.csv) records the version identifier on the first
page and the file digest for each arXiv snapshot. The reading map links to those versions.
To check the snapshots, place the files under their versionless identifiers with a PDF extension.
Run `python3 -I -B study/documents.py /path/to/pdfs` with PyMuPDF and compare the CSV. A publisher
rebuild can change a PDF digest without changing the authors or claims. For FunSearch we used the
[publication record with affiliations](https://pubmed.ncbi.nlm.nih.gov/38096900/) and the
[DeepMind account](https://deepmind.google/blog/funsearch-making-new-discoveries-in-mathematical-sciences-using-large-language-models/).
A named Google team indicates at least one listed author affiliation, including university collaborations.
It does not imply endorsement. Google and Microsoft coverage use different sources and selection logic.

The closest links are functional. [AutoHarness](https://arxiv.org/abs/2603.03329) synthesizes a
controller that can filter game actions. In M20 we measure separately whether admitted work passes an audit.
[RRSI](https://arxiv.org/abs/2609.24972) addresses overfitting during harness evolution.
[Harness squared](https://arxiv.org/abs/2610.14224) distinguishes changes within a task from changes
to the process that adapts to future tasks. [Self-Improvement Memory](https://arxiv.org/abs/2611.18856)
motivates [M23](EDIT-HISTORY.md). Our experiment records a numerical score difference for a single
change. It does not reproduce their rationale memory, benchmark or model transitions.
