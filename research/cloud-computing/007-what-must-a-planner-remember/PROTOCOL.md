# What must a planner remember?

Cloud Computing study 007 · 1 January 2027 · Design before measurement

An exact finite search can run out of space on a collection of independent requests. Study 005 proved that equal resource totals admit the same extensions. Can different totals also be treated as the same? Test whether an upper bound on the demand of the remaining requests is sufficient. The question concerns the state of a calculation. All real charges stay with their owners.

## Rules fixed before the observations

Start with study 005's nonnegative integer costs, one option or omission per request, fixed complete menus and one residual budget per physical constraint. The objective is the number selected. Keep the order and software limits fixed. At each boundary, for each resource, add the largest cost that each remaining request could contribute on that resource. Cap each residual at the resulting sum for the purpose of comparison only. Retain a largest count per key and the full original witness. Compare with keeping every total. Never merge results from different states.

Require an independent Lean specification of when a suffix fits, a proof that this comparison preserves all allowed suffixes and the best count, and an overflow-safe form of the bound. Deliberately reduce the bound too far in an isolated copy and require a wrong answer detected by the reference. Reject the change on any mismatch, increase in layer width or extra candidate extensions on the complete small grid, or loss of a previously exact result in the checks. Count only extension attempts and distinct retained keys for this comparison. They exclude skip transitions, computing bounds, hashing and witness recovery.

## Finite checks

Enumerate all ordered triples of menus from this list on two hosts and a shared service. A triple is the cost in that order. Omitting the request always remains possible.

1. No eligible option.
2. (1,0,0).
3. (0,1,1).
4. (1,0,1) or (0,1,1).
5. (2,0,0) or (0,2,0).
6. (0,0,1).

Vary each available amount independently from zero through three. Compare both methods with direct enumeration in Lean. Verify original debits for every reported witness. Publish all small cases with their input identities, answers, peak widths and candidate counts.

## Scale and failure controls

At the existing 16,384-key and 250,000-extension limits compare the following deliberately constructed inputs. There is one known state. Names sort in the order given.

- Twenty sites with one place each. Two requests pinned to each site, adjacent in order. Every request also consumes a common unit. Vary the shared budget over 0, 1, 10, 19, 20 and 40. Repeat with one request for each site followed by the second round in site order. The maximum is the smaller of 20 and the common budget.
- One hundred requests each choosing either of two sites with 100 places apiece. Fifteen requests costing distinct powers of two from 1 to 16,384 on a single resource with budget 32,767. The existing tests expect the old method to stop on these two inputs. The correct answers by construction are 100 and 15.
- Keep genuine refusals. For width, follow the fifteen powers by a sixteenth request costing 32,767. For work, use 128 requests each with sixteen unit alternatives, cycling among four sites with 32 places each. Inspect which limit actually stops each search and preserve separate checks for both limits. A fixed count established before a later limit must still be withheld.

An improvement must recover at least one stopped adjacent case without crossing either limit. A stopped calculation has no answer. Do not remove difficult orders from the report. A correct calculation may still be slow or memory intensive. Make no claim about a cloud deadline.

## Transfer

Write up the result before changing the Go project. In a disconnected copy check the actual previous and revised binaries. Repeat the original 1,134 cases, the new finite grid, larger cases, refusal tests, witness checks, concurrent tests, mutation controls and a repeatable build. Compare cost separately on the four existing Go benchmarks in five groups of five calls on the same machine. Report any slowdown. Review existing implementations and the release path before any adoption. No authorized production data enter this study.
