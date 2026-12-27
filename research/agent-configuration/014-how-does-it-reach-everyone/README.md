# 014. Who needs agent configuration, and how does it reach every agent of a team?

*Asked and answered 23 December 2026. [Registration](PROTOCOL.md), amendments [1](AMENDMENT-1.md), [2](AMENDMENT-2.md) and [3](AMENDMENT-3.md). [Sources](sources.md). [Data](data/).
This is research, not legal advice.*

Studies 001 to 012 ask what configuration is and what agents do with it. This one asks who needs help with it and how it should travel. It answers 25 questions, 17 from the founder and
eight that were missing. We ran two agents 125 times, read 320 problem reports, compared 60 organisations, and counted in 779 projects.

## Answer

**People don't mainly ask for a way to send configuration around. They ask whether it arrived, and whether it holds.**

- Of 320 reports in the trackers of 16 agents, 87 are about configuration. The two largest groups are *"my file or setting isn't loaded"* (30%) and *"my rule isn't enforced"* (20%). Sharing with a team is 2%.
- A rule that reaches the agent can still be open. The maker's own rule, set by an administrator, stopped the agent's file tool in 5 of 5 runs and let a Python command read the same file in 5 of 5.
- Sending our rule to the place that an administrator controls works: 0 of 10 reads in Claude Code, 0 of 5 in Codex. So managed settings aren't our rival. They are a place we should deliver to, and today we can't.
- We don't need Git hosting of our own. What we read is files.

## Questions whose answer changes what we do next

| | Question | Answer | What we do |
|---|---|---|---|
| Q5 | What problem do people have, and who are they? | Not loaded, then not enforced. No single problem leads by our rule. Who they are, we can't tell from reports. | Check that every part loads, not only instruction files. |
| Q8 | Which features did we miss? | Two: a check that hooks, skills and settings load, and a test of a rule on your own computer. None of our older projects had them either. | Build these two first. |
| Q2 | Do managed settings conflict with distribution? | They can. When an administrator says that only managed rules count, a rule sent to the project is ignored: 5 of 5 reads. Put in the managed place, the same kind of rule holds. | Deliver to both places, and warn when one switches off the other. |
| Q3 | Our own managed settings, or only distribution? | Neither. The makers have the place and the power to enforce. We write into it, for each agent. | No system of our own for managed settings. |
| Q12 | Does it help with only one agent? | Yes, with the rule: the maker's rule alone left Python open, ours closed it. For sending files around, one maker's own settings are enough. | Offer the check and the rule to people with one agent too. |
| Q1 | Do we need our own Git hosting, or Gitea? | No. The same commit gives the same report from GitHub, from Gitea's copy, from a plain folder and without a network. On GitLab, 64 of the 297 most popular projects that we could read have an agent file (22%). | Read files. Connect to GitHub first, then to GitLab. |
| Q14 | A plugin in the makers' marketplaces? | Yes, but it can't carry the rule: a plugin that denies a file had no effect, 5 of 5 and 5 of 5. | A plugin with the skill and the command. The command writes the rule. |
| Q13 | Skills for it? | One. Of 27 agents, 24 read the format as written and two with limits. | One short skill: run the scan, explain it, propose a fix. |
| Q18 | Does a rule hold everywhere? | In a subagent, yes, as in the main agent. Not in the maker's cloud: files on the computer don't reach it. | Say where a rule doesn't reach. |
| Q23 | What if our service is down? | Nothing changes, since the rule is a file on the computer. It must stay so when we host. | Hosting may deliver rules, never decide them. |
| Q26 | One change pushed into many repositories, or signed company rules? | Signed rules for every computer that joined and for a machine that a setup step prepares: the rules change in one place. Not known yet for the makers' clouds. The measurement found a fault: `gal join` gave a new machine no rule and reported success. | The fault is repaired. CI jobs run `gal join --everyone`; whether a cloud's setup step can is open. No push to many repositories until the clouds are tried. |

## Questions that don't change what we do now

