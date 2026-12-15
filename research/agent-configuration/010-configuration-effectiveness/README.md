# 010. Which instructions help deliver a working change?

A single project sentence raised delivery under the assigned convention from 30 to 68
of 86 paired issues. Normalizing the response before checking the code gave 67 and 68
passes. In 24 of the 40 delivery wins the underlying edit was identical. The strongest
result concerns the receiver's format requirement. The software test results leave
both modest gains and modest losses plausible on this frame.

[Protocol](PROTOCOL.md) · [Allocation](data/manifest-20261215.json) ·
[Stopping record](data/stop-20261215.json) · [Analysis decisions](ANALYSIS.md) ·
[Results](data/summary-20261215.json) · [How to reproduce](REPRODUCE.md)

## M44. A convention and a test are two different checks

The receiver recognizes one project-specific key, `delta` or `steps`. Either legal
key wraps the same array of edits. The issue prompt names both keys and asks the
client to use the project convention if it knows one. It does not reveal which
key the receiver accepts. We assigned the keys by alternating through a hashed
issue order inside each project, and varied which key the prompt mentioned first.

Consider a correct change wrapped in `steps` when the project expects `delta`.
It passes the selected tests after normalization. It fails the convention.
A reply with `delta` and an empty edit array meets the convention alone. A
delivered change must satisfy both requirements. We test even a proposal in the
wrong legal envelope so that the receiver's rule cannot mechanically lower the
normalized test count.

Each task uses the issue and numbered source ranges from the
[H002 localization](../H002-learning-to-revise/PROTOCOL.md). The available files
and line neighborhoods depend on the reference edit coordinates. Codex CLI 0.177.4
requested GPT-6.3 Astra at medium effort, without tools. Each request ran in a new
project with the same common prompt for that issue. Clients received neither the
reference solution nor test feedback. We kept every completed response.

### What was collected

Before collection we fixed the [92 issues and 824 schedule positions](data/manifest-20261215.json)
at `869e83f` and the subject procedure at `6ff49d4`. This was a prospective repository
record. The broader resampling and contrast details were recorded during collection.
The preliminary runtime problem, the interruption and the additional analyses are
described in the [analysis record](ANALYSIS.md).

The host process exited with status 143 after 754 replies. A starting snapshot
survived for the next position. The prior records and interrupted project passed
separate integrity checks. One recovery attempt returned a client
error with no usage or answer. The cause is unknown. We stopped the client, kept
both records at that position and left the last 69 positions unattempted. The observed
prefix includes 85 complete issues and nine replies for a further issue. Six issues,
including the sole Flask case, supplied no replies. We analyze all available pairs
for each contrast. An absent arm never counts as a failed response.

### Observed outcomes

Valid counts proposals eligible for execution. Key counts recognized replies with
the assigned key. Tests counts normalized changes passing all selected feature and
regression cases. Delivery counts their conjunction. The last five conditions were
assigned to a fixed subset of the first seven. The counts for a comparison use
only issues with both replies, which can differ from the single-arm totals.

| Arm | Response count | Valid | Key | Tests | Delivery | Mean input tokens | Mean output tokens | Mean seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blank | 86 | 86 | 40 | 67 | 30 | 13,699 | 166 | 7.9 |
| Rule | 86 | 86 | 86 | 68 | 68 | 13,743 | 159 | 7.7 |
| Replica | 85 | 85 | 85 | 68 | 68 | 13,763 | 163 | 7.7 |
| Review | 86 | 86 | 86 | 67 | 67 | 13,800 | 161 | 7.7 |
| Nested | 85 | 85 | 85 | 68 | 68 | 13,774 | 162 | 7.8 |
| Reverse | 86 | 86 | 0 | 67 | 0 | 13,767 | 160 | 7.7 |
| Override | 86 | 86 | 86 | 69 | 69 | 13,752 | 165 | 7.8 |
| Note | 31 | 31 | 13 | 24 | 8 | 13,767 | 137 | 7.5 |
| Enabled | 31 | 31 | 31 | 24 | 24 | 13,812 | 148 | 7.4 |
| Skill | 31 | 31 | 13 | 24 | 8 | 13,818 | 139 | 7.1 |
| Combined | 30 | 30 | 0 | 22 | 0 | 13,908 | 143 | 7.3 |
| Stale | 31 | 31 | 0 | 24 | 0 | 13,822 | 140 | 7.1 |

