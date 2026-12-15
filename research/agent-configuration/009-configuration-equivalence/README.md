# 009. Can two clients see the same repository?

At `src/sample`, put `CLAUDE.md` in the project root and `AGENTS.override.md` in the
current directory. Write a distinct, harmless instruction in each. The six primary
profiles from [008](../008-behavioral-conformance/) give four answers.

| Profile | Root instruction | Local instruction | Ordered markers |
|---|:---:|:---:|:---:|
| Codex | No | Yes | 5 |
| Pi | Yes | Yes | 25 |
| Kimi, Vibe and configured Gemini | No | No | Empty |
| OpenHands | Yes | No | 2 |

This is layout 36 in the [protocol](../008-behavioral-conformance/PROTOCOL.md).
There are 16 single-directory probes that separate the four classes and 16 optimal
whole-layout probes. No smaller suite can distinguish anything. The three clients in
the third row agree on every one of the 512 primary observations. Their agreement
ends when the fixture changes.

## M42. Equivalence depends on the domain

Two profiles agree on a layout if and only if all four ordered marker sequences agree.
Each cell below counts matching layouts out of 128. The number in parentheses counts
jointly empty agreements. K, V and G stand for Kimi, Vibe and configured Gemini.
The diagonal has no comparisons. Exact order matters. Ignoring order adds only two
agreements, both for Pi and OpenHands.

| Profile | Pi | K | V | OpenHands | G |
|---|---:|---:|---:|---:|---:|
| Codex | 98 (1) | 32 (4) | 32 (4) | 3 (1) | 32 (4) |
| Pi | | 18 (1) | 18 (1) | 5 (1) | 18 (1) |
| K | | | 128 (16) | 12 (4) | 128 (16) |
| V | | | | 12 (4) | 128 (16) |
| OpenHands | | | | | 12 (4) |

With only the three ordinary `AGENTS.md` sites, the five profiles other than OpenHands
agree on all eight layouts. Each agrees with OpenHands on three. Layout 8 explains
one failure. A lone `src/AGENTS.md` is visible in `src` for all six, but at `src/sample`
only five still return it. With one middle name and no cross-directory moves, a translator
cannot make the sixth profile express this pattern.

### Additional probe selection

We included the five nonprimary controls in a separate, exploratory analysis. Three
queries now distinguish all six profiles. For example, read from `0src` in the lexical
fixture, then from the root with the long root file and again with only the root override.
There are 13,312 minimum sets of three individual queries, and 660 minimum sets of three
whole layouts. Those units are different. Requiring disagreements on two different
queries for every pair raises the minimum to six queries. Requiring three raises it to
nine. For whole layouts the third requirement is impossible since Kimi and Vibe differ
only on the two long-file layouts. This is a distance between recorded outputs.
It does not estimate the probability of a client error.

## M43. Transfer is directional

Every source layout is evaluated against each of five different destinations. Copy keeps
all names and locations. Rename permits an injective reassignment within each directory.
Omit also permits an original file to disappear. In all three cases one resulting tree
must preserve the identities and order of the source markers at all four directories.
No duplication, combining, moving across directories or rewriting text is allowed.

| Evaluation set | N | Copy | Rename, keep all | Rename or omit |
|---|---:|---:|---:|---:|
| All source layouts and directions | 3,840 | 1,352 | 2,413 | 2,847 |
| At least one original profile sees text | 3,684 | 1,196 | 2,257 | 2,691 |
| Source sees text | 3,555 | 1,196 | 2,221 | 2,562 |

Of 3,840 cases, 156 were empty on both sides. Another 434 can match only by discarding
at least one file. The remaining 993 cannot be made to match even with omissions. For
example, all 128 Pi layouts can be transferred to Codex while retaining all files. In
the other direction this holds for 98. A root `CLAUDE.md` alone is invisible in the
source Codex trace. Pi can see every possible solitary name in that directory. Deleting
the file would recreate the observed silence, at the cost of its future availability.

### Certificates and independent checks

[translations](data/translations-20261215.jsonl) stores one record per direction and
layout. A seven-character plan gives the source marker installed at each destination
site. A dash means no file. JSON null means no plan satisfies that condition. For layout
36 from Pi to Codex, `2---5--` puts the two source clauses into ordinary files and
preserves the ordered observations.

The main solver matches the observations under admissible relabelings. A second
implementation enumerates 133,128 candidate trees across receiving profiles and
checks feasibility, every selected plan, minimum retained size and full retention.
Every distinct nonidentity rename used by the selected plans was then materialized.
The 867 destination trees produced 3,468 readings with no mismatches. Identity plans
use the original 008 measurements. Another clean package installation reproduced the
renamed-tree observations. The infeasibility argument assumes that relabeling a marker
does not affect file selection. The physical checks cover selected witnesses only.

The unit is a layout and a direction. These are exhaustive finite counts with reused
observations. This is neither a repository prevalence estimate nor evidence that a
model interprets similar prose the same way. In particular, discarding a dormant rule
can matter after a later deletion. See [012](../012-minimal-configuration/).

## Replay

From this directory run `bash check.sh` with Python 3.12. It reads the ordered 008
observations, [summary](data/summary-20261215.json), [sensitivity results](data/sensitivity-20261215.json)
and [renamed observations](data/materialized-20261215.jsonl). The independent solver and
tests run without network access. Use the [008 instructions](../008-behavioral-conformance/)
for an optional isolated replay of the actual clients and packages.
