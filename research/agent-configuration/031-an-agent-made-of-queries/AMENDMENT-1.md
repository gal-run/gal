# Amendment 1: the question itself

*24 December 2026. Written after two trial runs with three functions and six questions that only said "Say ok.", and before any run that counts.*

## What we had seen

- With three functions, way A broke 0 of 60 rules and read 189,954 tokens. The way that we had called Q broke 0 of 60 and read 452,978. So our Q was worse. E3 looks doubtful already.
- A question in Claude Code has 17,416 tokens before it holds anything of the project. With our own words and three tools it has 2,303, with one tool 1,212, with none 641. Claude Code offers both as settings (`--system-prompt`, `--tools`).

Our Q began every piece of work with the maker's whole text and all its tools. That contradicts the third consequence in the protocol, by which a question needs what its step needs. It was a mistake in how we built Q, and we would have made the same change after any result.

## What changes

Q now has a short text and the tools Read, Write and Edit. To see where a difference comes from, there is one more way, **S**, and the old Q keeps its place as **BC**.

| Way | Rules | Context | Words and tools |
|---|---|---|---|
| **A** | in `CLAUDE.md` | one session | as shipped |
| **A+** | in `CLAUDE.md`, and a check before finishing | one session | as shipped |
| **B** | in `rules.gal` | one session | as shipped |
| **C** | in `CLAUDE.md` | new for each function | as shipped |
| **BC** | in `rules.gal` | new for each function | as shipped |
| **S** | in `CLAUDE.md` | one session | short |
| **Q** | in `rules.gal` | new for each function | short |

The expectations E1 to E8 stay as they were written, and are judged as they were written. The trial runs don't count.

## A limit that stays

In A, A+, B, C and BC the agent can run its code with `node`. In S and Q it can't. If that makes the work worse, E8 shows it.
