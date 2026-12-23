# 019. What is possible at all?

One law decides which wishes about configuration can come true, for every agent, also for one that doesn't exist yet: something can be recovered exactly when what was kept still tells the cases
apart. A tool that keeps three things, what was meant, what arrived and what was there before, can answer all the questions that have an answer.

[Protocol](PROTOCOL.md) · [Proofs](formal/Possible.lean) · [Predictions](predictions.md) · `bash check.sh`

## The equation

    result = control c (model (received c) task)

A configuration `c` stands in it twice. **Inside**, it is what the agent receives and the model reads. **Outside**, it is what the harness allows, whatever the model wants. Four things follow,
each of them proved:

- What stands outside holds with every model, if everything that it lets through is good.
- What stands inside can't do that alone. If the outside lets one bad wish through, some model has it, whatever it was told.
- What isn't received can't matter inside. So the first question about a configuration is whether it arrives.
- If nothing that the outside lets through changes the configuration, it stays as it was written, after any number of tasks. If one change gets through, some model makes it.

That is why there are three subjects: whether it arrives (configurations), whether it holds (enforcement), and what the model does with it.

## Six wishes

| | Wish | Possible exactly when | What follows |
|---|---|---|---|
| P1 | To know what an agent received | agents that look the same to the check receive the same | Never from the files alone. Always with a receipt from the agent itself. |
| P2 | To write once for all agents | no two agents read the same place and should get different things | Always, when all should get the same |
| P3 | To move to another agent and lose nothing | the new agent can receive everything that the old one did | No tool can repair this. It can only say what is lost. |
| P4 | To go back | no two states become the same, or the old one is kept | Keep the old state. What the agent did meanwhile is another matter. |
| P5 | To know that a change helped | every task was tried | Never certain. One can only make it likely. |
| P6 | To leave out what isn't needed | no agent tells the difference, now or after a change that one is prepared for | Name the changes first |

P1, P2, P4 and P6 are cases of the one law. P3 is its mirror image: there the question is whether what is wanted can be produced, and not whether it can be recovered. P5 shows what remains
when one can't look at everything.

## The least that a tool must keep

What was meant, what arrived, and what was there before. With all three, these questions have an answer: did it arrive as meant, what do I send again, and what do I go back to? Without any one of
the three, there is a case in which one question has none. So complexity that remains in a tool beyond these three has to be justified by something else.

## What we measured, next to what is proved

| Proved | Measured |
|---|---|
| Files alone never tell | The same two files gave six agents four different readings ([008](../008-behavioral-conformance/)). Our reading of the documentation was wrong in 6 of 30 cases ([015](../015-how-should-a-person-meet-it/)). |
| A move can be impossible without loss | 993 of 3,840 moves between six agents had no solution among those that we allowed ([009](../009-configuration-equivalence/)) |
| Less is relative to what comes | 1,032 smallest sets of files failed after one deletion ([012](../012-minimal-configuration/)) |

## Against the protocol

- I expected one law for all six. It covers four. P3 needs its mirror image, and P5 an example of its own.
- The three things that a tool must keep are the three that I expected. "Least" holds for these three questions. Another question could need a fourth.
- The equation, the statements about time, and the [predictions](predictions.md) were added after the protocol was registered, when the founder asked whether configuration can be written as an equation,
  and for a theory that lasts.

## What this doesn't show

The law is elementary and old: a function factors through another exactly when the other tells its cases apart. New is only its use here. The equation says how the parts fit together. It doesn't say
what a model will do. The theorems hold for every agent because they assume so little. Cost, time and people aren't in them, and a real project is richer than a state. What can turn out wrong is in the
[predictions](predictions.md).
