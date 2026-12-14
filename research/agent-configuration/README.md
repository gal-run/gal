<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-dark.svg">
  <img src="logo/logo.svg" alt="Agent Configuration Research logo: a page with a folded corner whose upper lines are written text and whose lowest line is a switch" width="260">
</picture>

# Agent Configuration Research

**Measures what shapes an AI coding agent besides its model, and what that layer should be called.**

[Status](#status) · [Reproduce](#reproduce) · [Questions](#the-questions-in-order) · [Layout](#layout) ·
[Contributing](#contributing)

<img src="docs/hero.svg" alt="Two bars drawn to scale: of 39 arXiv uses of agent configuration in 2025, 21% mean the configuration layer; of 160 uses in 2026, 19%" width="900">

</div>

## What is Agent Configuration Research?

Every AI coding agent can be shaped by files and settings that people write: instruction files, skills, subagents,
commands, hooks, MCP servers, permissions, plugins. Every vendor defines them its own way, so moving from one agent to
another means rewriting them. This research (`research/agent-configuration`) asks, from the bottom up, what these things
are, what they should be called, how they compose, and whether a common standard for the whole stack is possible or
needed. When it has found enough, the foundation it points to (specifications and reference code) is built in this
repository too.

The research text, the raw data, the code that produced it, and citations and links for every paper and primary source
are all public.

## Contents

- [What is Agent Configuration Research?](#what-is-agent-configuration-research)
- [Status](#status)
- [Reproduce](#reproduce)
- [The questions, in order](#the-questions-in-order)
- [Method](#method)
- [How to cite](#how-to-cite)
- [Layout](#layout)
- [Related](#related)
- [Maintainers](#maintainers)
- [Contributing](#contributing)
- [License](#license)

## Status

Active research. What exists today:

- **Question 001 is answered** (10 December 2026): [the answer](001-what-is-it-called/), its four measurements with
  their dated data files, the scripts that produced them, and every source with a citation.
- **Question 002 is answered** (13 December 2026): [the parts](002-what-are-the-parts/), by what each item does to
  the agent (nine effects) and how it reaches the agent (five triggers), from one measurement of 27 agents' documentation
  coded by two coders.
- **Question 003 is answered** (14 December 2026): [how the parts compose](003-how-do-the-parts-compose/), by a join
  (an added item can only make the outcome stricter) or by rank and order (an added item can loosen it), from one
  measurement of 27 agents' documentation coded by two coders, with a formal model checked in Lean.
- **Questions 004 to 007 are open**; 004 is next. A question is closed only when its answer cites primary sources or
  a measurement that anyone can rerun.
- Nothing here is a product or a specification yet. Question 007 is where one would be built.

## Reproduce

```sh
cd research/agent-configuration
python3 scripts/term_usage.py --out /tmp/term-usage.json             # arXiv, Hacker News and GitHub (needs `gh` signed in)
python3 scripts/term_usage.py --no-github --out /tmp/term-usage.json  # without GitHub
python3 scripts/usage_table.py /tmp/term-usage.json                   # the table used in the text
```

For question 001 there are four more measurements and two videos, each rerun from the data, and a formal model:

```sh
python3 scripts/arxiv_entries.py --out /tmp/arxiv-entries.json        # M2: every arXiv entry behind six umbrella phrases
python3 scripts/code_senses.py sheet /tmp/arxiv-entries.json > /tmp/kwic.jsonl
python3 scripts/code_senses.py code /tmp/kwic.jsonl --model claude-sonnet-5-5 > /tmp/coder-b.tsv   # needs `claude` signed in
python3 scripts/code_senses.py agree 001-what-is-it-called/data/senses-coder-a-20261210.tsv /tmp/coder-b.tsv
python3 scripts/vendor_docs.py --out /tmp/vendor-docs.json            # M3: vendor documentation snapshot
CHROME=/path/to/chrome-headless-shell python3 scripts/vendor_nav.py --out /tmp/vendor-nav.json   # M3: navigation
python3 scripts/umbrella_candidates.py /tmp/vendor-nav.json > /tmp/umbrella-candidates.tsv      # M3: candidates
python3 scripts/standard_adoption.py --out /tmp/adoption.json         # M4: which agents adopt which standard
python3 scripts/agent_files.py --out /tmp/agent-files.json            # M5: each agent's instruction and settings files
python3 scripts/readme_hero.py                                        # the README hero, from the M2 labels
001-what-is-it-called/simulation/layer-lab/render.sh                  # the video of M4 and M5 (Blender, with music)
(cd 001-what-is-it-called/formal && bin="$(sh install-lean.sh)" && export PATH="$bin:$PATH" &&
  lake exe cache get Mathlib.Data.Set.Lattice.Indexed && lake build && python3 -I check.py)   # the formal model
```

For question 002, one measurement (M6) and its coding:

```sh
python3 scripts/mechanisms.py --out /tmp/m6.json --keep-text /tmp/m6-text   # M6: 19 kinds of mechanism, 27 agents
python3 scripts/code_mechanisms.py sheet /tmp/m6.json > /tmp/m6-sheet.jsonl
python3 scripts/code_mechanisms.py code /tmp/m6-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m6-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_mechanisms.py agree 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv /tmp/m6-coder-b.tsv
python3 scripts/code_mechanisms.py tally 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv   # the table in 002
```

For question 003, one measurement (M7), its coding, and a formal model:

```sh
python3 scripts/composition.py --out /tmp/m7.json --keep-text /tmp/m7-text   # M7: 8 dimensions of composition, 27 agents
python3 scripts/code_composition.py sheet /tmp/m7.json 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m7-sheet.jsonl
python3 scripts/code_composition.py code /tmp/m7-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m7-coder-b.tsv   # needs `claude` signed in
python3 scripts/code_composition.py agree 003-how-do-the-parts-compose/data/composition-coded-20261214.tsv /tmp/m7-coder-b.tsv
(cd 003-how-do-the-parts-compose/formal && bin="$(sh ../../001-what-is-it-called/formal/install-lean.sh)" &&
  export PATH="$bin:$PATH" && lake build && python3 -I check.py)   # the formal model (see its README for the cache)
```

Counts change daily; compare a rerun with the dated file in `data/`, not with a number in the text.

## The questions, in order

Each question is answered from what the one before it established. A question is closed only when its answer cites
primary sources or a measurement that anyone can rerun.

| # | Question | Status |
|---|---|---|
| [001](001-what-is-it-called/) | What is it, physically, and what is it called (or what should it be called)? | answered, 10 Dec 2026 |
| [002](002-what-are-the-parts/) | What are the parts? A taxonomy of the mechanisms across agents, by what each one does to the agent | answered, 13 Dec 2026 |
| [003](003-how-do-the-parts-compose/) | How do the parts compose? Load order, precedence and conflicts, measured per agent | answered, 14 Dec 2026 |
| 004 | What is already portable today, and what is not? A measured compatibility matrix | next |
| 005 | Who standardizes what today (AAIF, Agent Plugins, vendors), and where are the gaps? | open |
| 006 | Is a standard for the whole stack needed? What would it have to guarantee? | open |
| 007 | The foundation: a specification and reference code built from 001 to 006 | open |

## Method

Claims are labelled by the evidence behind them: a primary source that was read, a measurement that was run, or a
secondary source used only as a lead. Negative and contrary results are kept. The method follows the
[ACM SIGSOFT Empirical Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) where they apply.

## How to cite

See [`CITATION.cff`](../../CITATION.cff) at the root of the repository, or cite a question directly, for example:

> GAL. *001. What is it, and what is it called?* Agent configuration research, 10 December 2026.
> https://github.com/gal-run/gal/tree/main/research/agent-configuration/001-what-is-it-called

## Layout

| Path | What it holds |
|---|---|
| `NNN-*/README.md` | the question, the evidence, the answer, the strongest counter-evidence and what would change it |
| `NNN-*/sources.md` | every paper, specification and documentation page used, with links |
| `NNN-*/references-*.bib` | BibTeX citations for every source, under the keys used in the text |
| `NNN-*/data/` | raw measurements, as produced by the scripts |
| `NNN-*/simulation/` | short videos rendered from the question's data files, one folder each, with their pinned tools |
| `NNN-*/formal/` | the question's formal model in set theory, with its theorems checked in Lean 4 and Mathlib |
| `scripts/` | the code that produced the measurements, the citations and the README hero |
| `docs/hero.svg` | the README hero, drawn to scale from the question 001 sense labels by `scripts/readme_hero.py` |
| `logo/` | the project mark, light and dark |

## Related

- The open standards this research measures: [AGENTS.md](https://agents.md/), [Agent Skills](https://agentskills.io/),
  the [Model Context Protocol](https://modelcontextprotocol.io/) and [Agent Plugins](https://agent-plugins.org/).
- Their steward, the [Agentic AI Foundation](https://aaif.io/projects) of the Linux Foundation.
- Every paper and documentation page used by a question is listed in its `sources.md`, for example
  [001](001-what-is-it-called/sources.md).
- The [root README](../../README.md) of this repository.

## Maintainers

Maintained by [GAL](https://gal.run) in [`gal-run/gal`](https://github.com/gal-run/gal). Ask in an issue there; name
`research/agent-configuration` in the title.

## Contributing

Questions, corrections and counter-evidence are welcome as issues in `gal-run/gal`; a counter-example to a claim is the
most useful contribution. A pull request that changes a measurement changes its script and its dated data file
together, and keeps every number in the text traceable to one of them.

## License

- Text, figures and data: [Creative Commons Attribution 4.0](LICENSE-TEXT) (CC BY 4.0). Quotations in the data (snippets
  of vendors' documentation, arXiv titles and abstracts) remain their authors'; the licence covers our selection, coding
  and text.
- Code (`scripts/`, the `.py` and `.sh` files in `NNN-*/simulation/`, and `NNN-*/formal/` except its README):
  [Apache License 2.0](LICENSE).
