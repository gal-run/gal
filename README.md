<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-dark.svg">
  <img src="logo/logo.svg" alt="GAL in Public logo: an open book from which one small tree grows, its branches ending in round project buds" width="260">
</picture>

# GAL in Public

**Everything GAL does in the open, in one repository: research, the data and code behind it, and what grows from it.**

[Projects](#projects) · [Conventions](#conventions) · [How to cite](#how-to-cite) · [Contributing](#contributing) · [License](#license)

</div>

## What is GAL in Public?

[GAL](https://gal.run) builds tools that manage how AI agents are configured. This repository (`gal-run/gal`) is where
that work happens in the open: research questions answered from primary sources and reproducible measurements, the
raw data and the code that produced it, and, when the research has found enough, the specifications and reference code
that grow out of it. It is one repository for the same reason GAL works in one internally: one tree, one history, every
project a folder.

## Projects

### Research

| | Project | What it is | Status |
|---|---|---|---|
| <img src="research/agent-configuration/logo/logo.svg" alt="" width="56"> | [Agent Configuration Research](research/agent-configuration/) | What shapes an AI coding agent besides its model, what that layer should be called, and whether it needs a common standard | question 001 answered, 10 Dec 2026; 002 next |

## Conventions

- Every project folder has a README in one layout, with its own logo built from a hand-drawn glyph; both are described
  in [`docs/readme/`](docs/readme/).
- Research cites every source it uses, with BibTeX under the keys used in the text, and keeps its raw data and the code
  that produced it next to the text. Counts are dated, so a rerun is compared with the dated file, not with the text.
- This repository's own GitHub settings are code, in [`infra/terraform/`](infra/terraform/).

## How to cite

See [`CITATION.cff`](CITATION.cff), or the "How to cite" section of the project's own README.

## Related

- [gal.run](https://gal.run), the company behind this repository.
- The open standards the research measures: [AGENTS.md](https://agents.md/), [Agent Skills](https://agentskills.io/),
  the [Model Context Protocol](https://modelcontextprotocol.io/) and [Agent Plugins](https://agent-plugins.org/).

## Maintainers

Maintained by [GAL](https://gal.run). Ask in an issue in this repository; name the project folder in the title.

## Contributing

Questions, corrections and counter-evidence are welcome as issues; a counter-example to a claim is the most useful
contribution. A pull request that changes a measurement changes its script and its dated data file together, and keeps
every number in the text traceable to one of them. Each project's README says how to rerun it.

## License

Each project folder states its own license. [`research/agent-configuration/`](research/agent-configuration/): text,
figures and data under [CC BY 4.0](research/agent-configuration/LICENSE-TEXT), code under
[Apache-2.0](research/agent-configuration/LICENSE). Everything outside the project folders: code (`scripts/`, `infra/`)
under [Apache-2.0](LICENSE), text, logos and figures under [CC BY 4.0](LICENSE-TEXT).
