# Preregistration amendment 2: signed pull requests and the stable path

Registered 20 December 2026, after the founder pasted a description of the kernel's way of working (a hierarchy of maintainers
with their own trees, patches as email on lists, signed pull requests up the chain, a merge window and a release-candidate phase,
`linux-next`, stable and long-term-support trees), and before the kernel cycles v6.17..v6.18 and v6.18..v6.19 were read. The
commit that adds this file is the registration. `prereg.md` and amendment 1 are not edited.

## What the description added to the study

Most of it was already in scope: the hierarchy and its trees (H7), patches as messages on lists (H6), the merge window (H3, H3p).
Two parts were not: the signed pull request that a maintainer sends upward, and the path by which fixes reach older releases.
Patch versions (`[PATCH v2]`, `v3`) and `linux-next` are described from the kernel's own documents in the paper, not measured:
versions live in the list archive, which refused automated access (HTTP 403), and `linux-next` is a tree that is rebuilt every
day and keeps no history to read.

## Disclosure: what was read before registering

- The kernel's guide to creating pull requests, which says: "Linus will only accept pull requests based on a signed tag. Other
  maintainers may differ."
- One merge commit of v7.2, to see that a merge of a tag carries a `mergetag` header.
- A count of `Cc: stable@` trailers over the 2,000 newest non-merge commits of v7.2 (916), made to see whether the trailer is
  common enough to measure. v7.2 is a cycle already read, so no hypothesis below is tested on it.

## Hypothesis

**H8 (a merge into mainline merges a signed tag).** At least 90% of the first-parent merge commits into mainline, in each of the
cycles v6.17..v6.18 and v6.18..v6.19, carry a `mergetag` header whose tag holds a PGP or SSH signature. A commit's own signature
(`gpgsig`) does not count. Supported if it holds in both cycles. The kernel's guide states this as a rule for one maintainer; the
hypothesis asks whether it holds across a whole cycle.

## Reported, not tested

**H9.** In the same two cycles, the share of non-merge commits that carry a `Cc: stable@` trailer and the share that carry a
`Fixes:` trailer, the two marks the stable path reads. No threshold is registered, because there is no basis for one: the
numbers are reported next to the kernel's description of how a fix reaches an older release.

## Decision rule

Signed pull requests are judged as the other kernel mechanisms are: used (H8), and not already recorded by GAL VC's merge flow.
GAL VC's merges ("Merge GAL VC PR #N") name a pull request and no signed tag. Whether that matters is argued in the paper from
the accountability the signed tag records, not decided by a threshold.

## Measurement

`study/measure_kernel.py --cycles 2 --skip 4`. Its tests, with real SSH-signed tags built at run time, are in this commit; a
negative control that counts any signature in the merge's header fails the intended test.
