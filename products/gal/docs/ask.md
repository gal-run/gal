# gal ask

Asks Claude Code for one thing, with a question that holds what this thing needs.

```
gal apply                                         # once, so that Claude Code follows your rules
gal ask "Add a test for src/price.js"             # one request
gal ask                                           # one request after another
gal ask --show "Add a test for src/price.js"      # show the question and send nothing
```

## Why

A model knows nothing about your project except what is in its question. So Claude Code sends the whole conversation again with each step, and all its own instructions and tools too. The tenth request carries the nine before it, whether it needs them or not.

`gal ask` starts from the other end. It asks what this request needs, and sends that.

In a session of 40 requests, Claude Code with the same small model read 9.1 times less this way and cost a third, and all 40 came out right both ways. In a single job of 24 files it read 2.3 times less. The longer the session, the larger the difference. These are our own runs, on projects that a program made. [The study](../../../research/agent-configuration/031-an-agent-made-of-queries/) has them all, with the ones that went worse.

## What is in a question

1. A few sentences that say what an agent is.
2. What is always in force: the items in `.agents/rules.gal` without a place, `CLAUDE.md` with the files of the project that it pulls in (a file from elsewhere is left out, and the question says so), your own `~/.claude/CLAUDE.md`, and one line for each skill of the project. If there is no `CLAUDE.md`, it takes `AGENTS.md`.
3. The rules for the places that you name, from `.agents/rules.gal` and from `.claude/rules`. If you name none, as in "make it faster", it takes the places that the last request changed, and [the parts of your project](#a-request-that-names-no-file) that the words of your request lead to. When the agent gets to another place, the rules for that place come then.
4. The names of the files beside them, and the text of the files that you name if they are short.
5. Your last requests, with what was written and answered, in 1,500 letters at most.
6. Your request.

### A request that names no file

"Prices are rounded in the wrong way" names no file, and an agent would begin to search. `gal ask` does that without asking a model. It takes your files apart where a function or a section begins, and compares the words of each part with those of your request, as search engines do. The likeliest parts go along whole, in 14 KB at most, with the names of some more. When 245 faults in GAL's own program were told in a few words each, the right part went along for 137 of them, and its name for 64 more. For the others the agent has to search, as before. It looks only into files that `git` would take.

### What stays out

It leaves out files whose name starts with a dot, files outside the project, and every file that a rule may refuse: yours in `.agents/rules.gal`, [your company's](company.md) and Claude Code's own `Read` rules. If a hook of yours checks what is read, no file is put in, because the hook would never see it. The same goes for options behind `--` that gal doesn't know. (It doesn't see the hooks of plugins.) If the agent needs more, it looks for it with its tools: Read, Edit, Write and Bash. A tool that your rules always refuse isn't offered.

`--show` prints all of it. If the second part is long, give its rules a place: a rule with a place is sent only when it is needed.

## When it asks again

Most steps of an agent hold no surprise: it knows what it will do next before it hears how the last step went. So the agent is told to answer with all steps at once. Claude Code carries them out one after another, with its permissions and hooks for each. The next question comes only if there is something new to hear:

- a step went wrong, or wasn't allowed,
- the agent wanted to see something first, or
- it came to a place with a rule that it hadn't heard yet.

If nothing of that happens, one question is enough, and the agent's own sentence for that case is the answer that you get. In 60 small requests this took 144 questions instead of 225 and cost 22% less. All of them were right both ways, and it took a tenth longer ([what was measured](../../../research/agent-configuration/031-an-agent-made-of-queries/README.md#what-went-into-the-product)).

Some things need a last word with the agent: a rule about [the end](format.md#check-the-work-at-the-end), a rule that depends on what happened before, a hook of yours after an action or at the end, a plugin. If you have one of them, there is one more question at the end, as in Claude Code itself.

It also thinks little at first (`--effort low`). If five questions didn't bring it to an end and the last one went wrong too, it begins anew and thinks more, with what it has tried in the question. If you say how much it should think, with `-- --effort high`, in your rules or in Claude Code's settings (`effortLevel`), it keeps to that.

## A request that takes long

Inside one request, too, Claude Code sends everything again with each step. Asking anew ends that, but a new question costs something as well: at list prices, storing it costs 12 times as much as reading it again. So `gal ask` lets Claude Code go on until reading again has cost as much as a new question would, and asks anew then: your request, one line for each step so far, and what the last three steps gave. That costs at most twice the best possible, and one step more. Short work is never interrupted.

The agent is told to say what it will need later. What it doesn't say and what isn't in a file is gone, and it has to look again.

## What it doesn't do

- **It switches no control off.** Claude Code's permissions, hooks, sandbox and the settings of your organization work as in every other session, and `gal follow` with them. That's why it asks you to run `gal apply` first. Only the guidance goes another way: `gal ask` starts Claude Code with the settings that it documents for leaving out its own instructions, `CLAUDE.md`, skills, tool servers and memory.
- **It allows nothing.** Claude Code asks its own permission rules. In this way of starting it, an action that would need your yes is refused. To allow changes to files: `gal ask "…" -- --permission-mode acceptEdits`. Everything after `--` goes to Claude Code.
- **It sends no tool servers and no helpers, and neither your personal skills nor what Claude Code remembered by itself.** For work that needs them, use Claude Code as before.
- **It doesn't know a long conversation.** It knows your last requests, and the files as they are now. If something matters for the next request and isn't in a file, say it again, or write it into `.agents/rules.gal`.
- **It works with Claude Code only.**

What you asked, what was written and what was answered stays on your computer, outside your project, in [the same format](format.md) as your rules. Only you can read it: `~/.local/state/gal/history/`.
