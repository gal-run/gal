# gal check

Checks a change against your rules, before it is merged.

For optional advice on a question that requires judgement, see [gal eval and gal review](eval.md). The two commands leave this check independent.

```
gal check                          # what you changed since your last commit
gal check --since origin/main      # everything on your branch
```

The rules in [`.agents/rules.gal`](format.md) hold where an agent follows them. A change can come from somewhere else: from a person, from an agent that `gal` doesn't know, or from a computer without `gal`. All of them pass one place, and that is where it is merged. The same file holds there too, so you don't write your rules twice.

```
$ gal check --since origin/main
acme-shop: 3 files changed

Against the rules
  vendor/lib.js: Don't edit vendor/. Make the change in the repository it comes from.

A person has to say yes to this
  prices.json: Dana decides prices.

4 rules hold. 2 are about what an agent does, and a change doesn't show that.
```

It ends with exit code 0 when all is well, with 1 when something is against a rule or needs a person's yes, and with 2 when something couldn't be checked.

## In a pipeline

```yaml
- run: git fetch origin main
- run: gal check --since origin/main --reviewed
```

- Get the project with its history. With only the last commit, git can't say where your branch began, and `gal check` ends with 2.
- `--reviewed` says that a person looks at every change here anyway. Then what needs a person's yes is shown and doesn't stop the change. Leave it out where nobody looks.
- A rule that starts a program of yours, such as `decide = { program = "tests" }`, starts it here too. So run it only where you would run the tests of this change.

## What it looks at

- **A rule about `write`** looks at each file that was changed, and with a `text` only at the lines that are new. What was there before isn't this change's fault.
- **A rule about `finish`** looks at the changed files as they are now, all of each.
- **A rule about running, reading or connecting** is about what an agent does. A change doesn't show that, and `gal check` says how many of these there are.
- **A change can't choose its rules.** The rules from before the change count as well as those in it and those that came into the other branch since, and the strictest wins. Whoever changes the rules themselves needs a person's yes.
