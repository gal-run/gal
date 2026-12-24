# gal apply

Gives Claude Code, Codex, Gemini CLI and OpenCode what [`.agents/rules.gal`](format.md) says, each in its own files.

```
gal apply                 write it
gal apply --dry-run       only show what would arrive and what would change
gal apply --import        start the file with the rules that Claude Code already has
gal apply --for codex     for one agent: claude, codex, gemini or opencode
```

Without `--for`, it writes for the agents that are set up in the project or installed on your computer.

Run it again after a change. `gal scan` tells you when you forgot.

`--import` keeps the meaning. In Claude Code, `Read(.env)` closes every `.env`, however deep, so you get two items: `.env` and `*/.env`.

## What it does to your files

- **What you wrote stays.** `gal` adds its lines to the agents' settings, and remembers them in `.agents/applied.json`. Take an item out, run `gal apply`, and exactly those lines go.
- **When a file can't be read, it changes nothing** and tells you which line is wrong.
- **Put all of it into git**, also `.agents/applied.json`. Your team then has it with the next pull.

## How an item reaches an agent

`gal` uses the agent's own settings where they can say the item. That works for everybody, without `gal`.

| Item | Claude Code | Codex | Gemini CLI | OpenCode |
|---|---|---|---|---|
| `say`, always | a file in `.claude/rules` | `developer_instructions` | `.gemini/gal.md` | `gal` |
| `say`, after some files were read | a rule file for these files | `gal` | `gal` | `gal` |
| `deny` for reading a file, a folder or a pattern such as `*.env` | a permission rule | its sandbox, also for scripts | `gal` | `gal` |
| `deny` for changing a file or folder | a permission rule | its sandbox, also for scripts | `gal` | `gal` |
| `deny` or `ask` for a command | a permission rule | a command rule | `gal` | `gal` |
| `set` | a setting | a setting | a setting, for the model only | a setting, for the model only |
| `deny` for [handing over](format.md#check-the-work-at-the-end) what breaks a rule | `gal` | `gal` | `gal` | – |
| `allow`, until its date | a permission rule, and `gal` for the date | – | – | – |
| everything else | `gal` | `gal` | `gal` | `gal` |

Where the table says `gal`, the agent starts `gal` before and after each action, and when it is done if a rule is about that. One start takes about 2 milliseconds, however long the session is.

Then three things are different:

- **Everybody on the project needs `gal`.** Without it, their agents refuse to act. That is on purpose: a rule that is silently missing is worse.
- **Codex and Gemini CLI ask you to trust it.** Type `/hooks` in Codex. Gemini CLI asks whether you trust the folder. Once is enough, also when the items change.
- **OpenCode gets a small plugin**, `.opencode/plugins/gal.js`, that asks `gal`. At its first start with one, OpenCode loads some packages. That took two minutes here.
- **A refusal names its rule**, such as `deny connect, after read customers/*`, and the agent can tell you.

`gal apply` also takes over two things that need no `rules.gal`:

- **Your skills** in `.agents/skills` arrive at Claude Code, and Codex shows its model what they are for.
- **Your tool servers** in `.mcp.json` arrive at Codex. Write a key there as `${NAME}`: each computer then takes it from its own variables, and `gal` never copies one. A server with a key in the file itself doesn't go to Codex, and `gal apply` says what to write. Codex starts these servers as soon as you trust the project, without asking about each.

## What doesn't arrive

`gal apply` names each item that an agent can't follow, and why. The most common:

- **Only Claude Code asks a person here.** An `ask` that Codex's own rules can't say becomes a refusal, and so does every `ask` in Gemini CLI and OpenCode. Gemini CLI could ask. But when it runs by itself, as in `gemini -p`, it waits for an answer for ever, and it doesn't tell `gal` which of the two it is.
- **Codex sees a file only when a command names it**, where its sandbox can't close it: with `ask`, with more than 100 files, and in a rule that looks back. The same holds for web addresses.
- **A company can switch off a project's rules** in Claude Code (`allowManagedPermissionRulesOnly`). Claude Code doesn't say so. `gal scan` does.
- **`allow` in Codex, Gemini CLI and OpenCode.** They decide by themselves what they allow.
- **`allow` without an owner and a date.** Add [both](format.md#who-decided-and-until-when).
- **A check at the end in OpenCode.** It has no moment at which a program can refuse that.
- **A control whose program isn't there** refuses until the program is there.

## What it keeps

For rules that look back, such as `after`, `gal` keeps a list for each session in `~/.local/state/gal/history`, [in the same format](format.md#what-happened): names of files and commands, readable only for you. It is deleted after 30 days without a change, and nothing is sent anywhere.
