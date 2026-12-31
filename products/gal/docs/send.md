# gal send

Shows your team in the web app what arrives, what holds, and who decided it.

```
gal send
gal send --to https://gal.example.com
gal send --show               see what would go, and send nothing
gal send --keep               send it now, and again while your agents work here
gal send --stop               stop that
```

It sends:

- **What arrives:** the names of your files and the answers, as `gal scan --json` prints them, and the name of this computer. Where only part of `.agents/rules.gal` arrives, the items that don't are named by what they do, such as `deny read secrets/*`, without their words. An older service takes the report without the computer's name.
- **Who decided:** each rule that refuses, asks or allows, with its [owner and its date](format.md#who-decided-and-until-when).
- **What holds:** what the last [`gal try`](try.md) saw on this computer, for each rule and agent. If nobody has tried the rules here, it says so and sends nothing about them.
- **Who asks:** when each agent here last asked `gal`, how often it was refused something in the last 7 days, and when it worked without asking.
- **What was refused:** for the last 20 refusals of each agent, when it was and which rules refused, up to ten of them. Never the command, the file or what you asked for. The project's page lists them for all computers. Only what `gal` refused is in it, not what an agent's own settings refuse without it. An older service takes the report without them.
- **Whose rules:** if this computer follows [the rules of a company](company.md), their number, their last day, and what is wrong with them.

What holds, who decided and who asks go only if your project has a `.agents/rules.gal`. What holds is named as `gal try` shows it, so a `say` that was tried is in it. Every report holds what your computer calls itself. Set `GAL_COMPUTER` to give it another name. No other text of a file is sent. Names can say something too, so look at `gal send --show` first if that matters to you.

## Keep it up to date

`gal send --keep` once, and your team sees it as it is: while your agents work here, it goes out again by itself, every ten minutes at most. The agent doesn't wait for it. When it doesn't arrive, `gal scan` says why. `gal send --stop` ends it.

It remembers the address and the key in a file of your own in `~/.local/state/gal/keep`, which other people on this computer can't read. An agent that you let read your home folder can, so give it a key that may only do this.

## Does the agent ask at all?

A rule that needs `gal` counts only while the agent asks `gal`. If somebody takes that out of the agent's settings, nothing fails, and nothing says so. So `gal` compares two lists: its own, of when it was asked, and the one that Claude Code and Codex keep of each session. Where an agent did something and nobody asked `gal`, `gal scan` tells you, and your team's page too:

```
Claude Code worked here 5 minutes ago without asking gal about your rules.
  Run gal apply, and start Claude Code again.
```

Of the agents' lists, `gal` takes the names of tools and the times. It looks back 7 days, and not further than your last `gal apply`. Gemini CLI, Antigravity CLI and OpenCode are named with when they last asked, and not with what they did without it.

## Where to

`--to` names one address for all three. Without it:

| Name | For | Without it |
|---|---|---|
| `GAL_URL` | all three, if they have one address | this computer |
| `GAL_ENFORCEMENTS_URL` | what holds | `GAL_URL`, or `http://127.0.0.1:8412` |
| `GAL_GOVERNANCE_URL` | who decided | `GAL_URL`, or `http://127.0.0.1:8413` |
| `GAL_TOKEN` | the word that a service asks for, or [the key of your team](team.md#send-for-a-team) | none is sent |

Send again after a change or let your pipeline do it. Configurations keeps the latest report for each computer label and one for GitHub. Choose a distinct, non-sensitive `GAL_COMPUTER` label for each source. Two machines that use the same label replace each other's report. A report from an older `gal` has no label, and the next labeled report from a computer takes its place. In a pipeline, where `CI` is set, the label is `pipeline` unless you set `GAL_COMPUTER`, because every runner has a new name. The labels describe the source and do not verify its identity.

Open a project in Configurations to switch between reports. Its tests and decisions apply to the whole project. The service accepts up to 32 sources and 8 MiB of stored reports per project. If the next report exceeds either limit, the service returns `413` and keeps the previous reports. The other services still receive their requests and `gal send` exits with code 1.
