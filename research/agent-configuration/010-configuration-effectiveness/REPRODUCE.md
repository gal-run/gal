# Reproducing 010

There are three levels of reproduction. The first checks reported measurements offline.
The second downloads upstream data and runs original and reference tests. The third needs
private replies or a separately authorized new experiment. The first two never request any
inference. Start in this directory in a clean checkout. Keep private work outside it.

## 1. Offline evidence

Use Python 3.12 with assertions enabled. Keep 008, E008 and H002 at the same revision.
The historical code supplies the test grammar, the client command and the public issue frame.

```sh
bash check.sh
```

* [design.py](study/design.py) generates the allocation, assignment, prompts and layouts.
  [The manifest](data/manifest-20261215.json) fixes the issue order, target key, display order,
  condition order, test selection digest, prompt digest and file and flag digests.
* [receipts.py](study/receipts.py) checks the issue and treatment bindings, candidate
  identifiers, case outcomes, timestamps, usage, qualification and repeated executions.
  The inputs are [calibration](data/calibration-20261215.jsonl), [runtime](data/runtime-20261215.json),
  [request probes](data/visibility-20261215.jsonl) and the two trial files
  [A](data/issues-a-20261215.jsonl) and [B](data/issues-b-20261215.jsonl). The split at index
  412 is for file size. It is unrelated to issue or treatment assignment.
* [stopping.py](study/stopping.py) checks the [stop record](data/stop-20261215.json)
  and the commitment to all 754 completed responses. The observed records are the exact
  schedule prefix, including nine arms from the last observed issue. One position has two
  attempts without a completed response. Another 69 positions were never attempted.
* [bounds.py](study/bounds.py) computes [marginal bounds](data/bounds-20261215.json)
  on the planned frame. It holds all observed scores fixed and varies missing scores
  independently, including the one partially observed issue. A separate exact enumeration
  of possible sums checks both endpoints under both weighting rules.
* [receiver.py](study/receiver.py) tabulates a [post hoc arithmetic decomposition](data/receiver-20261215.json)
  by target position, verifying both sides of the identity for all 16 possible paired states.
  Each record retains the left and right arms in the order named by its key.
* [analyze.py](study/analyze.py) produces the [report](data/summary-20261215.json).
  [recount.py](study/recount.py) reads the compact rows without importing the original
  analysis. It reconstructs the three endpoints and paired comparisons, including project
  weights, project exclusions and the exact bootstrap by convolution. [test_effects.py](study/test_effects.py)
  checks malformed envelopes, deliberately changed evidence and small known distributions.
* [robustness.py](study/robustness.py) computes the [post hoc sensitivity tables](data/robustness-20261215.json)
  by base-test status, number of exposed modules, target key, its display position and
  relative arm order. Each split recovers the primary margins. These splits were specified
  after inspecting the base-error counts and partial measurements.
* [transitions.py](study/transitions.py) tabulates joint [key and test transitions](data/transitions-20261215.json)
  in each comparison, checks all margins and counts gains and losses among matching
  normalized proposals. This descriptive decomposition was added during collection
  after examining a partial series.
* [reconstructed.py](study/reconstructed.py) checks [a third execution](data/reconstructed-20261215.jsonl)
  on separately reconstructed project sources and dependencies. It compares the actual outcome
  vectors, bindings, states and exit codes, omitting only wall time. The original qualified
  execution defines the primary outcomes even if a replay differs.

A row's `convention` may be null. A syntactically valid envelope may contain a rejected or
empty edit. `candidate.binding` commits to the normalized proposal. `response_digest` commits
to the returned string. The test vector starts with the specified number of feature cases,
followed by the stable regression cases. A valid test admission requires every element to be
`passed` and a matching complete execution. The manifest records only digests of actual task
prompts and test selections. Regenerate them in step 2. Digest equality checks integrity. The provider
did not sign these rows. Public receipts alone cannot verify what bytes a private
reply contained or execute an undisclosed proposal.

## 2. Rebuild tasks and controls

