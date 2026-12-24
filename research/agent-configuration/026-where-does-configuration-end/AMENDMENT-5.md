# Amendment 5. Refusing less in doubt, and saying why

*Written on 24 December 2026, after amendment 4.*

Where the program can't tell what a command does, it refuses it. Amendment 4 made sure that nothing gets past a rule this way. This time the question was the other side: *how often is something harmless refused, and does the agent know what to do then?* We asked an ordinary set of rules about commands that an agent had really run. It was refused too often, and mostly the agent read only that the command was "against the rules", which wasn't true.

| | What was wrong | Now |
|---|---|---|
| 1 | Who was refused in doubt heard nothing about the doubt | the refusal names the rule that it could be against, the part that nobody knows, such as `$F`, and how to go on |
| 2 | `for F in a b; do rm $F; done` counted as unknown, though its names stand in the line | each round is a command of its own, if nothing else in the line can change the name |
| 3 | In `bash deploy.sh --dry-run`, the reader took `--dry-run` for an option of the shell that it doesn't know | what stands after the script belongs to the script |
| 4 | `$HOME/bin/x` could be any command, so a rule on `git push*` refused it | a name from outside with a `/` behind it is taken for a place |

The fourth is a choice and not a proof. Somebody who sets a variable to `git push x` before the agent starts, and lets it run `$A/b`, gets past the rule. An agent's own line can't: what the line itself puts into a name stays unknown.

## What this search found on the way

Loops needed a judge of their own. `study/shells.py --loops` puts each command into a loop, in 19 ways, or lets a loop do something to its name. The first runs found one thing, and looking at it found two more. All three were older than the change. Reviews of the change then found the fourth and the fifth, and the judge learned to look for them.

| | What was wrong | Now |
|---|---|---|
| 5 | `(echo -i; echo s/x/y/ a) \| xargs sed` changes `a`. The reader looked at the words of each `echo` alone | it looks at all of them together too |
| 6 | `sed $A` can change any file, and counted as reading | if nobody knows the first word, the others count as files that it changes |
| 7 | `mkdir new && echo x > new/a` got past a rule on `new/*`, as long as there was no such folder | a place that is written counts, whether its folder is there or not |
| 8 | `read A\B`, `read -aA`, `printf -vA` and `read {A,x}B` give a value to a name, and the text of the line doesn't show it. So `A=k; printf -vA l; rm $A` was taken for `rm k`, and loops had the same fault | the reader looks at the text without its quotes too, and at the words that such a command gets. `for` counts as a loop only where the shell sees one |
| 9 | A quote takes a word its meaning. `"for" A in k` is no loop, and `A"="k` gives no value, so `$A` stayed what it was before. A file or a `trap` can also change a name between two rounds | the reader notes where a word was quoted. If something can change any name, and nobody sees when, no value counts as known |

## The numbers

| Shell | Lines with | Lines | Forbidden | Missed | Harmless | Refused in doubt |
|---|---|---|---|---|---|---|
| bash 5.2.21, Linux | a loop in each command | 3,000 | 1,605 | 0 | 1,395 | 1,020 |
| dash, Linux | a loop in each command | 3,000 | 1,627 | 0 | 1,373 | 999 |
| bash 5.2.21, Linux | the ways of amendment 4 | 3,000 | 1,459 | 0 | 1,541 | 1,055 |
| dash, Linux | the ways of amendment 4 | 3,000 | 1,542 | 0 | 1,458 | 849 |
| bash 5.2.21, Linux | a name changed out of sight | 2,000 | 1,083 | 0 | 917 | 884 |

Of 7,316 lines that did what a rule forbids, none got through. The lines hadn't been used before. They are written to be hard to read, so the last column says nothing about daily work. We didn't run zsh this time.
