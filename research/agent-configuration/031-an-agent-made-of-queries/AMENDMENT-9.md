# Amendment 9: requests that name nothing

Written on 24 December 2026, before the run. The faults with the numbers 100 to 109 were used to build the program and aren't counted.

## Why

In part 8 each request named its file, and the files were small. Then one question is nearly always enough, and that says little about real work. Here the program is a real one, and nobody says where to look.

## What is asked

The program is GAL's own command line tool: 9,338 lines of Rust, with 168 tests. Study 026 has a list of single faults that its tests notice. Each request is one of them, told by what goes wrong: "Something is wrong in this program: OpenCode never hears of a refusal. Find out where, and repair it. Don't change the tests." The first twelve of the list, in an order drawn by chance, are the measurement. Both ways know the command that runs the tests.

- **A** is Claude Code as it comes, in a new session for each request. That is the best case for it, because no request carries the text of an earlier one.
- **O** is `study/deep.py`. The program runs the tests first. The first question holds the names of all parts of the program, the tests that fail, and what they print. The model answers with a list: what it wants to see, all at once, or the change. After a change the program runs the tests again, and it only accepts the end when they pass.

A request is right when all tests pass, with the test code put back as it was.

Each way does the twelve faults three times, because one run can be luck.

**What the practice changed, before the first counted run.** The ten practice faults were run with four versions of O. The first showed only the names of the parts and got 4 of 6 right. The second also says in the first question what each part does, and shows the parts that the failing test calls. It got 9 of 10. The third said that only for some files, and got 4 of 6 before we stopped it. The one that counts is the second, with one change: Claude Code's own switch for not storing questions, because O never sends the same question twice, and storing one costs twice its price.

**The first judge was wrong, and all that it judged is dropped.** To put the original tests back, it cut each file at the first mark of a test. In `shell.rs` a single test helper stands at line 275 of 1,852, so the judge also put back the right code behind it. For 3 of the twelve faults it said "repaired" whatever an agent had done, and it removed good repairs that stood in that part. We saw it after two rounds of A and one round of O, when the program's own run of the tests passed and the judge's run of the same tests failed. Both ways start again with three rounds. O was not changed after that. The numbers of the practice above are those of the program's own runs of the tests.

The new judge puts back only the tests at the end of a file. It has a control that the first one lacked: for all 22 faults it has to say "wrong" without a repair, and "right" with the right line back (`deep.py control`). It runs the tests a second time when they fail, names the tests that fail, and what each agent changed is kept, so that every run can be judged again.

## What we expect

| | Expectation | Fails if |
|---|---|---|
| E41 | O reads at least 10 times less than A, over all runs | it is less than 10 |
| E42 | O gets at least as many right as A | it gets fewer |
| E43 | O costs at most half of A | it costs more |
| E44 | O asks at most half as many questions | it asks more |

## What this can't show

One program, one language, and one small model. The faults were planted, most of them in one line, by us and with the help of Claude Code. A real fault can lie in many places. A public benchmark still has to follow.

## What came out

Written after the last of the 72 runs, on 24 December 2026.

| for each fault | right | questions | tokens read | tokens written | price | seconds |
|---|---|---|---|---|---|---|
| Claude Code as shipped | 35 of 36 | 16.1 | 698,427 | 8,657 | $0.0190 | 60 |
| asks when surprised | 31 of 36 | 4.2 | 77,327 | 8,984 | $0.0122 | 60 |

O read 9.0 times less, cost 1.56 times less, asked 3.8 times less and took the same time. **E41, E42 and E43 fail. E44 holds.**

O never repaired "a program in the line changes nothing", which A repaired three times. It missed "sed has no short names for its options" and "an item that can't be followed allows" once each. A missed "a rule without an effect is only about files" once.

So this isn't yet an agent that is ten times better, and it is less often right. What we would try next is to let it write less, on faults that haven't been used, with the expectations written first.
