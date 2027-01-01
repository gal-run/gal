# Can a rollback lose a contribution without losing its file?

A team can export and erase the data it owns. Returning a successful response while leaving a new class of records outside those operations breaks the promise. An old service can even let erased records reappear after a later upgrade.

A safe predecessor understands retention before the first new record exists. It can omit the editor, submission and review routes entirely. The two operations that must survive are team export and deletion, subject to the original ownership checks. A return to an older service that lacks either operation requires positive evidence that no such records exist. Unknown state is a reason to stop. Restoring a prior snapshot over newer data could undo valid writes and deletions.

## Independent specification

[Availability.lean](Availability.lean) models four facts at the instant of a change. The previous writer has finished outstanding work. Records may exist. The target supports export. It supports deletion. A switch needs a drained writer and both operations if data exists. The model cannot tell whether an operator observed these facts correctly.

Run `lean -DwarningAsError=true --run Availability.lean` with Lean 4.36.0. Check the proofs and the sixteen resulting cases. In [the services](../../products/gal/services/) run `go test -race ./accounts-api ./internal/hub`. The reusable proposal reader is the Go source from revision `051b8e7ead0579ca10d657627c7155f34fa27ab1`. The [proposal paper](paper.md) describes the records.

The test `TestRecoveryOfProposals` implements the existing-data case of `compatible`. Seed two teams, export the first, delete it, reopen the same data under another handler and check both teams. The board lock covers each complete change. Check that an owner never exports the reviewer's ID or the other team's text. An independent negative control can run the previous accounts binary on a disposable copy. A successful deletion that leaves the first record behind must fail the last assertion. The version without the Hub routes still needs this test.

Separately exercise `before`, `after` and `inFlight` under traffic. Hold a slow export open during the switch. Wait for it to finish, switch once, and count retries of the same submission as one record. Check anonymous refusal and team identities throughout. Compare both the export and storage after deletion and another upgrade. Keep the readable fallback until the last retained record has gone. These tests assume a single local data volume with working directory locks and atomic file replacement.

The [retention study](retention.md) covers delayed writes, historical evidence and unfinished files.
