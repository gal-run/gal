# Contract: the open/secret line (study 001)

This is the behaviour that [`formal/Line.lean`](formal/Line.lean) proves and [`reference/line.py`](reference/line.py)
implements. Any other implementation of the line, such as a publishing check, must satisfy the same six clauses.

**Input.** One item, described by seven booleans and nothing else: `published`, `credential`, `personal`, `customer`,
`attack`, `third_party`, `designated`. `personal` means personal or health data its subject has not chosen to publish.
`designated` means the item has a complete entry on the trade-secret register (owner, reason, review date, need-to-know).

**Output.** `open`, or `secret` with exactly one reason: `credential`, `personal`, `customer`, `attack`, `third_party`
or `trade_secret`.

1. **Total and deterministic.** Every item gets exactly one verdict, and equal inputs get equal verdicts.
2. **No other input.** The verdict depends on nothing but the seven booleans: no date, product, price, vendor, law or
   headcount.
3. **Justified.** A `secret` verdict names a reason whose property is true for the item.
4. **Open by default.** An unpublished item with no reason is `open`. An item is `open` exactly when it is published or
   has no reason.
5. **Designation required.** `secret: trade_secret` only for a designated item.
6. **Publication is final.** A published item is `open`, whatever its other properties.

When several reasons hold, the reported one is the first in the order credential, personal, customer, attack,
third_party, trade_secret. The order changes which reason is reported, never whether the item is open.

**Out of scope.** When an item is published. A release plan may set a date; it does not change the verdict.
