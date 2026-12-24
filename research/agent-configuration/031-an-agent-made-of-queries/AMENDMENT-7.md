# Amendment 7: a shorter record, after the first pair

*24 December 2026. Written after the first pair of amendment 6 and before the second.*

The first pair, one session of 40 requests each way:

| | P, Raptor as it is | R, one question for each step |
|---|---:|---:|
| Requests done right | 40 of 40 | 40 of 40 |
| Read | 8,546,744 | 2,161,941 |
| Of it, not from the cache | 108,984 | 379,157 |
| Questions | 181 | 200 |
| Cost | 100% | 97% |
| First ten requests, read | 1,024,372 | 399,473 |
| Last ten requests, read | 3,248,711 | 656,800 |

E28 fails: 4.0 times, not 5. E29 and E30 hold, E30 by only 3%. E31 fails: the last ten read 64% more than the first ten.

**A fault of ours in this run.** While it was going on, we changed the program that it ran, during request 36 of R. The first 35 requests are the first version alone: P read 6,793,214 and R 1,840,072, which is 3.7 times, for 99% of the cost. From now on each run has its own copy.

**What we saw.** A token from the cache costs far less than a new one, so what counts for the price is how much of a question is new. In 11 of 35 requests about 3,000 tokens became new again, because one old request in the middle of the record had been shortened. And the record kept every action of every old request.

**What we changed.** Old requests are shortened ten at a time. Of a request before the last one, only the files that it changed are named, and the answer is cut at 120 letters. The whole past is still in the file.

Worked out from the recorded session, without a model, this gives 30% fewer tokens in the part that grows.

| | Expectation for each of the next two pairs | It fails if |
|---|---|---|
| E32 | P reads more than 4.5 times as much as R | less |
| E33 | R does as many of the 40 as P, less two at most | fewer |
| E34 | R costs at least a tenth less than P | more than that |
| E35 | in R, the last ten requests read less than half more than the first ten | otherwise |

Pair 1 stays in the report. The limit of one dollar stays.
