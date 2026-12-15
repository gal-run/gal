# 012. Which files can be removed?

15 December 2026. This is an analysis designed after seeing the first discovery results from
[008](../008-behavioral-conformance/). No claims of independent confirmation follow from reusing
those observations. Freeze these criteria before computing the deletion certificates.

## M48. Keeping current and future behavior

Consider each of the 128 small layouts as a set of seven possible sites. Retain a subset of its
files in place. No renaming, rewriting or combining. Use the complete ordered marker sequence at
all four working directories, including empty sequences. Test each primary profile, every nonempty
subset of profiles and all six together. A group requires equality within every profile, with
no requirement that the profiles agree with one another.

Compare the least number of files under five obligations.

1. **Current** preserves all observations today.
2. **Addition** also preserves observations after adding any subset of previously empty sites.
3. **One deletion** also preserves observations after deleting any one originally present site.
4. **Two deletions** additionally allow removing any two originally present sites at once.
5. **All deletions** compare after removing any subset of the original sites.

Apply identical edits on both sides. A deletion of an omitted file has no effect on that side.
Ask how many originally invisible files must be kept for a future edit, how often a currently
minimal subset survives each class of edits, and which small witnesses refute equality.
Report all minima, including ties. Sites never selected by the named profiles might remain removable
even after every deletion. A guarantee on this finite edit alphabet is distinct from a guarantee
on changed file contents, future versions or all possible user tasks.

## M49. Moving the working directory

Compute a second minimum for each profile and layout using only the leaf observation. Examine
what the thinnest such subset would do in the other three working directories. Count an unsafe
minimum if any other directory changes and report whether *every* minimum is unsafe. Do not use
quantity of files as a proxy for the quality or token cost of one document. Use M44 for a separate
empirical comparison of a short and extended instruction. The task scores never choose a file set.

## Checks

Use two algorithms. One examines all smaller subsets and their edit scenarios. Another checks
observation classes and their refinements, with small independently generated counterexamples.
Retain per-profile, per-layout witnesses and a complete count by number of profiles.
Prove the conditions for safe deletion and a limit on merging distinguishable information,
then challenge the statements with modified hypotheses.
