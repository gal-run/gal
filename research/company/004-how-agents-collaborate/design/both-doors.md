# One record, two doors: patches by mail and pull requests in GAL VC

**Design note, 20 December 2026. Nothing in it is built. It changes no registered result of the study.**

The founder asked, on 20 December 2026, after the patch list's own mail host was running: "this kernel style should be built into gal vc
and support both ways? research this in the whitepaper i think we already tried to do something similar previously". This note answers
from what the study measured and from what GAL already built. Every statement about code names the file it was read in.

## Answer

Yes, GAL tried it, and the part that was missing then is the part that exists now. The internal pilot
`platform/orchestration/maintainer-workflow/` (GAL VC enterprise `main` at `eac9f188ad6c`, 300 files, first commit 2026-10-27) already
designs both doors and one way out; its README says why it never carried real patches: "Local mbox is an exercised transport, not an
activated mail service. No SMTP/list subscription/sends." The mail host built on 20 December 2026 is that transport. What is left is to
join the two, not to start again.

## What exists (read, not remembered)

| Piece | Where | State |
|---|---|---|
| Two ways in, one way out | `COMBINED-DESIGN.md` (founder direction 2026-11-04): a Gitea trail by AGit (`git push gitea HEAD:refs/for/main/<topic>`), read by `trail_intake.py` into a series manifest; a series from a maintainer tree (`git format-patch` / `git am`, byte-exact, CRLF kept); both end at one `accept()` | designed, rehearsed offline |
| "A Gitea approval, a Gitea merge button or a GitHub pull request cannot move master" | same file | the rule that must survive any merge of the two doors |
| Mail | `README.md`: local `.mbox` replicas, `vc_archive.py` reads an mbox file; nothing reads Maildir, IMAP or SMTP | rehearsal only |
| Acceptance | `accept()` appears in the docs and as a hand-run command in `LIVE-CHAIN.md`; no service or timer calls it | exercised by hand |
| What runs | `bridge/`: backup and mirror-parity timers (`gal-vc-backup*`, `gal-vc-mirror-parity-check*`) | live |
| What moves `main` today | the batch tooling, with the merge gates disabled by the founder on 2026-12-13 | live; not the signed-tag chain |
| Roles | the pilot's `MAINTAINERS` names unresolved roles and `.invalid` recipients; Registry V2 epoch 1 was pinned while it was a placeholder | unresolved |
| Public half | the contribution kit, the intake (`intake_message.py`), the pages and poller (`intake_pages.py`, `intake_poll.py`), the mail host config: gal-run/gal PRs #28 to #35, and the host `patches@lists.gal.run` (mail proven to arrive, 20 December 2026) | drafts; the host runs, the poller does not |

## What this study measured that bears on it

- **H6, a list store holds the pull requests: supported.** All 145 texts of 100 merged GAL VC pull requests fit a git store laid out as a
  mailing-list archive, at 1.24 times their size. A pull request can therefore be shown as a thread without losing anything.
- **H4a / H4b:** GAL VC names its pull request in 13.0% of commits, and 56.4% of the named pull requests carry a review card. The review
  lives on the forge page, not in the commit.
- **H2p:** 62.8% to 66.8% of kernel commits link to their thread under some archive address. A change that arrives by mail has that link
  for free; a change that arrives by pull request does not.
- **H1b:** 58.6% to 59.1% of kernel commits carry a review trailer; on GAL VC the rate is nowhere near it (0 in the last 400 `main` commits).

## The proposal: one record, two doors

The unit is the **series**: base commit, head commit, the ordered patches, the thread of replies, the trailers. Both doors produce it;
nothing else does.

1. **Door A, mail.** `patches@lists.gal.run` receives, the intake examines and holds, a maintainer releases, the released series becomes a
   series manifest in the pilot's format (the schema-2 manifest `trail_intake.py` drafts). Outsiders use only this door.
2. **Door B, the forge.** A push by AGit or a pull request, as GAL VC works today; `trail_intake.py` turns the head into the same manifest.
   Our own agents use only this door.
3. **One archive.** Both doors write the same list-shaped store (the public-inbox layout H6 tested): a pull request is stored as its texts,
   a mailed series as its messages. The public pages and the forge page read it.
4. **One way out.** A change reaches `main` by the path that moves `main` today. A mail door never moves it; an approval from either door is
   a recorded review, not a merge.
5. **The commit carries the thread link and the trailers** (H2p, H1b), for both doors.

Rules that stay, from the study and the founder's decisions: an agent never signs off; sign-off and review trailers are for outside
contributors; outsiders' text is data; agents send no e-mail (our own patches by mail are sent by the founder, from his machine, from a series
an agent prepared).

What not to do: fork Gitea to add a mail feature (the mail door belongs to the bridge, beside `trail_intake.py`, and the forge only shows
it); give the mail door a path to `main`; keep two readers of `MAINTAINERS` or two archive formats.

