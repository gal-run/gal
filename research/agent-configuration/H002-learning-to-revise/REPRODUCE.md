# Reproducing H002

## Three levels of evidence

1. **Replay the analysis offline.** From this directory run `bash check.sh`. Use CPython 3.12
   and Lean 4.36.0 for Linux x86-64. The Python replay uses only the standard library. It imports
   the client configuration from the adjacent [M20 study](../E008-preserving-the-requested-change/study/measure.py).
   There is no inference or network call. Set `H002_WORKERS=2` to limit parallelism.
2. **Rebuild public inputs and execute the archived first proposals.** On a disposable Linux x86-64
   machine with unprivileged user namespaces enabled, install Python 3.12, Git, curl, uv and bubblewrap.
   Read the runner before executing. Run `bash public-rerun.sh --run-upstream /absolute/path/to/empty-directory`.
   This explicitly downloads public code, data and binary wheels, then runs maintainer tests and
   archived proposals. It never launches an agent client. Allow several gigabytes of temporary space.
3. **Repeat live measurements only as a new study.** New model calls need a suitable subscription,
   explicit execution authority and separately named outputs. Results may differ. The repository
   publishes outcome receipts, identifiers, hashes, timing and usage. It omits client session logs,
   source excerpts, answer text, upstream patches and generated code. A hash checks identity when bytes
   are available. It cannot reconstruct them or establish correctness by itself.

With `H002_WORKERS=4` the public script completed on a clean extraction at `ea57783`, using
an empty destination and a separate CPython installation directory. It recovered all 147
screening decisions, the 93 sets of grouped controls, the wider transfer checks and the 59
archived initial proposals. We observed 337 and 344 case outcomes on the two archived panels,
respectively, with no test-group differences. Runtime on the original host was 11 minutes
49 seconds. The working directory, including downloaded source and a separate interpreter,
occupied about 4.9 GiB after completion. Allow additional space for temporary files and
package caches. Other hardware, network speed and caches will affect the runtime.

The archived starts are the exception to the limitation on recovering proposals. The exact changes are public and
hash-pinned. The optional run reconstructs them independently from upstream files. It checks all
three primary groups on those edits against the recorded results. For live proposals the original
investigator retained the answers separately and reran the checks against reconstructed trees.
The offline replay checks the published equality commitments and any reported discrepancies. It
does not execute the omitted proposals. Compare the counts in `data/retest-20261214.json`.

## What runs where

The host reads a pinned Parquet file, creates source trees from GitHub commit archives and applies
maintainer test and reference diffs to separate layers. It parses a restricted representation of
agent edits and computes their hashes. It never evaluates the benchmark's shell field. The project
interpreter is CPython 3.10.22 with the wheel hashes in [dependencies.txt](study/dependencies.txt).
The recorded host used CPython 3.12.3, uv 0.13.13, DuckDB 2.0.1 and bubblewrap 0.9.0.

Each test group runs in a fresh network namespace with a read-only repository, a read-only candidate
overlay, an isolated Python interpreter and a private writable temporary directory. There is no
mounted home directory. Resource limits prevent process creation and bound CPU, address space and
file size. The host expects a complete receipt for the requested identifiers. The namespace is a
precaution for ordinary upstream and generated code. This runner is unsuitable for adversarial code.
The project under test and its result reporter share an interpreter, and the host kernel is shared.

