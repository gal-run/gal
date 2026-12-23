# Amendment 1. A shorter way to write a pattern

*Written on 23 December 2026, after parts A to D and E2 were done, and before anything below was measured.*

E2 found that 23% of the characters in our file are content, more than in any other format that we compared and still less than a quarter. The structure of an item holds about 10 bits. Most of what is around the content are the patterns:

    on = { effect = "read", target = "secrets/*" }

A pattern can be one text instead, with the words in the order in which people say them:

    on = "read secrets/*"

- `WHO: DID WHERE -> RESULT`. Only *did* is needed. `*` stands for everything, so `on = "*"` is every action, and `on = "* secrets/*"` is everything there.
- *Did* is one word of small letters and hyphens. Anything else is refused, so that a lost space is seen.
- Nothing else changes. The long way stays possible, because both hold the same pattern.

**Measured** as in study 025: every slip in the eight configurations, and 24 requests to three models with the same tasks.

**The short way becomes the usual one** if all of this holds: no slip is *changed and looser*; the number of slips that loosen a rule at all, those inside a word included, doesn't rise; models write at least 95% of the items right; and the files are at least 10% shorter. Otherwise the long way stays the only one.
