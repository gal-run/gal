# Run it for your team

Three small services keep what `gal send` brings, a fourth puts it together for [your risk register](register.md), and the web app shows it. All of it runs on your own computer or server, with every feature, for free.

```
cd products/gal
make run
```

Then open http://127.0.0.1:3000. You need Rust 1.88, Go 1.26 and Node 24. For a team, [Docker is enough](server.md).

| Service | It answers |
|---|---|
| Configurations API | Does it arrive? |
| Enforcements API | Does it hold? |
| Governance API | Who decided it, until when, and what changed? |
| Compliance API | Does what was decided in your risk register hold? |

## Settings

| Name | For | Without it |
|---|---|---|
| `GAL_ADDR` | where a service listens | `127.0.0.1` with port 8411, 8412, 8413 or 8416, only for this computer |
| `GAL_DATA` | the folder for what they keep | `~/.local/share/gal` |
| `GAL_TOKEN` | the word that everybody needs who reads or sends reports | needed as soon as others can reach a service |
| `GAL_DAYS` | for how many days a try counts, and what a computer said about your company's rules | 7 |
| `GAL_API_URL` | where the web app finds the services, if they have one address | `http://127.0.0.1:8411` for the first |
| `GAL_ENFORCEMENTS_URL`, `GAL_GOVERNANCE_URL`, `GAL_COMPLIANCE_URL` | where it finds the others. The compliance API needs the first two as well | `GAL_API_URL`, or ports 8412, 8413 and 8416 of this computer |
| `PORT` | where the web app listens, only for this computer | `3000` |
| `GAL_WEB_HOST` | the name under which your team opens the web app | only `localhost` |

The services speak plain HTTP. For a team, put them behind something that adds HTTPS. Their paths differ, so one address can lead to all of them. Without more, everybody who reaches the web app sees everything in it. So let only your team reach it, or let people [sign in with GitHub](team.md).

## Configurations API

| Request | What you get |
|---|---|
| `GET /v1/projects` | every project, those with most to fix first |
| `GET /v1/projects/{name}` | the latest report and, when present, reports from other sources in `others` |
| `PUT /v1/projects/{name}` | stores a `gal scan --json` report with an optional `computer` label |
| `GET /v1/computers` | every computer with [your company's rules](company.md): which number it has, and whether the newest ones count there |
| `PUT /v1/computers/{computer}` | stores what a computer says about them |
| `GET /v1/agents` | what the documentation of 27 agents says |
| `GET /v1/studies/{table}` | the tables of our studies: `parts`, `compose`, `portable`, `standards`, `reach`, `loading`, `followed` |

```
gal scan --json | curl -X PUT --data-binary @- http://127.0.0.1:8411/v1/projects/shop
```

## Enforcements API

| Request | What you get |
|---|---|
| `GET /v1/proofs` | every project: how many rules hold, don't hold, or aren't known, on all its computers |
| `GET /v1/proofs/{project}` | each rule, on each computer, in each agent |
| `PUT /v1/proofs/{project}/{computer}` | stores what the last `gal try` saw there |

It says `holds` only if a try saw the rule hold, with the rules as they are now, in the last seven days. Everything else is `not known`, and it says why: nobody tried it, the rules have changed, or the try is too old. That a file is in its place says nothing. The seven days are chosen, not measured.

## Governance API

| Request | What you get |
|---|---|
| `GET /v1/decisions` | every project: how many decisions have ended, end within 30 days, or have no owner |
| `GET /v1/decisions/{project}` | each decision with its owner, its date and what it answers today, and all changes |
| `PUT /v1/decisions/{project}` | stores the decisions of a project, and writes down what changed |

The newest report counts, whichever computer sent it. So let one place send it, such as the pipeline of your main branch.

Each change is one line in a record. The web app marks those that make something looser: a refusal that goes or ends sooner, or a permission that comes or lasts longer. A seal covers each line and all lines before it. If somebody changes a line later or takes one out of the middle, the web app says so. It can't see that the newest lines were cut off, or that somebody with the folder in hand wrote the whole record anew.

## Compliance API

| Request | What you get |
|---|---|
| `GET /v1/evidence/{project}` | whether each decision with a number holds, as assessment results of OSCAL 1.2.3 |

It keeps no copy of what the others know. It can also bring this [to CISO Assistant](register.md#ciso-assistant).

## What they keep

Configurations keeps [one report per source](send.md) for each project. Older files without source labels remain readable. Back up the data directory before upgrading. Older writers replace the entire project file and can discard reports from other sources. Avoid mixing service versions that write to the same directory.

`GET /healthz` says whether a service runs, and at the web app [whether all of them do](server.md#keep-it-safe-and-new). Each refuses a report with anything in it that doesn't belong there. What they keep are files in one folder, so a copy of the folder is a backup, and deleting a file removes what it holds.

With [teams](team.md), no team can fill a service or keep the others waiting. In each folder of a service a team keeps up to 64 MB, and up to 8 MB for one project with its history. Whoever sends more gets the answer `413` and the reason, and what was kept stays. If newer decisions had no room, the web app says since when, and in the [evidence](register.md) the older ones are not known instead of holding. Four requests of one kind run at once, so those who send don't hold up those who read. One more waits for up to 3 seconds and then gets `429`. An owner can [take everything along and delete it](team.md#take-everything-along-or-delete-it).
