# gal send

Shows the report to your team in the web app.

```
gal send
gal send --to https://gal.example.com
```

It sends what `gal scan --json` prints: the names of your files, and the answers. It never sends the text of a file. Names can say something too, so look at `gal scan --json` first if that matters to you.

Without `--to` it uses the address in `GAL_URL`, or else the service on your own computer. If the service asks for a token, put it in `GAL_TOKEN`.

Send it again after a change, or let your pipeline do it: the newest report takes the place of the one before.
