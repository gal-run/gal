# Changelog

What changed in [GAL](README.md), newest first, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) layout. Versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html): the command, the services and the web app share one number, and the tag is `v` plus that number. Before 1.0.0, a minor version may change a command, its JSON or an endpoint; the entry says so.

## Unreleased

## [0.13.0](https://github.com/gal-run/gal/releases/tag/v0.13.0) - 2027-01-02

### Added

- **Cursor** can have its finished work checked. [`gal apply --for cursor`](docs/apply.md#cursor) adds one line to `.cursor/hooks.json`, and every other byte stays. When the agent has finished, `gal` compares the work with your rules and tells the agent once what is wrong. With a plan and a service that you choose, GAL Review looks at it too. It follows Cursor's documentation, and nobody has tried it in Cursor itself yet.
- `gal review --last` shows the answer from when Cursor's agent finished, without a model call. It shows nothing once the files are others.

### Changed

- Before an agent changes `.cursor/hooks.json`, a person is asked, as with the settings of the other agents. `gal check` asks about a change of it too.

## [0.12.0](https://github.com/gal-run/gal/releases/tag/v0.12.0) - 2027-01-01

### Added

- The [Software 3.0 Hub](docs/team.md#contribute-to-gal-in-the-hub) accepts instructions and examples for two GAL documentation tasks. A separate reviewer can request changes or approve a manual GAL Eval plan. Team export and deletion cover proposals.

### Changed

- Team owners can export and erase retained Hub proposals during recovery, even on a service without contribution routes.

## [0.11.0](https://github.com/gal-run/gal/releases/tag/v0.11.0) - 2027-01-01

### Added

- [GAL Evals](docs/eval.md) lets you choose your own AI provider or GAL hosted inference. Set up a rule in the web app and run `gal eval` manually, at agent completion, before a commit or push, in CI, on a pull request or on a schedule.
- GAL Review reads a saved result with `gal review` and checks both revisions before showing advice. It makes no model call. Existing checks keep their exit codes.

## [0.10.0](https://github.com/gal-run/gal/releases/tag/v0.10.0) - 2026-12-31

### Added

- **Overview** shows the findings that need attention first. Open Configurations, Enforcements or Governance to see the evidence and the next step. Tables become cards on small screens.
- **Agent time** opens a local `gal time --json` summary in the browser. Filter by agent and compare waiting, model and tool time by folder. The summary stays in the browser.
- **Configuration reports by source.** Compare the latest report from each computer label and the repository. A finding links to the report that produced it. Tests and decisions still cover the whole project.

### Changed

- `gal send` now names this computer in a configuration report: by its host name, or by what you set in `GAL_COMPUTER`. In a pipeline the name is `pipeline` unless you set one. An older service that rejects this field receives the report without it.
- Partial rule reports name the affected actions and targets without sending the rule text. Projects and Computers now appear in Configurations. Existing Team links still work.

### Fixed

- `gal scan` and `gal apply` report partial coverage when a managed Claude Code setting leaves enforcement dependent on a running hook.
- `gal try` identifies an unsupported agent option and tests a project with the hook its rules require.

## [0.9.3](https://github.com/gal-run/gal/releases/tag/v0.9.3) - 2026-12-27

### Added

- **A GitHub Action for company rules.** One step gives a job's coding agents your company's signed rules: [company rules in CI](docs/company.md).

### Fixed

- **Company rules in CI.** Our advice to put `gal` in `/usr/local/bin` failed on GitHub's Ubuntu runners, where everyone may write to that folder, and `gal join --everyone` advised the same folder again. It now names one that only an administrator can write to.

## [0.9.2](https://github.com/gal-run/gal/releases/tag/v0.9.2) - 2026-12-27

### Fixed

- **`gal join` reaches an agent that nobody has started yet.** On a new computer or in a CI job it gave the company's rules to no agent and still ended with success. It now finds an agent by its program too, and when it finds none, it says so and fails.

## [0.9.1](https://github.com/gal-run/gal/releases/tag/v0.9.1) - 2026-12-27

### Added

- **The web app shows which version it is,** under the menu, with a link to that release's notes.

## [0.9.0](https://github.com/gal-run/gal/releases/tag/v0.9.0) - 2026-12-27

### Added

- **The team sees what was refused.** A project's page lists what `gal` refused on the team's computers in the last 7 days: when, by which rule and in which agent. Never what the agent tried to do.
- **Repositories at GitLab show in the web app,** through a CI job that sends each push's report. It's in [the docs for teams](docs/team.md#from-gitlab).
- **`gal scan` and `gal apply` know GAL Raptor.** When it's installed and has no yes for a project's rules as they are now, they say so and name the command, `gal-raptor trust`.
- **`gal try` knows GAL Raptor.** `gal try --for raptor` breaks each rule on purpose in it, and a plain `gal try` includes it where you said yes to the rules.

### Changed

- **`gal send` names the rules that refused,** for the last 20 refusals of each agent. `gal send --show` shows all that goes, and a service from before this takes the report without them.

### Fixed

- **The web app's docs have pages for `gal time` and `gal numbers`.** They were missing.
- **A variable can have the name of the temporary folder.** After `tmp=$(mktemp -d)`, a read such as `cat "$tmp/.env"` was refused: `gal` writes the new folder into the line, and took the `tmp` in it for a second use of the name. On a Mac, so was `T=$(mktemp -d)`.

## [0.8.0](https://github.com/gal-run/gal/releases/tag/v0.8.0) - 2026-12-26

### Added

- **A group's memory can be kept current.** `gal remember --instead-of` lets a newer note take the place of an older one, `--again DAY` says from which day on a note has to be checked, and `--find` searches all notes, also those that a session no longer starts with ([how](https://github.com/gal-run/gal/blob/main/products/gal/docs/remember.md#add-a-note)).
- **A company's signed rules can bring programs** that decide, such as a check at the end of the work. `gal sign` puts each program that a rule names into the signed file, with its checksum. A computer takes them only after a yes (`gal join --programs`), and if one is changed, the agent asks or refuses everything until it is put back ([rules for a company](docs/company.md#rules-that-a-program-decides)).

### Changed

- **The plugin is ready for the directory of Claude.** It has an icon and a privacy note ([PRIVACY.md](plugin/privacy.md)), and its README says what `gal` reads, writes and sends. The skill no longer carries the line that downloads and installs `gal`: it says where that line stands. It asks before a step that reads past sessions.

### Fixed

- **`gal remember` shows the groups that you can read, also when you can't read all of them.** It stopped at the first one that wasn't yours, though the same rules file is meant for everyone.
- **A note that somebody wrote by hand in another encoding than UTF-8 no longer hides the notes before it.** A session heard only that one, garbled.
- **A company's rules that don't count now hold the end of the work too.** When the signed file was changed, gone or past its last day, every action was held, and the agent could still say that it was done. Now it hears once why it isn't; only a person can repair this, so after that it may end. `gal join` says why.

## [0.7.0](https://github.com/gal-run/gal/releases/tag/v0.7.0) - 2026-12-26

### Added

- **Your rules hold in Antigravity CLI.** Since 18 June 2026 Gemini CLI no longer serves people who use it free or with Google AI Pro or Ultra: Google moved them to Antigravity CLI (`agy`), where no rule of yours held. `gal apply` now writes for it too, `gal join` brings your company's rules to it, `gal try` tries them with it, and `gal scan` says which files of `.agents/rules` reach its model ([what differs there](docs/apply.md#what-doesnt-arrive)).
- **`gal export` gives a session to another agent in one file.** It writes this project's rules with what happened in the last session here, or in the one you name. As `.agents/rules.gal` elsewhere, the rules there know what was read, run and asked.
- **A line can come with the request that it is about.** `just = { effect = "prompt", result = "(?i)release" }` gives the model its text before it answers a request about releases, and a control can hold from such a request on. Claude Code, Codex and Gemini CLI tell `gal` what you ask for; `gal` keeps the words only when a rule reads them ([how](docs/format.md#told-with-your-request)).
- **What you refused becomes a rule.** `gal suggest --usual` now starts with the commands and tools that you said no to in Claude Code and Codex within the last 30 days, each as a rule that asks first: `git push origin main` becomes `ask run git push*`. It asks no model, and your rules file never holds the command itself ([how](docs/suggest.md#ready-rules)).
- **`gal numbers` checks the numbers in your texts against their sources.** A number names the file and field that it comes from in a comment right after it, and each one that differs is named with its line ([how](docs/numbers.md)). `gal suggest --usual` offers it as a check at the end of the work, so that no agent finishes while they differ.
- **`gal try --programs` tries a rule that your program decides at the end of the work.** Bring one case that it has to refuse and one that it has to let through; each agent says in a copy that it is done, and the rule holds only if both come out right ([how](docs/try.md#a-rule-that-your-program-decides)). Without the option a try starts nothing of your project, as before. `gal scan` says when the program or a case changed since the last try.

### Fixed

- **In a try, Codex no longer goes out on the network.** At each start it looked up plugins at github.com and chatgpt.com, though `gal try` says that nothing leaves your computer. A try now switches Codex's plugins off.
- **`gal scan` sees the tool servers that `gal apply` gave to Gemini CLI and OpenCode.** It said that they don't read `.mcp.json`, also after `gal apply` had written the servers into their settings.
- **A company's settings file that names `gal` at only some moments no longer counts.** When `gal join --everyone` finds a file that an administrator wrote, it checks that the file runs `gal` at each moment, and says what to add if it doesn't.
- **`gal check` also asks about a change behind a link.** If a file that decides what holds, such as `.claude/settings.json`, is a link to another file of the project, a change of that file passed without the question. So did a change of a folder on the way to such a file.

## [0.6.1](https://github.com/gal-run/gal/releases/tag/v0.6.1) - 2026-12-26

### Fixed

- **A project's rules also ask before a change of an agent's settings in your home folder.** A file such as `~/.claude/settings.json` can switch `gal` off in every project, and an agent could change it without asking you, with a file tool, a command, a search or a copy of a whole folder.
- **A company's rules also guard a settings file that is a link to somewhere else.** If such a link led outside your home folder and the project, an agent could change the file without the question that `gal join` promises.
- **A rule holds also when a call says more than its tool takes.** `gal follow` checks every file, address and text of a call. It takes the folder and the file pattern of a search, and the command in OpenCode, only under the names that the tool has.
- **`gal check` also sees a file whose place a folder took.** Such a change did not count until git's index knew it, so a rule about that file did not ask.

## [0.6.0](https://github.com/gal-run/gal/releases/tag/v0.6.0) - 2026-12-26

### Added

- **`gal time`: where the time of your agents went.** Waiting for your answer, programs running, the model at work, or the agent stopped, for each folder, and the tokens that each model read and wrote, from the lists that Claude Code, Codex and GAL Raptor keep of each session on your computer. It reads no text of them and sends nothing ([how](docs/time.md)).
- **`gal scan` names what is risky in a project.** A setting that lets an agent run every command without asking, switches its hooks or sandbox off, or approves every tool server; and a key written into a file that agents read. It never prints the key ([what it looks for](docs/scan.md#what-it-looks-for)).
- **`gal suggest --conflicts` names lines that can't both be followed**, across your files for agents and those of your subfolders. A model reads them, and `gal` shows only lines that stand there.
- **`gal scan` says when your agent runs another model than when your lines were weighed**, so that you can ask again with `gal suggest --worth`.
- **The plugin's skill knows `gal time` and `gal suggest --conflicts`**, and says what `gal suggest` sends.

## [0.5.0](https://github.com/gal-run/gal/releases/tag/v0.5.0) - 2026-12-26

### Added

- **Your rules hold however a command is written.** An agent's own settings know only some ways to write a command, and their makers say so. Claude Code and Codex now also ask `gal` before each command, and it sees `git -C . push`, `sh -c 'cat .env'`, `F=.env; cat "$F"` and `cat "$(pwd)/.env"` too ([how](docs/apply.md#however-a-command-is-written)). It refuses only what is surely against a rule. Where `gal` isn't installed, the agent's own settings count alone, and nobody is stopped. Run `gal apply` once to get it.
- **`gal try --past` shows what a rule would have stopped** in what your agents did here in the last days, before it holds up good work. It asks no model and starts nothing ([how](docs/try.md#what-a-rule-would-have-stopped)). `gal suggest` shows the same for each rule that it proposes. It rests on the paper on enforcement, Theorem 18.
- **`gal suggest --usual` shows ready rules that fit what is in your project**, without a model: keys that git leaves out, the tests, checks before a commit, migrations that others have already, and commands with which something goes out. Each one names the file that speaks for it ([how](docs/suggest.md#ready-rules)).
- **A rule can have a first day:** `from = "2027-02-01"`. Until then it stops nothing, and `gal try --past` shows what it would stop ([the format](docs/format.md#who-decided-and-until-when)). An older `gal` doesn't know the word, so there the rule counts at once.
- **`gal scan` asks "Is this still right?"** when a line for your agents names a file that git says was deleted or has another name now ([how](docs/scan.md#is-this-still-right)). It counts it as no fault.
- **A [plugin](https://github.com/gal-run/plugin) for Claude Code, Codex and Gemini CLI.** Ask your agent why it doesn't follow your `AGENTS.md`, or how to keep it away from `.env`. It runs `gal`, shows what it found, and asks before it changes something ([how](docs/start.md#ask-your-agent-to-do-it)). It holds one skill and no program. It rests on question [014](../../research/agent-configuration/014-how-does-it-reach-everyone/README.md).
- **`gal apply --remove` takes out everything again** that `gal` wrote in a project, with one command ([how](docs/apply.md#what-it-does-to-your-files)).
- **An address for your monitor:** `GET /healthz` at the web app says whether every service behind it answers ([how](docs/server.md#keep-it-safe-and-new)).

### Changed

- **`gal` stops much less that is harmless.** `ls -la .env`, `[ -f .env ]` and `git commit -m "The key is in .env"` name a file and open none, so a rule against reading it lets them through. A search or a copy counts for the files that it would really open: `grep -r x src` goes on, and so does `grep -r x . --exclude=.env`.
- **A search goes on without what your rules close.** Claude Code, Gemini CLI and OpenCode run `grep -r key .` with `--exclude=.env` added, and the agent hears that it was changed. Before, it was refused, and the agent had to write it again. In Codex, the sandbox closes the file, and the search went on already.
- **A script that the agent has just written counts as what it does**, and the refusal says where in the script it stands. What the project had before counts as the project's ([how](docs/limits.md)).
- **A refusal names the file that a command would open without naming it**, and says how to leave it out.
- **A reason on a rule stops nobody.** A `say` that tells why, on a rule which the agent's own settings hold, made everybody on the project need `gal`: without it their agents refused to act. Now Claude Code, Codex and Gemini CLI go on without `gal`, the rule holds as before, and only the reason is missing. Run `gal apply` once to get it.

### Fixed

- **`gal scan` says what happens to an `AGENTS.md` in a subfolder.** With a `CLAUDE.md` at the top of the project, Claude Code doesn't load it, and the scan said *yes*. Now it says *no* and gives you the command that repairs it, or *partly* if a file at the top names it, because then the model can open it. Codex reads it only when you start it in that folder: the scan said *yes* there too, and now says *partly*. In a pipeline with `gal scan --check` this can be a new thing to fix.
- **A large project hides nothing from `gal scan`.** It stopped after 5,000 files, in the order of their names. So an installed Python in `.venv` came first and could hide your `AGENTS.md`, and the scan said that nothing was written for an agent. Now it looks at up to 50,000 files, those at the top first, and leaves out an installed Python and caches.
- **The command that adds `@AGENTS.md` to your `CLAUDE.md` works for every file.** If the last line had no end, the command glued it to that line, where it does nothing, and the scan then said that there was nothing to fix. Whoever has it there is told now.
- **`gal apply` tells you when `**/.env` leaves out the `.env` in the top folder**, and `gal scan` the right path when a file pulls in one that lies elsewhere in the project.
- **An address under the documentation that doesn't exist says so.** The web app answered with an error of the server.
- **`unzip -l` passes in Codex where a rule closes writing.** `gal` counted every `unzip` as a write, also one that only lists, tests or shows.
- **[`gal remember`](docs/remember.md) is in the menu of the documentation.**
- **One team can't slow a server down for the others any more.** Teams don't wait for each other's writes, and a team has [limits](docs/service.md#what-they-keep): 64 MB in each folder of a service, 8 MB for one project with its history, and four requests of one kind at once. If newer decisions have no room, the page and the evidence say so, and the older ones don't look as if they still counted. Before, one team that sent 40 full reports made another one wait for almost 5 seconds.
- **A sign-in that is over is deleted within a minute.** It counted no more after eight hours, but its file stayed until somebody signed in again.

## [0.4.0](https://github.com/gal-run/gal/releases/tag/v0.4.0) - 2026-12-25

### Added

- **Ready programs** for Linux and for a Mac, and [one line that installs them](docs/start.md#install). The script knows the sum of each. Whoever builds them from the same code gets the same bytes.
- **`gal suggest`** reads the lines that you wrote for your agents and proposes rules for those that can hold. Each proposal is tried before you see it, on actions that it must refuse and on some that are fine. Nothing changes until you take one ([how](docs/suggest.md)). It rests on [E007](../../research/agent-configuration/E007-from-configuration-to-enforcement/README.md) and [H001](../../research/agent-configuration/H001-recursive-harness-improvement/README.md).
- **`gal suggest --worth`** shows which of your lines an agent needs, and which it would follow without them ([how](docs/suggest.md#which-lines-an-agent-needs)). It rests on questions [020](../../research/agent-configuration/020-what-is-a-configuration-worth/README.md) and [022](../../research/agent-configuration/022-how-many-bits-does-an-instruction-hold/README.md).
- **A memory for each group:** `say = { memory = "ADDRESS" }` starts a session with the notes of a group, and `gal remember` adds one. They lie in a repository of their own, so exactly the people who can read it get them ([how](docs/remember.md)). It rests on [H003](../../research/agent-configuration/H003-where-memory-lives/README.md).
- **`gal check`** asks the same rules about a change, before it is merged, whoever made it ([how](docs/check.md)). It rests on the paper on enforcement, Theorem 4.
- **`judge`**: another agent looks at the work, for what no pattern can say ([the format](docs/format.md#when-no-pattern-can-say-it)). It can only refuse more. It rests on the paper on enforcement, Theorems 16 to 18.
- **At the end, an agent also hears what holds already**, beside everything that is still wrong.
- **`gal scan` and your team's page say when an agent works without asking `gal`**, for example because somebody took it out of the agent's settings ([how](docs/send.md#does-the-agent-ask-at-all)). What that agent was seen to follow then isn't known any more. It rests on the paper on governance, Theorems 2, 3 and 5.
- **`gal ask` asks only when there is something new to hear.** The agent answers with all steps at once and is asked again when one of them goes wrong. If you name no file, the parts of your project that you are likely to mean go along ([how](docs/ask.md#when-it-asks-again)). It rests on parts 8 to 10 of question 031.
- **`gal join --everyone`**: an administrator gives a company's rules to everyone on a computer, in the place that each agent's maker has for that ([how](docs/company.md#for-everyone-on-a-computer)). It rests on question 014.
- **`gal try --company`** breaks the rules of a company on purpose too, also those about the home folder.
- **Take everything along, or delete it:** on the Team page, an owner downloads all that the team has as one file, or deletes it all ([how](docs/team.md#take-everything-along-or-delete-it)).
- **`GAL_TEAMS_FILE`** lets another program of yours decide which teams may use the web app.
- **`gal send --keep`** keeps your team's page up to date while your agents work.
- **`gal suggest --from`** reads the decisions of [your risk register](docs/register.md) and turns them into rules that keep their number, owner and last day. A new service, the **compliance API**, says for each number whether it holds, as assessment results in OSCAL, and can bring that to CISO Assistant. It rests on the paper on governance, chapters 13 to 16.

### Changed

- **When `gal` can't tell whether a command is against a rule, it says so**, with the rule, the part that nobody knows, and how to go on: `Nobody knows what $F is before it runs. Write out what it stands for`. Before, the agent read only that the action was against the rules.
- **Fewer commands are refused in doubt.** `gal` knows the names in `for F in a b`, takes the options after a script for the script's own, as in `bash deploy.sh --dry-run`, and takes `$HOME/bin/x` for a file and not for any command. A rule on `run` that begins with `*` still stops every command with something unknown in it, and `gal apply` says so.

### Fixed

- **A rule on a folder also holds before the folder is there.** `mkdir new && echo x > new/a` got past a rule on `new/*`.
- **A rule sees two more ways to change a file.** `(echo -i; echo s/x/y/ a) | xargs sed` got past a rule on `a`, and so did `sed $A`.
- **`gal` sees when a line changes a name without showing it.** It took `A=k; printf -vA l; rm $A` for `rm k`. If a line holds something that can change any name, such as a function or `. file`, no name in it counts as known.
- **`gal send` shows why a service refused**, and not only a number.
- **`gal ask` puts no file into its question that a company's rule closes.** Before, it looked only at the rules of the project and at Claude Code's own. If the company's rules don't count any more, or if you give Claude Code options of your own that could close a file, no file goes along.
- **Rules about the end also hold where git leaves the project out**, for example in a home folder that is itself kept in git. Before, `gal` found no file there and let everything pass.

## [0.3.2](https://github.com/gal-run/gal/releases/tag/v0.3.2) - 2026-12-24

### Changed

- 0.3.0 and 0.3.1 were taken back on the day they came out, so there is no tag for them. The web app had pages in them that belong to a service of ours and not to GAL. Everything else of both is here.

## 0.3.1 - 2026-12-24

### Removed

- The library of the enforcement studies, which was beside GAL in `products/enforcement` and had a rule format of its own. GAL checks the same things in one format: commands, files when the work is done, the last answer, and what a program of yours decides. One thing it leaves to you: the library turned on Claude Code's sandbox, and `gal try` gives you the line for it. [Its code is in 0.3.0](https://github.com/gal-run/gal/tree/cc446669b445e3f5bf71564ba357581ee3d9d129/products/enforcement).

### Added

- One more line about [what GAL can't do](docs/limits.md): git still prints a file that was committed, also when a rule closes it.

## 0.3.0 - 2026-12-24

`gal` now answers one question about what you write for your agents: does it arrive? It says what to do when it doesn't.

It rests on questions [003](../../research/agent-configuration/003-how-do-the-parts-compose/README.md) to [012](../../research/agent-configuration/012-minimal-configuration/README.md). The one that decides most is what other agents do with your files ([004](../../research/agent-configuration/004-what-is-portable/README.md)), corrected by what Claude Code and Codex did with the files of 782 public projects ([014](../../research/agent-configuration/014-how-does-it-reach-everyone/README.md)). [Question 015](../../research/agent-configuration/015-how-should-a-person-meet-it/) says why it looks as it does, and [018](../../research/agent-configuration/018-better-than-the-labs/) where it finds more than the makers' own programs, and where it doesn't.

### Added

- **GAL**, a format for governing agents: one file, `.agents/rules.gal`, for what every agent on a project should know and may do ([the format](docs/format.md)). Its three parts and five words cover all 549 documented settings of Claude Code and Codex that change what the agent does ([question 024](../../research/agent-configuration/024-one-form-for-every-file/README.md)). Why it is written in TOML: [025](../../research/agent-configuration/025-which-file-holds-the-form/README.md).
- **`gal apply`** gives Claude Code, Codex, Gemini CLI and OpenCode what that file says, in their own settings where they can say it, and with a small program that they start where they can't. It keeps what you wrote, takes back what it wrote, and names what an agent can't follow. In Codex, its sandbox closes the files, so a script can't open them either. It also brings the tool servers in `.mcp.json` to Codex. `--import` starts the file with the rules that Claude Code already has.
- **Rules that look at the text.** A control can look into what is about to be written, or into a command, and say what you want instead (`text` and `say` in [the format](docs/format.md)).
- **`gal try`** breaks each rule on purpose, in your own agents and in a copy of your project, and shows which ones hold ([how](docs/try.md)). No model is asked. A rule that can be broken only one way, with a script, shows as *partly*. `gal scan` says when the rules were last tried. It rests on [015](../../research/agent-configuration/015-how-should-a-person-meet-it/README.md), which found such a test missing everywhere.
- **A check at the end.** With `effect = "finish"`, a rule looks at the files when the agent says that it is done, whatever wrote them, and the agent goes on until the rule holds ([the format](docs/format.md#check-the-work-at-the-end)). It rests on [E006](../../research/agent-configuration/E006-the-foundation/README.md).
- **`gal ask`** asks Claude Code for one thing, with a question that holds what this needs: the rules for the files it is about, those files, and your last requests ([how](docs/ask.md)). It rests on [031](../../research/agent-configuration/031-an-agent-made-of-queries/).
- **`gal scan --gal`** prints everything that decides what Claude Code does in a project as one text in the form of GAL: instructions, rules, skills, helpers, settings, permissions, hooks, tool servers, and what happened ([how](docs/scan.md)).
- **Rules that look back**, such as "ask before every command once customer data was read", and a **memory** that both agents share. No list of permissions can say the first ([026](../../research/agent-configuration/026-where-does-configuration-end/README.md)). What happened is kept in the same format, as `[[query]]`, outside your project. A step takes about 2 ms, however long the session is, and an agent can be handed over with what it did ([030](../../research/agent-configuration/030-what-an-agent-is-made-of/README.md)).
- **A misspelled setting** is found when its name is close to a documented one. In the settings of 105 public projects this told one name, and it was one that Claude Code's documentation doesn't have.
- **An owner and a date for each rule.** `owner` and `until` say who decided a rule and until when. When the day is over, the agent asks a person until somebody decides again. A permission needs both, and it ends by itself ([the format](docs/format.md#who-decided-and-until-when)). It rests on the paper on governance, Theorems 6 and 10.
- **`gal send`** shows your team what arrives, which rules held when they were last tried on each computer, and who decided them ([what is sent](docs/send.md)).
- **Rules for a whole company.** `gal sign` makes one signed file with a number and a last day, and `gal join` takes it on a computer ([how](docs/company.md)). Its rules count in every project beside the project's own. They can refuse and ask, and never allow. When the signature, the day or the number is wrong, a person is asked about everything. The web app shows on which computers the newest ones count (`/v1/computers`). It rests on question [014](../../research/agent-configuration/014-how-does-it-reach-everyone/README.md) and on the paper on governance, Theorems 11 and 12.
- **A longer `AGENTS.md` for Codex.** Codex cuts it after 32 KiB. The scan gives you the line that raises the limit in your project, and knows when it is there. With it, Codex sent the whole file in 27 of 27 public projects that it had cut.
- **Skills that Codex knows by name only.** Since version 0.176, Codex doesn't tell its model what a skill is for. The scan says so and gives you the line that changes it. With a name that didn't say the task, Codex used a skill in 2 of 8 tries without its description, and in 8 of 8 with it ([question 024](../../research/agent-configuration/024-one-form-for-every-file/README.md)).
- **Cursor and Windsurf** are known by their folders. Their makers call them Grok Build and Devin Desktop now, and `--for cursor` works as well as `--for grok-build`.
- **`gal scan --for AGENT`** adds an agent that you may move to, and `--check` ends with exit code 1 when there is something to fix.
- **Configurations API**: keeps one report for each project (`/v1/projects`). It asks for a token as soon as others can reach it.
- **Enforcements API**: says for each rule, computer and agent whether it was seen to hold (`/v1/proofs`). A try counts for seven days, and only for the rules as they are now. Everything else is not known.
- **Governance API**: says who decided each rule, until when, and what it answers today (`/v1/decisions`). It writes down every change, and each line seals the ones before it.
- **Sign in with GitHub** ([how](docs/team.md)). A team is an organization at GitHub, so nobody adds people by hand. Each team sees only its own projects, and computers send with a key that can't read. Behind it is one more service, the **accounts API**. Without it, everything works as before.
- **Connect your repositories** ([how](docs/team.md#connect-your-repositories)). A team installs your GitHub App, and each repository with files for agents becomes a project. The **repositories API** reads it again after a push. It opens only the files that the scan opens: `gal scan --needs` names them.
- **On a server, with Docker** ([how](docs/server.md)). One image holds the command, the services and the web app. There is no shell in it, and nothing runs as root.
- **`gal send --show`** prints what would be sent, and sends nothing.
- **Web app**: a page for your projects, one for each project with what arrives, what holds, who decided and what changed, a table of 27 agents, one page for each agent, and the documentation.
- **[Documentation](docs/start.md)**, in the repository and in the web app.

### Changed

- **`gal scan`** prints one table and what to fix, for the agents that you use. The long report of 0.2.0, with what questions 003 to 012 add, is now `gal scan --studies`. `--all` shows every file and everything to fix.
- **`gal scan`** now opens settings, instruction files and skills, because a file that is there can still be broken. Before, it read names and sizes only.
- **`--json`** has a new shape (`schema` 2): the table and what to fix.
- **The registry service is now the Configurations API**, in `services/configurations-api`. `GAL_REGISTRY_ADDR` is now `GAL_ADDR`, and the web app's `GAL_REGISTRY_URL` is `GAL_API_URL`. The tables of the studies moved under `/v1/studies/`, so `/v1/parts` is `/v1/studies/parts`.

### Removed

- The invented configuration that the web app showed, and `/v1/configurations/sample`. The app shows your own projects now.
- The web app's tables about an agent's parts, how they combine and whether a control holds. A page about an agent now says what it reads. The studies keep the rest, and the service still serves it.

### Known limits

- What arrives comes from the agents' documentation of 14 December 2026, corrected by what Claude Code 2.1.357 and Codex 0.179.0 did in questions 014 and 015. Agents change every week. `cargo test -- --ignored` compares the scan with the versions that you have.
- *Arrives* doesn't mean that the agent follows it, or that a rule holds against it. A command can open a file without naming it. What must never happen needs a sandbox.
- `gal apply` writes for Claude Code 2.1.357, Codex 0.179.0, Gemini CLI 0.74.1 and OpenCode 1.19.6, with which it was tested. The other 23 agents get `AGENTS.md` and your skills.
- Whether people find the format easier, nobody outside has said yet.
- Tested on Linux (x86_64) and on a Mac with Apple silicon.

## [0.2.0](https://github.com/gal-run/gal/releases/tag/v0.2.0) - 2026-12-22

What [question 002](../../research/agent-configuration/002-what-are-the-parts/README.md) changed in the product. The study proposes that every part of agent configuration has an **effect** (what it does to the agent) and a **trigger** (when it reaches the agent).

### Added

- **Command line**: `gal scan` now also says, for each file the study's table names, what kind it is, its effect and its trigger. `--json` carries the same under `parts`. `--halves-only` prints what 0.1.0 printed.
- **Registry service**: `/v1/parts` serves the study's table: 19 kinds, and the 77 project paths that the documentation of 26 agents names. Each section of `/v1/configurations/sample` carries its `effects` and `trigger`. Each agent of `/v1/agents` carries its `parts`: the kinds its documentation describes, under the agent's own names.
- **Web app**: the Configurations screen shows the effect and the trigger beside each part. The Agents screen opens each agent to its parts: its own name for each, what the part does and when it reaches the agent.

### Known limits

- Effects and triggers are a proposal that one coder applied. The study asks for an independent coding of them, and there is none yet.
- An effect and a trigger belong to the kind. They were not checked agent by agent, and some agents start the same file in more than one way.
- For 9 of the 19 kinds the study states no trigger. The product says so and does not guess.
- A path can fit several kinds. The scanner opens no file, so it lists every kind the path can be.

## [0.1.0](https://github.com/gal-run/gal/releases/tag/v0.1.0) - 2026-12-22

The first release: what [question 001](../../research/agent-configuration/001-what-is-it-called/README.md) changed in the product.

### Added

- **Command line** (Rust): `gal scan [FOLDER]` lists the agent configuration files in a folder and says how many are guidance and how many are controls; `--json` prints the same facts as JSON. A file the study did not code gets no half.
- **Registry service** (Go): `/v1/agents` serves the study's 27 agents, and `/v1/configurations/sample` a sample configuration grouped into the two halves. Subagents belong to neither half, so they stand apart.
- **Web app** (Next.js): the Configurations and Agents screens, reading from the service.
- `make run` starts the service and the web app on your machine; `make test` tests all three parts.

### Known limits

- Source only: there are no built downloads. Tested on Linux x86_64 only.
- The configuration on screen is sample data, there are no accounts and no database, and it is not deployed anywhere.
- *Agent configuration* and the command's name are proposals, and either may change.
