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

Loops needed a judge of their own. `study/shells.py --loops` puts each command into a loop, in 19 ways, or lets a loop do something to its name. The first runs found one thing, and looking at it found two more. All three were older than the change. Reviews of the change then found more, and the judge learned to look for them.

| | What was wrong | Now |
|---|---|---|
| 5 | `(echo -i; echo s/x/y/ a) \| xargs sed` changes `a`. The reader looked at the words of each `echo` alone | it looks at all of them together too |
| 6 | `sed $A` can change any file, and counted as reading | if nobody knows the first word, the others count as files that it changes |
| 7 | `mkdir new && echo x > new/a` got past a rule on `new/*`, as long as there was no such folder | a place that is written counts, whether its folder is there or not |
| 8 | `read A\B`, `read -aA`, `printf -vA` and `read {A,x}B` give a value to a name, and the text of the line doesn't show it. So `A=k; printf -vA l; rm $A` was taken for `rm k`, and loops had the same fault | the reader looks at the text without its quotes too, and at the words that such a command gets. `for` counts as a loop only where the shell sees one |
| 9 | A word means nothing to the shell if it is quoted, comes out of a name, comes out of `{fi,b}`, or stands after `A=k`, `A=(k)`, `> a` or `>&2`. `"for" A in k` is no loop, `X=fi; $X` ends no `if`, and `A"="k` gives no value | such a word makes the line unreadable, and it is refused |
| 10 | A function, a file, a `trap` or a `case` can change a name before or after the reader thinks so | see below |

## Turning it around

The first repairs of 8 to 10 went the usual way: for each trick that somebody found, one more case. Every review found another trick. So the reader now asks the other question. It takes a value from the line only if everything in the line that could change a name is something it follows: `A=k`, `for A in k l`, and commands such as `read` and `export` with names that are written out. If there is anything else, it reads the line a second time, and then no name has a value that it knows.

That costs little. Of 500 commands that an agent had really run, seven ordinary rules refused 0 to 6 more than before.

The judge was also too weak: it found nothing wrong in a version that the review had just taken apart. Now it uses a name that never gets its value, as in `X=fi; if false; then $X; FG=zz; fi; rm ${FG}data/keep`. Whoever believes in `zz` sees another file. This judge found 24 misses in 700 lines of that version.

Two reviews of the repair found three words more that aren't what they seem: `>&2 fi`, `{fi,b}` and `A=(k) fi`. The judge writes them too now. It found 11 misses in 700 lines of the repair, 4 in 700 lines of the next one, and none in this version.

## The numbers

| Shell | Lines with | Lines | Forbidden | Missed | Harmless | Refused in doubt |
|---|---|---|---|---|---|---|
| bash 5.2.21, Linux | a loop in each command | 3,000 | 1,684 | 0 | 1,316 | 978 |
| dash, Linux | a loop in each command | 3,000 | 1,670 | 0 | 1,330 | 948 |
| bash 5.2.21, Linux | the ways of amendment 4 | 3,000 | 1,477 | 0 | 1,523 | 1,063 |
| dash, Linux | the ways of amendment 4 | 3,000 | 1,541 | 0 | 1,459 | 848 |
| bash 5.2.21, Linux | a name changed out of sight | 3,000 | 1,551 | 0 | 1,449 | 1,393 |
| dash, Linux | a name changed out of sight | 1,500 | 649 | 0 | 851 | 814 |

Of 8,572 lines that did what a rule forbids, none got through. The lines hadn't been used before. They are written to be hard to read, so the last column says nothing about daily work. We didn't run zsh this time.
