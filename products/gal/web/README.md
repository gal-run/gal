# Web app

The pages:

- **Projects**: what each project's report says, those with most to fix first. A project shows the same two tables and the same commands as `gal scan`, and can show one more agent beside yours.
- **Computers**: which number of your company's rules each computer has.
- **Agents**: 27 agents in one table, and for each one everything that our studies found.
- **Docs**: the files in [`../docs`](../docs/).
- **Team**: the keys that computers send with. Only with a sign-in.

Next.js. The pages are made on the server from the three [services](../services/), so a browser talks only to this app and never sees the token. [Run it for your team](../docs/service.md) has the settings.

People can [sign in with GitHub](../docs/team.md), and then each team sees only its own, and can connect its repositories. Without that, let only your team reach the app. It answers as `localhost`, and as the name in `GAL_WEB_HOST` if you set one.

On a very busy computer, React sometimes starts before the browser has read the whole page. It then draws the page again, and the browser's console shows React's error 418. We saw it about once in 100 rounds through the sign-in. Nothing on the page is lost.
