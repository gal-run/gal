# Web app

Three pages:

- **Projects**: what each project's report says, those with most to fix first. A project shows the same two tables and the same commands as `gal scan`, and can show one more agent beside yours.
- **Agents**: 27 agents in one table, and for each one everything that our studies found.
- **Docs**: the files in [`../docs`](../docs/).

Next.js. The pages are made on the server from the three [services](../services/), so a browser talks only to this app and never sees the token. [Run it for your team](../docs/service.md) has the settings.

People can [sign in with GitHub](../docs/team.md), and then each team sees only its own. Without that, let only your team reach the app. It answers as `localhost`, and as the name in `GAL_WEB_HOST` if you set one.
