# Formal scope

Run Python 3 and Lean 4.36.0 with the latter on PATH.

    python3 -IB check.py

The four files use Lean's standard library. The checker records dependencies of 21 declarations and
requires 15 local mutations to fail. Proofs apply to mathematical decision functions.
The programs, measurement framework, registry, host adapters and completeness of an input graph remain outside
the trusted proof boundary. The earlier Mathlib developments in E002 through E006 are separate.

- Observation.lean characterizes partial observation and forced releases.
- Selection.lean treats uncertain interpretation and advisory refusal.
- Placement.lean proves exact placement, tests split information, and lifts the result to delivered traces.
- Dynamic.lean proves necessity and sufficiency of coverage for arbitrary outcome vectors. It gives the
  least supplement to a selected set and the exact implication needed when outcomes are correlated. It also
  states the obstruction from incompatible readings and the additional implication required for utility.

Validity of every delivered state leaves termination open. Two executions with equal observed decisions
may still deliver different states if the observed object and the recipient's object are not bound together.
