# Contributing to GAL

This repository is open research by GAL Runtime: questions answered from primary sources, with the data and the code behind every
number. Corrections, counter-evidence, reproductions and new measurements are welcome. A counter-example to a claim is the most
useful contribution there is.

New here? [`docs/what-gal-does.md`](docs/what-gal-does.md) says in plain words what GAL does and who needs it. All these guides are also at
[gal.run/docs](https://gal.run/docs), with a menu and a search. Your first patch can take an hour: [`docs/process/first-patch.md`](docs/process/first-patch.md) walks you from a clone to a sent series, by reproducing one study and
recording the result.

## How a contribution works here

You send a change as a **patch series, by e-mail, to the patch list: `patches@lists.gal.run`**. You do not open a pull request or an issue on
GitHub: GitHub holds a read-only copy of this repository, and its issues, discussions and pull requests are switched off.

The maintainers work in a private forge, GAL VC. Your message is written into a public archive of the list (https://patches.gal.run/), with your name and address as you sent them, and is never removed from it. A maintainer, helped by
agents that check the patch and route it, reads it, asks for changes by replying in the archive, and when it is right applies it. You
read the replies in the archive, or follow its feed (https://patches.gal.run/feed.atom). Nothing is sent back to you by e-mail; whether your
mail arrived is at https://patches.gal.run/arrivals.html. The whole path is in
[`docs/process/how-a-change-travels.md`](docs/process/how-a-change-travels.md).

This is the way the Linux kernel takes outside work, adapted to how GAL works: a private forge for the maintainers, and agents that
do the checking, triage and routing while people keep the decisions. It is not a copy; each difference and the reason for it are in
the design notes under `research/company/004-how-agents-collaborate/design/`.

## Where to start

1. Read [`docs/process/submitting-patches.md`](docs/process/submitting-patches.md): what a patch is, what it must say, and the
   sign-off every outside patch carries.
2. Pick something to do from [`docs/process/starter-tasks.md`](docs/process/starter-tasks.md) or from the [open issues](https://gal.run/issues)
   (here as text: [`docs/process/open-issues.md`](docs/process/open-issues.md)), or bring your own. [`docs/process/issues.md`](docs/process/issues.md) says how
   to report a bug and how to take an issue.
3. Follow [`docs/process/first-patch.md`](docs/process/first-patch.md), a worked example from a clone to a sent series.
4. Check it with `python3 -I scripts/check_patch.py` before you send it ([`docs/process/checklist.md`](docs/process/checklist.md)).
5. Send it as plain text ([`docs/process/sending-a-patch.md`](docs/process/sending-a-patch.md)). Find who looks after the files you
   changed with `python3 -I scripts/get_maintainer.py --diff your.patch`; the list is where every area's mail goes.

## What we ask of a change

- **One idea in each patch.** A reviewer should be able to say yes or no to it as a whole.
- **Say why, not only what.** The description is the part nobody can recover later.
- **A change to a measurement changes its script and its dated data file together**, and keeps every number in the text traceable to
  one of them. A new measurement is registered (written down, with what would count as support) before its data are read.
  Each project's README says how to rerun it.
- **Sign it off.** `git commit -s` adds a `Signed-off-by:` line, which certifies the
  [Developer Certificate of Origin](https://developercertificate.org/): that the work is yours to give under this repository's licence.
- **Say what helped you**, if an AI assistant did. A person certifies every patch; an agent never signs one
  ([`docs/process/agents-and-ai.md`](docs/process/agents-and-ai.md)).
- **Be patient.** Nobody is obliged to answer at once, and the maintainers are few. A series that waits has not been refused.

## What happens to what you send

It gets one of three answers in the archive: asked to change (reply with a new version, `[PATCH v2]`), accepted (a maintainer applies it
and adds `Reviewed-by:` and your own sign-off stays), or declined with the reason. See
[`docs/process/how-we-decide.md`](docs/process/how-we-decide.md) for who decides and how.

## Other things

- **A security problem:** [`SECURITY.md`](SECURITY.md). Report it privately, never to the patch list.
- **Conduct:** [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- **Licence:** code under [Apache-2.0](LICENSE), text and data under [CC BY 4.0](LICENSE-TEXT). There is no contributor licence agreement;
  your sign-off and the licence of the folder you change are the whole terms.
- **Who to ask about a file:** [`MAINTAINERS`](MAINTAINERS).
- **Instructions for AI agents working in this repository:** [`AGENTS.md`](AGENTS.md).
