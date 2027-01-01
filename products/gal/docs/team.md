# Sign in with GitHub

Without this, everybody who reaches your web app sees everything in it. That is fine on one computer. For a team, let people sign in with GitHub.

- **A team is an organization at GitHub.** You add nobody here. Whoever is in the organization is in the team, and whoever leaves it is out within eight hours.
- **Each team sees only its own.** That holds for projects, rules, decisions and computers.
- **Computers send with a key.** An owner of the organization makes it on the Team page. A key can only send. It can't read anything.

Each person also has a place of their own, for what they send without a team.

## Set it up

1. Register an app at GitHub, in the settings of your organization under *Developer settings*. A **GitHub App** with the organization permission *Members: read-only* is enough, and it needs no access to code. An OAuth app works too, but can't [connect repositories](#connect-your-repositories). As its callback address, give the address of your web app with `/auth/github/callback` behind it.
2. Say who may come in. Without this nobody can.
3. Start the accounts API beside the other three services, and tell the web app where it is.

```
export GITHUB_CLIENT_ID=... GITHUB_CLIENT_SECRET=...
export GAL_SIGNIN_ALLOWLIST=your-organization
cd products/gal
make run
```

| Name | For | Without it |
|---|---|---|
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | your app at GitHub | needed |
| `GAL_SIGNIN_ALLOWLIST` | the organizations and people that may come in, with commas between them | nobody can sign in |
| `GAL_SIGNIN_OPEN` | `true` lets in everybody who has an account at GitHub, each to their own teams | only the list counts |
| `GAL_TEAMS_FILE` | a file that says which teams may use this, see [below](#let-another-program-decide) | whoever may sign in may use it |
| `GAL_WEB` | the address of your web app, such as `https://gal.example.com`. Then set `GAL_WEB_HOST` to `gal.example.com` too | needed. `make run` takes `http://127.0.0.1:3000` |
| `GAL_TOKEN` | the word between the services. Nobody else needs it now | needed. `make run` makes one up |
| `GAL_ACCOUNTS_URL` | where the web app finds the accounts API. This switches the sign-in on | no sign-in |
| `GAL_CONFIGURATIONS_URL`, `GAL_ENFORCEMENTS_URL`, `GAL_GOVERNANCE_URL`, `GAL_COMPLIANCE_URL` | where the accounts API finds the others | ports 8411, 8412, 8413 and 8416 of this computer |
| `GITHUB_URL` | your own GitHub Enterprise Server | `https://github.com` |
| `GAL_TERMS_URL`, `GAL_PRIVACY_URL` | your terms, shown below the button if both are there | not shown |

Only the web app has to be reached from outside. The services can stay where nobody else gets to them.

### Let another program decide

If another program of yours knows which teams may use this, let it write a file, and name that file in `GAL_TEAMS_FILE` for the accounts and the repositories API. It has the number of a team in each line, as GitHub counts it: `o42` for an organization, `u7` for a person.

- Everybody with an account at GitHub can sign in. Whoever isn't in the file sees on the Team page that their team can't use this yet.
- A change counts at once. Write a new file and move it over the old one, so that nobody reads half of it.
- The teams in `GAL_SIGNIN_ALLOWLIST` are always in. If the file is missing, only they are.

Such a program can ask who somebody is: `GET /auth/me` with their cookie says the person, the team and whether they own it.

## Connect your repositories

Then nobody has to send anything. On the Configurations page, an owner of the organization installs your GitHub App and chooses the repositories. Each one with files for agents becomes a project, and is read again a few minutes after a push.

It lists the names of the files in a repository, and opens only those that `gal scan` opens: the instructions, skills and settings of your agents. [`gal scan --needs`](scan.md#which-files-it-opens) prints that list for a folder. What it says about them is the same as if you had run `gal send` there.

1. Give your GitHub App two more permissions, for repositories: *Contents: read-only* and *Metadata: read-only*. Let it be installed on other accounts if they aren't all yours.
   If the app asks for an authorization during the installation, that is fine: whoever has installed it comes back to the Configurations page.
2. On the page of the app, generate a private key. Put the file where only this service can read it.
3. Start the repositories API beside the others. `make run` does it when it has the name of that file.

```
export GITHUB_PRIVATE_KEY_FILE=/path/to/your-app.private-key.pem
make run
```

| Name | For | Without it |
|---|---|---|
| `GITHUB_PRIVATE_KEY_FILE` | the private key of your GitHub App | needed |
| `GITHUB_CLIENT_ID`, `GITHUB_URL`, `GAL_TOKEN`, `GAL_SIGNIN_ALLOWLIST`, `GAL_SIGNIN_OPEN`, `GAL_TEAMS_FILE`, `GAL_CONFIGURATIONS_URL`, `GAL_GOVERNANCE_URL` | the same as for the accounts API | the same |
| `GAL_BIN` | where the `gal` command is | `gal`, found on the `PATH` |
| `GAL_REPOSITORIES_URL` | where the accounts API finds this service | port 8415 of this computer |

- **What holds isn't known from here,** because no agent runs in this service. [`gal try`](try.md) says that on a computer.
- **Configuration reports are kept separately.** Open a project in Configurations to compare the latest GitHub report with the latest report for each computer label. Removing the repository leaves the computer reports in place.
- **What you take away at GitHub goes here too:** a repository, or the whole app. Only the record of who decided stays, and says that the rules are gone: nobody can make it go with a push. A renamed repository counts as a new one, so its record starts again.
- **Very large repositories:** this service looks at the first 5,000 files of a project, in the order of their names, and at most 8 folders deep. `gal scan` on a computer looks at up to 50,000, and 16 folders deep. If GitHub doesn't list a repository at once, it goes folder by folder until it has them.
- **Some aren't read:** archived repositories, those with too many folders or links on the way to those 5,000, and those with more than 500 files for agents. A name that another repository already has here, such as `_github` beside `.github`, waits until that one is gone. One that takes longer than two minutes is tried again after an hour. The Configurations page names all but the archived ones.

## Send for a team

Make a key on the Team page. You see it once. On the computer or in the pipeline that sends:

```
export GAL_TOKEN=gal_...
gal send --to https://gal.example.com
```

If somebody else could have the key, take it away on the same page. It stops at once. A key belongs to the team, so it goes on when the person who made it leaves.

### From GitLab

A GitLab pipeline can send for the team, so that a repository at GitLab shows up in the web app too. Signing in to the web app stays with GitHub. Make a key on the Team page. In the GitLab project, under *Settings > CI/CD > Variables*, add `GAL_URL` with the address of your web app, and `GAL_TOKEN` with the key, *masked* and *protected*. Then add this job to `.gitlab-ci.yml`:

```yaml
gal:
  image: alpine:3
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  variables:
    GAL_COMPUTER: GitLab CI
  script:
    - apk add --no-cache curl
    - curl -fsSL https://raw.githubusercontent.com/gal-run/gal/main/products/gal/release/install.sh | GAL_DIR=/usr/local/bin sh
    # Under its whole path, so that two repositories of one name stay two projects.
    - cp -a . "/tmp/$CI_PROJECT_PATH_SLUG"
    - gal send "/tmp/$CI_PROJECT_PATH_SLUG"
```

Each push to the default branch then brings the repository's report: what [`gal scan`](scan.md) finds in its files for agents and, if it has a rules file, who decided each rule. The project is named after the repository's whole path, such as `group-project`.

## Take everything along, or delete it

On the Team page, an owner can download all that the team has here, as one file, and can delete it all: they write the name of the team, and then projects, computers, rules, the record of who decided and the keys are gone. Your GitHub App is taken away from that organization too, so nothing comes back.

Both also work for a team that can't use this any more. Copies that you make of the folder yourself keep what was in them.

## Contribute to GAL in the Hub

Open the Hub while signed in with an eligible team. Choose a GAL documentation task, read the linked file and propose an instruction, an example and an expected answer. You can try an example before submitting. Text you have yet to submit stays on the page. Reloading loses that text. Use only examples you can share publicly.

Only `gal-run/gal` is eligible. A separate owner of the gal-run GitHub organization reviews your version for relevance and the [code of conduct](https://github.com/gal-run/gal/blob/main/CODE_OF_CONDUCT.md). Open a returned proposal to read the feedback and submit one revised version. Refresh to check for decisions. An accepted proposal has a downloadable [GAL Eval plan](eval.md). Acceptance leaves publication, provider choice and spending to separate decisions. No hosted compute is included.

The author sees submissions under the original team. GAL reviewers can read submitted text and prior decisions. The service keeps the author, team, source, versions, feedback, reviewer and checks until team deletion. Owners can export the team's proposals without reviewer IDs. The inbox holds up to 32 versions per author and team and 512 in total. When full it refuses new versions. A matching retry returns the existing proposal. Deleting the team's data removes its proposals across the inbox. Copies already downloaded remain with their recipients.

Older tasks remain visible as superseded when the source or evaluation format changes. They cannot produce a new plan. Submit the current version for review. After team deletion, reload any open forms before starting again. Earlier submissions and decisions cannot be replayed.

For operators, the accounts service stores the inbox in `hub.json` beside the sign-in folders. It removes incomplete saves before using the board and keeps up to 512 hashes of recently erased team IDs with random markers to reject delayed requests. When that table fills, an open form for an empty workspace may require a refresh. Use one local volume supporting directory locks, atomic renames and sync. Keep a recovery version that understands both the records and deletion markers.

## What it asks, and what it keeps

GitHub says who you are and which organizations you are in. The sign-in doesn't ask for your code. It gives GitHub's token back as soon as it has the answer, and keeps no copy.

It keeps your login, your teams and the end of your sign-in for eight hours, and the name of each key with who made it. Of a sign-in and of a key it keeps only a sum, from which nobody can make them again. All of it is files in one folder.

If you connect repositories, it keeps the name of each, the time of its last push and one sum of its list of files. While it reads one, the files for your agents and the names of all others lie in a folder of the service. Then they are deleted. GitHub's token for that can only read, and ends after an hour.

After eight hours GitHub is asked again. Mostly you won't notice, because GitHub sends you straight back.

No study of ours compares ways to sign in. We took GitHub because the teams are already there.
