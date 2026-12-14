# Sources for question 006

Question 006 reads no new text. Measurement M11 codes two texts that earlier questions read and hashed.

**Citations.** The vendor documentation (V1 to V27) keeps its keys from questions 001 to 004:
[`../001-what-is-it-called/references-web.bib`](../001-what-is-it-called/references-web.bib). The specifications
(C1 to C17) keep theirs from question 005.

**What "read" means.** The text was fetched by M8 or M10, and the quoted sentence was found in it:

- by `code_mediation.py check`, for the quotes in the coded files;
- by a search of the same text, for the quotes in the README.

The texts are not stored here. The SHA-256 of every file read is stored, in the data of questions 004 and 005.

## 1. The texts coded

| # | What | Read by | Provenance |
|---|---|---|---|
| T1 | The 27 agents' documentation, read on 14 Dec 2026 between 07:03 and 07:13 UTC | 004, measurement M8 | [../004-what-is-portable/sources.md](../004-what-is-portable/sources.md), with per-file SHA-256 in [../004-what-is-portable/data/portability-20261214.json](../004-what-is-portable/data/portability-20261214.json) |
| T2 | The seventeen candidate specifications, read on 14 Dec 2026 between 09:11 and 09:16 UTC at pinned commits | 005, measurement M10 | [../005-who-standardizes-what/sources.md](../005-who-standardizes-what/sources.md), with per-file SHA-256 in [../005-who-standardizes-what/data/standards-20261214.json](../005-who-standardizes-what/data/standards-20261214.json) |

## 2. Data produced here

| Measurement | What | Files |
|---|---|---|
| M11, agents | 27 agents × 4 dimensions, up to six windows of T1 per row | [`data/mediation-agents-sheet-20261214.jsonl`](data/mediation-agents-sheet-20261214.jsonl) |
| M11, specifications | 17 specifications × 2 dimensions, up to six windows of T2 per row | [`data/mediation-proposals-sheet-20261214.jsonl`](data/mediation-proposals-sheet-20261214.jsonl) |
| M11 coding | Coder A: code, detail, verbatim quote and note per row. Coder B: code per row. Settled: coder A's file with each of the 29 disagreements, and coder B's 2 uncoded rows, settled and given a reason | `data/mediation-{agents,proposals}-coder-a-20261214.tsv`, `-coder-b-`, `-coded-` |

The codebook is [`../scripts/codebook-mediation.md`](../scripts/codebook-mediation.md). Coder B was
`claude-sonnet-5-5`, run by [`../scripts/code_mediation.py`](../scripts/code_mediation.py) from an empty directory,
one call per agent or specification, blind to coder A.

## 3. Literature

These works are cited through question E001, which checked their records against Crossref on 14 Dec 2026
([E001's checked records](../E001-what-kinds-of-enforcement/data/sources-checked-20261214.json)):

- J. H. Saltzer and M. D. Schroeder, "The protection of information in computer systems", *Proceedings of the IEEE*
  63(9), 1278–1308, 1975. [doi:10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939)
- F. B. Schneider, "Enforceable security policies", *ACM Transactions on Information and System Security* 3(1),
  30–50, 2000. [doi:10.1145/353323.353382](https://doi.org/10.1145/353323.353382)

As in E001, the statements made of them rest on their titles and standard results, not on a reading of the full
text.

## 4. Reproducing M11

From `research/agent-configuration`, with M8's and M10's text kept (004's and 005's reproduce steps):

```sh
python3 scripts/code_mediation.py sheet agents /tmp/m8-text > /tmp/m11-agents.jsonl
python3 scripts/code_mediation.py sheet proposals /tmp/m10-text > /tmp/m11-proposals.jsonl
python3 scripts/code_mediation.py code /tmp/m11-agents.jsonl --model claude-sonnet-5-5 > /tmp/m11-agents-coder-b.tsv
python3 scripts/code_mediation.py code /tmp/m11-proposals.jsonl --model claude-sonnet-5-5 > /tmp/m11-proposals-coder-b.tsv
D=006-what-must-a-standard-guarantee/data
python3 scripts/code_mediation.py agree $D/mediation-agents-coder-a-20261214.tsv /tmp/m11-agents-coder-b.tsv
python3 scripts/code_mediation.py agree $D/mediation-proposals-coder-a-20261214.tsv /tmp/m11-proposals-coder-b.tsv
python3 scripts/code_mediation.py check $D/mediation-agents-coded-20261214.tsv /tmp/m11-agents.jsonl /tmp/m8-text
python3 scripts/code_mediation.py check $D/mediation-proposals-coded-20261214.tsv /tmp/m11-proposals.jsonl /tmp/m10-text
```

The documentation changes. A rerun on another day reads other text, and M8 and M10 must then be rerun first.
