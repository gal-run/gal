# How many refusals suffice?

[Retries.lean](Retries.lean) isolates one assumption of [E004](../../E004-which-rules-by-which-mechanism/formal/).
A gate judges a fixed snapshot correctly on every attempt. The host can still override its answer.
We count consecutive attempts with no intervening action. A host with limit *n* releases on the *n*th refusal.
Here `none` represents a disabled cap, including a setting whose external spelling is zero.
`some 0` would mean an immediate override.

- `finite_fails` gives a witness for every finite limit, a failing snapshot with enough preceding refusals.
- `sound_iff_no_override` characterizes soundness for this host model over all attempt counts.
- `early_agreement` explains why a short test can miss the difference. Below the limit both hosts agree on every input.

This is a local decision model. It assumes that arbitrarily many retries are possible, that state is stable and that
the host implements this particular override. A host that halts without releasing at its limit is outside the model.
M16 tests a real host for a finite horizon. It cannot prove the absence of an override at a higher count.

With Lean on PATH and the dependencies of [E002](../../E002-what-is-an-enforcement/formal/) available, run
`lake build && python3 -I check.py` here. The checker reports axioms and requires Lean to reject each mutation at
the named theorem.
