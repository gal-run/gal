# 019. What is possible at all?

*Registered 23 December 2026, before the proofs were written. The founder asked for it: the best outcomes that we can imagine should be part of the research, "to determine the absolute physics
behavior possible within this domain and solve it in the most elegant way".*

## The question

An ideal configuration: you say once what you want, every agent gets it, you can see that it did, you know whether it helped, and you can take it back. Which parts of that are possible,
under which condition exactly, and what is the least that a tool must keep to make them true?

| | Property | In words |
|---|---|---|
| P1 | Certainty | I know what an agent received |
| P2 | One source | I write once, and each agent gets what it should |
| P3 | Freedom | I can move to another agent and lose nothing |
| P4 | Undo | I can go back |
| P5 | Proof | I know whether a change helped |
| P6 | Less | I can leave out what isn't needed |

## The method

Each property becomes a statement about functions: a project is a state, an agent is a function from states to what it receives. For each one we prove, in Lean without placeholders or added
axioms, a condition that is both necessary and sufficient. Then we compare the condition with what the earlier studies measured.

## What I expect

One statement covers all six: something can be recovered exactly when what was kept still tells the cases apart. That statement is elementary and old. New would be only that these six
questions are cases of it, and what follows for a tool.

- P1, P4: possible for every agent, if the agent itself says what it received, and if the old state is kept. Impossible from the files alone.
- P2: possible unless two agents read the same place and should get different things.
- P3: depends on the agent one moves to. No tool can repair it.
- P5: never certain from a limited number of tasks, only more or less likely.
- P6: only relative to the changes that one is prepared for.
- The least a tool must keep: what was meant, what arrived, and what was there before. Without any one of the three, one property becomes impossible.

## What would show that I'm wrong

A property that needs a different kind of argument. A condition that isn't both necessary and sufficient. A fourth thing that a tool must keep, or one of the three that it can do without.

## What this can't show

That a model does what it received, or that a control holds. Those are other subjects. A model of a project is simpler than a project: time, cost and people are left out.
