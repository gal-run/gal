# M38 · Will a reviewer keep the same patch in another representation?

**Exploratory follow-up.** On the first transfer pass the model explicitly retained 84 of 108
starting proposals. For the eligible Sonnet 3.7 starts that count was 4 of 87. The sources differ
in many ways. One potentially consequential difference is how the preceding edits are written.

This check was added after seeing the initial and Sonnet 3.7 results, during collection of the
Sonnet 4 panel. It uses the same 36 issues and the initial Codex answers from the first pass.
We inspected equivalence and representation counts before making any new calls. The intervention
cannot affect the fitted policies, original response tables or primary analysis.

## Intervention

Draw three fresh, tool-free plain reviews of each of the 36 initial patches. The issue, original
source and instruction are identical. Give each reviewer only one rendering of the preceding
JSON edit array. All reviews replace the same numbered lines in the original source or return
an empty array to keep the proposal. Check admission and the withheld audit as in M28.

1. **Original.** The unaltered initial reply. Each is already in compact JSON.
2. **Explicit newline.** Supply the final line terminator in every nonempty replacement where
   the receiver would have supplied it. Preserve edit ranges and ordering. A terminal newline
   in the replacement is encoded inside the JSON string. Change no other whitespace.
3. **Archive format.** Compute replacement ranges from the original and changed source bytes
   with the same [diff converter](study/history.py) used for archived patches. Encode final
   line terminators explicitly.

Check that all three versions reconstruct exactly the same changed module bytes before collection,
and bind them to the same issue and base. Every explicit version differs from its original.
The explicit and archive versions have identical text on 19 issues, providing a repeat-prompt control.
On 17 issues an additional change in the edit representation remains. Collect all three even on
exact prompt ties. Assign each of the six presentation orders to six tasks in salted hash order.
Use a fresh session per call and the same isolation, usage and stop checks as the original panel.
Do not tell the reviewer the source, condition, order, or measured outcome of the first patch.

## Readout

The first contrast is the change in **explicit retention**, the fraction returning an empty array,
under the explicit newline versus original representation. Compare paired wins, ties and losses.
Measure separately how often the returned candidate produces the same changed bytes, how often the
receiver delivers the same edit or retains the same refusal, how often a reviewer is refused and
how the audited outcome changes. Report token use, elapsed time and incomplete executions.
For the archive condition, also compare the two subsets with identical and different explicit prompts.

These calls test a review response to identical underlying edits, with one new reply per condition.
They do not give the effect of the representation on routing. The policy observes edit counts and
sizes, which could themselves change under another representation. They cannot establish why
a different author produced a different patch. No new replies are available to policy selection.
