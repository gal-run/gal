# Agent configuration: open research

Every AI coding agent can be shaped by files and settings that people write: instruction files, skills, subagents, commands,
hooks, MCP servers, permissions, plugins. Every vendor defines them its own way, so moving from one agent to another means
rewriting them. This research asks, from the bottom up, what these things are, what they should be called, how they
compose, and whether a common standard for the whole stack is possible or needed. When it has found enough, the foundation
it points to (specifications and reference code) is built in this repository too.

The research text, the raw data, the code that produced it, and citations and links for every paper and primary source are
all public.

## The questions, in order

Each question is answered from what the one before it established. A question is closed only when its answer cites
primary sources or a measurement that anyone can rerun.

| # | Question | Status |
|---|---|---|
| [001](001-what-is-it-called/) | What is it, physically, and what is it called (or what should it be called)? | answered, 10 Dec 2026 |
| 002 | What are the parts? A taxonomy of the mechanisms across agents, by what each one does to the agent | next |
| 003 | How do the parts compose? Load order, precedence and conflicts, measured per agent | open |
| 004 | What is already portable today, and what is not? A measured compatibility matrix | open |
| 005 | Who standardizes what today (AAIF, Agent Plugins, vendors), and where are the gaps? | open |
| 006 | Is a standard for the whole stack needed? What would it have to guarantee? | open |
| 007 | The foundation: a specification and reference code built from 001 to 006 | open |

## Layout

| Path | What it holds |
|---|---|
| `NNN-*/README.md` | the question, the evidence, the answer, the strongest counter-evidence and what would change it |
| `NNN-*/sources.md` | every paper, specification and documentation page used, with links |
| `NNN-*/references-*.bib` | BibTeX citations for every source, under the keys used in the text |
| `NNN-*/data/` | raw measurements, as produced by the scripts |
| `scripts/` | the code that produced the measurements and the citations |

## Reproduce

```sh
cd research/agent-configuration
python3 scripts/term_usage.py --out /tmp/term-usage.json             # arXiv, Hacker News and GitHub (needs `gh` signed in)
python3 scripts/term_usage.py --no-github --out /tmp/term-usage.json  # without GitHub
python3 scripts/usage_table.py /tmp/term-usage.json                   # the table used in the text
```

For question 001 there are two more measurements and the sense coding of M2:

```sh
python3 scripts/arxiv_entries.py --out /tmp/arxiv-entries.json        # M2: every arXiv entry behind six umbrella phrases
python3 scripts/code_senses.py sheet /tmp/arxiv-entries.json > /tmp/kwic.jsonl
python3 scripts/code_senses.py code /tmp/kwic.jsonl --model claude-sonnet-5-5 > /tmp/coder-b.tsv   # needs `claude` signed in
python3 scripts/code_senses.py agree 001-what-is-it-called/data/senses-coder-a-20261210.tsv /tmp/coder-b.tsv
python3 scripts/vendor_docs.py --out /tmp/vendor-docs.json            # M3: vendor documentation snapshot
```

Counts change daily; compare a rerun with the dated file in `data/`, not with a number in the text.

## Method

Claims are labelled by the evidence behind them: a primary source that was read, a measurement that was run, or a
secondary source used only as a lead. Negative and contrary results are kept. The method follows the
[ACM SIGSOFT Empirical Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) where they apply.

## How to cite

See [`CITATION.cff`](../../CITATION.cff) at the root of the repository, or cite a question directly, for example:

> GAL. *001. What is it, and what is it called?* Agent configuration research, 10 December 2026.
> https://github.com/gal-run/gal/tree/main/research/agent-configuration/001-what-is-it-called

## Licence

- Text, figures and data: [Creative Commons Attribution 4.0](LICENSE-TEXT) (CC BY 4.0).
- Code (`scripts/`): [Apache License 2.0](LICENSE).

By [GAL](https://gal.run).
