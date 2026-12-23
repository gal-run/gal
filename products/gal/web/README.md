# Web app

Three pages:

- **Projects**: what each project's report says, those with most to fix first. A project shows the same two tables and the same commands as `gal scan`, and can show one more agent beside yours.
- **Agents**: 27 agents in one table, and for each one everything that our studies found.
- **Docs**: the files in [`../docs`](../docs/).

Next.js. The pages are made on the server from the [Configurations API](../services/configurations-api/), so a browser talks only to this app and never sees the token. `GAL_API_URL` says where the service is (`http://127.0.0.1:8411` without it), and `GAL_TOKEN` is its token.

The app has no sign-in of its own. Let only your team reach it. It answers as `localhost`, and as the name in `GAL_WEB_HOST` if you set one.