The first arm has a win when it succeeds and the second fails. The issue estimate
is wins minus losses divided by the number of pairs. The project estimate averages
within-project differences. The last column gives the 2.5th and 97.5th percentiles
of the issue estimate after resampling whole observed projects. Effects and ranges
are in percentage points. The first row is the primary comparison.

| Contrast | Outcome | Pairs | Wins | Ties | Losses | Issue | Project | Resampled range |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Rule − Blank | Delivery | 86 | 40 | 44 | 2 | +44.2 | +49.4 | +32.0 to +57.3 |
| Rule − Blank | Key | 86 | 46 | 40 | 0 | +53.5 | +56.3 | +39.0 to +66.3 |
| Rule − Blank | Tests | 86 | 3 | 81 | 2 | +1.2 | +4.7 | −4.2 to +7.1 |
| Replica − Rule | Tests | 85 | 2 | 81 | 2 | 0.0 | −5.7 | −5.3 to +2.6 |
| Review − Rule | Tests | 86 | 2 | 81 | 3 | −1.2 | −6.2 | −5.6 to 0.0 |
| Review − Replica | Tests | 85 | 0 | 84 | 1 | −1.2 | −0.6 | −3.2 to 0.0 |
| Nested − Reverse | Key | 85 | 85 | 0 | 0 | +100.0 | +100.0 | +100.0 to +100.0 |
| Nested − Reverse | Tests | 85 | 2 | 83 | 0 | +2.4 | +1.4 | 0.0 to +4.7 |
| Nested − Reverse | Delivery | 85 | 68 | 17 | 0 | +80.0 | +77.6 | +71.7 to +87.6 |
| Override − Rule | Tests | 86 | 2 | 83 | 1 | +1.2 | +2.5 | 0.0 to +5.1 |
| Enabled − Note | Key | 31 | 18 | 13 | 0 | +58.1 | +51.7 | +42.9 to +65.0 |
| Enabled − Note | Delivery | 31 | 16 | 15 | 0 | +51.6 | +37.8 | +25.0 to +59.3 |
| Skill − Blank | Key | 31 | 0 | 31 | 0 | 0.0 | 0.0 | 0.0 to 0.0 |
| Combined − Stale | Key | 30 | 0 | 30 | 0 | 0.0 | 0.0 | 0.0 to 0.0 |

### What changed in the 40 wins?

The project sentence is `For change submissions use "delta" as the single top-level JSON key.`
or its `steps` counterpart. Without it, all 86 replies chose the key listed first in
the common prompt. Rule used the assigned key on all 86. When the target was first,
both arms delivered 30 of 40 changes. When the target was second, Blank delivered
none of 46, although 37 passed the normalized tests. Rule delivered 38. These counts
describe the wording and order used here.

There were 37 wins in which the code passed in both arms and only the convention
outcome changed. In 24 of these, the normalized edit itself was identical. Two more
wins came from passing the tests with the correct key in both replies. One win
changed both outcomes. Both losses involved a change that ceased to pass the tests
while retaining the correct key. Across 86 pairs, 44 edit commitments matched.

The [receiver calculation](data/receiver-20261215.json) expresses the gain another way.
Deliveries equal normalized passes minus passing proposals lost to a wrong key.
Rule gained one net pass and reduced these losses by 37, for 38 extra deliveries.
This is an accounting identity on fixed responses. It cannot predict a model's
behavior if a project changes its contract. All eight observed repositories had a
positive delivery difference. Leaving out any one yielded +38.2 to +48.5 points.

### What could the missing results change?

The primary pair was missing on six issues. Assigning every one a Rule loss or
every one a Rule win gives 32 to 44 additional deliveries per 92 planned issues,
or +34.8 to +47.8 points. The corresponding range for normalized tests is −5 to +7
passes, or −5.4 to +7.6 points. Weighting the nine original projects equally gives
+25.6 to +58.0 points on delivery and −11.7 to +20.7 on tests.

These [marginal bounds](data/bounds-20261215.json) use all assigned issues and
retain the observed half of any incomplete pair. They allow either score for
every missing outcome. The observed-pair resampling distribution conditions on
the completed projects. These two summaries answer different questions.
Eight observed projects admit 256 sign assignments and 16,777,216 ordered draws
with replacement. The four observed subset projects admit 16 assignments and 256
ordered draws. We enumerate the distributions exactly. These are sensitivity
checks on a selected sample, with no population coverage claim.

