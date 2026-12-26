# GAL for your coding agent

A plugin with one skill. Ask why your agent ignores `AGENTS.md`, or how to keep it away from `.env`. It runs [`gal`](https://github.com/gal-run/gal/tree/main/products/gal), and tells you what it found.

**Claude Code**

```
claude plugin marketplace add gal-run/plugin
claude plugin install gal@gal-run
```

**Codex**

```
codex plugin marketplace add gal-run/plugin
codex plugin add gal@gal-run
```

**Gemini CLI**

```
gemini extensions install https://github.com/gal-run/plugin
```

Then ask, for example: *Why doesn't my agent follow our AGENTS.md?*

- **It holds no program.** The skill needs the command `gal`. If it isn't there, your agent says where the line that installs it stands. You run it.
- **It asks before it changes anything.** `gal scan` only reads.
- **It can't hold a rule by itself.** We tried it: a plugin that closes a file had no effect ([study 014](https://github.com/gal-run/gal/blob/main/research/agent-configuration/014-how-does-it-reach-everyone/README.md)). So `gal` writes the rule into your project, where it holds.
- **Nothing leaves your computer.** `gal` needs no account and counts nothing. When it asks a model, it asks your own agent.

## Three things to ask

- *Why doesn't my agent follow our AGENTS.md?*
- *Keep my agents from reading .env, and show me that it holds.*
- *Where did my agents' time and tokens go this week?*

## What `gal` reads, writes and sends

- **It reads**, on your computer, your instruction, skill and settings files. To suggest rules from what you refused, to show what a rule would have stopped, and to add up time and tokens, it also reads your agents' sessions there. The skill asks you first.
- **It writes** rules into your project, with the name of who decided them, and it changes your agents' own settings in that project, such as Claude Code's permissions and hooks. The skill shows you the change before it writes it.
- **It sends** nothing to us. When it asks a model about your lines, it asks your own agent. [PRIVACY.md](PRIVACY.md) says it in full.

## Help

The contact stands in our [privacy policy](https://gal.run/privacy). Report a security problem [privately](https://github.com/gal-run/gal/security/advisories/new). If a rule doesn't hold, `gal try` says which one, and `gal scan` says what doesn't arrive.

You can do all of it without the plugin: [start here](https://github.com/gal-run/gal/blob/main/products/gal/docs/start.md).

This repository is made by [a script](https://github.com/gal-run/gal/blob/main/products/gal/plugin/make.py). To change something, change it [there](https://github.com/gal-run/gal/tree/main/products/gal/plugin). Code and text: [Apache-2.0](LICENSE). The GAL name and the mark are ours, and no licence covers them.
