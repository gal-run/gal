# GAL

What [question 001](../../research/agent-configuration/001-what-is-it-called/README.md) and [question 002](../../research/agent-configuration/002-what-are-the-parts/README.md) changed in the product. Question 001 proposes the name *agent configuration* and splits it into **guidance**, which the model reads and can ignore, and **controls**, which the harness enforces. Question 002 proposes that every part has an **effect** and a **trigger**. Here are those results as working code:

| Part | What it does |
|---|---|
| [`cli/`](cli/) (Rust) | `gal scan` finds the agent configuration files in a folder and says how many are guidance and how many are controls, then what each file does and when it reaches the agent |
| [`services/registry/`](services/registry/) (Go) | serves question 001's registry of 27 agents and question 002's table of parts, and groups a configuration into the two halves |
| [`web/`](web/) (Next.js) | the dashboard's Configurations and Agents screens, reading from the service |

## Run it

With Rust 1.80, Go 1.26 and Node 24 installed:

```
make run                                    # then open http://127.0.0.1:3000
cli/target/release/gal scan path/to/project
make test
```

## What it is not

It holds only what questions 001 and 002 need. There are no accounts and no database, the configuration on screen is sample data, and it is not deployed anywhere. *Agent configuration* is still a proposal, and so is the command's name. Tested on Linux x86_64 only.

What changed in each version: [`CHANGELOG.md`](CHANGELOG.md).

Code: Apache-2.0 ([`LICENSE`](../../LICENSE)). Text: CC BY 4.0 ([`LICENSE-TEXT`](../../LICENSE-TEXT)).