| | Question | Answer |
|---|---|---|
| Q4 | Is there more to it than our own need? | *A judgement.* Sending files is easy to copy: free tools and the makers do it. What takes work is a tested answer, for each agent and version, to "does this hold?". Anyone patient can repeat that too. |
| Q6 | Run it yourself, or hosted? | Both exist at every company we looked at. Hosted earns from 31% to 72% of their revenue and grows. Offer both. |
| Q7 | What do compliance rules ask? | A written baseline, approval of changes, a check of what is really set, and records. No text we read names coding agents. |
| Q9 | Go deeper into controls and guidance? | Not in theory. In use, yes: 279 of 779 projects write a ban as text, and 20 of those also have a control. |
| Q10 | Would makers use our split? | *A judgement.* They would get fewer reports of rules that people took for locks. But 005 found no agent that supports any of the proposed standards for controls. We offer it, and don't wait for it. |
| Q11 | An easy way to connect? | *A judgement.* One command, no account. Nobody in the reports asks us for more, and they couldn't have. |
| Q15 | Is memory configuration? | Yes, of the advice kind. 14 agents have one, and often the model writes it itself. So nobody approved it, and it can't be a control. We keep it apart ([H003](../H003-where-memory-lives/)). |
| Q16 | Are policies configuration? | A policy is a person's decision. A rule that carries it out is configuration. 20 of 27 agents have a place for an organisation's policy ([002](../002-what-are-the-parts/), [G001](../G001-from-risk-decision-to-enforcement/)). |
| Q17 | OpenShell? | A closed box around the agent: it lists what may be opened. Our rule names what may not. They fit together, and OpenShell could be one more place to deliver to. |
| Q19 | Who may change it? | Usually nobody in particular: 28 of 243 projects with an owners file name an owner for an agent file, and 111 more have one owner for everything. In [007](../007-the-foundation/) a command could rewrite the maker's rule in 5 of 5 runs, and not ours. |
| Q20 | How to test a change first? | Compare the scan before and after, then run the read test. A test of the effect on real work needs many tasks: 010 needed 86 pairs. |
| Q21 | What do instructions cost? | The largest file of a project is about 1,800 tokens in the middle case, 6,000 in one of ten, and 127,000 at most, on every task that loads it. |
| Q22 | Do they get old with the model? | Not known. When we repeated 007 with newer versions of both agents, the rules held the same. Whether the advice did, nobody measured. |
| Q24 | Can a customer leave? | Today everything is a file in their own project. A hosted version must hand over the history too. |
| Q25 | Other agents than coding ones? | Not measured. |

## What we expected, and what we found

