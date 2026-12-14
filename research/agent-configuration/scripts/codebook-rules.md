# Codebook: the rules people write for agents (M13, question E003)

The unit is one list item, or one sentence of other prose, from an agent context file (CLAUDE.md, AGENTS.md or
.github/copilot-instructions.md) in a public repository. The row gives the unit and the headings above it. Code it from
the unit and its headings alone, as the agent reading the file would take it.

Every row gets five codes. The last three depend on the first: a unit coded `I` gets `-` for form, object and decision.

## 1. Rule or information

| Code | The unit |
|---|---|
| `R` | tells the agent what to do, what not to do, or how to do something it will do: an instruction, a prohibition, a requirement, a preference ("prefer X"), or a convention stated as what the agent's work must follow ("we use tabs", "commits follow Conventional Commits"). |
| `I` | only informs: what the project is, how it is built, where things are, what a command does, how to run something when one wants to ("`npm test` runs the tests", "To start the server, run `make dev`"), with nothing the agent must or must not do. |

A procedure ("To deploy, run X") is `I` unless it says when or whether the agent must follow it ("Always deploy with X",
"Run X before every deploy"). A fact that implies a rule is `I` unless the unit or its heading states the rule
("Secrets are in .env" is `I`; under a heading "Never touch", or "Do not read .env", it is `R`).

## 2. Topic (all rows)

The sixteen categories of Chatlatanagulchai et al. (arXiv 2511.12884), applied to one unit rather than a whole file.
Pick the one the unit is most about.

| Code | Category | The unit is about |
|---|---|---|
| `OVR` | System overview | what the system is and does, its features |
| `AI` | AI integration | how the agent itself should behave or work, its role, or other AI tools |
| `DOC` | Documentation and references | other documents, links, references |
| `ARC` | Architecture | structure, components, design principles, where code belongs |
| `IMP` | Implementation details | how to write the code: style, naming, patterns, language features, types |
| `BLD` | Build and run | compiling, running, package managers, commands to build or start |
| `TST` | Testing | tests: writing, running, coverage, frameworks |
| `CFG` | Configuration and environment | setting up the environment, configuration files, environment variables, tools to install |
| `OPS` | DevOps | deployment, release, CI/CD, operations |
| `DEV` | Development process | the workflow: version control, commits, branches, pull requests, reviews |
| `PM` | Project management | planning, issues, tasks, roadmaps |
| `MNT` | Maintenance | keeping code healthy: readability, refactoring, dependencies, fixing bugs |
| `DBG` | Debugging | finding and handling errors, logs, diagnostics |
| `PRF` | Performance | speed, memory, efficiency |
| `SEC` | Security | secrets, permissions, vulnerabilities, safe handling of data |
| `UI` | UI/UX | the user interface and user experience of the product |

## 3. Form (rules only)

What a run that breaks the rule looks like. This decides which theorem of question E002 applies.

| Code | Form | A breach is | Examples |
|---|---|---|---|
| `S` | something must not happen | one action or change that takes effect, which the rule forbids. Includes a requirement that rules out alternatives ("use pnpm, not npm": running npm breaks it) and a limit on scope ("only edit files under src/") | "Never push to main", "Do not modify generated files", "Use pnpm" |
| `B` | before or after an event | an event the rule names happening without something the rule requires before it, or after it | "Run the tests before committing", "After changing the schema, regenerate the client", "Ask before deleting files" |
| `P` | a property of what the agent produces | something the agent produced (code, a file, a commit, a message, documentation, a reply) that lacks the property | "Use 2-space indentation", "Write docstrings for public functions", "Commit messages use the imperative mood", "Keep functions small" |
| `L` | something must happen, with no event | the thing never happening, where the rule names no event before which it must, and it is not a property of one output | "Keep the changelog up to date", "Report progress regularly", "Always look for opportunities to refactor" |
| `M` | how the agent thinks or approaches the work | nothing the agent does or produces shows it: the rule is about reasoning, attention, intent or judgement | "Think step by step", "Understand the code before changing it", "Consider edge cases", "Be careful" |

Choose by what the rule requires, not by its wording: "Always X" can be `S`, `P` or `L`. A conditional rule ("if the
tests fail, fix the cause, not the test") is coded by what it requires when the condition holds (here `P`: the fix
must be to the cause). A rule whose condition is the agent's own state of mind ("when unsure, ask") is `M`.

## 4. Object (rules only)

What a mechanism would have to see to tell whether the rule was kept. For `B` and `L`, what it would have to see at the
event the rule names, or else at the end of the agent's task.

| Code | Object | Examples |
|---|---|---|
| `C` | the commands and tools the agent runs, with their arguments | "Use pnpm", "Never run `rm -rf`", "Use the GitHub CLI for issues" |
| `F` | what the agent writes into files: their content, their paths, which files change | "Do not edit files in vendor/", "Use type hints", "Add a test for every new function" |
| `A` | what the agent reads or reaches: files it opens, secrets, environment, network, external services | "Do not read .env", "Never call the production API", "Do not access the internet" |
| `H` | what enters the repository's shared history: commits, branches, pushes, pull requests, merges, and the checks run on them | "Never commit to main", "Commit messages follow Conventional Commits", "All tests must pass before a PR" |
| `U` | what the agent says to the person | "Answer in English", "Summarize your changes at the end", "Be concise" |
| `N` | none of these: nothing the agent does or produces shows it | "Think step by step", "Be careful" |

A rule that names a command as the way to change history ("never use `git push --force`") is `H`, since other commands
can make the same change. A rule about a command as such ("use `rg`, not `grep`") is `C`. A rule about running
something whose result matters ("make sure the build passes") is about that result: `H` if it is tied to a commit,
pull request or merge, otherwise `F` (the files must build) or `C` (the command must be run).

## 5. Decision (rules only)

Given that object, could a program decide whether the rule was kept, with no model and no person?

| Code | Decision |
|---|---|
| `E` | exact: a pattern, a path, an exit status, a parser, a linter, a type checker or a test run decides it ("Use pnpm", "Do not edit vendor/", "Commit messages start with feat:, fix: or chore:", "All tests must pass") |
| `J` | judgement: it needs someone or something to judge meaning, quality or intent ("clear names", "minimal changes", "only when necessary", "keep functions small" with no size given, "be concise") |

`M` rules and `N` objects are `J`.

## Fields

Coder B answers one line per row: `row<TAB>rule<TAB>topic<TAB>form<TAB>object<TAB>decision`, with `-` for the last three
on an `I` row. Coder A's file adds a note where a choice was close.

## Process

1. Coder A codes every row.
2. Coder B codes every row from the same units, blind to coder A. Agreement is Cohen's kappa for each of the five codes,
   the last three over the rows both coded `R`.
3. Disagreements are settled by reading the unit and its headings again; the settled codes and the reason go into
   the coded file.

## Settlement notes

Three readings were applied to every settled row, and are the codebook's from now on:

- A unit with several requirements is `J` if any of them needs judgement.
- A step in a task guide that fixes where or how the agent's work goes ("Edit components in their package") is `R`.
  A command for running, building or starting something is `I`.
- A permission ("you can delete it", "feel free to open an issue") is `I`: it forbids and requires nothing.