The runtime uses the relevant snapshot's Django or pytest runner. A generated pytest version file
replaces missing distribution metadata. We enable pytest's own test fixtures for pytest projects.
For Django we return absent Git version metadata without launching a process. For Seaborn we
suppress a thread that only schedules a delayed font-cache warning while importing Matplotlib.
The [official evaluation](https://www.swebench.com/SWE-bench/guides/evaluation/) uses different
environments and a different protocol. These measurements have no leaderboard interpretation.

## Reconstructing the sequence

The [frame](data/frame-20261214.json) is the full calibration record. It includes every attempted
issue, reason codes, the source archive hash, reference revision, case indices, test group counts
and digests, and the source intervals. Calibration requires complete final groups separately on
base and reference. Preliminary pools sometimes contain unrelated failing tests. They are filtered
symmetrically on both controls. The reporting unit is an issue-specific test ID. A test that appears
in two snapshots contributes two observations. The supplementary audit freezes different test
functions in [a separate file](data/extended-controls-20261214.json).

The model collection entry point is `study/collect.py`. Each opt-in invocation takes a client, phase,
source of initial work, cache, Python root, private output root and an explicit `--live` flag.
Use `--one` to limit a process to one scheduled entry. Only run one collector per client. A marker is
written before each attempt. A rejected call or changed working tree stops the client. Any partial
entry requires inspection. A new trial must never replace the published evidence.

Each issue has one start and three review entries. `study/score.py` verifies the prompt, response
and schedule commitments and evaluates each distinct valid proposal. Identical proposed bytes
reuse a result within the issue. `study/table.py` validates all groups against the frame and extracts
a public table. Each table has a JSON metadata file and one JSONL row per issue. Times are seconds
for individual receipts and milliseconds in aggregate cost tables. Input tokens include cached input.
Reasoning output, when reported separately, is already part of the output count.

Fit and select on the live tables with `study/freeze.py`. The full trace retains training moves,
proposed and selected programs, scores and adoption decisions. `study/generations.py` reconstructs
all incumbent paths and common-start policies. Both locks precede the first transfer call. A rerun
of the analysis defaults to comparing with the existing files. For a fresh collection use the
initial layout in `study/render_locks.py --initial` immediately after creating the selected policies.
Then generate `path-lock` and run `study/render_locks.py --before-collection`. The renderer only
reflows the arrays for review. The path file commits to the final byte layout of the first file. Creation modes are for a fresh study
with fresh destinations.

The transfer tables have origin `live`, `s37` or `s4`. The latter two take archived proposals made
with different SWE-agent configurations. A private replay of the original agent trajectories is
unnecessary. The initial proposal validator interprets only ordinary, exact-context diffs and
requires byte-equivalent output in the permitted source ranges. It rejects the entire proposal on
any discrepancy. See [history.py](study/history.py) for the two immutable sources.

## Reading the outputs

- `study/report.py` computes all primary effects, coverage, calls, tokens, timing, alternative
  admission rules and sensitivity checks. Each archived cohort is separate. `overlap` reranks on
  their common task intersection with the live panel. The same tasks across panels are dependent.
- `study/generations.py score` distinguishes the retained path from the selected updater.
- `study/summary.py` regenerates the text of [the tables](RESULTS.md) and checks every byte.
  The published results contain no upstream source text or private client logs.
- `study/support.py` and `study/opportunity.py` compute the [exploratory identification diagnostics](LIMITS.md).
- `study/retest.py` compares normalized receipts, removing elapsed time only. `formal/check.py`
  checks the Lean statements and negative controls. Neither proves the Python implementation.
- An archive hash mismatch can reflect a change in archive encoding at the host. Investigate it
  before interpreting any rerun. The published hashes are never updated in place.

The offer-level calculation in `study/identity.py` enumerates the first eight successors of each
seed. The companion `formal/check_offered.py` checks the offer-specific criterion. A second
implementation in `study/recount.py` imports no other study module. It reconstructs observations
from receipts and checks all endpoint scores, selection decisions, primary and fresh-start effects
and retained trajectories. This is a second software calculation by the same researcher.

## Secondary checks

- [M35](EDIT-HISTORY.md) uses every attempted edit in two source histories, including rejected
  attempts. `study/memory.py plan` checks the pre-audit probability tables. Its `score` command
  weights the effects of all signed edits and magnitudes by their exact probabilities.
- [M36](REPEATED-RESPONSES.md) uses two additional draws of the entire live transfer cohort.
  The original commands for collection and scoring apply in two fresh directories. Each review
  must reference its own initial proposal. For each pass use `study/draws.py 2 table ROOT`
  or the corresponding command with 3 to validate and export the separate tables. After the
  broader audit use `study/draws.py 2 extended EXTRA` to export the additional receipts. The
  `repeat` and `compare` modes retest original answers on a clean installation. The default
  invocation replays all three panels and checks identical task order, initial prompts,
  collector, requested model, client version and policy lock.
- [M37](AUDIT-SENSITIVITY.md) uses `study/sensitivity.py` to compute the effect of changing
  an audit label across every occurrence of a delivered edit. `formal/check_labels.py`
  verifies the binary extrema and the sufficient conditions for the budget optimum.
  `either.path[b]` stores lower and upper numerators for up to `b` influential labels.
  Multiply by 100 and divide by `units` to convert to points. Beyond the last stored budget
  the range stays unchanged. A null minimum means the requested sign is unattainable.
- [M38](REPRESENTATION.md) starts with the first pass's 36 original Codex replies.
  `study/representation.py verify` checks the input commitments and trial order. With the
  original replies available, `study/representation.py plan CACHE PANEL` reconstructs each
  rendering, checks candidate byte equality and compares all prompt digests with the lock.
  The fresh study would use `one CACHE PANEL RENDER --live` once per review. This mode
  launches a real client. It checks the expected collector and version and stops on failure.
  For offline grading with private replies, use `study/format_score.py batch CACHE RUNTIME
  PANEL RENDER SCORES 0 36 WORKERS` once per installation, with separate score directories.
  The `export SCORES REPLICA RENDER` mode compares the two installations and emits the
  [issue records](data/presentation-20261214.jsonl). With no arguments, `study/format_score.py`
  verifies public commitments and recalculates paired effects from those records.
  A [separate implementation](study/check_presentation.py) reconstructs the choices and
  deliveries, compares the first pass with the new original-format review of the exact same
  prompt, and splits the newline comparison by which version was shown first. These last
  diagnostics are exploratory. All comparisons use one fresh session per response.
  The same program verifies the [balanced label count](PRESENTATION-CHECK.md) by convolution
  and by direct counting at the two extreme gaps. We added this calculation after inspecting
  the retention results.
- [M39](RECOMBINATION.md) uses `study/recombine.py` to calculate expected scores under
  three choices of response grouping. Each policy is evaluated on every whole-pass and
  repository assignment by direct sorting as a cross-check. `study/test_recombine.py` also
  compares the issue-level calculation with direct enumeration on small examples. For the
  exact stored fractions, divide `delta` or any entry in `totals` by `units` and multiply by
  100. Per-assignment extrema use `units` divided by the number of assignments.
  The [post hoc check](REDUCTION.md) uses `study/reduction.py` to rerank all 16 distinct
  inputs and compute the score distributions. It verifies every method total against the
  first calculation and tests the five affine identities at every input.

After inspecting the primary transfer outcome, we repeated three selected failure assertions
on the second installation. The [case records](data/cases-20261214.json) contain only the identifiers,
measurements, proposal binding and test-group commitment. The default `study/case_replay.py`
links them to the published failure positions. Verifying the observed values against the assertion
text requires replay with the private edits. These illustrations carry no extra statistical weight.

We also ran the wider checks on the second installation. Each `replica-*.json` records hashes
of the two sets of receipts, with only elapsed time omitted. `study/wider_retest.py` regenerates
the first hash and counts from the public records and checks the reported second hash. Recreating
the second execution requires the corresponding unpublished candidate source.

## Reconstructing route costs

`python3 -I -B study/verify_cost.py` uses the feature extraction and receipt interpretation
of the second implementation. It rebuilds the priority order, charges actual calls, checks
cached input as a component of total input, and charges tests only for the selected actions.
It computes the smallest realized review-token total and stops before a request would exceed
it. It checks both budget rules on all five transfer panels, including all seeds and the
fixed policies. The 2,880 route totals include repeated policies. They refer to alternative
ways of using the logged replies. They count no new model calls.

## Local chronology

The [chronology record](data/order-20261214.json) identifies 40 content hashes at 14 milestones.
The offline check compares them with the supplied files and checks the recorded ordering relative
to client request times. In an unshallowed checkout of the published history, running
`python3 -I -B study/order.py --git` also checks the historical blobs and ancestry. These local
timestamps cannot establish an independently witnessed time commitment or prove when a person
saw an outcome. The complete primary scoring table was exported only after collection.

The [later record](data/later-order-20261214.json) adds 21 content hashes at ten milestones.
Use `python3 -I -B study/sequence.py --git` to check these against Git history as well.
The offline check verifies their relation to the logged start times across the eight panels.
A timestamp of a call is its recorded start. It cannot establish when the call finished.
M38 was added later. Its [paired plan](REPRESENTATION.md) was committed at `270a652` and its
[108 input commitments](data/representation-lock-20261214.json) at `cc341bb`, before those reviews.
The table digests for the primary and repeat passes remain separate.
