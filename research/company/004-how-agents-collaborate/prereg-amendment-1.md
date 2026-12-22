# Preregistration amendment 1: two definitions corrected, tested on cycles not yet read

Registered 20 December 2026, after the first measurement of H1 to H3 (`data/kernel-20261220-run1.json`, the kernel's cycles
v7.1..v7.2 and v7.2..v7.3) and after an exploratory look at the same two cycles, and before the cycles v6.19..v7.0 and
v7.0..v7.1 were read. The commit that adds this file is the registration. The original registration, `prereg.md`, is not
edited: its hypotheses and thresholds stand, and their results are reported as registered.

## What the first measurement found

As registered, over v7.1..v7.2 and v7.2..v7.3:

| | Threshold | v7.1..v7.2 | v7.2..v7.3 | |
|---|---|---|---|---|
| H1a, two or more sign-offs | 90% | 83.5% | 85.0% | not supported |
| H1b, a Reviewed-by, Acked-by or Tested-by | 40% | 58.6% | 59.1% | supported |
| H2, a Link to lore.kernel.org | 50% | 13.4% | 15.1% | not supported |
| H3, first-parent merges dated in the merge window | 85% | 48.8% | 46.2% | not supported |

## Why two definitions are corrected

**H2 named one address.** H2 asks whether the kernel ties a commit to the thread that preceded it. Among the `Link:` trailers
of those two cycles, the host `patch.msgid.link` (8,874 and 10,206 trailers) outnumbers `lore.kernel.org` (2,377 and 3,130).
`patch.msgid.link` is the short address that the kernel's patch tooling writes and that redirects to the list archive. H2 as
registered counted one spelling of the thing its question is about.

**H3 counted merge commits.** H3 asks whether the kernel's work arrives in the merge window. A merge made after the first
release candidate is usually a small pull of fixes, so counting merges weighs a fix pull the same as the pull of a whole
subsystem. Counting the commits that each merge brings gives 13,410 of 16,418 and 15,263 of 18,765 non-merge commits (81.7% and
81.3%) arriving through merges dated in the window.

Both numbers were seen on the cycles v7.1..v7.3, so the amended hypotheses below are tested on other cycles.

## Amended hypotheses

**H2p (a commit points to its thread, under any of the archive's addresses).** At least 50% of the non-merge commits in each
of the cycles v6.19..v7.0 and v7.0..v7.1 carry a `Link:` trailer whose host is `lore.kernel.org`, `lkml.kernel.org` (path
`/r/`) or `patch.msgid.link`.

**H3p (the work arrives in the window).** At least 75% of the non-merge commits in each of the same cycles arrive through a
first-parent merge dated no later than the tag of that cycle's first release candidate.

These are replications of an exploratory observation on cycles not yet read. The thresholds are set below the values seen in
exploration (about 69% to 71% by trailer count for H2p, 81% to 82% for H3p). A pass shows that the pattern holds on other
cycles; it does not show that the thresholds were predicted before any data were seen.

H1a is not amended and not retested: its result stands as not supported.

## GAL VC: what the first measurement found, and one definition corrected

As registered, over the last 400 non-merge commits of `galvc/enterprise` main at `375149c4f8c9`
(`data/galvc-enterprise-20261220.json`):

| | Threshold | Result | |
|---|---|---|---|
| H4a, the commit names a pull request | 80% | 13.0% (52 of 400) | not supported |
| H4b, of the pull requests named, those with a review card | 50% | 56.4% (62 of 110) | supported |

H4 is therefore not supported as registered. The exploratory counts, over the last 400 first-parent entries of main, show why:
243 are merge commits and 157 are direct commits to main. 202 of the 243 merge commits (83.1%) name their pull request in the
subject ("Merge GAL VC PR #N"); the pull request's own commits do not. 118 of those 202 pull requests (58.4%) carry a review
card.

**H4a asked where the commit names its review, and the forge names it one level up.** The link from a change to its review
sits in the merge commit, not in the commits that carry the change. A kernel commit carries its own `Link:`, which survives a
cherry-pick or a rebase; a merge commit's subject does not. The comparison the study needs is therefore between the kernel's
commit-level link and GAL VC's merge-level link, and H4 as registered measured only the first kind.

## Amended GAL VC hypotheses

Tested on the first 50 first-parent merge commits of `galvc/enterprise` main made after the commit
`ba1e1551d05035179c7e5ffbccc8f168fc337ecd` (the forge's main head at 07:19 UTC on 20 December 2026, before this amendment was
committed), so on merges not yet made when this was written.

**H4p (a merge names its pull request).** At least 80% of those merge commits name a pull request in their subject.

**H4q (a merged pull request carries a review card).** At least 50% of the pull requests those merges name carry a review card
from the review service.

H4p replicates an exploratory 83.1% and H4q an exploratory 58.4%, with thresholds below them, so the caution given for H2p and
H3p applies. The founder's decision of 13 December 2026 to disable the merge gates is part of the background: a pull request
merged after it need not carry a card.

## Not changed

H5 (2 of 5 channels linkable, supported) was measured once and is not amended. H6 and H7 are not yet measured.

## Decision rule, restated

The decision rule of `prereg.md` is unchanged, with one clarification. A mechanism is judged against (i), the kernel's data
show it is used, by the registered hypothesis and, where an amendment corrects that hypothesis's definition, by the amended one
as well. Both results are reported; neither is dropped.

## Measurement

`study/measure_kernel.py --cycles 2 --skip 2` reads the two kernel cycles named above, and
`study/measure_galvc.py --after ba1e1551d050 --merges 50` the merges on GAL VC. If fewer than 50 merges exist when it is run,
the result is marked `enough: false` and is run again later; no earlier look counts. Their tests are in this commit, and the first runs, as the
scripts made them, are in this commit and the one before it.
