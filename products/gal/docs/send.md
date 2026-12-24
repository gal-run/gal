# gal send

Shows your team in the web app what arrives, what holds, and who decided it.

```
gal send
gal send --to https://gal.example.com
gal send --show               see what would go, and send nothing
```

It sends:

- **What arrives:** the names of your files and the answers, as `gal scan --json` prints them.
- **Who decided:** each rule that refuses, asks or allows, with its [owner and its date](format.md#who-decided-and-until-when).
- **What holds:** what the last [`gal try`](try.md) saw on this computer, for each rule and agent. If nobody has tried the rules here, it says so and sends nothing about them.
- **Whose rules:** if this computer follows [the rules of a company](company.md), their number, their last day, and what is wrong with them.

The middle two go only if your project has a `.agents/rules.gal`. What holds is named as `gal try` shows it, so a `say` that was tried is in it. Both hold what your computer calls itself. Set `GAL_COMPUTER` to give it another name. No other text of a file is sent. Names can say something too, so look at `gal send --show` first if that matters to you.

## Where to

`--to` names one address for all three. Without it:

| Name | For | Without it |
|---|---|---|
| `GAL_URL` | all three, if they have one address | this computer |
| `GAL_ENFORCEMENTS_URL` | what holds | `GAL_URL`, or `http://127.0.0.1:8412` |
| `GAL_GOVERNANCE_URL` | who decided | `GAL_URL`, or `http://127.0.0.1:8413` |
| `GAL_TOKEN` | the word that a service asks for, or [the key of your team](team.md#send-for-a-team) | none is sent |

Send it again after a change, or let your pipeline do it: the newest report takes the place of the one before. What one service doesn't take doesn't hold back the others, and `gal send` ends with exit code 1.
