# Preregistration: what a forge for agent-written code should take from how the Linux kernel collaborates

Registered 20 December 2026. The commit that adds this file is the registration. Hypotheses H2, H3, H5, H6 and H7 are
registered before the kernel history, the mailing-list archive or the forge's pull request records were read for this study.
This is research, not legal advice.

## Disclosure: what was read before registering

Two things were read on 20 December 2026, when the founder asked whether GAL VC had a Linux-like approach, and so before this
file existed. They are descriptive, not tests.

1. On `main` of the closed monorepo, the last 400 commits were counted by author and by trailer: none carries a
   `Signed-off-by` or a `Reviewed-by`, 299 carry a `Co-Authored-By`, and all 400 are authored by five seat or build identities (309, 44, 34, 9 and 4 commits). H4
   below is therefore written to test something else: where the review that happened is recorded.
2. The kernel's own rules for AI-written patches were read at their public pages (the coding-assistants guide, the
   submitting-patches guide and the report of the 2026 Maintainers Summit that deprecates the `Assisted-by` tag). H7(c) states
   the rule as those pages gave it on that day.

## Question

When most of a project's authors are agents, what should its forge take from how the Linux kernel collaborates (mailing lists,
patch series, maintainers and their trees, merge windows, trailers, sign-off), what must it change, and what does each
mechanism record that a pull-request flow does not?

"Record" means information kept in a durable place that a commit can point to and a program can check: who proposed a
change, what changed between its versions, who reviewed it, who tested it, who accepted it, and who answers for it.

## Subjects

- **The kernel.** The mainline tree at git.kernel.org (`torvalds/linux`) read as commits only, over the two most recent
  completed release cycles, identified by release tags at the measurement date; and one subsystem mailing list's public
  archive (a public-inbox repository on lore.kernel.org), chosen by the rule below.
- **GAL VC.** The `galvc/enterprise` repository (closed; measurements print counts and paths only) and `gal-run/gal`
  (public), each at a commit pinned in the data file.

A subsystem list is chosen as the smallest archive among lists of the `Documentation` and `docs` subsystems whose archive holds
at least 300 patch series in the cycle, so the choice cannot be steered by what it shows.

## Hypotheses

**H1 (the kernel records who handled and who reviewed).** Over the non-merge commits of each of the two cycles:
- *H1a:* at least 90% carry two or more different `Signed-off-by` identities (the author, then each maintainer who passed it on);
- *H1b:* at least 40% carry a `Reviewed-by`, `Acked-by` or `Tested-by`.

Supported if both hold in both cycles.

**H2 (the kernel ties a commit to its thread).** At least 50% of non-merge commits in each cycle carry a `Link:` trailer to
lore.kernel.org, so a reader can go from a commit to the review that preceded it. Supported if it holds in both cycles.

**H3 (the kernel merges in windows).** In each cycle, at least 85% of the first-parent merge commits into mainline are dated
before the tag of the first release candidate (the merge window), and the others are fixes after it. Supported if it holds in
both cycles.

**H4 (GAL VC records review somewhere else).** On the closed repository's last 400 non-merge commits at the pinned commit:
- *H4a:* at least 80% name a pull request number;
- *H4b:* for the pull requests those commits name, at least 50% carry a review card from the review service.

H4 is supported if both hold. If H4a holds and H4b fails, the review that happened is not recorded for most changes.

**H5 (agents coordinate where no commit can point).** Of the five channels the seat's agents use to coordinate (pane messages,
handoff files, parked human-decision rows, memory notes, pull request comments), at most two leave a record in a place a commit
can link to (a git repository or a forge page). Counted from the systems' storage, by listing where each channel keeps its
data. Supported if the count is two or fewer.

**H6 (a list-and-patch record can hold what a pull request holds).** Take the last 100 merged pull requests of the closed
repository at the pinned commit. Re-express each as a patch series (cover letter, one message per commit, one message per
review comment) stored as messages in a git repository laid out as public-inbox lays out a list. Supported if:
- *H6a:* at least 95% of the pull requests' comments and descriptions appear as messages, threaded under the right series;
- *H6b:* the store's size is no more than three times the size of the pull requests' text.

H6 tests feasibility and cost, not whether the record is worth more.

**H7 (formal).** In Lean 4, without `sorry`, a model of a list, a series and a tree, and a reference implementation tested
against it, with these properties:
- *(a)* the archive is append-only, message identifiers are unique, and a thread is a forest rooted at cover letters;
- *(b)* a series is applied to a tree only if a party other than its author has recorded a review of it, and a maintainer of
  every area it touches has accepted it;
- *(c)* a `Signed-off-by` is accepted only from a registered human identity, never from an agent identity (the kernel's rule as read on
  20 December 2026);
- *(d)* a subsystem tree is merged into the integration tree only while a window is open;
- *(e)* every commit in the integration tree has a named responsible party, a human or a maintainer role.

The reference implementation's tests assert each. A mutation of each must fail its test.

## Decision rule

A mechanism is recommended for GAL VC if (i) the kernel's data show it is used (H1 to H3), (ii) GAL VC's pull-request flow does
not already record what it records (H4, H5), and (iii) the list-and-patch record can hold what GAL VC holds today (H6). A
mechanism that fails (i) is reported as folklore, one that fails (ii) as redundant, one that fails (iii) as costly.

## Constraints on the design

The founder's rule that no agent sends email applies: the design under study is an archive that is written through the forge's
API and read with the same tools as a mailing list; it does not send mail. A deployment that sends or receives email is out of
scope until the founder allows it. GitHub stays a read-only mirror of the forge.

## Not tested

Whether the kernel's way of working produces better software for agents than the pull-request flow (no controlled comparison
exists, and this study does not make one); the kernel's culture and its maintainers' load; the legal effect of the Developer
Certificate of Origin; email deliverability; and any forge other than GAL VC and the kernel's own.