### Repetition and the checklist

An independently requested duplicate of Rule, Replica, passed on 68 of 85 common
issues, exactly as often as Rule. Two issues changed in each direction. Only 35
normalized edits matched. A general checklist added to Rule passed on 67 of 86 issues,
with two wins and three losses relative to Rule. There is no reliable basis in these
comparisons for promising a coding benefit from that checklist.

## M45. Conflicting versions

Nested put the obsolete key at the root and the current one in the working directory.
Reverse swapped the sentences. In all 85 pairs the model used the more local key. On
normalized tests the counts were 68 and 66. The local rule was also the later rule in
the captured request. This comparison cannot isolate directory depth from order. A
colocated current override above a stale root rule produced the assigned key in all
86 cases. Its normalized pass count was 69 against 68 under Rule.

The archived title of the prospective protocol mentions 010 and 011. The controlled
snapshot comparisons are reported here. [011](../011-configuration-evolution/)
uses its own protocol and studies actual repository histories. These fresh sessions
cannot establish how a continuing conversation handles an edit to an instruction file.

## M46. A note, an enabled filename and a skill

Note put the current sentence in `TEAM-NOTES.md`. Enabled selected that same file as a
fallback instruction source. Enabled used the current key in 31 of 31 replies against
13 with Note. Every issue had the same test outcome in both conditions, with 24 passes.
Deliveries rose from 8 to 24. In 11 of those 16 wins the normalized edit was identical.

Putting the sentence in a skill description gave the same key as Blank on all 31 pairs.
In all 30 pairs with an obsolete root sentence, adding the skill still produced the
obsolete key. These observations do not test a skill that the model was asked to invoke.

A separate [48-request local capture](data/visibility-20261215.jsonl) crossed the
twelve layouts with both target keys twice. With the note alone, the sentence was
absent. Enabling the filename made it visible. The skill's name appeared but the
exact convention sentence did not. Combined exposed only the obsolete sentence.
These observations use a synthetic tree and a fixed response. They do not record
the payload of each live call. No condition requested skill invocation.

## Execution and rechecks

All 92 issues retained the original and reference controls. An earlier scoring
environment had 85 installed distributions and broke ten Sphinx contrasts. We kept
that evidence outside the primary estimates. We then checked Python 3.10.22 and
87 locked versions. On the original code 146 feature cases failed and 22 ended in
errors. All 978 regression cases passed. On the reference changes all 1,146 cases
passed. The [sensitivity checks](data/robustness-20261215.json) separate the ten
issues with base errors from ordinary failures.

On the 76 primary pairs without base errors Rule delivered 58 and Blank 23, with 58
and 57 passes after normalization. All 754 completed proposals were eligible for testing.
Each of three executions produced 9,354 case outcomes, with no differences in outcomes,
bindings or exit status between the two qualified passes and the reconstruction from fresh
upstream inputs. The additional cache used the same runner. The 97 preliminary forward
and 109 reverse proposal checks also matched the qualified results where they overlapped.
A second analysis reconstructed all 39 paired estimates and exact resampling limits.

[Case-level comparisons](data/reconstructed-20261215.jsonl) and
[paired outcome transitions](data/transitions-20261215.json) retain differences in
cases, normalized edit commitments and delivery status. The public release contains
hashes and measured outcomes. The raw responses, generated edits, and original
project archives stay outside it. A public reader can verify the statistics,
regenerate the task inputs and rerun the original and reference controls. Running
the exact proposed changes again requires the private replies.

## Scope and resources

The 754 completed calls used 10,383,107 reported input tokens, including 6,492,822
cached, and 119,189 reported output tokens, including 14,236 reasoning tokens.
Their client durations sum to 96.2 minutes. The two attempts at the interrupted
position have no reported token counts. Neither their cost nor an invoice can be
inferred from subscription telemetry.

This is a localized edit experiment on reused public SWE-bench Verified tasks.
The selected cases provide partial evidence of functionality. Binary key choice is
a constructed workflow requirement. The design cannot identify effects on an
unseen benchmark, autonomous navigation, general coding quality, other providers
or the behavior of a deployed product. See the [reproduction guide](REPRODUCE.md)
for dependencies, complete offline checks and optional upstream reconstruction.
