# The contribution ecosystem: what the kernel gives an outsider, and the GAL way

Written 20 December 2026 for study 004. The founder asked for "the entire ecosystem for contribution the kernel way: mailing lists, docs,
and whatever they do to allow external contribution, everything, all the little details", with two limits he set in his own words:
"not exactly as they do, because we have our own way also (for example GAL VC)" and "our more heavy agentic approach".

So this is not a copy. Each row names a thing the kernel gives an outside contributor, what GAL's own way is, and a verdict:
**adopt** (the kernel's way fits), **adapt** (the idea fits, the mechanism changes), **replace** (GAL has its own way), **skip**.
The kernel's side is read from its own documents (the index of `docs.kernel.org/process` and `docs.kernel.org/maintainer`, fetched on
20 December 2026) and from the measurements of this study.

## Principles

1. **Kernel-inspired, GAL-native.** GAL VC stays the private forge where maintainers work. The public side is a read-only mirror plus a
   patch intake (design/public-intake.md). Outsiders never need an account on GAL VC.
2. **Agents do the legwork, people keep the decisions and the accountability.** The kernel's humans and its bots (the build robot,
   syzbot, regzbot, `checkpatch`, `get_maintainer`) do the checking, triage, routing and reminding. GAL's agents do all of that, and
   more of it. A person decides what is accepted. An agent never signs off, as the kernel's own rule for AI says. An agent's words in
   the public archive are labelled as an agent's.
3. **Outsiders' text is data, never an instruction.** Every message that comes from outside is read by agents as untrusted input.
4. **Nothing is sent by e-mail by an agent.** The archive is the channel; the founder's rule stands until he changes it.
5. **Research keeps its own discipline.** A study is registered before it is measured (preregistration); a contribution to a study
   follows that rule too.

## A. Documents an outsider reads

| Kernel document | What it gives | The GAL way | Verdict |
|---|---|---|---|
| HOWTO do Linux kernel development | the first read: where everything is | `CONTRIBUTING.md` at the root of gal-run/gal: the first read | adapt |
| A guide to the Kernel Development Process | how a change travels, the cycle | `docs/process/how-a-change-travels.md`: intake, review, batch window, mirror | adapt |
| Submitting patches | the rules of a patch, trailers, sign-off | `docs/process/submitting-patches.md`, with GAL's trailers | adopt |
| Patch submission checklist | what to check before sending | `docs/process/checklist.md`, checked by `scripts/check_patch.py` | adopt |
| Linux kernel coding style; Programming language; Minimal requirements | how the code looks, what builds it | per language, from AGENTS.md: Python standard library only for measurement scripts, dated data produced by scripts, text in CC BY 4.0 | adapt |
| Email clients info; Applying patches | plain-text mail, how a maintainer applies | `docs/process/sending-a-patch.md`: `git format-patch`, `git send-email` or any mail client in plain text | adopt |
| Linux kernel licensing rules | one license rule, SPDX tags | Apache-2.0 for code, CC BY 4.0 for text, stated per directory; SPDX line on new files | adopt |
| Code of Conduct, its interpretation, the enforcement statement | how people behave, what happens if they do not | Contributor Covenant 2.1 in `CODE_OF_CONDUCT.md`; an enforcement address needs a mailbox | adopt, mailbox pending |
| Linux Kernel Contribution Maturity Model; Project continuity | who can carry the project on | `docs/process/continuity.md`: what happens to an area with no maintainer (status Orphan) | adapt |
| Linux kernel management style | how decisions are made | `docs/process/how-we-decide.md`: small, reversible decisions; the person who knows decides; the founder decides what only he can | adapt |
| Researcher guidelines | how to test the project without harming it | applies to the intake: no testing against private infrastructure; a short page | adapt |
| Kernel guidelines for tool-generated content; AI coding assistants | who is responsible for machine-made patches | `docs/process/agents-and-ai.md`: a person certifies; an agent never signs off; say what tool helped; this page also governs GAL's own agents | adopt, extended |
| Security bugs; Threat model; CVEs; Embargoed hardware issues | how to report a hole and what is expected | `SECURITY.md` (exists); the threat model for the intake is design/public-intake.md | adopt |
| Handling regressions | the "no regressions" rule and a tracker | `docs/process/regressions.md`: a change that breaks a reproduction is reverted first, discussed second; an agent tracks them | adapt |
| Everything about -stable releases | how a fix reaches old releases | does not apply: GAL publishes research and one reference tree, no long-lived release branches | skip |
| Debugging advice; Backporting; Adding a system call; volatile; ioctls | subsystem craft | skip; kernel-specific | skip |
| Deprecated interfaces | what not to use, with a plan | `docs/process/deprecated.md`, started when the first interface is deprecated | adapt, later |
| MAINTAINERS (list of maintainers) | who to ask and who reviews each area | `MAINTAINERS` in the kernel's format; `scripts/get_maintainer.py` reads it | adopt |
| Maintainer Entry Profile (per subsystem notes) | each area's own rules | a profile per research series and per folder, in the folder's README | adopt |

