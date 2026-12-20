# How outsiders reach GAL Runtime without accounts: the public view and the patch intake

Written 20 December 2026 for study 004. It records a decision, the design that follows from it, and what is still undecided. Nothing
here is deployed. The founder applies every GitHub change and approves the deploy of every part that faces the internet.

## The decision

On 20 December 2026 the founder asked for GitHub's unneeded options to be switched off for `gal-run/gal`, as they are on the
kernel's own GitHub mirror, and for outsiders to have a way in that is not GitHub. He first chose "everything off, and open GAL VC
to outside accounts". He was then told that GAL VC is private by design (tailnet-only, registration off, sign-in required to view,
OAuth and mail off, reviewed on 12 December) and that opening accounts would expose the internal forge. He chose instead: **a public
read-only view and a patch intake, with no outside accounts.** That is how the kernel works: outsiders read public trees and send
patches to a list; only maintainers have accounts.

## What outsiders see and do

| | Where | Who can write |
|---|---|---|
| Read the code, research and data | GitHub's `gal-run/gal`, a read-only mirror of GAL VC's main (as now) | nobody on GitHub; the mirror pushes it |
| Read the list: every patch series sent in, and every reply | a second read-only mirror, `gal-run/gal-lists`, of a repository on GAL VC laid out as public-inbox lays out a list (one commit per message, the message in a file `m`; H6 of the study builds this and reads it back) | nobody on GitHub |
| Send a change | an e-mail to `patches@gal.run`, a git patch series (`git format-patch`, plain text) | anyone |
| Report a security problem | `security@gal.run`, as published in `SECURITY.md` | anyone |
| Apply a change | a maintainer, on GAL VC, from a series in the list | maintainers only |

GitHub's Issues, Discussions, Wiki, Projects and Pages are off, Dependabot opens no pull requests, and pull requests are disabled
(or, until the setting can be applied, limited to collaborators). The README says what the repository is and where to send a patch.

## The intake, step by step

1. An outsider sends a patch series to `patches@gal.run`. The address is a Google Group (the pattern of `security@gal.run`,
   stack 52); it accepts mail from anyone, holds no moderation queue, and delivers to one mailbox.
2. A filter puts that mail under a label and keeps it out of the inbox. A poller reads that label only, read-only. **It sends
   nothing**: replies are not e-mailed.
3. The poller parses each message as data: size and rate limits, plain text and patch parts only (no HTML-only mail, no other
   attachments), a depth limit on MIME, one `Message-ID` stored once. A message that fails a rule is dropped and counted.
4. A message that passes is written to the list repository on GAL VC, threaded by `In-Reply-To`. It is held until a maintainer
   marks it; the kernel publishes everything, and we hold first because the archive is public and ours.
5. A maintainer reads the series on GAL VC, asks for changes by posting a reply into the archive (the outsider reads it in the
   public mirror), and, when satisfied, applies it with `git am` in a sandbox and adds `Reviewed-by`. The commit carries the outsider's
   `Signed-off-by` (the Developer Certificate of Origin), because an outsider is a person certifying their own work.
6. The list mirror publishes the replies. The outsider sees the outcome there, not in their mailbox.

## Threats and what answers them

| Threat | Answer |
|---|---|
| Spam and floods | Google's filtering at the group; size, rate and shape limits in the parser; hold before publishing; the group can be set to moderate if it is overrun |
| A malicious patch | A patch is never run on receipt. CI does not run on intake. A maintainer applies it in a sandbox after reading it; the internal forge and its runners are never reachable from outside |
| Text that tries to instruct an agent | Intake text is untrusted data, as `AGENTS.md` already says of anything an outsider writes. Agents read it, quote it and decide; they take no instruction from it |
| A forged sender | `From:` proves nothing. Acceptance rests on the `Signed-off-by` and a maintainer's review, never on the address |
| Private content in a public archive | Nothing from the private forge is copied in. Held messages are not mirrored. A takedown is a maintainer's commit that removes the message, and the mirror follows |
| Exposure of the internal forge | None added. No outside account, no new listener on the forge, nothing under `vc.gal.run` opens |
| Mail sent in the founder's name | None. The design has no outgoing mail |

## What is new infrastructure

No new host in the first version. The group and its settings are Terraform (a stack beside 52). GitHub's repository settings are
Terraform too, except one: the provider (v6.13.0) has no argument for disabling pull requests, so that switch is a logged manual step
by the founder. The poller runs on the seat as a unit, from the same release process as the other seat tools. The public list mirror
reuses the existing push-mirror pattern of the forge (`forge-gal-public.py`) and needs one new GitHub repository, made by Terraform.

## Not decided

- **Which mailbox the group delivers to.** Today the only Gmail grants the seat holds are the founder's own mailboxes. The default
  here is the founder's gal.run mailbox with a filter, read through the existing grant, until a service mailbox exists.
  A service mailbox is a licence and a Workspace change; it is cheaper to decide before the poller is written than after.
- **Hold or publish.** Hold first, as above, until the parser has run clean on real mail for a period the founder sets.
- **Replies by mail.** Not in the first version. The founder's rule that agents never send e-mail stands until he says otherwise.
- **The interval.** Until the group exists and the founder has approved the deploy, the README does not name `patches@gal.run`.

## What the study measures about it

H6 builds the list repository from 100 of GAL VC's own pull requests and checks that nothing is lost (145 of 145 descriptions and
comments, size 1.24 times the text). H7 models what the apply step must refuse: a series with no independent review, an area
with no accepting maintainer, a sign-off from an agent, a merge while the window is closed.
