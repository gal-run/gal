# Amendment 4: one long request, and the maker's guidance taken over

*24 December 2026. Written after the tests with 40 requests and before the first run of what it describes.*

## 1. What the 40 requests showed

With ten new functions in four variations, G read 487,844 tokens and A 3,608,503: 7.4 times less, and 10.6 times less in the last ten requests. The price was 0.74 of A's. Both did 40 of 40. A broke 4 rules of 800 and G none.

With requests that say "it", G read 6.7 times less at 0.75 of the price. It did 38 of 40, and A 40.

- **E9 fails.** We expected more than 10 times.
- **E11 fails.** We expected a third of the price. What is stored in the cache and what is written costs most, and G stores more.
- **E12 holds, and E13 holds.** What one request reads grew in A from 48,000 to 130,000 tokens. In G it stayed at 11,000.
- **E14 fails.** Two of G's 40 functions were wrong. Our sentence was not clear: for 60 minutes the test wanted "1 h 0 min", and G wrote "1 h". The rule was written before, so it counts.

The last one shows something that we hadn't seen. A decision that nobody wrote down is tossed again in every new question. A session remembers its first toss.

## 2. Real work looks different

We replayed 75 sessions of real work on our own computer, with 96,541 questions, and kept only counts (`study/replay.py`). A question held 302,803 tokens on average. For each token that was written, 271 were read. One request took 27 questions.

So the past requests are the smaller part. If only they become a record, a question gets 2 times smaller. The request that is going on grows too. If a question holds the last few steps and one line for each step before them, it gets 10 to 12.5 times smaller. This is arithmetic on real sizes. It doesn't say whether the work is as good.

## 3. What changes in G

1. **All guidance goes through GAL.** Claude Code's own instructions, `CLAUDE.md`, skills, tool servers and memory are switched off with the settings that it documents for this. G reads those files itself and puts them into the question: what is always in force, what belongs to the places that the request names, and one line for each skill.
2. **Every control stays on.** Permissions, hooks and the settings of an organization work as before. They cost no tokens. In a try in which we switched everything off, Claude Code read a file that the project's settings forbid.
3. **A long request is asked in stretches of eight steps.** The next stretch gets the request, one line for each step so far with what the model said, and what the last three steps gave.

The words of G now say that outputs are kept for a few steps only, and that the model should write down what it needs later.

## 4. The test

One request that takes many steps, in a project with 24 files of about 110 lines. Each file has one fault, and its test fails. The request is to repair all of them until every test passes, and then to write `REPORT.md` with one line for each file: what was wrong. The report needs what happened at the beginning.

Same model, tools, permissions and project in A and G. A is Claude Code as shipped. Three runs each with Haiku 5.5.

| | Expectation | It fails if |
|---|---|---|
| E16 | A reads more than 5 times as much as G | less |
| E17 | G repairs as many files as A, less one at most | fewer |
| E18 | G's report names the right fault in as many files as A's, less two at most | fewer |
| E19 | G costs less than half of A | more |
