# Preregistration: who has the configuration problem, who solves it already, and what should it cost

**Public reading copy of the plan recorded on 23 December 2026.** The original is preserved privately.
The summary below replaces two quotations from the internal request. We retain product classifications
and source references in the accompanying data and omit quoted vendor text. The questions, hypotheses,
decision rules and disclosures are unchanged. The study records what the authors had already read under
“Disclosure”. The public commit date is later than the registration.

## Why this study exists

GAL wanted to understand the problems teams encounter when configuring coding agents, the competing tools,
what to charge individuals and teams, and which earlier projects to maintain. The starting decision was
one open product with the same features for self-hosted and managed use, subject to the confidentiality
rules below.

## Questions

1. **Pain.** How often do public projects have the problem our studies 001 to 012 describe?
2. **Competition.** Who already solves which part of it?
3. **Price.** What do comparable open products charge one person and one team for hosting?
4. **Code.** Which of our own configuration code is maintained from now on?
5. **Openness.** Does any part qualify as closed under [`VALUES.md`](../../../VALUES.md) and study [003](../003-trade-secrets/)?

## 1. Pain: a count over public projects

**Samples**, both drawn by script from GitHub's public search on the day of the count, forks and archived projects left out, pushed to since
1 December 2026. *Popular*: the 1,000 with the most stars. *Ordinary*: 100 random creation days between 2015 and 2026 (seed 20261223), and for
each day up to ten projects with 100 to 999 stars in the order the search returns them.

**What is read**: the default branch's file names at the root, in `.claude`, `.cursor/rules` and `.github`, and the text of `AGENTS.md`,
`CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` and `.claude/settings.json`. Only counts are published, never a project's text.

- **H1, more than one agent.** Of projects with any of these agent files, at least 40% carry files written for two or more agents.
- **H2, two texts.** Of projects with both `AGENTS.md` and `CLAUDE.md`, at least 25% keep two different texts: neither the same content, nor a
  link, nor an import or mention of the other file.
- **H3, agents left out.** In at least half of the projects with any agent file, 5 or more of the 27 agents of study 005 start with no instruction
  file at all, by the table of which agent reads which file.
- **H4, a deny with holes.** Of projects whose committed `.claude/settings.json` denies reading a file, at least 80% don't switch on the sandbox in
  the same file. Study 007 found that such a deny stops the file tool and not a script.

H2 can't tell a deliberate difference from drift, and H4 can't see a user's own settings. Both limits are stated with the result.

**Voiced demand**, described and not tested: the most supported issues about another agent's files in the public trackers of the agents, found by
fixed searches, with their reaction counts; downloads and stars of the free tools; published surveys on how many tools one person uses.

## 2. Competition: a table from the vendors' own pages

Twelve products in three groups. *Makers*: Anthropic, Cursor, GitHub, OpenAI, each for its own agent. *Free tools*: rulesync, ruler, ai-rulez,
cc-switch. *Governance companies*: Prismor, Endor Labs, Mintive, Island. For each, from its own public page and with the sentence quoted: (a) covers agents of three or
more makers, (b) tells you for one project which files reach which agent, (c) says whether a deny holds on every route, (d) writes the
files, (e) delivers them to a team, (f) open-source licence, (g) can be self-hosted, (h) shows a price. "Not stated" is its own value and never "no".

- **H5, the gap.** No product has (b) for agents of three or more makers, and none has (c).

## 3. Price: products that are open and hosted

**Rule for the set**: a tool for developers or small teams; an OSI-approved licence for the version one hosts oneself; the maker hosts it for money; a
public price. Candidates named before any price was read: Healthchecks.io, Plausible, Umami, PostHog, Bitwarden, Infisical, Cal.com, Supabase,
Grafana, Unleash, Flagsmith, GrowthBook, Langfuse, Windmill, Gitea, Ghost, Miniflux, Chatwoot. One that fails the rule is dropped and named.
For each: the cheapest paid plan for one person, the cheapest plan that names a team or several members, flat or per person, whether the hosted
version has features the self-hosted one lacks, and the free hosted plan if there is one.

- **H6.** The median cheapest paid plan for one person is at most $15 a month.
- **H7.** Fewer than half of the set give both versions the same features.

**Decision rule.** Personal: the set's median, rounded down to a whole dollar. Team: a flat price per team if at least a third of the set has one, otherwise per
person; the amount is the set's median for five people, rounded down. This replaces our earlier $99 a month only if the founder agrees. Asking prices
show what sellers ask, not what buyers pay: only a real price on a real page can test that, and the study says so.

## 4. Code

For each project of ours that manages agent configurations, by script and by reading: is it running, does our own work use it, is it in the public product,
and which finding of 001 to 012 does it carry. **Rule.** Maintained: it runs today and nothing replaces it yet, or it is the public product. Archived: everything else, once
its useful idea is written down. Nothing old is moved into the public product as it is.

## 5. Openness

Every part the hosted version needs is put to the test in `VALUES.md`: closed only if it is a credential, unpublished personal data, customer data, attack
detail, material we may not redistribute, or an entry in the trade-secret register.

## Controls

- The counter runs first on ten made-up projects with known answers, one for each case above, and must get all ten right.
- Twenty projects drawn by the same seed are read by hand after the count; more than one wrong is a failure and is reported.
- Each deliberate break of the counter (ignoring links, ignoring imports, counting forks) must change a made-up project's answer.

## Disclosure: what had been read

Seven web searches on 23 December 2026, and the pages of Anthropic, Cursor, GitHub, Endor Labs, Prismor and Mintive on price. Seen: rulesync 1,760 stars
and 1.8 million downloads in 30 days, ruler 3,028 and 0.9 million; Prismor's one-person plan at $15 a month; a survey of 906 engineers in which 70%
use two to four tools. We also know from use that a request for `AGENTS.md` in Claude Code has many supporters. No project was counted, no price
in section 3 was read.

## What would change our mind

If H1 and H2 both fail, few projects have the problem and the product should stay a free command. If H5 fails, the product that closes the gap is named
and compared before anything is built for sale.
