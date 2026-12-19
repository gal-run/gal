# Contract: the trade-secret register (study 003)

This is the behaviour that [`formal/Secret.lean`](formal/Secret.lean) proves and
[`reference/register.py`](reference/register.py) implements. GAL Runtime's register and its batch review must
satisfy the same five clauses. This is a design contract, not legal advice.

**Register entry.** `item`, `owner`, `reason`, `review_by` (a date for the next review), `need_to_know` (who must read
it). An entry with any field empty designates nothing.

1. **Named, not assumed.** Nothing is treated as a trade secret without a complete entry.
2. **Three conditions.** An item is a trade secret only while it is not generally known, has value because it is
   secret, and every reader is on its need-to-know list.
3. **Need to know.** Granting a reader keeps the measures if and only if that reader is on the list. Adding someone
   who is not on the list breaks them, so the list changes first.
4. **The batch review.** Each reviewed batch keeps an item with a complete, unreleased entry closed, and publishes
   any other item it touched that has no other reason to stay closed ([study 001](../001-core-values/SPEC.md)).
5. **Publication is final.** Publishing makes the item generally known; no later step (granting, releasing,
   designating) makes it secret again.
