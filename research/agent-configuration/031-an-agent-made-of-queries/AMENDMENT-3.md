# Amendment 3: what the first runs taught us about our own program

*24 December 2026. Written after part 1 had run once with Haiku 5.5, and parts 2 and 3 with ten functions. Before the runs with 40 requests.*

Work with ten functions is where we build. Work with 40 is the test, and nothing of it has been run.

## 1. A refusal has to say that the rest is right

With a consequence, the agent got 39 of 40 right, in three tries at most, and not in two. We read one session. The refusal named the three sides that were wrong. The agent changed these, and two others that had been right, because nobody had told it that they were. That is a bit that our own answer left out. The theorem `says_what_is_wanted` keeps what isn't named, and an agent can't know that it may.

`gal` asks all rules before it answers, so it knows. A refusal now names everything that is wrong and ends with *"Change only this. Nothing else in it is against a rule."* Our task had also said "try again with other sides", which asks for the mistake. It now says "try again". Part 1 is run again with both, and both runs are reported.

## 2. The rules for a place go into the question

In Q the agent learned each rule by breaking it: 32 refusals for ten functions, 5.3 questions for each. That is what the theory says of bits that only come back: each round costs a question. A program can work out from the request which rules will matter, since the request names the file and each rule names its places. So the question carries them, and the control still stands behind it.

## 3. The way that is tested is the product

We built this into `gal` as a command, `gal ask`. It works out each question from the rules, from the list of what happened, and from the request, and Claude Code carries it out. From here on **G** is this command, with nothing added by the study.

| | In the question |
|---|---|
| words | three sentences of our own |
| tools | Read, Edit, Write, Bash, less those that a rule always refuses |
| rules | those for the places that the request names, or that the last request touched |
| before | the last requests, with what was written and answered, in 1,500 letters at most |
| request | as it was written |

## The test

40 requests, one after the other, for A, C and G. The expectations E9 to E13 stay, with G in the place of Q. Then 40 requests of which every fourth refers to the one before without naming it, such as "Now let it also throw when …", because this is where an agent without the transcript could fail. We expect:

| | Expectation | It fails if |
|---|---|---|
| E14 | G does these as well as A, less one at most | more fail |

## 4. After the first test

*Written when A and the first G had done 40 requests, and before the runs with new functions.*

G read 758,493 tokens and A 4,001,689, so 5.3 times less, at 0.81 of the price. E9 and E11 failed. We read what G had done. It asked 3.2 questions for each request, and A two. In G the agent ran its code after writing it, and looked into files. In A it didn't.

A check is a consequence. In a control it costs no question, and it is never forgotten. So the words of `gal ask` now say that nobody has to run checks that weren't asked for, and the names and texts of the files that a request is about go into the question.

We built this with the ten functions of before. So the test that counts now uses ten **new** functions (`NEW` in `work.py`), in four variations. The design stays as it is from here on. Both tests are reported.

E9, E11, E12, E13 and E14 are judged on it, with 40 requests. There is one more expectation, for a session of twice the length:

| | Expectation | It fails if |
|---|---|---|
| E15 | with 80 requests, A reads more than 15 times as much as G | less |
