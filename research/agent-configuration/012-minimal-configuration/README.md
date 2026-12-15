# 012. When is a file safe to remove?

An invisible file can be the one a client needs tomorrow. At the root of a Codex project,
place one ordinary file and an override with a different marker. Removing the ordinary file
preserves every observation in [008](../008-behavioral-conformance/). Now delete the
override from both trees. The original tree displays the ordinary marker. The reduced tree
displays nothing.

[Protocol](PROTOCOL.md) · [Per-layout minima](data/minima-20261215.jsonl) ·
[Summary](data/summary-20261215.json) · [Lean proof](formal/Support.lean) ·
[Proof checks](data/proofs-20261215.txt)

## M48. Files needed after a change

A candidate is a subset of the original files in their original locations. A group of
profiles accepts it if, for each member, the original and reduced trees have identical
ordered marker sequences in each required working directory, both before and after
every permitted edit. The group members may disagree with one another.

We used all 128 small layouts and all 63 nonempty subsets of six profiles. For each
of the 8,064 resulting problems, we minimized file count under six requirements. Every
minimum was unique. Totals below count retained file occurrences across the 128
layouts, each containing between zero and seven files. There are 448 occurrences per
profile group. Columns for deletions include all smaller deletions. The last row sums
over groups and therefore counts many of the same observations repeatedly.

| Profiles | Available | Leaf only | Four directories | All additions | One deletion | Two deletions | All deletions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Codex | 448 | 256 | 256 | 256 | 320 | 320 | 320 |
| Pi | 448 | 288 | 288 | 288 | 416 | 448 | 448 |
| Kimi | 448 | 192 | 192 | 192 | 192 | 192 | 192 |
| Vibe | 448 | 192 | 192 | 192 | 192 | 192 | 192 |
| OpenHands | 448 | 192 | 320 | 320 | 320 | 320 | 320 |
| Configured Gemini | 448 | 192 | 192 | 192 | 192 | 192 | 192 |
| All six together | 448 | 424 | 448 | 448 | 448 | 448 | 448 |
| All 63 groups | 28,224 | 21,616 | 22,656 | 22,656 | 23,872 | 24,384 | 24,384 |

The current four-directory minimum failed after some single deletion in 1,032 problems.
An additional 308 first failed after two deletions. No further problems failed after
larger deletions. All 1,340 failures have concrete witnesses. Identical additions at
previously empty sites caused no failure on this domain.

A two-deletion example uses Pi and Kimi and all three root names. The ordinary file and
the override suffice today and survive any one deletion. Removing both exposes the
original `CLAUDE.md` to Pi. A candidate that omitted it cannot reproduce this reading.

## M49. Moving between directories

Of 8,064 leaf minima, 992 lost an observation elsewhere. OpenHands alone accounts for
92 of its 128 layouts. With a lone `src/AGENTS.md`, the measured project-skills
interface gives an empty leaf view and a nonempty view from `src`. Even all six profiles
together lost information in 24 layouts when the minimum was selected at the leaf alone.

## Why the minimum is unique here

Suppose an observer has two properties.

1. Every visible marker belongs to a file that is present.
2. If a smaller tree retains all markers visible in the larger one, the entire ordered
   observation stays the same.

Take the union of visible original identities over every required edit and query. Exclude
any identity supplied afresh by the edit itself. A solution must keep every member of
that union, since an omitted original could not be seen when needed. Conversely, after
any allowed edit, keeping the union retains every visible identity in the edited original.
Property 2 gives equality, including order. Thus the union is the unique least solution.

For the addition result assume in addition that a visible file remains visible when
other files are removed while that file is kept. Any previously present file visible
after adding sites must then have been visible before the additions. Every added site
is supplied symmetrically. Property 2 again gives equality. A selector that only shows
two files when both exist violates this extra condition. A hidden switch that suppresses
a different file can violate property 2. The tests exercise both counterexamples.

The proof covers conditional statements about observers and about information preserved
by an encoding. A common decoder cannot recover two different observations from the
same representation. If one target slot must recover the original identity, two distinct
required identities cannot share that slot. This does not rule out richer encodings.
Lean checks seven results without axiom dependencies. Nine mutations of the statements
or their hypotheses invalidate the supplied proofs. Mutation failure tests those proofs,
without claiming that the changed statements all have counterexamples.

## Reproduce or inspect a failure

Run `bash check.sh` with Python 3.12 and Lean 4.36.0 for Linux x86-64. No Mathlib
packages are required. To run only the finite computations, use `bash check.sh --finite`.
The first solver tries every retained subset under the relevant edits. The second
partitions candidates by their entire observation histories and compares those classes
with the visible-identity criterion. It checks 26,244 nested layout pairs across the
four-directory and leaf views, and all 48,384 minimum certificates. A separate traversal
finds the shortest deletion failure for every problem.

```sh
python3 -IB study/counterexamples.py 1 3
python3 -IB study/counterexamples.py 6 7
python3 -IB study/counterexamples.py 16 8
```

The first argument is the group mask. Bits in ascending order denote Codex, Pi, Kimi,
Vibe, OpenHands and configured Gemini. The second mask selects the seven sites in
[008](../008-behavioral-conformance/PROTOCOL.md). A null witness indicates no failure
of that type. In a deletion witness, `before` and `after` compare the original and
reduced observations after the same edit.

These are file-count minima under fixed identities, profiles, directories and contents.
They do not minimize tokens, prove that prose is equivalent, predict task success or
authorize deletion from any real project. The design uses the discovery observations
already seen in 008. The independent computations check deductions from those tables.
They do not certify future versions or an unmeasured loader.
