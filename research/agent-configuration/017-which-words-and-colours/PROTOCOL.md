# 017. Which words and which colours?

*Registered 23 December 2026, before the measurement. One thing was known already: we had computed the contrast of the web app's colours, and all of them pass C1 there. It takes the
place of the product question P004 (what each operation is called) and of question 013, whose rule for `scan` is used here unchanged.*

## Why now

[015](../015-how-should-a-person-meet-it/) says which four operations a person needs. [016](../016-what-should-it-be-built-with/) measured what they are built with. Two choices still
had no reason: the names `scan`, `lock`, `try` and `send`, and the colours. The names were a working choice. The colours came from our website and from habit.

## The rule that decides

As in 016. The product exists, so the question is whether the choice we have meets the needs. If it does, we keep it. If it fails one that another choice meets, we change it.

## The needs of the names

| Need | Passes when |
|---|---|
| N1. A shared word, if there is one | 013's rule: at least 14 of the 27 agents document such a command, more than half of those use the same word, and it wins under the broad and the strict rule. Then we use it. If not, this need decides nothing |
| N2. The program's name is free | no program called `gal` in Debian's main packages, and none in Homebrew's |
| N3. One slip never runs another command | from each name to each other one it takes at least two slips. A slip is one letter more, less, changed, or two neighbours swapped |
| N4. A word means one thing in the product | no name is also the name of another thing in the product's own documentation |

N1 is asked for all four operations, with the same pages: *report what applies*, *close a file*, *test a rule*, and *show the result to others*.

N3 matters because two of the four commands do something: `lock` writes, and `send` leaves the computer. It can be proved for every possible slip, so it is proved, in Lean.

## The needs of the colours

| Need | Passes when |
|---|---|
| C1. Text can be read | contrast of at least 4.5 to 1 between each text colour and each background it stands on, light and dark ([WCAG 2.2](https://www.w3.org/TR/WCAG22/#contrast-minimum), level AA) |
| C2. Nothing is said by colour alone | without colour, every answer still says the same ([WCAG 2.2, 1.4.1](https://www.w3.org/TR/WCAG22/#use-of-color)) |
| C3. *Yes*, *partly* and *no* look different to everybody | a difference of at least 10 (CIEDE2000) between each two, seen with normal eyes and with each of the three kinds of colour blindness, simulated after [Machado and others 2009](https://doi.org/10.1109/TVCG.2009.113) at full strength |
| C4. The same in a terminal | C1 and C3 with the colours that well-known terminals have when nobody changed them. The command names a colour, and the terminal decides how it looks |

The limit of 10 is ours. About 2.3 is the smallest difference that people notice side by side ([Mahy and others 1994](https://doi.org/10.1002/col.5080190207)), and small words in a
table don't stand side by side.

C1 and C2 are what we require. C3 and C4 can fail in some terminal without anybody losing an answer, because C2 holds. If another choice of colour passes in more terminals, we take
that one.

**The terminals:** Terminal on macOS (Basic, and Pro), Windows Terminal, VS Code (dark and light), GNOME Terminal, xterm, iTerm2. The colours are taken from the makers' source or
settings files, with the address and the date. A terminal whose colours we can't read there is left out and named.

## What I expect

No shared word for any of the four. `gal` is free in both lists. N3 holds, with `scan` and `send` the closest. The web app passes C1 and C2, and fails C3 for *yes* and *partly* or
for *partly* and *no* in red-green blindness. In terminals the plain red is too dark on black in at least one, and yellow is too light on white in at least one.

## What this can't show

- Whether people understand the words. Nobody was asked.
- Whether the colours are beautiful, or fit the company. That is a decision, not a measurement.
- A simulation of colour blindness is a model of an average eye.
- One reader of the documentation, an AI. The quoted sentences are in the data, so that somebody else can read them again.
