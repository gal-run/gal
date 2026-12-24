# Amendment 5: when to ask anew, and a session like real work

*24 December 2026. Written after the long request of amendment 4 and before the first run of what it describes.*

## 1. The long request wasn't long

24 files to repair, three runs each way. Both ways repaired all of them in every run. The results are in `data/`.

- **E16 fails.** A didn't read 5 times as much as G. It read 1.2 times as much, because the model read all 24 files with one command and needed only 11 to 14 questions.
- **E17 holds.** All 24 files were repaired in all six runs.
- **E18 fails.** A's reports named the right fault in 24, 24 and 24 files, and G's in 23, 24 and 17. In the third run G asked anew before the report was written, and the agent hadn't said what it had found.
- **E19 fails.** G cost 1.5 times as much as A.

Both failures have one cause. G asked anew after eight steps, and what a new question holds has to be stored again. At list prices, storing costs 20 times as much as reading from the cache.

## 2. The rule for asking anew

Let a new question hold *c* tokens and the present one *s*. Going on costs (*s* − *c*) × 0.1 more with each step. Asking anew costs *c* × 2, once. Nobody knows how many steps are left. So G goes on until reading again has cost as much as a new question, and then asks anew. Whoever does this pays at most twice what they would pay if they knew the end. This is the old problem of renting or buying skis.

## 3. The test

A session of 40 requests in the project of amendment 4: 24 repairs and 16 new functions, mixed. Each needs a look at a file, a change and a run of its test. The order is fixed. The judge is a test for each request that the agent doesn't see for the new functions.

A is one session of Claude Code as shipped. G is `gal ask` for each request. Haiku 5.5.

| | Expectation | It fails if |
|---|---|---|
| E20 | A reads more than 10 times as much as G | less |
| E21 | G costs less than half of A | more |
| E22 | G does as many of the 40 as A, less one at most | fewer |
| E23 | the last ten requests in A read more than twice what the first ten read, and in G less than a quarter more | otherwise |

## 4. A consequence instead of a question

*Added while the first session ran, before its result was read for G.*

An agent needs a question only where the answer depends on something that nobody knew before. To run the test of a file after a change isn't such a place. It follows from the change. So there is a second pair, with the same program in both: AC gets it as a hook of Claude Code, and GC as one item in `.agents/rules.gal`:

```
[[guidance]]
just = { effect = "write", target = "*.js" }
say = { program = "check" }
```

| | Expectation | It fails if |
|---|---|---|
| E24 | GC needs at most three quarters of G's questions | more |
| E25 | A reads more than 15 times as much as GC | less |
| E26 | AC reads more than 10 times as much as GC | less |
| E27 | GC does as many of the 40 as A, less one at most | fewer |
