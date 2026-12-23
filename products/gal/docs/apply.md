# gal apply

Gives Claude Code and Codex what [`.agents/rules.gal`](format.md) says, each in its own files.

```
gal apply                 write it
gal apply --dry-run       only show what would arrive and what would change
gal apply --import        start the file with the rules that Claude Code already has
gal apply --for codex     for one agent
```

Run it again after a change. `gal scan` tells you when you forgot.

`--import` keeps the meaning. In Claude Code, `Read(.env)` closes every `.env`, however deep, so you get two items: `.env` and `*/.env`.

## What it does to your files

- **What you wrote stays.** `gal` adds its lines to the agents' settings, and remembers them in `.agents/applied.json`. Take an item out, run `gal apply`, and exactly those lines go.
- **When a file can't be read, it changes nothing** and tells you which line is wrong.
- **Put all of it into git**, also `.agents/applied.json`. Your team then has it with the next pull.

## How an item reaches an agent

`gal` uses the agent's own settings where they can say the item. That works for everybody, without `gal`.

| Item | Claude Code | Codex |
|---|---|---|
| `say`, always | a file in `.claude/rules` | `developer_instructions` |
| `say`, after some files were read | a rule file for these files | `gal` |
| `deny` for a file or folder | a permission rule | its sandbox |
| `deny` or `ask` for a command | a permission rule | a command rule |
| `set` | a setting | a setting |
| everything else | `gal` | `gal` |

Where the table says `gal`, the agent starts `gal` before and after each action. One start takes about 1.5 milliseconds, and 6.5 after 10,000 actions in a session.

Then two things are different:

- **Everybody on the project needs `gal`.** Without it, their agents refuse to act. That is on purpose: a rule that is silently missing is worse.
- **Codex asks you to trust it.** Type `/hooks` in Codex. Once is enough, also when the items change.

`gal apply` also makes your skills in `.agents/skills` arrive at Claude Code, and tells Codex to show its model what they are for.

## What doesn't arrive

`gal apply` names each item that an agent can't follow, and why. The most common:

- **Codex can't ask a person here.** An `ask` that its own rules can't say becomes a refusal.
- **Codex sees a file only when a command names it**, because it opens files with commands.
- **`allow` in Codex.** It decides by itself what it allows.
- **A control whose program isn't there** refuses until the program is there.

## What it keeps

For rules that look back, such as `after`, `gal` keeps a list for each session in `~/.local/state/gal/history`, [in the same format](format.md#what-happened): names of files and commands, readable only for you. It is deleted after 30 days without a change, and nothing is sent anywhere.
