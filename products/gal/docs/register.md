# Your risk register

Somebody in your company decides about risks: which one is taken, which one isn't, who answers for it, and until when. That stands in a register, in a table or in a system for governance, risk and compliance. GAL carries such a decision to your agents, and carries back whether it holds.

## From a decision to a rule

```
gal suggest --from risks.csv
gal suggest --from https://risks.example.com/api/applied-controls/
gal suggest --take 1,3
```

`gal` reads a table (CSV), JSON, or a plan of actions in [OSCAL](https://pages.nist.gov/OSCAL/), the format of NIST. Of each decision it takes four things:

| It takes | From the first of these that is there |
|---|---|
| the number | `ref`, `ref_id`, `id`, `uuid` |
| the words | `decision`, `text`, `treatment`, or the name with what stands under it (`statement`, `description`) |
| the owner | `owner`, `owners`, `approver` |
| the last day | `until`, `expiry_date`, `expires`, `valid_until`, `deadline` |

Then it goes on as [`gal suggest`](suggest.md) does with your own lines: a model proposes, `gal` tries each proposal on purpose, and you take what you want. The words of the decisions go to that model. A decision whose last day is over is left out. What you take keeps its number, its owner and its last day:

```toml
# risks.csv: R-12: Agents don't read customer data.
[[control]]
on = { effect = "read", target = "exports/*" }
decide = "deny"
owner = "Dana"
until = "2027-06-30"
ref = "R-12"
```

You can also write `ref` yourself, beside [`owner` and `until`](format.md#who-decided-and-until-when). Several rules can have the same number, and then all of them carry that decision.

If your register needs a key to be read, put it into `GAL_REGISTER_TOKEN`. It goes only to the address that you name, and only over HTTPS. A key with its kind before it, such as `Token abc`, is sent as it is. Without a kind, it goes as a `Bearer`.

## And back: does it hold?

[`gal send`](send.md) brings the numbers to [your team's services](service.md). There, the compliance API puts two things together: who decided, and what [`gal try`](try.md) saw when it broke the rules on purpose. For each number, the answer is one of three:

| Answer | When |
|---|---|
| it holds | every rule with this number was seen to hold, on every computer that sent something |
| it doesn't hold | a rule was seen not to hold, or only partly, or the decision's last day is over |
| not known | nobody has tried it in every agent that works with these rules, the try is too old, the rules have changed since, or an agent worked without asking `gal` |

"Not known" is never shown as "it holds". That is the point of it: a file with a rule in it is no evidence.

On the page of a project, **Evidence for your risk register** gives you all of this as a file. The same comes from `GET /v1/evidence/{project}`. It is an assessment result in OSCAL 1.2.3. OSCAL knows only `satisfied` and `not-satisfied`, so what isn't known is `not-satisfied` there, with the reason `other` and the words why. Each observation says when it was made, and when it stops counting.

## CISO Assistant

If you run [CISO Assistant](https://github.com/intuitem/ciso-assistant-community), the evidence can go there by itself. Give the compliance API these:

| Name | For |
|---|---|
| `GAL_CISO_URL` | its address, such as `https://risks.example.com` |
| `GAL_CISO_TOKEN_FILE` | a file with a personal access token. Let it belong to a user who can read controls, and add and change evidence, and nothing more |
| `GAL_CISO_TEAM` | with a [sign-in](team.md): whose projects go there, as the number of your organization at GitHub with an `o` before it, such as `o12345` |

The number of a decision is the reference of an applied control there. That control gets one evidence, `GAL: shop, R-12`. When something is different, it gets a new revision, with the answer in words and the file. It looks every hour, and once a week a revision comes in any case, so you see that somebody still looks.

It changes nothing else: no control, no status, no date. Whether the evidence is good enough is for a person to say.

We built this after the public source of CISO Assistant 4.5.0 and tried it against a stand-in that answers in the same way, not yet against a running one. If yours answers differently, the log of the compliance API says how.
