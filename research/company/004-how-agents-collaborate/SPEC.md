# Contract: an archive of patches, and what may be done with it (study 004)

This is the behaviour that [`formal/Forge.lean`](formal/Forge.lean) proves and [`reference/forge.py`](reference/forge.py) implements: the
five properties registered as H7. Whatever GAL builds as a list archive for patches must satisfy the same clauses. The proofs cover the
model and its assumptions; they do not show that the kernel's practice or GAL's follows the model.

| Clause | Lean theorems | Reference tests assert | An implementation must |
|---|---|---|---|
| **(a) The archive.** Append-only; message identifiers unique; a thread is a forest rooted at cover letters. | `post_result`, `post_keeps_every_message`, `post_preserves_good`, `good_replies_are_older` | an archive that accepts a taken identifier, or a reply to a message that is missing or not older, is rejected | refuse a duplicate id and a reply to a message not yet archived; never remove a message |
| **(b) Review and acceptance.** A series is applied only after a review by someone other than its author and an acceptance by a maintainer of every area it touches. | `reviewedByOther_sound`, `acceptedInArea_sound`, `acceptors_sound`, `acceptors_first`, `apply_needs_independent_review`, `apply_needs_acceptance_in_every_area` | applying a series reviewed only by its author, or accepted in one area for all, is rejected | check both before applying |
| **(c) Sign-off.** A `Signed-off-by` is accepted only from a registered human identity, never from an agent. | `an_agent_never_signs`, `accepted_signoffs_are_registered_humans`, `accepted_signoffs_have_no_agent` | a sign-off from an agent is rejected | never add a sign-off, and refuse an agent as releaser |
| **(d) Windows.** A subsystem tree is merged into the integration tree only while a window is open. | `merge_refused_when_closed`, `merge_only_while_open`, `merge_keeps_the_integration_tree` | a merge while the window is closed is rejected | carry a window state and refuse outside it |
| **(e) Responsibility.** Every entry of the integration tree has a named responsible party, a human or a maintainer role. | `apply_names_a_responsible_party`, `apply_keeps_the_tree`, `apply_preserves_responsible`, `merge_preserves_responsible` | an entry made under the series' author instead of a maintainer is rejected | record who answers for every applied series |

## Where GAL implements it today

Only clauses (a) and (c), in the patch intake store (`scripts/intake_store.py` in the contribution kit): a duplicate message id is refused, a reply waits for its
parent, nothing is ever removed from the public list (a take-down adds a message), and only a registered maintainer, never an agent, releases a message or replies.
Its tests carry the names of the theorems they check, and a randomised walk of 150 operations checks the invariants of (a) after every step. Clauses (b), (d) and
(e) are not implemented anywhere at GAL: applying a patch is a maintainer's own act.