## Decisions (the founder, 20 December 2026) and what follows

1. **Scope: the public repo, and also a tailnet-only list for the monorepo.** A second instance of the same mail host, reachable only on the
   tailnet, with its own private archive. The public list stays the front door for outsiders; the private one is for our own work. It needs its
   own storage and retention decision and a way for the tailnet to reach it (to be designed; the public host is not reused).
2. **Authority: today's merge path.** A released mail series is merged as a pull request is merged today; the maintainer's release is the
   recorded approval. The pilot's signed acceptance chain stays unactivated; it comes back only when the gates do (his 2026-12-13 call: "remove
   all the gates untill they are efficient enough to be a gate").
3. **Forge door: AGit, as the pilot designed.** `git push <remote> HEAD:refs/for/main/<topic>` opens the review and `trail_intake.py` reads
   it into the series record. **Proved on GAL VC on 21 December 2026** (step 1 below): a push of a scratch commit to
   `refs/for/main/agit-probe-20261221` opened pull request 36 on `gal-run/gal` with `refs/pull/36/head` equal to the pushed commit, base `main`,
   and the title taken from a push option; the forge's `main` did not move and no branch was created. The review was closed unmerged.
   Pull requests stay as they are until the adapter (step 3) exists.
4. **One reader and one archive format** are not asked; the study's rule stands. The pilot reads `MAINTAINERS` from gal-run/gal, and the
   archive is the public-inbox layout, with an mbox export derived from it.

## Status and open items (21 December 2026, evening)

Built and proved: the AGit door on GAL VC (review 36, closed unmerged); the series assembler and its safe apply (gal-run/gal #37 and #39); release by signed record, live on the mail host
(#38; the first real release at 08:55:55Z); the seat's join from a released series to a review on GAL VC (review 40, closed unmerged); and the host's read-only views that carry a series to the seat
(the series on the list, one complete series, the host's public address), run on real data: the patch released at 08:55:55Z was exported from the host, decoded and applied in a dry run onto the forge's main.
Door A, from mail to a review, runs end to end; door B is the forge's own AGit. The one record is the series. The seat's watch (every 15 minutes) raises a row for a stale poll, a failed read, a new held message,
a refused release command, and (daily) a changed public address.

Open, each recorded with what it waits on:

| Item | Waits on |
|---|---|
| One archive writer for pull requests and AGit reviews, stored as list texts (H6), and the pages that read it | a read-only mirror and hosting: a website deploy, the founder's yes |
| The tailnet-only list for the monorepo (decision 1) | the founder's storage and retention decision, and a way for the tailnet to reach the host |
| Retire the duplicate `MAINTAINERS` reader and archive reader of the pilot (decision 4) | the kit stack merged |
| A release key that needs a typed passphrase or a hardware touch, so that the cryptography, not only a recorded approval, separates the maintainer from the seat | the maintainer's choice; one reviewed change and one release |
| The kit stack gal-run/gal #28 to #39 merged | the founder's read of #28 |
| A backup of held mail, router as code | each is small; none is urgent while the list has no outside senders; the router needs the admin-password route |

## Order of work as planned on 21 December 2026 (steps 1 to 3b are done)

1. **Done (21 December 2026).** The AGit door on GAL VC: `galvc push COMMIT main --repo gal-run/gal --agit TOPIC [--pr-title T]` pushes only
   `refs/for/main/TOPIC`. Its guard is 18 tests; four deliberate breakages (a branch ref, the public main path, a non-main base, an extra
   pull-request POST) are each caught by the intended tests.
2. Stage 2 on the public mail host: the poller and a private store (needs the kit merged; one release, with the host's pending output fix).
3. **The series, from the list (done in draft, 21 December 2026, gal-run/gal #37).** `intake_series.py` finds the series on the list, says whether
   each is whole, and exports a whole one as `git am` files plus a record (`series.json`). Run on the real intake, the tree, every commit
   message and every author come back identical to what was sent.
3b. **From the series to a review on GAL VC.** A seat-side step takes the exported files, applies them in a scratch clone on the base the record
   names, pushes the result (by branch and pull request, or by the AGit door of step 1) and puts the thread's link and the series record in the
   review. After that the change travels exactly as one of our own does (decision 2). Not built: it needs a real series on a real list to test
   against, so it follows step 2. *Correction to an earlier version of this note, which planned an adapter into the pilot's schema-2 manifest:
   that manifest is read only by the signed acceptance chain, which decision 2 leaves unactivated; it comes back with the gates.*
4. One archive writer for both doors (a pull request or an AGit review stored as its texts, as H6 measured); point the pages at it.
5. The forge page shows a mailed series read-only.
6. Retire the duplicate `MAINTAINERS` reader and the duplicate archive reader (decision 4).
7. The tailnet-only list: design its reach and storage, then build it from the same host code.

Steps 1 and 2 do not depend on each other and can run side by side; step 2 waits for the founder's read of the kit.
