# Sources and replication boundaries

## Predecessors

The [prior experiment](../E007-from-configuration-to-enforcement/) measured feedback and incoming
Git checks. It used a compatibility predicate that accepted a reversion. It supplies the Click
connectivity request and part of the expression interpreter. The [delivery foundation](../007-the-foundation/)
and [enforcement foundation](../E006-the-foundation/) set up the distinction between delivery of an
instruction and control of an effect.

- [Gloaguen et al.](https://arxiv.org/abs/2602.11988) study repository context. Here every condition
  receives the same sentence. The experiment cannot estimate the effect of adding the file itself.
- [Sharma](https://arxiv.org/abs/2603.00822) studies executable constraints derived from instructions.
  Here a trusted external party supplies a finite interpretation.
- [Self-Refine](https://arxiv.org/abs/2303.17651) revises outputs after feedback, and
  [Reflexion](https://arxiv.org/abs/2303.11366) carries feedback in memory. Our diagnostic is
  produced by a deterministic checker and each call is fresh.
- [Fan et al.](https://arxiv.org/abs/2609.20804) examine changes to coding agent harnesses.
  We hold the calling convention and proposed editing task constant.
- [SWE-bench](https://arxiv.org/abs/2310.06770) uses repository issues. The
  [source projections here](data/sites-20261214.md) are synthetic changes at real source sites.
  No issue resolution or package-level success follows from the M20 results.

The [resolution log](data/sources-checked-20261214.json) and [BibTeX](references.bib) were generated
with [source_check.py](../scripts/source_check.py) from [sources.txt](sources.txt). Source links refer
to the exact files used. Project snapshots and model authentication state are outside this repository.

## Collection

Python 3.12.3 and Git 2.43.0 on Linux. The successful pilot used Codex CLI 0.177.4 with
`gpt-6.3-astra` requested at medium effort. The comparison pilot used Claude Code 2.1.322 with
`claude-sonnet-5-5` requested. [Pilot fields](data/pilots-20261214.json) are a filtered observation
from a new run of the fixed [M17 Click prompt](../E007-from-configuration-to-enforcement/study/measure.py).
The comparison client emitted a quota rejection and recorded zero model tokens. Collection stopped for
that client. This says nothing about its task performance or the cause of the earlier M17 pilot error.
The benchmark includes no model-to-model estimate.

[measure.py](study/measure.py) records the requested model name and client version. It cannot certify
a server-side revision, hidden context, cache policy or weights. The same requested model can produce
different answers. Client wall time includes startup, network and generation. Git timings include the
local push command and any receiver process. These observations are not service-level guarantees.
The action comparisons reuse the same recorded replies. Summing usage across arms overcounts
the actual collection. A new live run uses subscription resources and cannot recreate exact samples.
All default checks run without a model.
