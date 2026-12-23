# gal lock

*Not part of GAL now. This says what the command did, for whoever takes it up again.*

Closes a file or a folder to your agents.

```
gal lock .env
gal lock private
gal lock private --remove     open it again
```

Run it in the project's main folder.

## What it does

It writes two small settings files, and keeps what is in them:

- `.claude/settings.json` for Claude Code: a rule for its file tools, and its own sandbox, so that the rule also holds for every command.
- `.codex/config.toml` for Codex: the same, in one block with a comment that says who wrote it.

There is no program of ours between you and your agent. You could write both files by hand.

It also stops each agent from changing the two files.

Commit them, and everybody who works on the project has the lock too.

## Before you use it

- **Your agents' programs can't read the file either.** If an agent starts your server and the server needs `.env`, it won't start. Start it yourself.
- **On Linux, Claude Code needs `bubblewrap` and `socat` for this.** Without them it doesn't start at all in this project, for anybody. `gal lock` stops and tells you when they aren't here. Tell your team before you commit: `sudo apt install bubblewrap socat`.
- **Codex reads a project's settings once you trust the project.** It asks when you start it there.
- **Git keeps what was committed.** If the file was ever committed, `git show` prints it. `gal lock` tells you. Take it out of the history and change the keys in it.

## What it refuses

A file that isn't there yet, a link, a path outside the project, and settings that would undo the lock. It says which one and changes nothing.
