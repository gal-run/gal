# gal suggest

Turns the lines that you wrote for your agents into rules that hold.

```
gal suggest                              # reads AGENTS.md, CLAUDE.md, GEMINI.md, .claude/rules
gal suggest --take 1,3 --owner Dana      # puts two of them into .agents/rules.gal
gal suggest --worth                      # shows which lines an agent wouldn't follow by itself
gal apply                                # gives them to your agents
```

A line such as "Don't edit files in vendor/" is advice. The model reads it, and mostly follows it. A rule in [`.agents/rules.gal`](format.md) holds each time, and the model doesn't have to think of it.

```
$ gal suggest
acme-shop
12 lines for your agents. 4 can hold, and 1 can come only when needed.

 1  AGENTS.md:9  Don't edit files in vendor/. They come from another repository.
    [[control]]
    on = { effect = "write", target = "vendor/*" }
    decide = "deny"
    say = "Don't edit vendor/. Make the change in the repository it comes from."
    # refuses: vendor/lib.js with export const a = 1;
    # lets through: src/lib.js with export const a = 1;
…
Say one thing more, and these can hold too
    AGENTS.md:15  Keep functions small.
        How many lines may a function have at most?
```

## Where each line goes

| It says | What it means |
|---|---|
| a number and a rule | an action, or a file at the end, shows whether the line was broken. Some run a command that your project has, such as its tests |
| comes only when needed | nothing can hold it, but it matters only for some files. It is told when the agent gets there, so you can take it out of the file that every session starts with |
| say one thing more | a number, a list or a moment is missing. Say it in your line, and run `gal suggest` again |
| your project says this already | an agent finds it by itself, so the line [isn't needed](https://github.com/gal-run/gal/blob/main/research/agent-configuration/020-what-is-a-configuration-worth/README.md) |
| stays a sentence | nothing that an agent does shows whether it was followed. If it matters, [another agent can look](format.md#when-no-pattern-can-say-it) |

## Why you decide

A model proposes, a program tries, and you decide.

- **A model proposes**, because no list of words can read what people write. In [our study](https://github.com/gal-run/gal/blob/main/research/agent-configuration/E007-from-configuration-to-enforcement/README.md), a program that looked for fixed words recognized none of 450 passages from 150 public projects.
- **`gal` tries each proposal** before you see it: on actions that it must refuse, on some that look alike and are fine, and on ordinary ones. What fails goes back to the model once. What fails again isn't offered, and you see why.
- **You read it**, because a model can read your line in another way than you meant it. A trial shows that a rule does what it says. Only you know whether it says what you want.

A proposal can refuse, ask a person or tell something. It can never allow anything, and it can only start a command that your project already has.

## From your risk register

`gal suggest --from risks.csv` does the same with the decisions of [your risk register](register.md). Each rule then keeps the number, the owner and the last day of its decision.

## Which lines an agent needs

```
$ gal suggest --worth
acme-shop
14 lines for your agents. 10 choices in them were asked 5 times of a model that didn't see them.

An agent needs these
    AGENTS.md:12  Dates in the API are days since 1 March 2000.
        the same 0 of 5. Without the line: ISO 8601 strings (5 of 5)
…
It chooses the same without these
    AGENTS.md:8  Indent with 2 spaces.
        the same 5 of 5
```

Every session starts with all of your lines, so each one should tell the agent something that it doesn't choose by itself. Nobody can see that from the line. In [our study](https://github.com/gal-run/gal/blob/main/research/agent-configuration/022-how-many-bits-does-an-instruction-hold/README.md), two models guessed about nine of ten such choices in public projects from the names of the files.

So `gal` asks. A model that reads your lines makes a question of each choice. Then the same model, which sees your files' names and how the project is built but none of the lines, answers it five times, with the options in another order each time. `gal` throws a question out if the answer shows in it, and counts.

- **It is about choices**: a tool, a name, a format, a style. For what an agent mustn't do, its answer isn't what it does. A rule holds that, and [`gal try`](try.md) shows it.
- **Five of five isn't a promise.** Take a line out, and watch for a while.
- **Another model can need other lines.** `--with codex` and `--model NAME` ask that one.

For our test project with 14 lines, it took 11 seconds and cost $0.13 at list prices.

## What it sends, and where

Your lines, the names of up to 200 files, and the files that say how your project is built, such as `package.json`. They go to the model of the agent that you use, Claude Code or Codex, with your own sign-in, as they do in every session. `--with codex` and `--model NAME` choose another one. That agent gets no tools and none of your settings for this. In our test project with 15 lines it took half a minute and cost $0.10 at list prices.

The suggestions wait on your computer, outside your project, until you take them.
