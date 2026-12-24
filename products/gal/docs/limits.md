# What it can't do

- **"Arrives" isn't "is followed".** An agent can read your advice and do something else. That is true for all guidance.
- **A control isn't a wall.** `gal apply` carries your rules to the agent. A rule about files stops the agent's own tools and commands that name the file. A rule about a command sees each command in a line. `gal` reads the text of a line and doesn't run it, so a command can still hide what it does, such as in a script that the agent wrote. Where `gal` can't tell, your rule counts: with a rule on changing one file, `rm "$F"` doesn't run, unless the line itself says what `$F` is. So it will sometimes refuse something harmless, and the agent can write it more plainly. For `gal`'s own files, such as `.agents/rules.gal`, it is the other way round: only a command that names one of them is stopped, or one that speaks of them and hides what it does, because you didn't write a rule about them. In Claude Code, that is so once `gal` carries one of your rules there. Before, Claude Code asks only when its own tool changes them. What `git pull` or another branch changes doesn't count. Where an agent has a rule of its own for this, the agent reads the line and not `gal`. What must never happen needs a place where the agent can't go: another computer, or a key that it doesn't have.
- **A check at the end sees what is there at the end.** It doesn't see what happened on the way: a file that was read, or something that was sent. And what the agent commits or pushes before the end is out already. Put a rule on that command too.
- **Scripts, in Claude Code.** Codex runs every command in a sandbox, and `gal` closes your files there. Claude Code has a sandbox too, but it is off until you turn it on: `"sandbox": {"enabled": true}` in `.claude/settings.json`. Then the same rules hold for scripts too, as long as nobody lets a command run outside it. Its maker says that it [isn't a security boundary](https://code.claude.com/docs/en/sandboxing).
- **Git keeps what was committed.** A rule that closes `.env` closes the file, and not what git has of it. In [our test](https://github.com/gal-run/gal/tree/cc446669b445e3f5bf71564ba357581ee3d9d129/products/enforcement), `git show` still printed a committed file in Claude Code and in Codex. So take a secret out of the history, and change it.
- **An agent with a shell can delete what `gal` remembers.** A rule with `after` needs the list of the session. If the list alone is gone or shorter, `gal` refuses everything until a new session. If somebody deletes all that `gal` noted about the session, it looks new.
- **`gal apply` writes for Claude Code, Codex, Gemini CLI and OpenCode.** The other agents get `AGENTS.md` and your skills.
- **A try breaks a rule in the ways that it knows.** `gal try` opens a file with the agent's own tool, a command and a script, and calls a stand-in program. A rule that held can still be broken in another way. It doesn't try what a program of the project or another agent decides, or what a rule changes.
- **Another agent can miss something.** With `judge`, a model looks at the work, and the agent that did the work wrote what it reads. It can be wrong in both directions. A rule that it decides adds to your other rules, and takes the place of none.
- **`gal suggest` shows that a rule does what it says, and not that it says what you meant.** It tries each proposal on some actions, and there are more.
- **`gal check` sees files, and not how they came about.** What an agent read, ran or sent isn't in a change.
- **An owner is a name in a file.** `gal` doesn't check that this person decided it. Whoever reviews a change of `.agents/rules.gal` does.
- **`gal try` knows the project's rules, and not those of a company.** What `gal join` puts into an agent we tested with the four agents ourselves.
- **Codex sometimes doesn't start when a rule closes a pattern such as `*.pem`.** Its own sandbox then says `failed to enumerate unreadable glob paths`. We saw it once in 18 runs of the same test, with Codex 0.179.0. Starting it again helps.
- **`gal join` writes into the home folder.** If you told an agent to keep its settings elsewhere, with `CLAUDE_CONFIG_DIR` or `CODEX_HOME`, it doesn't see them.
- **`gal scan` starts nothing.** It knows the agents' documentation of 14 December 2026, and what we saw in Claude Code 2.1.357, Codex 0.179.0, Gemini CLI 0.74.1 and OpenCode 1.19.6. Agents change every week.
- **It finds a misspelled setting only when the name is close to a documented one.** `codex doctor` finds all of them for Codex.
- **It reads your company's settings only where they lie as files on your computer.** Some companies send them in other ways.
- **It reads the project, not your own settings.** If you raised Codex's limit for yourself, the scan still says that a long file is cut. It is, for everybody else.
- **It looks at the start of a session, in the project's main folder.** Some agents read more files later, when they work in a subfolder.
- **Tested on Linux (x86_64) and on a Mac with Apple silicon.** On Windows it runs inside WSL, and it sees the agents that run there.

## Why we built it this way

Each part comes from a study with its own protocol, data and limits. The [main paper](https://github.com/gal-run/gal/blob/main/research/agent-configuration/papers/agent-configuration.md) puts them together.
