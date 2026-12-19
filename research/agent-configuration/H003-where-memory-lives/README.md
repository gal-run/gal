# Where should an agent's memory live when the code lives in one repository?

**H003 • GAL Research • 19 December 2026** · [Contract](SPEC.md) · [Proofs](formal/Placement.lean) · [Reference model](reference/placement.py) · [Measurements](data/measurements-20261219.json)

Coding agents that share a memory need somewhere to keep it. Ours keeps it as a signed log of changesets: each
note is cited, each changeset is signed by an enrolled writer, and every host folds the same log into the same
notes. The log needs a git remote. The obvious place was the repository we already had: the code monorepo,
on a branch called `memory`.

Then the organization adopted a one-branch rule for that repository: **main is the only long-lived branch, tags
mark releases, everything else merges by pull request.** The memory branch is the last exception. This study asks
where the log should go instead, and finds that the branch was the wrong place for reasons that have nothing to do
with the branch rule.

## Answer

**Give each memory scope its own repository with a single main branch, readable by exactly that scope's readers.**
It is the only placement we compared that isolates every scope (theorem `per_scope_isolated`), keeps the memory
tool's write path unchanged, and keeps the log out of code clones and CI checkouts. Moving there loses nothing: the
log's integrity comes from its signatures and from non-forced pushes, not from the repository that hosts it
(`ff_keeps`, `move_keeps`).

## Setting

One organization, one self-hosted Gitea forge, one code monorepo. The memory tool publishes the organization scope
from the orchestration host every five minutes. Measured on 19 December 2026 with [study/measure.py](study/measure.py),
counts only (no note was read):

| Measure | Value |
|---|---|
| Changesets on the memory branch since 27 November | 452 |
| Mean commits per day, 14 to 19 December | 72.7 (45 to 115) |
| Log size | 456 files, 22 MiB in the tree; 13.5 MiB on disk |
| Roles that can read the code repository | 6: the founder, the orchestration agent, the CI runner, code review, the release publisher, a model-serving reader |
| Roles the organization memory is meant for | 2: the founder and the orchestration agent |
| CI workflows that fetch the full history (every branch) | 2 of 4 |
| Memory commits already in main's history | 16, with a full copy of the log's 28 November state under `archive/` |
| CI runs triggered by memory pushes | 0 |

## Three hypotheses

**H1. A memory branch in the code repository exposes the memory to every reader of the code. Supported.**
Git authorizes reads per repository; Gitea, like GitHub, has no per-branch read permission. So the four roles that
need only code (CI, review, release, model serving) can read every memory note. The model makes this exact: a scope
kept with the code is readable by every code reader (`code_readers_read`), so isolating it would require every code
reader to be one of its intended readers (`colocated_needs_code_readers`). With two scopes in one repository and any
reader that may read one but not the other, no read list isolates both (`shared_repo_leaks`). The reference model
reports the four over-exposed roles for the measured setting.

**H2. Operations on the code repository carry the memory with them. Supported.** On 8 December a repository-wide
import of branch snapshots copied the memory branch into main: main now holds 16 of the log's commits and a full
copy of its 28 November state, in every clone. Two of the four CI workflows check out with full history, which
fetches every branch, the memory log included. None of this was a decision about memory; it followed from where the
memory was.

**H3. A repository of its own keeps the memory tool's guarantees. Supported in the model; the live move is the next
step.** Nothing the memory tool verifies depends on the hosting repository. A non-forced push accepts only a
fast-forward, so no accepted changeset is lost (`ff_keeps`); readers fold only the extension (`fold_incremental`);
a new repository that starts as an exact copy and then only fast-forwards holds every changeset the branch accepted
and folds to the same state (`move_keeps`).

## Six placements compared

| Placement | Isolates scopes | One-branch rule | Write path | In code clones and CI | Change to the memory tool |
|---|---|---|---|---|---|
| Branch of the code repository (today) | No (H1) | Violates | Direct push | Yes (H2) | None |
| Directory on main | No | Complies | A reviewed batch per write: 73 a day against a few batches | Yes | Path prefix |
| Non-branch ref in the code repository | No (same repository) | Nominally | Direct, if the forge accepts it (not tested) | In mirror clones | None |
| **One repository per scope, main only** | **Yes** | **Complies** | **Direct push, as today** | **No** | **Remote URL** |
| Object-store bucket per scope | Yes, by bucket policy | Not applicable | Needs conditional writes for fast-forward | No | New transport, new service |
| Directory on a shared filesystem | Yes, by file permissions | Not applicable | Direct | No | Reachable from one host only |

## Recommendation and migration

1. Create one private repository per scope on the forge, as code (a reviewed runner action, like the forge's
   other settings), with the scope's writer and readers only: for the organization scope, the orchestration agent
   writes and the founder reads. CI, review, release and model-serving accounts get no access.
2. Push the existing log to its main unchanged: same commits, same signatures (`move_keeps`).
3. Point the hosts' memory remote and the five-minute sync at it. Check that a fresh fold from the new remote
   produces the same notes as the old one.
4. Freeze the old branch, keep the sync's receipts for a week, then delete the branch. The code repository then has
   main only.
5. The 28 November copy in main stays in history. Removing it from main's tree keeps it out of new working trees;
   rewriting main's history is out of scope.

A per-scope repository also makes credentials simpler: a host that should read one scope gets a token for one
repository.

## Limits

- The isolation results assume repository-level read authorization. A forge with per-ref read rules (Gerrit has
  them) could isolate a non-branch ref; ours cannot.
- One organization, one forge, six days of write rate. Push load on the forge was not measured; the forge's
  memory incidents that week came from CI checkouts of code, not from memory pushes.
- Counts only: this study does not assess what the notes say or how sensitive they are, only who can read them.
- H3 is proved for the model. The live move (step 3's equal-fold check) is what confirms it.

## Reproduce

`./check.sh` rechecks the proofs (Lean 4.36, no Mathlib, no placeholders) with seven mutations of the guarantees,
each rejected for a proof reason, and the reference tests with five negative controls, each failing for its intended
reason. `study/measure.py CODE_REPO MAIN_REF MEMORY_REF LOG_REPO` recomputes the measurements from a full-history
clone and the memory transport.
