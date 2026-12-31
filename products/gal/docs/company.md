# Rules for a whole company

Some rules hold in every project: a folder with keys that nobody opens, a question before customer data leaves the computer. Write them once, sign them, and give them to every computer.

```
gal sign company-rules.gal --as Acme --until 2027-03-01
gal join https://acme.example/company.gal --key KEY
```

The first command is for whoever decides. The second runs once on each computer, by hand or with the tool that sets up your computers. After that nobody has to do anything: when a session starts, `gal` looks for new rules, at most once an hour.

## Sign

`gal sign` takes a file [in the usual form](format.md) and writes `company.gal`. It is the same text with two lines above it, and a line for each program that it [brings](#rules-that-a-program-decides):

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

They can't allow anything. So joining never makes a project looser, and nobody has to check that first. They also can't change a setting. `gal sign` says so when one of them does.

## Rules that a program decides

A rule can name a program, to decide, to add a text or to run after an action, such as `decide = { program = "claims" }` at the end of the work. Put the program in a folder `programs` beside your rules, as `programs/claims`. `gal sign` puts it into the signed file, with its checksum. It takes each one from that folder, or from a signed file that nobody changed since:

```toml
# gal set 2 of Acme until 2027-03-01
# signed kXb0…
# gal program claims sha256:8f3b… IyEvYmluL3No…
[[control]]
on = { effect = "finish" }
decide = { program = "claims" }

[end]
```

A program runs on each computer with the rights of whoever works there. So no computer takes one without a yes:

```
gal join https://acme.example/company.gal --key KEY --programs
```

Without `--programs`, `gal join` shows what each program says, and takes nothing. The yes counts for the programs of later rules too. Rules that bring a program to a computer that never said yes wait there, and `gal join` says so.

- A company's rules start only the programs that came with them, never one of the project.
- Each computer keeps them in its own folder, and `gal` compares each, byte for byte, before anything goes through and again before it starts one. If one was changed or is gone, the agent asks or refuses everything, and `gal join` says which program it is.
- Together they can have at most 500,000 bytes. A program that needs more should start one that is installed already.
- A program sees the project that somebody works in. Don't let it run anything that lies there, or a stranger's project could run what it likes.

A project's own `.agents/rules.gal` stays as it is and counts beside them. The stricter one decides.

## Join

`gal join` puts one small entry into the settings of each agent that is installed: Claude Code, Codex, Gemini CLI, Antigravity CLI and OpenCode. It finds them by their folder in your home folder or by their program on your `PATH`, so also one that nobody has started yet. With none installed, it says so and changes nothing. With it, the agent asks `gal` before and after each action. Everything else in these files stays.

| | |
|---|---|
| `gal join` | whose rules this computer follows, until when and in which agents |
| `gal join company.gal` | takes them from a file. Then `gal` can't look for new ones by itself |
| `gal join company.gal --programs` | takes rules that [bring programs](#rules-that-a-program-decides) |
| `gal join --leave` | takes them out again |
| `gal try --company` | [breaks each of them on purpose](try.md), and shows which ones hold in your agents |

In Codex, type `/hooks` once and trust it.

**In a CI job** nobody can type that. Give the rules to [everyone on the machine](#for-everyone-on-a-computer) instead. In GitHub Actions one step does it, before the agent runs:

```yaml
- uses: actions/checkout@v4   # if the rules are a file in your repository
- uses: gal-run/gal/products/gal/action@v0.10.0
  with:
    rules: company.gal   # or its https address
    key: KEY
```

The step installs `gal` where only an administrator can write, gives the rules to every agent on the runner, and fails the job if they aren't signed with your key. On a runner of your own they stay after the job. GitHub's runners give a job `sudo` without a password, so take the rules there as a guard on the agent, not as a wall around the job. We tried the step with a local runner set up like GitHub's Ubuntu ones, not yet on GitHub or on a Mac.

Elsewhere, install `gal` [for everyone](#for-everyone-on-a-computer) and run `sudo gal join company.gal --key KEY --everyone`. We haven't tried this with agents in their makers' clouds.

`gal send` tells your team which number a computer has. The web app shows it on the Configurations page, under Computers: where the newest rules count, where they are old, and which computer nobody has heard of for a week.

## For everyone on a computer

With `gal join`, each person follows the rules, and can take them out. An administrator can give them to everyone instead:

```
sudo gal join https://acme.example/company.gal --key KEY --everyone
```

The makers of the agents keep a folder for what administrators say, and this writes there. Nobody has to run anything in their own account, and Codex asks nobody to trust it.

| Agent | On Linux | Can a person switch it off? |
|---|---|---|
| Claude Code | `/etc/claude-code/managed-settings.d/50-gal.json` | no, also not with `disableAllHooks` |
| Codex | `/etc/codex/requirements.toml` | no, also not with `features.hooks` |
| Gemini CLI | `/etc/gemini-cli/settings.json` | yes: Gemini CLI lets a person switch programs off, or read another file |
| OpenCode | `/etc/opencode/opencode.json` | we know of no setting that does |

Antigravity CLI reads no file of an administrator. There the rules hold only after each person ran `gal join`, and can be left again.

On a Mac these folders lie in `/Library/Application Support`. The rules and your key lie in `/etc/gal`, on a Mac in `/Library/Application Support/GAL`. We tried all four agents on Linux with switched-off programs, and not yet on a Mac.

- **`gal` has to lie where only an administrator can write**, such as `/usr/local/bin`. Otherwise somebody could put another program in its place, and `gal join` says so. Some computers let others write to that folder, GitHub's Ubuntu runners for one. There `gal` gets a folder of its own, `/usr/libexec/gal` (on a Mac `/usr/local/gal`): `curl -fsSL https://raw.githubusercontent.com/gal-run/gal/main/products/gal/release/install.sh | sudo env GAL_DIR=/usr/libexec/gal sh`, and then `sudo /usr/libexec/gal/gal join …`.
- **If one of these files is there already**, `gal` changes nothing in it and shows you what to add.
- **New rules** arrive as before. A session keeps newer ones in the person's home folder, and takes them only with the key from the administrator's folder. If a person deletes them there, the administrator's own copy counts until the next look. Run the command again from time to time, so that this copy isn't old.
- **If the maker's server or your device management sends settings too**, Claude Code may leave these files out. `gal try --company` shows whether the rules hold.
- `sudo gal join --leave --everyone` takes them out again.

Whoever is an administrator on their own computer can undo all of this. And a rule about `~/` means the home folder that the agent was started with, so somebody who starts it with another `HOME` gets around that one. The web app shows when a computer stops sending.

## When something is wrong

`gal` checks the signature first, then the last day, then the number, and then each program. If one of them is wrong, or the file is gone, it follows none of the rules. Then Claude Code asks you before every action, and the other agents refuse, because a program can't make them ask. At the end of its work, an agent that can be held there hears once why it isn't done. Only a person can repair this, so after that it may end. `gal join` says what is wrong.

If your server doesn't answer, nothing changes: the rules on the computer count until their last day.

Before an agent changes these files, `gal` asks, also where a link leads to them. It asks too before an agent writes a file that can switch programs off, such as the project's `.claude/settings.json`, because then nobody asks for the rules. `gal join` and `gal send` say when somebody did that. [A script can hide such a change](limits.md), as with every rule. A person can take the rules out: they lie in their own home folder, and the web app shows it when a computer stops sending. What no person should be able to change, [an administrator gives to everyone](#for-everyone-on-a-computer).

It rests on question [014](https://github.com/gal-run/gal/blob/main/research/agent-configuration/014-how-does-it-reach-everyone/README.md) and on Theorems 11 and 12 of the paper on governance.
