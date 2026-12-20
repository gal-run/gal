# Preregistration amendment 4: how the kernel decides what is done

Registered 20 December 2026, after the founder clarified the planning question: "how do they decide what needs to be done". It is
about who proposes work and who decides it stands, not about the calendar (amendment 3). It is registered before the author
domains, the reporters and the committers of the kernel's last eight cycles were counted for this question. The commit that adds
this file is the registration. Earlier files are not edited.

## The question

When nobody owns a backlog, what puts a piece of work on the list, who does it, and who decides it is accepted?

## Disclosure: what was read before registering

- The kernel's own statements: its "Early-stage planning" chapter says "most Linux kernel work is" done "in a corporate environment"
  and that "nobody is obligated to review or comment on ideas posted by others"; its HOWTO points a person with no task to the Kernel
  Janitors' list of simple problems and to the bug tracker, "only a handful of kernel subsystems use it actively"; and its
  management-style document says "The name of the game is to avoid having to make a decision", to turn big decisions into small ones
  by making sure that "you can always undo the damage later by backtracking", and that "the people you manage had better know the
  details better than you".
- The 2.0% share of commits with an automated reporter (amendment 3). No domain, committer or reporter count of any other kind
  was computed.

## Hypotheses

Over the non-merge commits of the last eight completed cycles:

**H14 (the work is paid for by companies).** At least 75% of commits have an author address at a company domain. A domain is
personal when it is a free-mail provider (gmail.com, googlemail.com, outlook.com, hotmail.com, live.com, msn.com, yahoo.\*, proton.me,
protonmail.com, pm.me, icloud.com, me.com, qq.com, 163.com, 126.com, sina.com, gmx.\*, web.de, mail.ru, yandex.\*, fastmail.com,
hey.com, tutanota.com, zoho.com) or `kernel.org` (an address a maintainer keeps for life, whatever the employer).

**H15 (no one company sets the agenda).** The largest single author domain accounts for at most 20% of commits, and the ten largest
together for at least 40%.

**H16 (much of the work is a reaction).** At least 10% of commits carry a `Reported-by:` trailer, from a person or a robot: a
report preceded them.

**H17 (someone other than the author decides it stands).** At least 80% of commits were committed under an address different from
the author's: a maintainer applied them. (One person with two addresses counts as two people; the measure can only overstate.)

## Reported, not tested

- **D5.** The number of distinct author addresses and of distinct committer addresses.
- **D6.** The share of all commits made by the 20 committers with the most commits.
- **D7.** The ten largest author domains and their shares.
- **D8.** The shares carrying `Suggested-by:` and `Requested-by:`.

## What the history cannot show

A patch that was rejected, ignored or never sent leaves nothing in git. The list archive holds them, and it refuses automated access
(HTTP 403). The study therefore sees what was accepted, never what was refused, and says so.

## Decision rule

None by threshold. The paper argues from these what GAL VC's equivalent of "who puts work on the list" would be.

## Measurement

`study/measure_origin.py`, tested on a repository built at run time with known authors, committers and reporters.
