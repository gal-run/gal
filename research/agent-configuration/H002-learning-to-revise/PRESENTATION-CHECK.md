# What does the order of a review explain?

The [paired plan](REPRESENTATION.md) compared the explicit newline rendering of each of
36 edits with its original representation. Both give exactly the same source bytes before
review. The reviewer sees each in a fresh plain review. An empty array means “keep this edit.”
[Results](RESULTS.md) distinguish this response from the final file and its audit outcome.

The reviewer explicitly kept 29 originals and 18 explicit versions. It changed from keeping
to editing on 11 issues and never changed the other way. It kept both on 18 issues and edited
both on seven. These comparisons use one reply for each rendering on each issue.

In six of the 11 switches the new response restated the original source bytes. In the other
five it changed the delivered file. The seven issues with two revision responses also had
different deliveries. In total **12 of 36 deliveries differed and none of the 36 scores did**.
Both conditions delivered 30 passing and five failing patches and withheld one.

## Two repeat checks

The original primary-pass review had exactly the same prompt as the new original-format
review. Of these 36 pairs, 27 returned identical text. Two switched from keeping to editing
and two switched the other way. That comparison also changes the time of collection.

The plan included a second repeat control. On 19 issues the explicit and archive renderings
gave identical prompts. One of these 19 pairs disagreed on explicit retention. On the 17
remaining issues the range representation changed as well. There were two disagreements
in this group, one in each direction. The only score difference between the explicit and
archive conditions occurred on Seaborn 3069, where the two prompts were identical. The
explicit draw passed and the archive draw failed. Attributing that loss to a change of ranges
would be an error. Neither group supplies another independent sample of problems.

## A finite reference for the order effect

We added this calculation **after** seeing the retention difference. In 18 cases the original
came before the explicit version. There were three fewer retentions of the explicit version
on those issues. On the other 18 there were eight fewer. Can a simple preference for an
earlier or later request account for every difference?

Keep each issue's three response positions fixed. Within an issue, leave the archive rendering
in its actual position. Call the remaining positions early and late. Within each of the three
groups of 12 issues the original appears early on exactly six. As a reference, consider
every way to place the original label on six early and six late responses in that group.
This leaves the counts of all six presentation orders unchanged.

| Archive position | Only early kept | Only late kept | Agreed | Assignments with all disagreements favoring original |
|---|---:|---:|---:|---:|
| First | 0 | 2 | 10 | 210 |
| Second | 0 | 4 | 8 | 28 |
| Third | 3 | 2 | 7 | 35 |

If only the early reply retains the edit on $r$ issues and only the late reply does so on
$s$, favoring the original on every disagreement fixes its position on those $r+s$ issues.
The remaining $6-r$ early labels can be placed in $\binom{12-r-s}{6-r}$ ways. Across the
three groups $210\times28\times35=205{,}800$ labelings favor the original by 11. Interchanging
labels gives the same count favoring the explicit form. These are the two most extreme effects.
They account for $411{,}600$ of the $\binom{12}{6}^3=788{,}889{,}024$ balanced assignments.
A [second count](study/check_presentation.py) enumerates the 924 possibilities within each
group and convolves the three integer distributions.

The reference changes labels on fixed observations. The actual order was determined by a
salted hash. It does not follow that every relabeling was equally likely in the experiment.
The fraction is a description of the finite reference, without a population significance
claim. The test cannot identify a preference for the reviewer's own work, distinguish every
effect of response timing, or tell us how a policy would route the reformatted inputs.
