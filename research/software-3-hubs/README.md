# Software 3.0 Hubs

[Read the paper](paper.md) and the [contributor guide](../../products/gal/docs/team.md#contribute-to-gal-in-the-hub).

The [recovery study](recovery.md) and [retention study](retention.md) cover the shared accounts volume, interrupted requests and changes to source material.

## Reproduce the checks

From this directory with Lean 4.36.0, Go 1.26, Node 24, Git, a GAL CLI with Evals and a Chromium executable available, use a disposable environment with only loopback networking. Install the web dependencies from its lock file before disconnecting.

```sh
set -eu
work=$(mktemp -d)
lean -DwarningAsError=true --run Review.lean > "$work/proof"
grep -E '^(false|true) ' "$work/proof" > "$work/table"
lean -DwarningAsError=true --run Retention.lean > "$work/retention"
grep -E '^[01] (false|true) ' "$work/retention" > "$work/writes"
cd ../../products/gal/services
cmp "$work/table" internal/hub/testdata/decisions.txt
cmp "$work/writes" internal/hub/testdata/retention.txt
go test -race ./internal/hub ./accounts-api
go build -o bin/ ./accounts-api
cd ../web
npm run build
test -x "$CHROME" && test -x "$GAL_BIN"
node --test test/hub.test.mjs
```

Check every printed axiom against Lean's built-ins. For a negative control copy the services directory into a temporary folder. Remove the final conduct conjunct in the copy of `Approve`. Run its `go test ./internal/hub` and require the decision table to report a difference for a pending proposal with a different authorized reviewer, relevance and no conduct check.

## Where the claims meet the code

The independent Go project revision `051b8e7ead0579ca10d657627c7155f34fa27ab1` is included as [source, tests and expected decisions](../../products/gal/services/internal/hub/). It has no external dependencies. An empty module with that directory's contents suffices to rerun it.

| Paper | Checked claim | Implementation and independent checks |
| --- | --- | --- |
| 1 | No inference from an example match. The question changes with an edit. | `hub.Plan`, `TestRevision` and [the browser test](../../products/gal/web/test/hub.test.mjs) compare the full question at a loopback provider across three accepted versions, holding the file bytes constant. |
| 2 | `required`, `succeeds` and `distinct` characterize acceptance on a role and four other facts. | `TestDecisionTable` reads all 32 rows and checks `Approve`, `Board.Decide` and `Plan`. `boundaries` covers instruction byte counts 0, 1, 1000 and 1001 in `TestRevision`. `TestCapacity` also checks the author limit. |
| 2 | `noSecond` requires a serialized decision, with pending cleared after success. | [Accounts](../../products/gal/services/accounts-api/hub.go) locks the directory across a complete update. `TestHubScope` runs two handlers with separate locks on one local volume. It checks one conflict, one acceptance, visibility, export and deletion. |
| 3 | Session, eligibility and project determine authority. | `TestHubScope`, `TestHubEligibility` and `TestHubSources` check sign-in, owner identity, revocation, fixed file hashes and the absence of a plan before approval. The [Hub](../../products/gal/web/app/hub/) submits only to accounts. The browser test checks a returned version, both review boxes, an author resubmission and explicit local preview. |
| 4 | A transport experiment distinguishes what the evaluator received from what it understood. | The browser test uses a scripted reply. It checks retry reuse and an unchanged set of evidence files. It does not measure accuracy or imply authorization for a provider call. |
| Retention | `retry`, `changed`, `late` and `fresh` assume that erasure rotates a workspace generation. | `TestWritePreconditions`, `TestErasure` and `TestDeleteDuringSubmission` check the four write decisions, a delayed request and a fresh identity. |
| Retention | `allCopies` requires deletion of the committed and unfinished records. | `TestRecoveryOfProposals` checks both copies on disk and the surviving team's data. |
| Retention | `history` preserves the number of entries. `limits` bounds new writes. | `TestHistory`, `TestSupersededDoesNotHideOtherProposals` and the browser test check each version. `TestBoardCapacity` checks the full board and retries. |

## Assumptions and limits

The model assumes an authentic session, accurate reviewer decisions, stable local storage and serialized state transitions. GitHub membership is a snapshot at sign-in and can remain valid for up to eight hours. A template's source hash records the reviewed guide. The existing CLI compares the files in the operator's checkout. The operator must check the baseline hash before committing a plan. An exported text file is editable and confers no identity, integrity guarantee or right to compute.

Use only trusted storage with a single local filesystem. The synchronization test does not cover separate hosts with independent disks, restoration after power loss, an unavailable identity service or the honest application of the code of conduct. The browser fixture checks a local service and synthetic identities. Production traffic and rollback require their own evidence.
