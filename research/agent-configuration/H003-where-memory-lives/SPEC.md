# Contract for where a signed, scoped memory log lives

This contract states what a placement of an agent-memory log must guarantee. Definitions are the ones checked in
[formal/Placement.lean](formal/Placement.lean). The reference model is [reference/placement.py](reference/placement.py).

## 1. Terms

| Term | Meaning |
|---|---|
| Scope | A set of memory notes with one set of intended readers (an organization, a restricted project). |
| Log | A scope's signed changesets, in order. Its folded state is what agents recall. |
| Placement | The repository that holds each scope's log. |
| Read access | Who can fetch a repository. Git and the forges studied grant it per repository, never per branch. |

## 2. Guarantees

1. **Isolation.** For every reader and scope: the reader can read the scope exactly when it is one of the scope's
   intended readers (`isolated`).
2. **No lost event.** An update of a log is accepted only as a fast-forward: the new log extends the old one, so every
   accepted changeset stays (`ff_keeps`). A divergent or shorter update is refused and the remote is kept.
3. **Incremental fold.** A reader that folded a log folds only the extension (`fold_incremental`).
4. **Faithful move.** A log moved to another repository starts as an exact copy and then only fast-forwards; it holds
   every changeset the old place accepted and folds to the same state over the copy (`move_keeps`).

Signatures (who wrote a changeset, checked against the scope's trust file) are verified by the memory tool on every
fold and are independent of the placement; this contract does not restate them.

## 3. What a placement must satisfy

| Requirement | Why | Checked by |
|---|---|---|
| Each scope's log is in a repository whose read list equals the scope's readers. | Sufficient for isolation. | `per_scope_isolated` |
| No two scopes with different readers share a repository. | Otherwise no read list isolates both. | `shared_repo_leaks` |
| A scope is kept in the code repository only if every code reader is meant to read it. | Every code reader can read it. | `code_readers_read`, `colocated_needs_code_readers` |
| Pushes to a log are never forced. | A forced push can drop accepted changesets. | `ff_keeps` |

## 4. Outcomes the reference model reports

`exposure(acc, place, allowed, readers)` lists each `(reader, scope, over|under)`: `over` is a reader that can read a
scope it is not meant for, `under` is an intended reader that cannot. A placement is isolated when the list is empty.
`push(remote, local)` returns the remote after a non-forced push and whether it was accepted.
