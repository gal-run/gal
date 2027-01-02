# gal apply

Gives Claude Code, Codex, Gemini CLI, Antigravity CLI and OpenCode what [`.agents/rules.gal`](format.md) says, each in its own files.

```
gal apply                 write it
gal apply --dry-run       only show what would arrive and what would change
gal apply --import        start the file with the rules that Claude Code already has
gal apply --for codex     for one agent: claude, codex, gemini, agy or opencode
gal apply --remove        take it all out again
gal apply --for cursor    have Cursor's finished work checked
```

Without `--for`, it writes for the agents that are set up in the project or installed on your computer. [Cursor](#cursor) gets something only when you ask for it.

Run it again after a change. `gal scan` tells you when you forgot.

`--import` keeps the meaning. In Claude Code, `Read(.env)` closes every `.env`, however deep, so you get two items: `.env` and `*/.env`. Here `*` stands for any text, so `**/.env` alone leaves out the `.env` in the top folder, and `gal apply` says so.

## What it does to your files

- **What you wrote stays.** `gal` adds its lines to the agents' settings, and remembers them in `.agents/applied.json`. Take an item out, run `gal apply`, and exactly those lines go.
- **When a file can't be read, it changes nothing** and tells you which line is wrong.
- **Put all of it into git**, also `.agents/applied.json`. Your team then has it with the next pull.
- **What can switch `gal` off is for you to change.** Before an agent changes what `gal` wrote, or the settings of Claude Code, Codex, Gemini CLI or Antigravity CLI in your home folder, you are asked, and where the agent can't ask, it is refused. In Codex, its sandbox does this. A script can hide such a change, [as with every rule](limits.md).
- **You can go back at any time.** `gal apply --remove` takes out all that `gal` wrote in this project, for every agent, and your files are as before. `.agents/rules.gal` stays, because you wrote it.

## How an item reaches an agent

`gal` uses the agent's own settings where they can say the item. That works for everybody, also without `gal`. With `gal`, such a rule also holds [however a command is written](#however-a-command-is-written).

| Item | Claude Code | Codex | Gemini CLI | Antigravity CLI | OpenCode |
|---|---|---|---|---|---|
| `say`, always | a file in `.claude/rules` | `developer_instructions` | `.gemini/gal.md` | `.agents/rules/gal.md` | `gal` |
| `say`, after some files were read | a rule file for these files | `gal` | `gal` | `gal` | `gal` |
| `deny` for reading a file, a folder or a pattern such as `*.env` | a permission rule | its sandbox, also for scripts | `gal` | `gal` | `gal` |
| `deny` for changing a file or folder | a permission rule | its sandbox, also for scripts | `gal` | `gal` | `gal` |
| `deny` or `ask` for a command | a permission rule | a command rule | `gal` | `gal` | `gal` |
| `set` | a setting | a setting | a setting, for the model only | – | a setting, for the model only |
| `deny` for [handing over](format.md#check-the-work-at-the-end) what breaks a rule | `gal` | `gal` | `gal` | `gal`, ten times a request | – |
| `allow`, until its date | a permission rule, and `gal` for the date | – | – | – | – |
| everything else | `gal` | `gal` | `gal` | `gal` | `gal` |

Where the table says `gal`, the agent starts `gal` before and after each action, and when it is done if a rule is about that. One start takes about 2 milliseconds, however long the session is.

Then three things are different:

- **Everybody on the project needs `gal`.** Without it, their agents refuse to act. That is on purpose: a rule that is silently missing is worse. A `say` that only tells why, on a rule which the agent's own settings hold, is the exception: without `gal` the rule holds as before, and nobody is stopped. OpenCode's plugin still needs `gal`.
- **Codex and Gemini CLI ask you to trust it.** Type `/hooks` in Codex. Gemini CLI asks whether you trust the folder. Once is enough, also when the items change.
- **OpenCode gets a small plugin**, `.opencode/plugins/gal.js`, that asks `gal`. At its first start with one, OpenCode loads some packages. That took two minutes here.
- **A refusal names its rule**, such as `deny connect, after read customers/*`, and the agent can tell you.

`gal apply` also takes over two things that need no `rules.gal`:

- **Your skills** in `.agents/skills` arrive at Claude Code, and Codex shows its model what they are for.
- **Your tool servers** in `.mcp.json` arrive at Codex. Write a key there as `${NAME}`: each computer then takes it from its own variables, and `gal` never copies one. A server with a key in the file itself doesn't go to Codex, and `gal apply` says what to write. Codex starts these servers as soon as you trust the project, without asking about each. Antigravity CLI gets them in `.agents/mcp_config.json`. It fills in no variables: each server gets all variables of your computer, so `"TOKEN": "${TOKEN}"` in `env` arrives, and a `${NAME}` in a command, its arguments or headers doesn't.

**GAL Raptor** reads `.agents/rules.gal` itself, so `gal` writes nothing for it. It follows the rules after your yes, `gal-raptor trust` in a terminal of your own, and again after they change. That command also says which rules Raptor can't follow yet. `gal apply` and `gal scan` say when Raptor has no yes for the rules as they are.

## However a command is written

The same command can be written in many ways, and an agent's own settings know only some. Their makers say so: a rule of Claude Code against `git push` [doesn't see](https://code.claude.com/docs/en/permissions) `git -C . push`, and Codex [compares a longer script as one piece](https://learn.chatgpt.com/docs/agent-configuration/rules).

So `gal apply` also lets Claude Code and Codex ask `gal` before each command. It reads the whole line: every command in it, also in `sh -c '…'` and `$(…)`, what `$F` stands for if the line says it, which files a search or a copy opens, and what a script does that the agent has just written. With a rule that closes `.env`:

| The agent wants to run | |
|---|---|
| `cat .env; echo $?` or `F=.env; cat "$F"` | is refused |
| `cat "$(pwd)/.env"` or `cat "$X/.env"` | is refused, because it is an `.env` whatever `$X` is |
| `python3 a.py`, if the agent wrote `a.py` and it opens `.env` | is refused. The agent hears where it stands |
| `grep -r key .` | goes on without `.env`: `gal` adds `--exclude=.env`, and the agent hears it. In Codex, the sandbox closes the file. Gemini CLI tells its model only that the command was changed |
| `cp -r . /tmp/copy` | is refused if there is a `.env`. The agent hears that this would open it, and how to leave it out |
| `ls -la .env`, `[ -f .env ]` or `git commit -m "The key is in .env"` | goes on, because nothing opens the file |
| `cat "$F"`, where nobody knows what `$F` is | goes on, as without `gal` |

- **Without `gal`, nobody is stopped.** Where it isn't installed, or can't answer, the agent's own settings count alone. That is different as soon as `gal` carries an item itself (see above).
- **It is no wall.** A script that hides which file it opens still gets to it in Claude Code. In Codex, the sandbox closes it for scripts too ([more](limits.md)).
- **It asks for a moment of your time.** Most commands wait a few milliseconds. A search through a large project waits longer, because `gal` looks first which files it would open.

## What doesn't arrive

`gal apply` names each item that an agent can't follow, and why. The most common:

- **Only Claude Code asks a person here.** An `ask` that Codex's own rules can't say becomes a refusal, and so does every `ask` in Gemini CLI, Antigravity CLI and OpenCode. Gemini CLI could ask. But when it runs by itself, as in `gemini -p`, it waits for an answer for ever, and it doesn't tell `gal` which of the two it is. Antigravity CLI lets an `ask` through when it runs with `--dangerously-skip-permissions`.
- **Codex sees a file only when a command names it**, where its sandbox can't close it: with `ask`, with more than 100 files, and in a rule that looks back. The same holds for web addresses.
- **A company can switch off a project's rules** in Claude Code (`allowManagedPermissionRulesOnly`). Claude Code doesn't say so. `gal scan` does. Where `gal` has to run anyway, it refuses there itself. For a rule that it only says why about, its hook lets the action go on when `gal` gives no answer, so `gal scan` says *partly*.
- **`allow` in Codex, Gemini CLI, Antigravity CLI and OpenCode.** They decide by themselves what they allow.
- **`allow` without an owner and a date.** Add [both](format.md#who-decided-and-until-when).
- **A check at the end in OpenCode.** It has no moment at which a program can refuse that.
- **A check at the end holds ten times in one request of Antigravity CLI.** After the tenth refusal it ends anyway, and no setting changes that.
- **A control whose program isn't there** refuses until the program is there.

## Cursor

Cursor, which its maker calls Grok Build now, can start a program when its agent has finished. `gal apply --for cursor` makes that program `gal`.

```
gal apply --for cursor                 check the finished work against .agents/rules.gal
gal apply --for cursor --dry-run       only show what would be added
gal apply --for cursor --remove        take it out again
```

Each time the agent has finished, `gal` does what [`gal check`](check.md) does: it compares what you haven't committed yet with your rules. When all is well, you notice nothing. Else Cursor sends its agent one more message, such as this one:

> gal: the work is against a rule of this project. Run `gal check` to see which one. Put right what you changed yourself, run it again, and tell me what is left.

**With GAL Review**, a model looks at the work too. Write [a plan](eval.md) with `agent-finish` among its `stages`, commit it, and choose who is asked:

```
gal apply --for cursor --plan .agents/evals/setup.toml --provider own --send
```

Each time one of the plan's files has changed when the agent finishes, the service that you chose gets these files, before and after, and that can cost money. If it finds something, the agent hears that there is a finding, and reads it with `gal review --last`. That command asks nobody. Once the files, the plan or your last commit are others, it shows nothing and returns 2.

- **Your own hooks stay.** `gal` puts one line into `.cursor/hooks.json`, in front of yours, and leaves every other byte where it is. `--remove` brings the file back as it was. A file that `gal` can't read stays untouched, and you hear why. It never goes to `~/.cursor`, where your hooks for all projects are.
- **Cursor sends one message at the end, and no more.** If a hook of your own in the same file has one too, yours is sent, and `gal`'s isn't.
- **You hear it once.** One message of yours is followed by one of `gal` at most, and the same about the same files is said once. Each costs you a turn of the model.
- **Only fixed sentences are sent.** Cursor takes them for your words. So what a rule, a file or a model says never stands in one.
- **Commit `.cursor/hooks.json`.** Your team then has it too. Who doesn't have `gal` notices nothing: Cursor goes on without it.

This is less than the other agents get. `gal` sees the work only when it is done, so it stops no command and no change on the way. It looks at all that isn't committed, also at what you changed yourself, and not at what the agent has committed. So let [`gal check`](check.md#in-a-pipeline) look again where your work is merged. In Cursor, the **Hooks** tab under **Customize** shows whether it ran.

It follows Cursor's [documentation](https://docs.grok.com/build/agents-window/hooks) of 9 December 2026, and we haven't tried it in Cursor itself yet. It is for the editor: Cursor's terminal program reads other files.

## What it keeps

For rules that look back, such as `after`, `gal` keeps a list for each session in `~/.local/state/gal/history`, [in the same format](format.md#what-happened): names of files and commands, readable only for you. It is deleted after 30 days without a change, and nothing is sent anywhere.

For Cursor, `gal` keeps one small file for each project in `~/.local/state/gal/cursor`, so that it doesn't say the same twice. It holds fingerprints of what was said, and no name of a file. GAL Review's last answer lies with [its other answers](eval.md#reuse-and-repeat).
