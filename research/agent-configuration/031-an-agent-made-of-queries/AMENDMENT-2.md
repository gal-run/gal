# Amendment 2: one request after another

*24 December 2026. Written when way A had finished ten functions, and before any run of what is described here.*

## What we had seen

With ten functions, A wrote all of them, all pass, and it broke 0 of 200 rules. It opened all the tasks at once and wrote several files in one answer, so it needed only 9 questions. S could not start: it had no tool that lists a folder.

- **E3 is failing.** A present model follows 100 rules in a short session. We keep the expectation and its result in the study.
- Part 2 gives all the work at once. That is one way to use an agent, and the kindest one to a long session.

## Part 3. Requests

A person seldom knows all the work before. They ask for something, look at it, and ask for the next thing, in the same session. The functions and rules are those of part 2, and each request comes after the one before has ended.

| Way | Rules | Context | Words and tools |
|---|---|---|---|
| **A** | in `CLAUDE.md` | one session, with everything that happened | as shipped |
| **C** | in `CLAUDE.md` | new for each request, as the maker recommends for work that isn't related | as shipped |
| **Q** | in `rules.gal` | new for each request | short |

Every third request now needs what happened before. It asks for the name of what the file *two before* exports, and doesn't say it. In A it stands in the transcript. In C and Q the agent has to look into the file.

We expect, at 40 requests:

| | Expectation | It fails if |
|---|---|---|
| E9 | A reads more than 10 times as much as Q | less |
| E10 | C reads more than 5 times as much as Q | less |
| E11 | A costs more than 3 times as much as Q at list prices | less |
| E12 | Q passes as many functions as A, less one at most | fewer |
| E13 | what one request reads grows in A with every request, and stays the same in Q | the last 10 requests in Q read a quarter more than the first 10 |

## In part 2

The words now name the files: "Do the tasks tasks/001.md to tasks/010.md, in their order." So S can start. The ways with one session are run again with these words, and both runs are reported.
