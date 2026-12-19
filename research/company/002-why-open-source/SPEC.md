# Contract: publishing without a second source (study 002)

This is the behaviour that [`formal/Publish.lean`](formal/Publish.lean) proves and
[`reference/publish.py`](reference/publish.py) implements. A publishing tool for GAL Runtime's repositories must
satisfy the same four clauses.

**State.** For each item, the list of trees where it is maintained: the closed tree, the public tree, or both.

1. **A move keeps one source.** Publishing an item by moving it leaves the public tree as its only maintained place.
   If every item had at most one place before, every item has at most one after.
2. **A copy makes two.** Publishing a closed-only item by copying it leaves it in both trees. A tool must not do this
   except for a stated, temporary reason, and must record the closed copy for retirement.
3. **Blocked items stay where they are.** An item with a secrecy reason ([study 001](../001-core-values/SPEC.md)) is
   not published; the procedure leaves the state unchanged for it and still keeps one source for everything else.
4. **The public history only grows.** Each publication appends to the public mirror's history and removes nothing.
   Withdrawal is not an operation, so the review happens before publication.
