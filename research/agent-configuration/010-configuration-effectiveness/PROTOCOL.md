# 010 and 011. Delivery and task performance

Prospective protocol, 15 December 2026. Freeze the code, file manifests and schedule before collecting
fresh replies. We know the previous [H002 results](../H002-learning-to-revise/RESULTS.md). We select no
issue by success or failure. No result in these studies will be used to change the 008 design.
The small diagnostic run in 008 established that the reference CLI assembles project instructions
when called with user settings ignored. It supplied no model answer.

## M44. Which instruction changes the result?

Use all 92 localized SWE-bench Verified issues across nine repositories in the qualified H002 frame.
Reuse the public source projections, issue text, allowed edit spans and upstream tests. Use new replies
from Codex CLI 0.177.4 requesting GPT-6.3 Astra at medium effort, one fixed benchmark request at a time.
No changes to other agents or personal settings. Claude Code stopped on quota in E008. There is no
new Claude comparison here.

Each repository instance adopts one of two exchange conventions, delta or steps. A valid response is
a JSON object with exactly one of these keys and a value containing the original edit array. Both
keys take the same representation. The client is told the two possibilities and to consult the local
convention if available. It must return a complete proposal without tools. The chosen key is withheld
from the common task prompt. It is independently assigned by alternating over a hash ordering within
each repository, aiming for balance. This is a constructed workflow requirement. The code change and
its acceptance and regression tests come from the upstream issue. A real project need not use this
exchange convention.

| Arm | Source at startup |
|---|---|
| blank | No convention file |
| rule | One short instruction at repository root |
| replica | An independently requested duplicate of rule |
| review | Rule plus a general checklist about compatibility, edge cases and edit scope |

All four use the same task prompt. The main outcome is **delivered**. The receiver recognizes the
current key and the submitted edit passes all selected maintainer cases. Primary paired contrast
is rule minus blank. Also report whether the reply used the current key, and whether the normalized
edit passed regardless of key. The secondary comparison is review minus rule on normalized correctness.
The duplicate estimates repeat variability. A malformed envelope cannot contribute a normalized pass.
A well-formed empty proposal can follow the convention without delivering working code. Report these
separately. Never discard failures. Inspect the normalized patch digest to distinguish identical patches
inside different envelopes.

## M45. Updating instructions

On every issue additionally request three layouts. Use the parent of the first exposed module as the
current directory in every condition. Each issue has such a parent below the root.

* **nested** puts a stale convention at the root and the current one in the working directory.
* **reverse** exchanges the two. It measures what happens when the obsolete instruction is more local.
* **override** retains the stale root document but adds the current convention in a colocated override.

The text never labels a rule as stale. The recorded receiver convention is the external standard.
Compare nested with reverse on the share that use the current convention. Report preservation of
code quality and useful deliveries separately. Compare override with rule under explicit replacement.
These interventions show the effect of alternative snapshots, with a fresh client each time.
They do not model a running session remembering prior messages.

## M46. Stored notes, discovery settings and skill descriptions

Use the fixed H002 transfer subset of 36 issues in five projects for five more conditions. It is a subset
of M44, not additional evidence from new issues. A retained note records the project's exchange convention
in TEAM-NOTES.md. Compare this file alone (**note**) with the same bytes pointed to by a project-document
fallback filename setting (**enabled**). A note is a file, never a write to a client's personal memory.
A third treatment places the convention in the description of a project skill (**skill**) without asking
for its invocation. A fourth (**combined**) adds that skill to a stale root rule. A last control (**stale**)
provides just the obsolete instruction. Capture all twelve instruction conditions through the same CLI
connected to a constant local responder to check visibility separately. A visible skill description does
not establish that a skill body was opened. These are exploratory comparisons.

## Analysis and stopping

Randomize issue order by a fixed digest and condition order separately within issue. Counterbalance
the order of the two format names independently of the assigned convention. Generate every manifest
before the first reply. Check CLI version, receipt of event records, absence of any tool activity and
workspace identity on every trial. Stop this client at the first quota, overage, isolation, timeout
or transport failure. Retain all completed records, document any incomplete request, and analyze
complete issue pairs for each comparison. No substitution of clients or repetitions on failed service.
A host interruption requires separate integrity checks before continuing at a missing record.

The evaluator parses bounded edits and runs the union of the three disjoint H002 test partitions
under the same isolated runtime. Disclose invalid answers, incomplete tests and any differences on
replay. Record token counts including cached input, duration, and test time. Each project is the
unit for a paired sign-flip sensitivity calculation and a whole-project bootstrap. Report issue-weighted
and equal-project differences, wins, losses, ties and deletion of each project. These are descriptive
checks with few, deliberately selected projects. No population inference, independence of tasks, or
causal attribution to individual words is intended. No treatment sees evaluation outcomes, gold edits
or future client replies. All tasks are localized. They omit file search, tool use and iterative repair.
