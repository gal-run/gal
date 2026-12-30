# Web app

The web app groups work by [service](../services/).

- **Overview** puts the most urgent findings first under *Needs you*. A service is marked healthy only when it answers and the reported results are complete and need no action.
- **Configurations** shows which files reach each agent. Select a project to compare reports by computer label or repository.
- **Enforcements** shows the results of rule tests and whether agents ask `gal` before they act.
- **Governance** shows who made each decision, when it expires and what changed. Download the evidence for your risk register.
- **Docs** brings together the [guides](../docs/) and the table of 27 agents.
- **Agent time** opens a local summary from `gal time --json`.
- **Team** lets signed-in users manage the keys that computers use to send reports.

On a phone, the tables become cards and the menu moves to the bottom.

Next.js. The pages are made on the server from the [services](../services/), so a browser talks only to this app and never sees the token. [Run it for your team](../docs/service.md) has the settings.

People can [sign in with GitHub](../docs/team.md), and then each team sees only its own, and can connect its repositories. Without that, let only your team reach the app. It answers as `localhost`, and as the name in `GAL_WEB_HOST` if you set one.

On a very busy computer, React sometimes starts before the browser has read the whole page. It then draws the page again, and the browser's console shows React's error 418. We saw it about once in 100 rounds through the sign-in. Nothing on the page is lost.