Use a disposable Linux x86-64 host with Python 3.12 at `/usr/bin/python3`, uv, Git, Bubblewrap
at `/usr/bin/bwrap` and unprivileged namespaces. Reserve room for downloaded wheels, archives,
an isolated Python 3.10.22 installation and selected source trees. Use a new empty directory.
The download step needs network access. The test process runs inside the isolated runner.
Review the [inherited runner](../H002-learning-to-revise/study/runner.py) and
[selection procedure](../H002-learning-to-revise/PROTOCOL.md) before executing third-party code.

```sh
bash public-rerun.sh --run-upstream "$WORK"
```

The script fetches the pinned public dataset, checks each source archive, regenerates every
scheduled task and compares the manifest before scoring. It installs the 87 distributions
from the hashed [lock](../H002-learning-to-revise/study/dependencies.txt). For each issue,
it runs the selected tests on the original and reference states, and compares both with
the published outcomes. `CONFIGURATION_WORKERS` sets concurrency. The default is four.
If interrupted after task reconstruction, resume the controls in the same directory using
the following commands. Set `RT` to the root of the downloaded CPython 3.10.22, containing
`bin/python3.10`. The evaluator skips existing issue records. Use a new directory for a
fully independent rerun.

```sh
python3 -IB study/evaluate.py controls "$WORK/cache" "$RT" "$WORK/unused" "$WORK/controls"
python3 -IB study/upstream.py check "$WORK/controls"
```

The [visibility probes](study/observe.py) use the loopback setup from [008](../008-behavioral-conformance/).
With the same verified lab, binary directory and a new output path, run the following
two commands. This is a synthetic check of what reaches a request. Its response is fixed.

```sh
python3 -IB study/observe.py "$LAB" "$BIN_01774" "$WORK/visibility.jsonl"
cmp "$WORK/visibility.jsonl" data/visibility-20261215.jsonl
```

## 3. Private replay or a new series

Only a holder of the original private replies can rerun the exact generated edits. From an
intact private trial directory, score the replies in forward and reverse within-issue order.
A different absolute directory for the second cache, rebuilt as in step 2, is required for
the additional cross-cache check. These commands do not send any requests.

```sh
python3 -IB study/evaluate.py first --recorded-prefix "$WORK/cache" "$RT" "$PRIVATE/trials" "$WORK/first"
python3 -IB study/evaluate.py second --recorded-prefix "$WORK/cache" "$RT" "$PRIVATE/trials" "$WORK/second"
python3 -IB study/evaluate.py second --recorded-prefix "$FRESH/cache" "$FRESH_RT" "$PRIVATE/trials" "$FRESH/third"
```

For provenance, the original packaging command was
`python3 -IB study/receipts.py PRIVATE QUALIFIED_CACHE PRELIMINARY_CACHE RT DESTINATION`.
The private root held `trials`, `controls`, `first` and `second`. It kept
`interruption-0754/continuation` for the recovery failure and `wrong-runtime` for
the preserved preliminary controls and overlapping checks. The script verifies layouts,
workspace files and normalized proposals against the raw receipts before emitting only
the permitted fields. The `--recorded-prefix` option is specific to this interrupted
series. Without it, the evaluator waits for a full issue. Packaging is specific to that history. A new study should qualify
its complete runtime before any proposal is scored. Do not create artificial preliminary
records. All dated measurement files are created exclusively and verified on replay.

A fresh generation series would require an approved subscription, the exact tested client
and an isolated research account. The [collector](study/subjects.py) requires its explicit
quota acknowledgement, an unused private directory and a fully reconstructed cache.
It runs sequentially with tools disabled and a separate disposable project per request.
The live request limit is 150 seconds. Stop on any quota, overage, isolation, transport
or timeout signal. Preserve interrupted records. Never reuse the historical series name
or mix a later reply with these results. A changing model service can produce different
answers under an identical requested name.

See the [analysis record](ANALYSIS.md) for the preliminary runtime discrepancy, paired
estimands and resampling weights. A public replay of a selected test suite is insufficient
to certify a general solution to the upstream issue.