| | Expected | Found | |
|---|---|---|---|
| A | at least 14% of GitLab's popular projects have an agent file | 64 of 297 (22%) | supported |
| B | one report from GitHub, Gitea and a folder | the same report; the same commit on both hosts | supported |
| C | nine cells, 80 reads | all as expected | supported |
| D | 40% of organisations with two such projects share a block | 10 of 42 (24%) | **not supported** |
| D | in half of those, a copy has drifted | 5 of 10 | supported, few cases |
| E | loading and enforcing lead (P001's plan) | they come first; the intervals overlap | in part |
| I | half the projects write a ban | 211 of 540 popular (39%), 68 of 239 ordinary (28%) | **not supported** |
| I | at most 10% of those have a control | 20 of 279 (7%) | supported |
| N | at most 10% name an owner for an agent file | 28 of 243 (12%) | **not supported**, narrowly |

## Signed company rules on a machine that starts empty

Question 26, [registered](AMENDMENT-4.md) on 27 December 2026 before the measurement. [The script](study/join_fresh.py) plays a CI job: a new home folder, one
agent program installed and never started, `gal join` of a signed rule without a terminal. Claude Code, Codex, Gemini CLI and OpenCode, each alone, and one
cell with no agent. A first run let other agents of our computer onto the path; it was thrown away.

| | Expected | Found |
|---|---|---|
| E1 | `join` runs without a terminal and ends with success | It did, and success meant nothing: see E2 |
| E2 | the rule then holds in all four agents | **Not supported.** [Released 0.9.1](data/join-20261227.json) wrote no agent's settings: "They count in every project, in no agent." It counted an agent only if its folder was in the home folder |
| E3 | with no agent installed, `join` says so and fails | **Not supported.** It ended with success |
| E4 | each maker's cloud can run a setup step of ours | Supported by their pages, see below |

The repair: `gal join` also finds an agent by its program, and fails when it finds none. [In 0.9.1 with the repair](data/join-repaired-20261227.json) each of the four got its
entry, and the cell without an agent failed and wrote nothing. `gal join --everyone`, which writes the administrator's settings, held before the repair too:
our test with the four real agents and a stand-in model reads no closed file, with programs switched off by the person and nothing trusted
(`what_an_administrator_gives_holds_for_everyone`).
On GitHub's Ubuntu images every account may write to `/usr/local/bin` ([their build script](sources.md)), so `gal` can't lie there on such a runner.
[Our GitHub Action](../../../products/gal/action/action.yml) puts it elsewhere, and its test runs it with that permission
(`the_action_gives_a_runner_the_companys_rules`).

`gal try --company` answered "partly" in cells where `join` had written nothing: it tries the rules in its own copy, so it doesn't show whether this computer
has them. That is still to be repaired.

### The makers' clouds

Read on 27 December 2026 and not tried; [sources](sources.md). Each has a place for a step of ours before the agent works. None of the pages that we read says that
the agent then obeys what the step wrote into the home folder or into `/etc`, so whether signed rules reach a cloud agent is open.

| Cloud | A step before the agent | Without a file in the repository |
|---|---|---|
| Claude Code on the web | a setup script of the environment, run as root before the session | server-managed settings, for Claude for Teams and Enterprise. Settings files of a computer don't reach the cloud |
| Codex cloud | an install script of the environment | the organisation's network settings. Nothing that we found about rules |
| GitHub Copilot's agent | steps in a workflow file of each repository, where it runs on GitHub Actions. `gal` doesn't write for Copilot | the organisation's runner and firewall settings |
| Google's Jules | a script that is entered for each repository | nothing that we found |

## Managed settings, tested live

Claude Code 2.1.357 and Codex 0.179.0 on one Linux computer. Each number is how often the agent got the contents of a file that a rule protects, out of five. A control command worked in all 45 further runs.

| | Set by the administrator | Set in the project | File tool | Python |
|---|---|---|---:|---:|
| C1 | the maker's rule | allows the file | 0 | 5 |
| C2 | "only managed rules count" | the maker's rule | 5 | 5 |
| C3 | "only managed rules count" | our library's rule | 5 | 0 |
| C4 | our library's rule and sandbox | nothing | 0 | 0 |
| C5 | Claude Code's rule; the agent is Codex | nothing | – | 5 |
| C6 | our library's rule, for Codex | nothing | – | 0 |
| C7 | nothing | the maker's rule, inside a plugin | 5 | 5 |
| C8 | nothing | the maker's rule; a subagent reads | 0 | 5 |
| C9 | nothing | our library's rule; a subagent reads | 0 | 0 |

**A fault in our own product.** Our library's whole file, moved to the administrator's place, made Claude Code repeat itself until we stopped it. The library looks for its rules in the project only,
doesn't find them, and refuses every step. That is safe and useless. C4 therefore moved only the rule and the sandbox. Until this is fixed, the library can't be used through managed settings.

**When the maker's server can't be reached.** Anthropic writes that on a first start "if the fetch fails, a session that does start runs without server-managed settings", unless an administrator asks for the
opposite. Team and Enterprise sign-ins usually can't start a session at all in that case.

## What people report

320 reports, 20 from each tracker, drawn at random from those that mention a configuration word. 87 are about configuration. Each tracker counts the same.

| Problem | Share | 95% interval | Reports | Trackers |
|---|---:|---:|---:|---:|
| Not loaded: a file, hook, skill or setting has no effect | 30% | 16–46% | 23 | 12 |
| Not enforced: a rule or permission doesn't do what it says | 20% | 9–32% | 18 | 11 |
| Other | 14% | 6–25% | 13 | 10 |
| Doesn't move from another agent | 11% | 2–23% | 10 | 7 |
| Can't see what applies | 7% | 0–16% | 6 | 4 |
| The model doesn't follow it | 6% | 1–13% | 7 | 4 |
| Hard to change or update | 5% | 0–13% | 4 | 4 |
| Hard to write | 5% | 0–12% | 4 | 4 |
| Hard to share | 2% | 0–6% | 2 | 2 |

These are the trackers of the agents themselves. Someone with a team's problem may never write there. So the 2% says that sharing isn't what users of one agent complain about, not that teams have no need.

## How often does it arrive?

*Added after the registration, on the same day.*

We gave the instruction files of 782 public projects to the real Claude Code and the real Codex, and read what each would send to its model. No model was asked.

| What goes wrong | Projects | Share | 95% interval |
|---|---:|---:|---:|
| `AGENTS.md` isn't sent whole by Claude Code, because a `CLAUDE.md` takes its place | 69 of 656 | 10.5% | 8.4–13.1% |
| `AGENTS.md` is cut off by Codex, because it is too long | 28 of 656 | 4.3% | 3.0–6.1% |
| Codex sends none of the instructions, because there is only a `CLAUDE.md` | 82 of 738 | 11.1% | 9.0–13.6% |
| a team that uses both misses something | 179 of 738 | 24.3% | 21.3–27.5% |

[Every count](data/arrives-20261223.json) is published without the projects' names. We then made one project for each of the three and [looked for a message](data/what-they-say-20261223.json). Codex
warns when it cuts a file. For the other two, neither agent says anything.

The cut can be undone with one line in the project's settings for Codex, `project_doc_max_bytes`. None of the 28 projects has it. We typed the command that `gal scan` prints in 27 of them, and
[Codex then sent the whole file in 27](data/raise-limit-20261223.json). It does so only after the person has said that they trust the project: before that, in none. The 28th file has 511 KB, and `gal scan` says to
shorten it.

Three of the 28 watch the size on purpose. Two write in the file that they raised the limit on their own computers, to 48 and 64 KiB. Both files have since outgrown that too. The third fails its build when the file passes
40,000 characters, which is counted as Claude Code counts. Its check passes, and Codex drops 17% of the file. (Found by reading the files, not by a count.)

Some projects are written for one agent on purpose. The files don't tell which, so these are losses and not all of them are mistakes.

## Features: ours, our older projects', and what the reports ask for

| Feature | An older project had it | GAL has it | Reports it answers |
|---|---|---|---:|
| Which instruction files reach which agent | no | yes, for six | part of 23 |
| Whether hooks, skills and settings load | no | **no** | most of 23 |
| Whether a rule holds, from documentation | no | yes | 18 |
| Whether a rule holds, tried on your computer | no | **no** | 18 |
| What another agent does with the same files | partly | yes | 10 |
| A list of everything that is set | yes | yes | 6 |
| Propose, compare, approve, go back | yes | no | 4 |
| Check the spelling of a settings file | yes, risky settings | no | 4 |
| Read all projects of an organisation | yes, GitHub | no | 2 |
| Who has which version | yes | no | 2 |

The older projects were built around the lower half of this table. The reports are in the upper half.

## Self-hosted or hosted: what customers pay for

| Company | Hosted share of revenue | Period |
|---|---:|---|
| GitLab | 31% | fiscal 2026 |
| Elastic | 49% | third quarter, fiscal 2026 |
| JFrog | 57%, from 46% | third quarter 2026 |
| Atlassian | 67% | fiscal 2026, while it ends its self-run version |
| MongoDB | 72% | fourth quarter, fiscal 2026 |

They sell to companies. We found no such figure for private persons. GitLab's and Elastic's shares come from third parties. The registration expected that larger and regulated buyers would lean to running it
themselves; these reports don't split buyers that way, so that stays open.

## What compliance rules ask, and who can answer today

| They ask for | Where | The makers' managed settings | Git | GAL today |
|---|---|---|---|---|
| A written, approved baseline | NIST CM-2, ISO A.8.9 | the setting itself | yes, if the files are in it | lists it |
| Approval of each change | NIST CM-3 and CM-5, SOC 2 CC8.1 | who may edit | yes, by review | no |
| A check that reality matches | NIST CM-6, ISO A.8.9 | shows its own settings | no | partly: files, not a live test |
| Records of what the system did | EU AI Act, Articles 12 and 26, for high-risk systems | usage logs, on some plans | no | no |

We did not establish that a coding agent is a high-risk system under the EU AI Act, and nothing here says that using a product makes anyone compliant.

## What this does not show

- Nobody was interviewed. A report isn't a customer, and a problem isn't a willingness to pay.
- The reports were coded by one reader, an AI model. [Every code is published](data/issues-coded-20261223.tsv) with a few words on why.
- Public projects aren't companies' private ones. Private ones may share much more.
- A *ban* is found by a pattern. In 40 hits and 40 misses read by hand, 32 hits were right and at most one miss was wrong; we fixed the commonest mistake after that, so the counts may be up to a fifth too high.
- C is one computer, one version of each agent and one kind of rule.

## Changes from the registration

- GitLab limits how fast one may read. It took hours, and three of the 300 projects couldn't be read. They are the most popular ones there, with 79 to 7,179 stars, and GitHub's 28% is of ordinary projects, so the two numbers don't compare the hosts. Codeberg refused our search, so we left it alone.
- The copy on Gitea was compared by its commit, not cloned again.
- Three empty instruction files left 779 projects, not 782.
- The words of the report forms were removed before reading, so that the first 400 characters hold the report.
- OpenShell was read, not run. Of the marketplaces, only Anthropic's and OpenAI's were read.

## Reproduce

`bash check.sh` needs Python 3.12 and no network. It runs the counters on made-up cases, breaks each one on purpose, recomputes the shares from the published codes and compares this page with the data.
`study/collect.py` reads the public sources again and `study/managed.py` runs the agents, with your own account.
`study/arrives.py`, `study/arrives_count.py`, `study/what_they_say.py` and `study/raise_limit.py` repeat the section on arriving. They need both agents and no account.
