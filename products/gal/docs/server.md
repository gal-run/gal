# On a server

For a team, run the web app and its services on one server, with Docker. You need a name for it, such as `gal.example.com`, and an [app at GitHub](team.md#set-it-up) for the sign-in.

1. Get the code, and write your settings into a file with the name `.env` in `products/gal`:

```
GAL_WEB_HOST=gal.example.com
GAL_SIGNIN_ALLOWLIST=your-organization
GITHUB_CLIENT_ID=...
GITHUB_CLIENT_SECRET=...
GAL_TOKEN=...
```

`GAL_TOKEN` is a word between the services. Make a long one up, for example with `openssl rand -hex 32`. Only you should be able to read this file.

2. Start it:

```
cd products/gal
docker compose up -d --build
```

3. Put something with HTTPS before it, and send `gal.example.com` to `127.0.0.1:3000`. The sign-in works only with HTTPS.

Then open your address and sign in.

## Read your repositories

With the private key of your GitHub App, the server [reads your repositories itself](team.md#connect-your-repositories), and nobody has to send anything.

```
export GITHUB_PRIVATE_KEY_FILE=/path/to/your-app.private-key.pem
sudo chown 65532 "$GITHUB_PRIVATE_KEY_FILE"
docker compose --profile repositories up -d
```

The number is the user in the containers. It is the only one that has to read the file.

## What runs

Seven containers from one image. The image has no shell in it, nothing in it runs as root, and only the folder for the data can be written.

| Container | Reached from | Reaches the internet |
|---|---|---|
| web app | this server, on port 3000 | it has no need to |
| accounts | the web app | GitHub |
| configurations, enforcements, governance | the other containers | no |
| compliance | the web app and accounts | only [your risk register](register.md#ciso-assistant), if you name one |
| repositories, if you start it | accounts | GitHub |

All other [settings](service.md#settings) can stand in `.env` too, such as `GAL_DAYS`, `GAL_SIGNIN_OPEN` or `GITHUB_URL`.

## Keep it safe and new

- **A copy of the data:** everything lies in the volume `gal_data`. `docker compose stop`, copy it, `docker compose start`.
- **A monitor:** let it ask `https://gal.example.com/healthz`. The answer is 200 as long as the web app and every service that it knows answer, and otherwise 503 with the names of those that don't. The pages alone don't show it: without a service, they still open and say what is missing.
- **A new version:** get the new code, and run the command of step 2 again. The containers start anew within seconds, and the data stays.