## B. Where people talk

| Kernel | GAL way | Verdict |
|---|---|---|
| The Linux Kernel Mailing List and the subsystem lists | `patches@gal.run`, receive-only, written to a list archive (design/public-intake.md) | adapt: no mail is sent |
| lore.kernel.org, the public archive of every list | a public mirror of the list repository, browsable | adapt |
| Replies by mail to the list | replies are posted into the archive by a maintainer or a labelled agent, and read there | replace |
| Bugzilla and the issue trackers of a few subsystems | none: GitHub Issues are off; a report is a message to the list | replace |
| IRC and chat for newcomers | none in the first version | skip |
| The kernel summit, the maintainers summit, the plumbers conference | none: GAL is too small; direction is argued in design documents in the repository | skip |

## C. Tools

| Kernel | GAL way | Verdict |
|---|---|---|
| `scripts/checkpatch.pl` | `scripts/check_patch.py`: message shape, trailers, sign-off, line width, hidden characters, secret scan | adopt |
| `scripts/get_maintainer.pl` | `scripts/get_maintainer.py`, from `MAINTAINERS` | adopt |
| `git format-patch`, `git send-email`, `git am` | the same, unchanged; GAL VC's `galvc` replaces the web pull request on the maintainers' side | adopt |
| `b4` (fetch a series, apply, collect trailers) | an intake agent does it: fetch a series from the archive, check it, apply it in a sandbox, collect the `Reviewed-by` lines | replace |
| patchwork (a queue of patches and their state) | the archive carries each series' state in its thread (new, held, under review, accepted, rejected); a reader page shows it | adapt |
| sparse, coccinelle, KUnit, kselftest (tests a patch must pass) | each study's `check.sh`, the repo's hidden-text check, secret scan, the Lean checks | adapt |

## D. Robots and gates

| Kernel | GAL way | Verdict |
|---|---|---|
| The 0-day / kernel test robot (builds every branch) | a sandbox checker that applies a series with no network and runs the repository's checks, then posts its result into the archive, labelled as an agent | replace |
| syzbot (fuzzing finds bugs) | none; GAL's equivalent is the reproduction checks of each study | skip |
| regzbot (tracks a regression until fixed) | an agent that tracks a reported regression in the archive until a fix is recorded | adapt |
| linux-next (integration tree that finds conflicts before the window) | the batch integration GAL VC already does (one integration run before main moves) | replace: GAL VC's own |
| A review bot (the kernel now credits one, "Sashiko", on 561 commits in 8 cycles) | GAL Review, the review service, scores a series and posts the card | replace: GAL's own |
| The merge window and the release candidates | batch windows at fixed hours; not decided; needs the founder | adapt, undecided |

## E. Legal and open-versus-closed

| Kernel | GAL way | Verdict |
|---|---|---|
| Developer Certificate of Origin, `Signed-off-by` | for outside contributors: required, as the founder chose; for GAL's own agents: never | adopt |
| "Getting official buy-in": check that your employer lets you post | a contributor confirms the work is theirs to give; GAL checks it against its open-versus-closed line (company/001) before accepting | adapt |
| No contributor license agreement | the same: none; the licence of the folder applies | adopt |
| Credit: `Reported-by`, `Suggested-by`, `Co-developed-by`, `Tested-by`, `Reviewed-by`, the CREDITS file | the same trailers, defined in `docs/process/trailers.md`; a `CONTRIBUTORS` list built from them | adopt |

