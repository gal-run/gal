# GAL, in public

Everything [GAL](https://gal.run) does in the open lives in this one repository: research, the data and code behind it,
and the specifications and code that grow out of it. One repository, the same way GAL works internally: one tree, one
history, every project a folder.

## Projects

| Folder | What it is | Status |
|---|---|---|
| [`research/agent-configuration/`](research/agent-configuration/) | What agent configuration is, what to call it, how it composes, and whether the whole stack needs a standard | question 001 answered |

## Conventions

- Every project folder has a README that says what it is, how to reproduce it, and how to cite it.
- Research cites every source it uses, with BibTeX under the keys used in the text, and keeps its raw data and the code
  that produced it next to the text.
- This repository's own GitHub settings are code, in [`infra/terraform/`](infra/terraform/).
- Questions and corrections are welcome as issues or discussions.

## Licence

Each project folder states its own licence. [`research/agent-configuration/`](research/agent-configuration/): text and
data under [CC BY 4.0](research/agent-configuration/LICENSE-TEXT), code under [Apache-2.0](research/agent-configuration/LICENSE).
