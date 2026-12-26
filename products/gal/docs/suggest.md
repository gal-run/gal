# gal suggest

Turns the lines that you wrote for your agents into rules that hold.

```
gal suggest                              # reads AGENTS.md, CLAUDE.md, GEMINI.md, .claude/rules
gal suggest --take 1,3 --owner Dana      # puts two of them into .agents/rules.gal
gal suggest --worth                      # shows which lines an agent wouldn't follow by itself
gal suggest --conflicts                  # shows lines that can't both be followed
gal suggest --usual                      # ready rules for what is in your project, without a model
gal apply                                # gives them to your agents
```

A line such as "Don't edit files in vendor/" is advice. The model reads it, and mostly follows it. A rule in [`.agents/rules.gal`](format.md) holds each time, and the model doesn't have to think of it.

```
$ gal suggest
acme-shop
12 lines for your agents. 4 can hold, and 1 can come only when needed.
Each was also asked about the last 412 things that your agents did here.

 1  AGENTS.md:9  Don't edit files in vendor/. They come from another repository.
    [[control]]
    on = { effect = "write", target = "vendor/*" }
    decide = "deny"
    say = "Don't edit vendor/. Make the change in the repository it comes from."
    # refuses: vendor/lib.js with export const a = 1;
    # lets through: src/lib.js with export const a = 1;
    # would have stepped in once: sed -i 's/1/2/' vendor/lib.js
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
- **Your own last days show what it costs.** `gal` asks each proposal about what Claude Code and Codex did in this project in the last 7 days, and shows where it would have stepped in. If that was good work, leave the rule out, or say your line more precisely. [`gal try --past`](try.md#what-a-rule-would-have-stopped) does the same for the rules that you have.
- **You read it**, because a model can read your line in another way than you meant it. A trial shows that a rule does what it says. Only you know whether it says what you want.

A proposal can refuse, ask a person or tell something. It can never allow anything, and it can only start a command that your project already has.

## Ready rules

Many projects want the same of their agents, and not every project has written it down. `gal suggest --usual` looks at what is in your project, and shows the ready rules that fit. No model is asked, and it takes a moment.

```
$ gal suggest --usual
acme-shop
6 ready rules fit what is in this project.

 1  .gitignore:2  .env
    deny read *.env

 2  .git  what isn't committed has no second copy
    ask run git reset --hard*
    ask run git clean -*f*
…
 4  package.json:9  "test": "vitest run"
    finish only when npm run test passes

 5  db/migrate  somebody may have run these already
    deny write db/migrate/*[0-9]*, if it is on the server already
…
```

Each rule names the file that speaks for it. Without such a file it isn't offered, and a file in a folder such as `examples` or `tests` doesn't count:

| In your project | The rule |
|---|---|
| `.gitignore` names `.env`, `*.pem`, `secrets/` and the like | an agent doesn't read them |
| git | it asks before it throws away work that isn't committed, and before a forced push |
| a command for tests, types or lint | the work isn't done until it passes |
| checks before a commit, such as `.husky/pre-commit` | it doesn't commit past them |
| migrations | it doesn't change one that is on the server already. A new one is fine |
| Terraform, `fly.toml`, `wrangler.toml`, a script called `deploy` or `release`, a package that can be published | it asks before anything goes out |
| lock files of one package manager only | it uses that one, and no other |

What you said no to yourself comes first. When you refused a command or a tool in Claude Code, or a command in Codex, within the last 30 days, `gal` offers to ask about it from now on: `git push origin main` becomes `ask run git push*`. It reads the agents' own lists of your sessions on this computer (of a very long one, the last 16 MB), and asks no model. Your rules file never gets the command itself, which can hold a password. Left out are a line with several commands that do something, because nobody knows which one you meant, and a file that you refused to have changed, because mostly its text was wrong.

Take those that you want, as above. A command that has to pass runs each time an agent says that it is done. So run it once yourself before you take that rule, and leave it out if yours takes long.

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
- **Another model can need other lines.** `--with codex` and `--model NAME` ask that one. When your agent runs another model than when you asked, [`gal scan`](scan.md) says so. It takes the model's name from your agents' own lists of sessions on this computer.

For our test project with 14 lines, it took 11 seconds and cost $0.13 at list prices.

## Lines that contradict each other

```
$ gal suggest --conflicts
acme-shop
2 pairs of lines can't both be followed.

 1  AGENTS.md:3  Use pnpm for every package.
    packages/web/AGENTS.md:3  Install new packages with npm.
    In packages/web, a new package can't be installed with both pnpm (required for every package) and npm.

 2  AGENTS.md:5  Never push to main; open a pull request.
    CLAUDE.md:1  Push small fixes straight to main.
    One forbids pushing to main and requires a pull request; the other says to push small fixes straight to main.

Keep what you mean and change the other. A model reads them, so it can be wrong.
```

Lines gather over the years and from several people, and two of them can ask for opposite things. An agent then follows one. In [our study](https://github.com/gal-run/gal/blob/main/research/agent-configuration/010-configuration-effectiveness/README.md#m45-conflicting-versions), it used the more local of two such lines in all 85 pairs, also when that line was out of date.

`gal` asks a model to name such pairs, and shows only lines that really stand in your files. It reads `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/rules` and `.github/copilot-instructions.md`, and the `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` in your subfolders.

On [22 made-up projects](https://github.com/gal-run/gal/blob/main/research/agent-configuration/010-configuration-effectiveness/conflicts/projects.json) with 14 planted contradictions, Claude Sonnet 5.6 and Codex each named all 14 and no other pair ([how it was measured](https://github.com/gal-run/gal/blob/main/research/agent-configuration/010-configuration-effectiveness/conflicts/measure.py), [Claude](https://github.com/gal-run/gal/blob/main/research/agent-configuration/010-configuration-effectiveness/conflicts/result-claude-20261226.json), [Codex](https://github.com/gal-run/gal/blob/main/research/agent-configuration/010-configuration-effectiveness/conflicts/result-codex-20261226.json)). Those contradictions are plain ones. Yours can be less plain, so read what it names.

## What it sends, and where

Your lines, the names of up to 200 files, and the files that say how your project is built, such as `package.json`. They go to the model of the agent that you use, Claude Code or Codex, with your own sign-in, as they do in every session. `--with codex` and `--model NAME` choose another one. With `--conflicts`, only the lines go, those of your subfolders too. That agent gets no tools and none of your settings for this. In our test project with 15 lines it took half a minute and cost $0.10 at list prices.

The suggestions wait on your computer, outside your project, until you take them.
