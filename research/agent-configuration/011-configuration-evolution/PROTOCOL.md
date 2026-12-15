# 011. Changes over time

M45 and M46 use the schedule in [010](../010-configuration-effectiveness/PROTOCOL.md). They change
the project convention under controlled conditions. M47 below adds natural revision histories.
This protocol was fixed before retrieving history. Earlier researchers already examined sampled passages
from the endpoint files in E003. They did not use trajectories for the sample.

## M47. Development of repository instructions

Take every AGENTS.md and CLAUDE.md entry in the dated [E003 sample](../E003-what-are-the-use-cases/data/rules-sample-20261214.json).
Those are the two root files in that frame that occur in the 008 naming experiment.
Keep all 50 of each including retrieval failures. The frame required an available file with sufficient
prose. The sampling unit is a path in a repository. The same project can occur twice.

For each entry use the public commits endpoint at its recorded revision, with that exact path,
up to 20 results in the server's order. Stop on an incomplete list request rather than switching
to a live branch. Reverse the returned list to put the anchor last. Read the selected blob at each
revision without executing its contents. Check the latest bytes against E003's hash. A 404 between
two fetched versions is an unavailable snapshot, not proof of deletion. Compare adjacent available
pairs only when no returned revision lies between them. Results cover the returned history, with
no rename following or reconstruction of all branches. A sequence of twenty may be left-censored.
Only a path with at least two successfully retrieved endpoints contributes to the endpoint change.
For the primary endpoint comparison also require a complete history in the returned window.

Measure the difference in byte length, sign of change, and normalized nonblank-line retention.
Strip both edges of each line, preserve case, punctuation, duplicate occurrences and internal whitespace.
Count retained lines by multiset intersection. Compare the initial and final available files and
adjacent transitions. An edit can reorder lines without changing this count. Count how often a later
revision restores an earlier exact file after at least one different file, and whether there are both
growth and shrinkage within one path. Treat lines as text, never as independent directives.
Compare with the 32,768 byte project budget observed in 008 as a hypothetical single-file budget.
Record exits, entries and intervals above that reference. CLAUDE.md is a size comparison and this is
not a claim about another product's default. No individual author, intent, model attribution, stale
meaning or frequency across all repositories may be inferred.

For a structural check at each recorded endpoint, inspect its recursive tree. Exclude truncated trees
from all structural denominators. Count ordinary files with the three primary names, the directories
with more than one of them, and standard files beneath other standard files. Select a deepest chain
of standard files by maximum number of these files, breaking ties by the total bytes then the
lexicographically smallest path. Also count all chains of standard files ending at their directories
that exceed the reference budget. Include the sizes of ancestor files. Do not read unrelated blobs.
This describes potential resource pressure. It does not reconstruct what any person actually loaded.
The controlled experiments establish behavior for the stated settings and profiles only.

Retain commit identifiers, blob digests and aggregate counts for replay. Do not redistribute source
text, personal information, messages, transcripts or account data. Compare paths within file family
and report denominators. No statistical test or post-hoc filter on content.
