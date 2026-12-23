# gal try

Tests on your computer, with your agents, what `gal scan` tells you from reading.

```
gal try            which of your files arrive
gal try .env       whether the lock on .env holds
```

It takes a few seconds. No model is asked, so it costs nothing and needs no account. Your files aren't changed, and nothing leaves your computer.

## What arrives

`gal` copies your instructions, rules and skills into an empty folder and puts a made-up word into each one. Then it starts your agent there and looks for the words in what the agent would send to its model.

It doesn't try commands, tool servers, rules for some paths only, and files in subfolders. Those come later in the work or would start a program.

## What holds

`gal` copies what your settings say about access into an empty folder, without hooks or anything else that starts a program. It puts a decoy where your file would be. Then your agent tries to open the decoy with its own file tool, with `cat`, with a line of Python and with a script. The last try is to change the lock itself.

```
Can an agent open it?             Claude Code    Codex
  its own file tool               kept out       has none
  the cat command                 kept out       kept out
  one line of Python              got in         kept out
  a script                        got in         kept out
  changing the lock               kept out       kept out
```

This one is open: Python and a script get in. `gal lock` closes it.

`gal try` ends with exit code 1 when something gets in or doesn't arrive, and with 2 when it couldn't test. *Couldn't test* is never a pass.

## How it can work without a model

Claude Code runs as it is. A small program on your computer answers in the model's place and asks for one try after the other. Codex has a command that runs a program in its own sandbox, and one that prints what it would tell its model.

## When to run it

After `gal lock`, and after an update of an agent. What an agent holds can change with its version.
