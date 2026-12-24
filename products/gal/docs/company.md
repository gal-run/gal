# Rules for a whole company

Some rules hold in every project: a folder with keys that nobody opens, a question before customer data leaves the computer. Write them once, sign them, and give them to every computer.

```
gal sign company-rules.gal --as Acme --until 2027-03-01
gal join https://acme.example/company.gal --key KEY
```

The first command is for whoever decides. The second runs once on each computer, by hand or with the tool that sets up your computers. After that nobody has to do anything: when a session starts, `gal` looks for new rules, at most once an hour.

## Sign

`gal sign` takes a file [in the usual form](format.md) and writes `company.gal`. It is the same text with two lines above it:

```toml
# gal set 1 of Acme until 2027-03-01
# signed kXb0…
[[control]]
on = { effect = "read", target = "~/.ssh/*" }
decide = "deny"
owner = "Dana"

[end]
```

Put it where your computers can read it: on a web server, or in a repository. It isn't secret, and who changes it breaks the signature.

- **The key** is made the first time, in `~/.config/gal/signing.key`. Who has this file can give rules to all of your computers, so keep it as you keep a password. `gal sign` prints the other half of it, the one that computers need for `--key`.
- **The number** goes up by one each time. A computer that has had number 7 never takes number 6 again.
- **The last day** is yours to choose. After it the rules don't count any more, and agents ask a person about everything. Sign the next ones before that.

## What such rules can say

They can **refuse, ask and tell** ([`deny`, `ask` and `say`](format.md)), also with `after`, with `events` and [at the end of the work](format.md#check-the-work-at-the-end). `~/` is the person's home folder, and every other place is one in the project. A project in the home folder has both names, and a rule holds for both.

They can't allow anything. So joining never makes a project looser, and nobody has to check that first. They also can't name a program or change a setting, because only the rules are sent. `gal sign` says so when one of them does.

A project's own `.agents/rules.gal` stays as it is and counts beside them. The stricter one decides.

## Join

`gal join` puts one small entry into the settings of each agent that it finds in the home folder: Claude Code, Codex, Gemini CLI and OpenCode. With it, the agent asks `gal` before and after each action. Everything else in these files stays.

| | |
|---|---|
| `gal join` | whose rules this computer follows, until when and in which agents |
| `gal join company.gal` | takes them from a file. Then `gal` can't look for new ones by itself |
| `gal join --leave` | takes them out again |

In Codex, type `/hooks` once and trust it.

`gal send` tells your team which number a computer has. The web app shows it under Computers: where the newest rules count, where they are old, and which computer nobody has heard of for a week.

## When something is wrong

`gal` checks the signature first, then the last day, then the number. If one of them is wrong, or the file is gone, it doesn't read the rules at all. Then Claude Code asks you before every action, and the other three refuse, because a program can't make them ask. `gal join` says what is wrong.

If your server doesn't answer, nothing changes: the rules on the computer count until their last day.

Before an agent changes these files, `gal` asks, also where a link leads to them. It asks too before an agent writes a file that can switch programs off, such as the project's `.claude/settings.json`, because then nobody asks for the rules. `gal join` and `gal send` say when somebody did that. [A script can hide such a change](limits.md), as with every rule. A person can take the rules out: they lie in their own home folder, and the web app shows it when a computer stops sending. What nobody on a computer should be able to change needs the settings that the agents' makers have for administrators.

It rests on question [014](https://github.com/gal-run/gal/blob/main/research/agent-configuration/014-how-does-it-reach-everyone/README.md) and on Theorems 11 and 12 of the paper on governance.
