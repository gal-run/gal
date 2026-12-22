# Changelog

What changed in [GAL](README.md), newest first, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) layout. Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html): the command, the service and the web app share one number, and the tag is `v` plus that number. Before 1.0.0, a minor version may change a command, its JSON or an endpoint; the entry says so.

## [0.1.0] - 2026-12-22

The first release: what [question 001](../../research/agent-configuration/001-what-is-it-called/README.md) changed in the product.

### Added

- **Command line** (Rust): `gal scan [FOLDER]` lists the agent configuration files in a folder and says how many are guidance and how many are controls; `--json` prints the same facts as JSON. A file the study did not code gets no half.
- **Registry service** (Go): `/v1/agents` serves the study's 27 agents, and `/v1/configurations/sample` a sample configuration grouped into the two halves. Subagents belong to neither half, so they stand apart.
- **Web app** (Next.js): the Configurations and Agents screens, reading from the service.
- `make run` starts the service and the web app on your machine; `make test` tests all three parts.

### Known limits

- Source only: there are no built downloads. Tested on Linux x86_64 only.
- The configuration on screen is sample data, there are no accounts and no database, and it is not deployed anywhere.
- *Agent configuration* and the command's name are proposals, and either may change.

[0.1.0]: https://github.com/gal-run/gal/releases/tag/v0.1.0
