# 017. Which words and which colours?

*Asked and answered 23 December 2026. [Registration](PROTOCOL.md), [amendment](AMENDMENT-1.md), [data](data/), [proof](formal/Slips.lean). It takes the place of question 013 and of P004.*

The product had four commands (`scan`, `lock`, `try`, `send`) and a few colours. Both came from habit. This study gives each a reason, or changes it.

## Answer

**The names stay, because nothing better is shared. The colours change, because some people couldn't read them or tell them apart.**

- **No word is shared for what our commands do.** The 27 agents have a common word for listing one kind of thing (`list`), and one for saving a conversation (`export`). Neither is what we do.
- **No slip runs another command.** This is proved, for every possible slip.
- **In a terminal, coloured words were hard to read in 8 of 8.** The words now have the terminal's own text colour, and a small coloured dot stands before them.
- **In the web app, *yes*, *partly* and *no* looked too much alike** to people who don't see red and green the same way. Two of the three colours changed a little.

## The names

| Need | Result | |
|---|---|---|
| N1. A shared word, if there is one | none | decides nothing |
| N2. `gal` is free | 0 programs in Debian, 0 in Homebrew | passes |
| N3. One slip never runs another command | at least 3 slips from any name to any other | passes, proved |
| N4. A word means one thing in our documentation | no other thing has one of the four names | passes |

A shared word needs at least 14 of the 27 agents with such a command, and the same word in more than half of them, under a broad and a strict rule ([013's rule](PROTOCOL.md)):

| What a person wants | Broad rule: agents | Most used word | Strict rule: agents | Most used word |
|---|---|---|---|---|
| see what applies | 19 | `list`, in 17 | 8 | `status`, in 3 |
| close a file | 0 | | 0 | |
| test a rule | 4 | `check` and `test`, in 2 each | 4 | `check` and `test`, in 2 each |
| show the result to others | 14 | `export`, in 12 | 1 | `share`, in 1 |

Two words come near, and both would mislead. `list` always lists one kind of thing, such as tool servers or skills. Our command looks at all kinds and says whether they arrive. `export`
writes a conversation to a file on your computer. Ours sends a report to your team.

**We found no command that closes a file.** Agents do it with a settings file or a menu. "Not found" means in the pages we read.

**After the integration.** `lock` and `try` left the product on the same day, and `apply` came: it gives Claude Code and Codex what one file says. The agents start a fourth command, `follow`, by themselves. N3 and N4 hold for the new names too, and the proof is about these four now. For `apply` we never counted a shared word, so that name is a choice ([amendment 1](AMENDMENT-1.md)).

## The colours

| Need | Before | Now |
|---|---|---|
| C1. Text can be read (4.5 to 1), web app | passes, lowest 4.72 | passes, lowest 4.72 |
| C2. Nothing is said by colour alone | passes | passes |
| C3. *Yes*, *partly* and *no* differ by 10 for everybody, light | **4.1** | 10.7 |
| C3. The same, dark | **5.3** | 11.3 |
| C4. All words can be read in a terminal | **0 of 8 terminals** | 8 of 8 |

The web app changed four values: *yes* and *no*, light and dark. We took the nearest colours that pass. With normal eyes the difference was never smaller than 30.

**Why the terminal has no coloured words now.** A program asks for "red", and the terminal decides which red. We compared three ways to write the answers:

| Way | All words can be read in |
|---|---|
| plain colours (before) | 0 of 8 |
| bright colours | 3 of 8 |
| the terminal's own text colour, with a coloured dot (now) | 8 of 8 |

Choosing the exact colour ourselves can't solve it. Take a white window and the Mac's dark one. For any colour between the two, its contrast with one multiplied by its contrast with the
other is always 16.86. Both would have to be 4.5, and 4.5 × 4.5 is 20.25. So no such colour exists.

The dot is a help and not the answer. In 3 of 8 terminals at least one of the three dots is faint, and in most of them some look alike to a person with a colour blindness. The word next
to it always says the same.

## What we expected and got wrong

We expected the names to pass, and *plain red* and *yellow* to be a problem in at least one terminal each. It was worse: not one terminal passed. We also expected `scan` and `send` to be the
closest names, and they are.

## What this can't show

- **Whether people understand the words.** Nobody was asked. That comes with the first people who use it.
- **Whether the colours are beautiful.** That is a decision.
- **Every terminal.** We read eight. For the Mac we took the dark window from our own recording, because its colours aren't in a file that we can read. Its light window isn't measured.
- **Every documentation page.** We read 680 of the 684 pages that [002](../002-what-are-the-parts/) had read. One is gone, and three are lists of files on GitHub that refused us that day.
- One reader coded the commands, an AI. Each row has its sentence and address, so that somebody else can do it again.
- The colour blindness is a model of an average eye. The limit of 10 is ours.

## Check it

```sh
bash check.sh        # the names, the colours of the product as it is now, this page, and the proof if Lean is installed
```
