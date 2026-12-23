# Run it for your team

The service keeps the reports that `gal send` brings. The web app shows them. Both run on your own computer or server, with every feature, for free.

```
cd products/gal
make run
```

Then open http://127.0.0.1:3000. You need Go 1.26 and Node 24.

## Settings

| Name | For | Without it |
|---|---|---|
| `GAL_ADDR` | where the service listens | `127.0.0.1:8411`, only this computer |
| `GAL_DATA` | the folder for the reports | `~/.local/share/gal/projects` |
| `GAL_TOKEN` | the word that everybody needs who reads or sends reports | needed as soon as others can reach the service |
| `GAL_API_URL` | where the web app finds the service | `http://127.0.0.1:8411` |
| `PORT` | where the web app listens, only for this computer | `3000` |
| `GAL_WEB_HOST` | the name under which your team opens the web app, if you put it behind your own sign-in | only `localhost` |

The service speaks plain HTTP. For a team, put it behind something that adds HTTPS. The web app has no sign-in of its own, so let only your team reach it.

## Configurations API

| Request | What you get |
|---|---|
| `GET /v1/projects` | every project, those with most to fix first |
| `GET /v1/projects/{name}` | one report |
| `PUT /v1/projects/{name}` | stores a report, as `gal scan --json` prints it |
| `GET /v1/agents` | what the documentation of 27 agents says |
| `GET /v1/studies/{table}` | the tables of our studies: `parts`, `compose`, `portable`, `standards`, `reach`, `loading`, `followed` |
| `GET /healthz` | whether it runs |

```
gal scan --json | curl -X PUT --data-binary @- http://127.0.0.1:8411/v1/projects/shop
```

The service refuses a report with anything in it that isn't a name or an answer. Each report is one file in the folder, so a copy of the folder is a backup, and deleting a file removes the project.
