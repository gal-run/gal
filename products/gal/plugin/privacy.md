# Privacy: the GAL plugin and the `gal` command

GAL Runtime, 26 December 2026. This is about the plugin in this repository and the open-source command `gal` that its skill runs. Our hosted services have [their own policy](https://gal.run/privacy).

**The plugin** holds no program and no server. It collects nothing.

**The command** runs on your computer. It needs no account, and it counts nothing.

## What it reads

Your instruction, skill, settings and rule files. `gal suggest`, `gal try --past`, `gal time`, `gal ask` and `gal export` also read your agents' sessions on your computer. The skill asks you before it runs one that does.

## What it writes

Rules in your project, in `.agents/rules.gal`, with the name that you give as their owner. `gal apply` also writes your agents' own files in that project, such as Claude Code's permission settings and hooks. `gal apply --dry-run` shows the change first. `gal apply --remove` takes it out again.

## What leaves your computer

Nothing goes to GAL. These are the cases in which something leaves your computer, each only when you run it:

- `gal suggest` (without `--usual`, `--take` or `--from`) and `gal suggest --conflicts` send your instruction files or their lines, the names of files and the commands of your project to the model of your own agent, as your agent does itself. That provider's terms apply.
- `gal ask` sends your request to Claude Code, with what it needs from your rules, your lines and what happened before. The skill doesn't use it.
- If your rules name a group's notes (`gal remember`), `gal` reads and writes that git repository, also when an agent starts.
- `gal send` sends a report to a server that you name. The skill doesn't use it.
- `gal join`, and `gal suggest --from` with a web address, fetch what you name.
- The line that installs `gal` downloads it from GitHub.

`gal try` sends nothing: it runs your agents with a script in the place of the model, in a copy that it throws away.

## Keeping and deleting

We keep nothing, because we receive nothing. What `gal` wrote stays on your computer until you take it out.

## Questions

The contact stands in [our privacy policy](https://gal.run/privacy).
