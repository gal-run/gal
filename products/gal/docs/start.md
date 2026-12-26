# Start here

You write things down for your coding agents: instructions, skills, settings. That works only when it arrives. Claude Code reads `CLAUDE.md`, and Codex reads `AGENTS.md`. When both files are there, Claude Code skips `AGENTS.md` and says nothing.

`gal` shows what arrives, and tells you what to do.

## Install

```
curl -fsSL https://raw.githubusercontent.com/gal-run/gal/main/products/gal/release/install.sh | sh
```

It puts one program, `gal`, into `~/.local/bin`, for you alone. It works on Linux and on a Mac, and on Windows inside [WSL](https://learn.microsoft.com/windows/wsl/install). The [script](https://github.com/gal-run/gal/blob/main/products/gal/release/install.sh) is short, and it holds the sum of each program: a file that isn't the one we built isn't installed. Run it again for a newer version.

To leave, run `gal apply --remove` in each project where you ran `gal apply`: it takes out what `gal` wrote, and nothing of yours. Then delete `~/.local/bin/gal`.

To build it yourself you need [Rust](https://rustup.rs). In a copy of the repository: `cd products/gal/cli && cargo install --locked --path .`. The programs that we hand out come from [this script](https://github.com/gal-run/gal/blob/main/products/gal/release/build.sh), and it gives you the same bytes.

## Look at your project

```
cd your-project
gal scan
```

The table shows what arrives at each of your agents. Below it is what to fix, most often with a command to type. Run it again after a fix.

## Write it once

Each agent has its own files for the same things. With `.agents/rules.gal` you write them once:

```toml
[[guidance]]
say = "Use pnpm, not npm."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[end]
```

```
gal apply
```

Now your agents know the first, and none of them can read the folder `secrets` with its own tools. [What else you can write](format.md), and [what happens to your files](apply.md).

See whether it holds:

```
gal try
```

It breaks each rule on purpose, in your own agents and in a copy of your project, and shows which ones held. No model is asked. [How it works](try.md).

And see whether it would be in the way:

```
gal try --past
```

It asks your rules about what your agents did here in the last 7 days, and shows [what they would have stopped](try.md#what-a-rule-would-have-stopped).

## Start from what you have

You have written lines for your agents already. `gal suggest` reads them, and shows which ones can hold as rules. You take those that say what you meant:

```
gal suggest
gal suggest --take 1,3 --owner Dana
```

[How it works](suggest.md). Nothing written yet? `gal suggest --usual` shows [ready rules](suggest.md#ready-rules) that fit what is in your project, without a model.

The same rules can hold for every change before it is merged, whoever made it: [`gal check`](check.md).

## Ask your agent to do it

You can also ask your agent, for example why it doesn't follow your `AGENTS.md`, or how to keep it away from `.env`. A small [plugin](https://github.com/gal-run/plugin) tells it how: it runs `gal`, shows you what it found, and asks before it changes something. In Claude Code:

```
claude plugin marketplace add gal-run/plugin
claude plugin install gal@gal-run
```

Codex and Gemini CLI [take it too](https://github.com/gal-run/plugin). The plugin holds no program, so it needs `gal` on your computer.

## What to write

Write what you decided and nobody could work out: a naming rule, a choice of library, a folder to leave alone. What an agent finds in the code by itself doesn't need a line. [Here is why](https://github.com/gal-run/gal/blob/main/research/agent-configuration/020-what-is-a-configuration-worth/README.md).

## What it changes

`gal scan` changes nothing in your project. `gal apply` writes, and shows you first what it would write with `--dry-run`. `gal try` starts your agents in an empty copy. `gal suggest` asks the agent that you use, as your agent does itself. Nothing else is sent anywhere until you run `gal send`.
