# What counts as recursive harness improvement?

A harness is the program that runs a model, supplies its context and tools, interprets responses and
chooses what happens next. A configuration can name a requirement, a harness can decide how to help
meet it, and a repository receiver can decide whether a particular effect may occur. The three
roles may use the same sentence. They have different authority.

This study limits the mutable part of the harness to a table of feedback choices and a small set
of rules for revising that table. Neither the model's weights nor the binding tests are search variables.
This supports a precise, deliberately narrow claim about self-modification.

## Three distinct interventions

| Intervention | State that survives | Test of improvement |
|---|---|---|
| Repair a proposal | A revised candidate within the attempt | Did the revision solve this task? |
| Revise the policy | A changed rule for future failures | Does the policy work on new tasks? |
| Revise the updater | A change to how future policies are proposed | Does the new updater produce better successors from common starting conditions? |

A system can do the first indefinitely without doing the second. A growing score on a fixed training set
does not establish the third. The [literature map](data/reading-20261214.md) gives related uses of these terms.
We use “recursive” for a restricted feedback loop in which the incumbent state can alter how its successor
is generated. The collection, action alphabet, selection and acceptance code remain fixed. The method
cannot synthesize a new operator.

## State and transition

For each failed initial proposal, observe one of four task families and whether the total count of failed
local inputs exceeds two. This gives eight table entries. An entry selects the original proposal, a retry
with notice, a retry with one failed example per suite, or a retry with the full diagnostic. If the local
gate passes, do not retry. Reuse recorded responses only under the exact task and repetition that generated
them. The same response is shared between all policies choosing that action.

Each search state is a pair (table, operator). The training utility of a state depends on its table alone.
The operator chooses a cell uniformly, chooses among cells with the highest aggregate training shortfall
from perfect delivery, or chooses two distinct cells uniformly. Replace each chosen action with a uniformly
selected different action. In the recursive condition also draw a successor operator uniformly. If the
training score does not decrease, the new state determines the next proposal. A tied score can therefore
change the update procedure even when the measured reward does not change. Selection for the transfer
evaluation is over every visited candidate, including proposals that did not become the incumbent.
This makes the learned search trajectory and the selected output different objects.

All searches begin with the witness table and spend the same number of candidate evaluations.
Uniform random tables and local search with the one-cell operator supply controls.
The recursive proposal uses an independent stream for the successor operator so the first table edit
is paired with the fixed local search. Runs use recorded response tables. Equal slots do not imply
equal processor time, tokens or unique proposals.

## External criteria and transfer

For a fixed search state and a fixed task, the evaluator first applies the joint binding gate.
Utility is 100 points for an admitted audit pass, minus 100 for an admitted audit failure, zero
on refusal, and a deduction of five points for using a retry. Report the raw outcomes with this
illustrative score. A search cannot earn credit just by refusing everything.

For an update accepted whenever the training score is nondecreasing, nondecreasing transfer for
**every** possible proposal function is equivalent to preservation of the training order by the transfer
score. In particular a training tie must also be a transfer tie under this universal requirement.
The condition can fail even with two states. It is stronger than the condition needed for a particular
restricted set of moves. A bounded integer score also limits any uninterrupted sequence of strict
gains. Ties do not count as gains. These claims and an external gate invariant are checked in
[Improvement.lean](formal/Improvement.lean). The gate invariant assumes soundness. The theorem
cannot establish that a finite suite captures the desired behavior.

[M21](PROTOCOL.md) evaluates selected policies on different repositories.
[M22](IMPROVER.md) evaluates operators on the same starting policies by exact enumeration.
A favorable result on one comparison need not imply a favorable result on the other.
