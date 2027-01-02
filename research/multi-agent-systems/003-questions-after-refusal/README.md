# When does a follow-up question cease to matter?

If the person declines a translation, asking for its typeface wastes a decision.
But if the original edition needs the same typeface, the question remains.

Study 003 considers known tasks on a directed acyclic graph. Every edge is
mandatory, each task has at most one explicit decision, and replies are supplied
by a trusted caller for the current scope and facts. The caller owns permission,
proof of completion, cancellation and cost. A retained question can still be
premature. Its mere presence authorises no work.

[Protocol](PROTOCOL.md) · [Results](results.json) · [Source](questions.py) · [Lean](Questions.lean)

We tried all 16,932 ordered graphs with decision states through four tasks.
2,807 snapshots contained questions solely about refused branches. Of 16,785
question occurrences, 13,578 remained. At a limit of one, 1,044 snapshots
changed from proposing nothing to allowing consideration of a ready root.
These are exhaustive descriptive counts over the chosen inputs. Many snapshots
describe similar graphs and most have four tasks. No elapsed time or real
person's attention was measured.

Run 'sh check.sh' here using Python 3.12 and Lean 4.36.0. It checks the plan,
the proof without placeholders, the enumerator and the recorded counts. A
temporary version that considers only direct parents must fail on the grandchild.

- Questions.correct and Questions.child relate a recursive Boolean test to an
  existential path of length bounded by the supplied depth. 1,024 Lean cases
  cover every ordered four-node graph and refusal mask. Smaller graphs use
  the same cases with extra isolated nodes. The independent backward search
  and the implementation's forward pass must both agree with the mask.
- Questions.question and Questions.shared specify when an unanswered request
  remains and why one surviving owner suffices. Python also checks that only
  the surviving recommendation and its deadline contribute to the question.
- Refusal is recomputed at each call. A changed answer, changed prerequisites,
  or a new revision demands a new snapshot. The proof assumes ordered mandatory
  edges and trusted classifications. A fallback path, an optional input or a
  changing graph requires a fresh analysis. This is no proof of model judgement.
