# 022. How many bits does a real instruction hold?

*Registered 23 December 2026, before any model was asked. The founder asked: "Did we dive deep enough to small enough scale of agent configurations?"*

## What was missing

[Study 020](../020-what-is-a-configuration-worth/) got down to one bit, on made-up decisions. Nobody has counted the bits of a real instruction. We had measured whole files.

## The idea

An instruction is worth what an agent couldn't have known without it. By the equation, a model that is right about a decision with probability P is missing m = -log2 P bits. So hide the instruction, let the model
guess what it says, and count. The share that it gets right without the text gives the bits that the text adds, on average, for this kind of decision and this model.

## The measurement

- **Where from.** The instruction files of the 782 public projects of [study 014](../014-how-does-it-reach-everyone/), as stored on 23 December 2026.
- **Which decisions.** Those with a closed choice, found by [written patterns](study/find.py) and not by a model: JavaScript package manager, Python tool, JavaScript test runner, indentation, quotes, line length. A
  project counts for a kind when its files name exactly one of the choices.
- **What the model gets**, in three steps:
  1. nothing: always the most common choice of the sample (counted, not asked);
  2. **name**: the project's name and main language;
  3. **files**: also the names of the files in its top folder. An agent sees them with its first command, so this is a part of what it can find itself.
- **Which models.** Claude Opus 5.6 in Claude Code and GPT-6.3 Astra in Codex, without tools. One answer for each decision, step and model, in batches of 45.
- **What is counted.** The share right with its 95% interval (Wilson), and the bits -log2 of it. An invalid batch is asked once more and then left out and reported. A choice outside the list counts as wrong.

The files' texts aren't sent to a model. The projects' names aren't published, only counts.

## What I expect

1. With the names of the files, both models are right about the package manager in at least 90%: less than 0.16 bits are left for the text.
2. Indentation, quotes and line length stay below 80% right: at least 0.32 bits are left.
3. For every kind, the file names help or change nothing: no kind is lower than with the name alone by more than its interval.
4. Over all decisions, a real instruction of these kinds holds less than one bit for these models.

## What would show that I'm wrong

If the models are right as often about style as about tools, then the difference between what can be found and what must be told doesn't show at this scale.

## What this can't show

- Open decisions, such as how a module is designed, have no list of choices, and they can hold many more bits.
- The patterns find what a text names, which can differ from what the project does.
- An agent can also open files. With their content it finds more, so these bits are an upper limit for what the text must add.
- The projects are public, and a model may remember some of the texts. Then it knows them, which is what we measure, but a private project would hold more bits.
