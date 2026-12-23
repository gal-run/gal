# GAL

What questions [001](../../research/agent-configuration/001-what-is-it-called/README.md), [002](../../research/agent-configuration/002-what-are-the-parts/README.md), [003](../../research/agent-configuration/003-how-do-the-parts-compose/README.md), [004](../../research/agent-configuration/004-what-is-portable/README.md), [005](../../research/agent-configuration/005-who-standardizes-what/README.md), [006](../../research/agent-configuration/006-what-must-a-standard-guarantee/README.md), [007](../../research/agent-configuration/007-the-foundation/README.md), [008](../../research/agent-configuration/008-behavioral-conformance/README.md), [009](../../research/agent-configuration/009-configuration-equivalence/README.md), [010](../../research/agent-configuration/010-configuration-effectiveness/README.md), [011](../../research/agent-configuration/011-configuration-evolution/README.md) and [012](../../research/agent-configuration/012-minimal-configuration/README.md) changed in the product. Question 001 proposes the name *agent configuration* and splits it into **guidance**, which the model reads and can ignore, and **controls**, which the harness enforces. Question 002 proposes that every part has an **effect** and a **trigger**. Question 003 asks what happens when several apply at once, and when a control still **holds** after someone else adds a rule. Here are those results as working code:

| Part | What it does |
|---|---|
| [`cli/`](cli/) (Rust) | `gal scan` finds the agent configuration files in a folder and says how many are guidance and how many are controls, then what each file does and when it reaches the agent, whether a deny holds when someone else adds a rule, what other agents do with the same files, which instruction files reach six clients, whether a rule about a file also holds in the shell, and which standard defines each kind. It prints a short report; `--all` prints everything |
| [`services/registry/`](services/registry/) (Go) | serves question 001's registry of 27 agents, question 002's table of parts, question 003's table of how they combine, question 004's table of what each agent takes from another, question 005's of the standards, question 006's of how far a rule reaches, question 008's of which files reach a client and question 010's of which one it follows, and groups a configuration into the two halves |
| [`web/`](web/) (Next.js) | the dashboard's Configurations and Agents screens, reading from the service |

## Run it

With Rust 1.80, Go 1.26 and Node 24 installed:

```
make run                                    # then open http://127.0.0.1:3000
cli/target/release/gal scan path/to/project
make test
```

## What it is not

It holds only what questions 001 to 012 need. There are no accounts and no database, the configuration on screen is sample data, and it is not deployed anywhere. *Agent configuration* is still a proposal, and so is the command's name. Tested on Linux x86_64 only.

What changed in each version: [`CHANGELOG.md`](CHANGELOG.md).

Code: Apache-2.0 ([`LICENSE`](../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../LICENSE-TEXT)).
