# Which commit did we test?

A maintainer can check two proposals against one revision and accept one.
The other needs a fresh comparison with the new main. This example builds
one exact candidate and records what was tested. A separate observer can
then compare two copies of the branch. See the [paper](paper.tex).

## Reproduce

Use Linux with Git 2.43, Python 3.12 and Lean 4.36.0. The tests use the
standard library and temporary local repositories. They need no network,
credentials, running service or production checkout. From this directory run

    sh check.sh

To build the reading copy, use the series fonts and the existing Tectonic
cache from the research environment. Pass an existing output directory.

    python3 -I -B paper.py /tmp

The source and tests are in this directory. The host project supplies
the separate research paper template under agent-configuration/papers.

## Adapter contract

[prepare.py](prepare.py) accepts a trusted reader, a trusted runner,
a full local repository with both commits and a private state directory
dedicated to a single project and destination. Use an ordinary complete
SHA-1 Git object database with no external alternates. Only pass trusted
local paths. Test unfamiliar code with an isolated adapter. The caller
must authenticate review evidence, pin the exact test profile and
resolve both sources independently.

Project.setUp in [the tests](test_prepare.py) defines a complete input.
Include the full observed base and reviewed head with their trees, the
mirror's main and a stable review reference. The profile must identify
the actual checks and runner policy. Include eligibility, held, reviewed
and capacity as booleans, a plain-language impact and a release decision.
The runner receives the checkout, check name, commit and observation. It
returns a trusted command description, exit status and log bytes. Keep
this data private. A CLI showing counts should derive them from the logs.

Use prepare with existing_only=True immediately before a human decision
to recheck the candidate. Inspect changes to the base, source, policy,
holds or review before starting over. Earlier records, interrupted
attempts and the current pointer are evidence only. Reject stale approvals
even when the resulting tree is identical. The maintainer must use a
receiver that compares the approved base at the write boundary.

verify_copies compares two pairs of commit and tree. Its local repository
must contain the compared objects. An exact match requires both branch
tips to be the tested revision. Later inclusion, lag and movement are
separate outcomes. Treat an inconclusive read as a reason to reconcile
before any retry. The library writes local evidence only.

## Evidence and limits

- Spec.lean defines the selection, readiness, serialization and observation
  rules. Rules.test_table compares every input with the checked model.
  The model assumes honest inputs and successful Git operations.
- Project exercises moving inputs, overlapping preparations, a failed
  command, changed logs, an unexpected checkout edit and mirror lag.
  faults.py requires each isolated defect to fail the intended assertion.
- A local lock orders cooperating processes sharing that directory.
  Matching observations cannot detect every intervening change.
  These checks establish no remote authorization or service health.

Code under Apache 2.0. Text under CC BY 4.0. The GAL mark is reserved.
