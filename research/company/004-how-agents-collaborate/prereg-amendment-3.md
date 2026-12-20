# Preregistration amendment 3: how the kernel plans ahead

Registered 20 December 2026, after the founder asked "how the kernel plans work ahead (if they even plan), or is it just
contribution however you want to unless it's compiling?", and before the kernel's release-tag dates, its release-candidate
counts and the `Reported-by` trailers of its last eight cycles were computed for this question. The commit that adds this file is
the registration. `prereg.md` and amendments 1 and 2 are not edited.

## The question

Does the kernel plan, and if so, where does the plan live: in a roadmap, in a calendar, in the contributor, or in automated gates
that decide what is allowed to stand?

## Disclosure: what was read before registering

- The kernel's development-process documents: "Early-stage planning" (the contributor posts plans early, to the right list and
  maintainer, but "nobody is obligated to review or comment"), the process overview, the deprecation list, the regression-handling
  guide (a bot, regzbot, tracks regressions) and the stable rules. None of the 11 documents saved for this study contains the word
  "roadmap".
- A search of LWN's pages found the old debate on whether the kernel needs a roadmap: Torvalds can state a vision but "is unable
  (and unwilling) to force anybody to work on" it; predictability comes from a nine-to-ten-week cadence (articles 114804 and 1050317),
  and the 2026 Maintainers Summit discussed contribution gating (article 1099594).
- Nothing was counted. Release-tag dates and trailers were not looked at.

## Hypotheses

**H10 (the plan is a calendar).** In each of the last 20 completed release cycles, the time from the previous release tag to the
tag is between 56 and 84 days (8 to 12 weeks). Supported if at least 18 of the 20 intervals do.

**H11 (the calendar has a weekly beat).** At least 90% of the release-candidate tags of those 20 cycles were created on a Sunday,
in the timezone recorded in the tag.

**H12 (the end is decided late, by readiness).** The number of release candidates before the release is 7 or 8 in at least 80% of
those 20 cycles; the release is not scheduled for a day fixed in advance.

**H13 (automated gates feed the work).** In the last 8 completed cycles, at least 5% of non-merge commits carry a `Reported-by:`
trailer that names an automated reporter: an identity containing `syzbot`, `kernel test robot`, `kbuild test robot`, `kernelci`,
`lkp@intel.com`, `[bot]` or `bot@`. This is the part of the founder's phrase "unless it's compiling": the build and test robots
that find what breaks after a change is merged.

## Reported, not tested

- **D1.** The number of paths whose name contains `roadmap` in the tree at the latest release tag, with the first five.
- **D2.** The number of files under `Documentation/ABI/obsolete/` at that tag, and how many of them say a removal is planned
  ("removal", "will be removed", "removed in").
- **D3.** The counts of the `S:` (status) values in `MAINTAINERS` at that tag: Supported, Maintained, Odd Fixes, Orphan, Obsolete.
- **D4.** The ten most frequent automated reporters among the `Reported-by:` trailers of H13's cycles.

## Decision rule

The findings describe how the kernel plans; they decide nothing for GAL VC by threshold. The paper argues from them what GAL VC's
equivalent would be (a cadence of merge windows, gates that run before and after a merge, the contributor's own plan posted to a
list) and what it would not copy (a roadmap the kernel itself does not have).

## Measurement

`study/measure_planning.py`, tested on a repository built at run time with known tag dates, weekdays, release-candidate counts and
reporters.