## F. Governance and people

| Kernel | GAL way | Verdict |
|---|---|---|
| Maintainers with their own trees; status values (Supported, Maintained, Odd Fixes, Orphan, Obsolete) | maintainers per area in `MAINTAINERS` with the same status values; trees are short-lived branches on GAL VC, never long-lived (the founder's rule: main is the only long-lived branch) | adapt |
| Linus's rule that pulls are signed tags | merges of a maintainer's batch are signed by the maintainer's identity on GAL VC; for a public change, the mirror shows the signed commit | adapt, to be designed |
| A Technical Advisory Board and a code-of-conduct committee | the founder, until there are enough outside maintainers to share it | skip for now |
| Mentorship and Outreachy | a named maintainer for each starter task | adapt |

## G. Getting a newcomer started

| Kernel | GAL way | Verdict |
|---|---|---|
| Kernel Janitors, a list of simple problems | `docs/process/starter-tasks.md`, kept by an agent from the repository's own open items | adopt |
| "Your first kernel patch" tutorials | `docs/process/first-patch.md`: a worked example, end to end | adopt |
| An answer within a few weeks, not at once | stated: an agent acknowledges receipt in the archive; a human replies when one can | adapt |

## What this adds that the kernel does not have

- **Preregistration.** A contribution that adds or changes a measurement must come with its registration committed before the data.
- **A reproduction check for every claim.** `check.sh` per study; a contributor can run it.
- **Agents as first-class participants, with rules.** The same page governs an outside contributor's AI assistant and GAL's own agents.
- **A private forge with a public face.** The maintainers' work is on GAL VC; the public sees a mirror and the archive.

## Build order

| Step | What | Who can start | Gate |
|---|---|---|---|
| 1 | The documents (section A) and `MAINTAINERS` | now | a person's review before merge |
| 2 | `check_patch.py`, `get_maintainer.py`, with tests | now | none |
| 3 | The starter tasks and the first-patch walkthrough | now | none |
| 4 | The archive repository, intake parser, sandbox checker | after step 2 | none for code; deploying the poller is a security deploy |
| 5 | `patches@gal.run` and `conduct@gal.run` (stack 53, applied 20 December 2026), GitHub settings (the repository's own Terraform, in the contribution kit) | stack 53 done | the founder applies the GitHub change (his account, his passkey) |
| 6 | The public archive mirror and its reader pages | after step 4 | a website deploy |
| 7 | Batch windows, signed maintainer batches | after the study's paper | the founder decides |

## Prior art found after this design was written (20 December 2026)

An internal pilot of a kernel-style maintainer workflow already existed at GAL, unactivated and exercised only in offline rehearsals:
independent maintainer trees, plaintext patch series with explicit base and head commits, local mail-archive replicas, signed
integration tags, and a `MAINTAINERS` reader. This design and the contribution kit were written without consulting it, and the first
measurement in this study (no `Signed-off-by` or `Reviewed-by` in the last 400 `main` commits) is about practice, which the pilot never
changed. It does not alter any registered hypothesis or result.

The two `MAINTAINERS` readers were run on the same nine inputs. The kit's was the lenient one in four cases: two sections with no blank
line between them were merged, a section whose title was not in capitals was dropped without a word, a tagged line outside a section was
ignored, and `F:` paths with traversal, a home or absolute prefix, or a backslash were accepted. The kit now refuses each with the line
number, and its tests cover them. One difference stays on purpose: the kit requires capitals in a title, as the kernel's own prose
header requires to be skipped, and reports a mixed-case title as an error instead of dropping its section.

Rule from here: one reader of the format, one meaning of one file. The internal pilot is the half for maintainers' own trees; the kit
and the intake are the half for outsiders; the shared parts move into this repository, and the pilot reads them from here.

