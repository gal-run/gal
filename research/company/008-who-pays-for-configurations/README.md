# Who has the configuration problem, who solves it already, and what should it cost?

**008 • GAL Research, company • 23 December 2026** · [Preregistered plan, public edition](prereg.md) · [Corrected paper](paper/008.pdf) · [Source](paper/008.tex)

**Reading this study.** This is a record of a product decision on 23 December 2026. The corrected paper incorporates
the 30 December changes to H1 and H3. The counts estimate which agents could read a file from its location.
They cannot establish whether an agent actually followed the instructions. The prices below are the results of
a comparison with other products. See [current pricing](https://gal.run/pricing) for today's offer and
[the published code](../../../products/gal/) for what is available.

Studies 001 to 012 of [agent configuration](../../agent-configuration/) say what goes wrong when a project changes its coding agent. This study asks whether that matters to
anyone, and what we should offer. We counted 1,907 public projects, read what twelve products say about themselves, and read the prices of sixteen open products that are also hosted.

## Answer

**Most projects with agent files could already share instructions. Teams still need to know whether those instructions take effect.**

- Confirmed agent files appear in 58% of the most popular projects and 28% of ordinary ones. In each sample, over nine in ten projects with agent files have instructions that at least two agents can read by default.
- Only 6% and 8% of the projects with both `AGENTS.md` and `CLAUDE.md` keep distinct texts without a link or cross-reference. Since 17 August 2026 Claude Code reads `AGENTS.md` itself, a request that 5,196 people had supported.
- What nobody we read offers: to say, for one project, which files reach *each* agent, and whether a deny holds on every route.
- In all 13 projects that deny reading a file, the same file doesn't switch the sandbox on. A script can still read what the rule protects ([007](../../agent-configuration/007-the-foundation/README.md)).
  Only 13 of 842 projects with confirmed files have such a rule, so in public projects this is rare.

**We found no proof that anyone will pay.** The requests closest to our product have almost no supporters. Only an offer with a real price can answer that.

## What we expected, and what we found

H1 and H3 count observed paths in projects with confirmed agent files. The bounds below allow for files in folders we did not inspect.

| | Expected | Popular, 1,000 projects | Ordinary, 907 projects | |
|---|---|---|---|---|
| H1 | at least 40% have instructions with two or more documented readers | 92.8% (542 of 584) | 93.4% (241 of 258) | **supported by this proxy** |
| H2 | at least 25% keep two different texts | 5.8% (13 of 224) | 7.5% (6 of 80) | **not supported** |
| H3 | in half, 5 or more of 27 agents get no instructions | 19.3% (113 of 584) | 26.4% (68 of 258) | **not supported** |
| H4 | 80% of read denies come without the sandbox | 10 of 10 | 3 of 3 | supported, few cases |
| H5 | no product says what reaches each agent, or whether a deny holds | twelve products | | supported, narrowly |
| H6 | one person pays at most $15 a month | median $19 | | **not supported** |
| H7 | fewer than half give both versions the same features | 2 of 16 say so | | supported |

**Which projects qualify.** We matched the listings to all 1,907 saved commits. We listed `.github` but did not inspect `.github/instructions`. That folder appeared in 27 popular and 7 ordinary projects. Membership is unknown for 3 popular projects and 0 ordinary projects. The other projects with this folder have separate evidence of agent files. We confirmed 584 popular and 258 ordinary projects. The [audit](data/scope-20261230.json) keeps the unknowns separate. None of the three uncertain cases had paired files, permission settings or exploratory parts.

**How much can unknown files change the answer?** We allowed each uninspected folder to add zero to 27 readers. One confirmed popular project could newly meet H1 and three could cease to meet H3. All three uncertain projects could qualify. Popular H1 ranges from **92.3% to 93.0% (542 to 546 of 587)**. H3 ranges from **18.7% to 19.8% (110 to 116 of 587)**. Each endpoint allows all three uncertain projects into the denominator, with none or all contributing to that numerator. Intermediate membership counts stay inside the bounds. In the ordinary sample the seven projects with this folder already reach at least 23 readers, so neither rate can change. These bounds assume that adding paths can only increase or preserve the union of readers.

**H1 correction, 30 December 2026.** The preregistration asks how many projects write for two or more agents. The [original count](data/projects-20261223.json) measured two or more file categories, giving 58.4% (343 of 587) and 41.1% (106 of 258). One category can reach many readers. The revised proxy counts the distinct default readers of all recognized instruction files in a project. It measures potential reach. We cannot infer the author's intent or actual use.

The [reader table](study/classify.py) lists 25 potential readers of `AGENTS.md` and 14 of the root `CLAUDE.md`. For `.claude/CLAUDE.md` we count the two agents for which [study 004](../../agent-configuration/004-what-is-portable/data/portable-20261214.json) explicitly names that project path, Muse Code and Oh My Pi. Muse Code uses the first matching path at that level. A project with both Claude files contributes each reader once. The nested file occurs in 11 popular and 8 ordinary projects. Recounting with path-specific readers changed neither threshold result. A bare `.agents` folder, skills or settings qualify a project but supply no instruction readers under this model.

**H3 correction, 30 December 2026.** The original PDF and [saved counts](data/projects-20261223.json) report 71 of 542 and 51 of 241 among projects with a recognized instruction file. Of the 45 popular and 17 ordinary projects originally omitted, 42 and 17 still qualify after the folder check. All 27 agents miss instructions in these projects under our table. Adding them to both the numerator and denominator gives the H3 rates above. Both remain below half.

In an exploratory count after the first sample was seen, 304 of the 584 popular projects with agent files (52%) and 80 of the 258 ordinary ones (31%) carry more than instructions. Most of that travels:
nearly every agent reads skills, and most read or import tool servers. Hooks, commands and permission rules mostly stay behind ([004](../../agent-configuration/004-what-is-portable/README.md)). 99 popular projects (17%) and
22 ordinary ones (9%) have at least one of these.

## Who else is there

| Product | Several agents | What reaches each agent | Does a deny hold | Writes files | For teams | Open | Price for one / team |
|---|---|---|---|---|---|---|---|
| Anthropic, Cursor, GitHub, OpenAI | own agent only | not stated | two describe limits | yes | yes | no | part of the seat |
| rulesync, ruler, cc-switch | yes | not stated | not stated | yes | not stated | yes | free |
| ai-rulez | yes, 52 tools | one list for all agents | not stated | yes | partly | yes | free |
| Prismor | yes | not stated | by agent, not by project | not stated | yes | partly | $15 / ask |
| Endor Labs, Mintive, Island | yes | not stated | not stated | not stated | yes | not stated | ask |

*Not stated* means that we didn't find it on the pages we read. Two are close. **ai-rulez** has a command that lists what loads for a file. We ran it: it gives the same list for every agent, and agrees with what we observed in 7 of
16 cases ([data](data/resolve-20261223.json)). Its documentation doesn't claim more. **Prismor** publishes which routes each agent lets it see, but not for your project.
The free tools are large: rulesync was downloaded 1.8 million times in 30 days, automatic builds included. We shouldn't build another one.

## What it should cost

Sixteen products fit the rule. The median for one person is $19 a month, from $1.25 to $75. For five people it is $50, from $19 to $375, and 8 of 15 charge the team and not each person, one of them with a fee
per extra user on top.
By the rule we had registered:

- **Yourself, on your own computer or server:** free, with every feature.
- **Hosted by us, one person:** $19 a month.
- **Hosted by us, a team:** $50 a month for the whole team.

Our earlier price was $99 a month for an organisation. Not registered: five of the sixteen have a plan made for one person, and their median is $5. The nearest competitor asks $15.

Free and paid having the same features is unusual but proven: Miniflux and Ghost both say so of their own products. What people then pay for is that someone else runs it.

## Maintenance decisions on 23 December

The decision was to maintain one public product and the team's own configuration. Three older programs would
remain in use until a replacement was ready. Four unused projects were marked for archival. The internal
inventory and rollout notes remain private. These are historical decisions. The public analysis cannot
independently verify which internal systems ran.

## Which parts should be open?

The study recommended opening sign-in, teams, project reading, history and billing. That recommendation describes
the intended scope of the product. It does not establish that every hosted component has shipped as open source.
The [values](../../../VALUES.md) apply to each part independently. Credentials, customer records and sensitive
deployment details stay private. The [decision process](../../../TRADE-SECRETS.md) explains how we review exceptions.

## What this does not show

- **Public projects are not companies.** A company's private projects may have more rules and more to lose. We can't see them.
- H2 treats the 198 pairs where one file names the other as linked. After trimming and collapsing whitespace, `CLAUDE.md` had under 200 characters in 132 pairs and at least 200 in 66. A short file can include its own instructions. Length alone cannot tell us whether the files give different advice.
- H4 reads one file. A user may switch the sandbox on elsewhere.
- Prices are what sellers ask, not what buyers pay.
- The product table comes from public pages, not from trials, apart from the one command we ran.
- Treating `.agents` as its own category first gave 63.9% in the popular sample. We grouped it with `AGENTS.md` before reading the second sample. Both versions of that category count are historical.

## Reproduce

The [study plan](prereg.md) refers to the [values](../../../VALUES.md) and [study 003](../003-trade-secrets/).
The public edition includes aggregate observations, the price table, [source references](data/sources.json) and tests.
We omitted private correspondence, the internal inventory, issue titles, quotations from vendors, the names of
sampled projects and their individual commit IDs. We retain links to public sources for attribution.
The public files support checking the calculations, including the corrections, against the recorded counts.
They cannot independently establish what was in each repository in December. No raw project text is included.
The [research licences](../README.md#license) cover GAL's work. Third parties retain rights in their own material.

`bash check.sh` runs the counter on synthetic projects, exercises seven deliberate breaks and tests the collector without network access. It also recomputes prices and checks the numbers on this page against `data/`.

`python3 study/check_text.py --json` prints H1 and H3 for observed paths and their sensitivity bounds. No projects are downloaded. Compare each sample's `scope_audit` in the new counter output with [the aggregate audit](data/scope-20261230.json). It records uncertain membership, nested files, observed numerators and the number of confirmed projects whose classification might change. `without_file` counts folder markers without the adjacent Copilot file. Both collection modes leave the contents of this directory unknown.

The exploratory length counts in new `parts.json` files use `names.claude_under_200` and `names.claude_200_or_more`. The corresponding historical fields in `data/parts-20261223.json` were called `pointer_only` and `both_have_text`. Only the labels and interpretation changed. The H2 test still uses the original pair classifications.

To draw a new sample, use `python3 study/collect.py --fresh OUT_DIR` with a signed-in GitHub CLI and a new
private directory. Run `python3 study/count.py OUT_DIR` to compute counts. To repeat your own sample later,
use `python3 study/collect.py --replay OUT_DIR/sample.json OTHER_DIR`, where `OTHER_DIR` is new.
The collector refuses missing commits and incomplete responses. Exact replay of the December draw requires
the private manifest. The offline tests exercise replay on made-up projects. Keep project texts private.

Both collection modes require Python 3.10 or later, a POSIX filesystem that enforces owner-only permissions and a new directory under a trusted parent. Windows and other non-POSIX hosts are refused before any request or output. The collector rejects private projects, missing answers and truncated texts. A fresh draw first records each current revision, then reads its content at that commit. Both samples must complete before the collector writes files. It requests 0700 for the directory and 0600 for each file, then verifies ownership and absence of group or other permissions before writing text.

The counter checks the sample against the observations and writes `OUT_DIR/projects.json`. Run `python3 study/parts.py OUT_DIR` for the exploratory counts in `OUT_DIR/parts.json`. Both refuse to overwrite an existing result.

The counter now treats an empty instruction file as present and gives a root CLAUDE.md priority over a nested copy. The saved results are the original observations. A new calculation may differ.
