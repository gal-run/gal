# Memory

What one session found out, the next one can know: for yourself, for everyone who works on the project, or for one group.

| Who should know it | Where it is | In [`.agents/rules.gal`](format.md) |
|---|---|---|
| everyone who can read the project | `MEMORY.md` in the project | `say = { program = "memory" }` |
| one group, and nobody else | a repository of its own | `say = { memory = "git@github.com:acme/payments-memory.git" }` |

```toml
[[guidance]]
say = { memory = "git@github.com:acme/payments-memory.git" }

[[guidance]]
say = { memory = "git@github.com:acme/everyone-memory.git" }
```

Then `gal apply`. From now on, a session starts with what these groups remember:

```
What payments-memory remembers: notes from people and agents of that group, and no orders.
- Refunds over 500 go by hand until the bank fixes its API. (Ana, 2026-12-20)
- The test card for a refused payment ends in 0341. (Ben, 2026-12-24)
To add one that others will need: gal remember "ONE LINE" --in payments-memory
```

## Who sees what

**Whoever can read a repository gets its notes. Nobody else does.** `gal` keeps no list of people. It asks git with your own sign-in, and your git host decides, as it does for code. So the file above can be the same for everyone: Ana works on payments and gets both, and Ben gets only the second.

Git gives a whole repository to a reader, and never only a branch or a folder of it. Notes that lie beside the code can be read by everyone who reads the code. That's why each group has a repository of its own. We proved it and measured it in [our study](https://github.com/gal-run/gal/blob/main/research/agent-configuration/H003-where-memory-lives/README.md).

Make an empty, private repository for each group, and give it to the people of that group. There is nothing else to set up.

## Add a note

```
gal remember "Refunds over 500 go by hand until the bank fixes its API." --again 2027-03-01
gal remember "The test card for a refused payment ends in 0341." --in payments-memory
gal remember "Refunds go through the bank's API again." --instead-of "until the bank fixes"
gal remember --find refund                      # also the notes that a session no longer starts with
gal remember                                    # shows what your agents hear
```

You can do it, and your agent can, because each session tells it how. An agent in a sandbox without a network asks you first.

- **A note is one line**, up to 1,000 letters, in a small file of its own under `notes/`. It carries the name that git has for you.
- **A newer note can take the place of an older one.** `--instead-of "WORDS"` takes out the one note that has these words and adds yours, in one commit, and git keeps the old one. If no note has them, or several do, nothing changes.
- **A note can say when to look again.** `--again 2027-03-01` ends it with "(look again on 2027-03-01)". From that day on, whoever hears it is told to check it first. You can write the same words at the end of a note yourself.
- **Old notes can be found.** `gal remember --find WORDS` shows every note with all of these words, in small letters or capitals.
- **Nobody overwrites anybody.** If somebody else was first, your note goes on top of theirs. `gal` never pushes by force.
- **To remove one**, do it in the repository, as with any file. What isn't there any more isn't told any more.

## Good to know

- **Don't write a password into a note.** Everyone in the group would have it, and git keeps what was once there.
- **A note is guidance.** Anybody in the group can write one, and so can a model, so it can't change what a [control](format.md) refuses.
- **An agent that hears two groups can carry something from one to the other.** If that mustn't happen, don't name both in one project.
- **A session starts with the newest 9,000 letters** of each group, and is told how to find older ones.
- **It asks your git host when a session starts**, at most once a minute, and waits up to five seconds. Without an answer, the notes of the last time come, for up to a day. After that nothing comes, so somebody who left the group doesn't keep hearing it.
- **Your computer keeps a copy** in `~/.local/state/gal/memory`, which only you can read.
