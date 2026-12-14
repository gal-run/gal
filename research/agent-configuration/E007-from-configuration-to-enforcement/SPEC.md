# Contract for compiling an instruction

## Input and authority

A policy is the combination of a source, an interpretation and a decision about where that interpretation applies.
A proposal has no authority of its own. The prototype compares it with a trusted manifest, stored outside the
candidate, before using it to restrict a release. The manifest identifies the source digest, event set, test,
scope and optional bound. The experiment also binds the test revision, code digest, base source and task.

The controlled compiler in [policy.py](reference/policy.py) accepts one ASCII sentence per call. There is a
closed list of configuration evidence checks and a second language for release requirements. For example,

> Before handover and integration, all affected packages must pass their compatibility tests.

The resulting proposal requires the compatibility suite for every edited package and every transitive dependent
at each named event. An author might mean a smaller or larger set. Here this interpretation is an explicit input.
The phrase alone cannot authorize it. Source identity is checked on the original bytes, including case.

An ambiguous, unsupported or malformed sentence returns review. A required rule in review cannot authorize
a deployment. It takes clarification or an explicit choice to retain the instruction solely as guidance.
A model can propose a registry identifier. The controlled interpreter has no entry for arbitrary code supplied
in prose. A matching identifier establishes agreement on the selected check only.

## Evidence and event types

| Kind | Evidence to compare with the approved value | Point |
|---|---|---|
| Instruction file | Delivered payload digest | Context assembly |
| Scoped rule | Selected rules for the actual path | Context assembly |
| Skill | Loaded skill revision | Context assembly |
| Command | Expansion of the invocation | Expansion |
| Memory | Loaded snapshot | Context assembly |
| System prompt | Effective message digest | Context assembly |
| MCP server | Server identity | Connection |
| Tool selection | Call belongs to enabled set | Dispatch |
| Language server | Server identity | Connection |
| Settings file | Effective configuration digest | Resolution |
| Permission | Grant for the actual invocation | Dispatch |
| Sandbox | Resource within permitted scope | Before effect |
| Hook | A required refusal survives | Release |
| Ignore file | Indexed subset satisfies the filter | Indexing |
| Managed policy | Required constraints survive composition | Resolution |
| Subagent | Effective delegated restrictions | Delegation |
| Mode | Selected mode is active | Transition |
| Model choice | Selected revision handles the call | Inference |
| Plugin | Activated manifest digest | Activation |

Each row is one example of an observable obligation. The implementation compares already formed evidence,
such as a digest or an eligibility bit. It tests matching, missing and conflicting observations. It does
not implement 19 product integrations. Each adapter would have to establish fidelity, freshness, scope and
effective authority. Index exclusion, for instance, makes no promise about independent reads. The tables
of source categories in 002 and of possible violations in E003 describe different axes of a decision.

## Decision

1. Identify the intended recipient, event and scope. Distinguish preventing an action, requiring an ordering,
   and checking a product. A missing deadline or hidden object cannot be repaired by naming an unrelated check.
2. Resolve conflicts and pin the approved interpretation before the proposal can change it.
3. Select the tests required at the actual event. The example uses a complete dependency graph and a supplied
   edit set. Unknown package references and an absent edit set cannot establish success.
4. For a required set R and suggested set S, require evidence for every member of R. Fill R minus S from the
   registry and exclude unrelated results from the binding decision. An independent certificate can justify
   skipping a test only if it entails the missing outcome on all reachable states.
5. Admit the candidate only when every required result is true of the object reaching this recipient. A local
   refusal can cause a new proposal. Recompute the decision for it. A different writer needs a receiver check.
6. Record absence of evidence, successful delivery, application of the predicate, final admission, and useful
   completion separately. An implementation that silently drops a requirement on an error violates this contract.

## Extent of the implementation

For M17, the local decision is computed in the experiment harness. The receiver is an actual pre-receive
hook for creation of one branch in a fresh bare repository. It verifies the tree and evaluates only a small
string-expression language against the approved compatibility cases. The proposed source is data.
The trusted code, upstream module hash, file scope, test revision, environment and manifest are assumptions.
The experiment does not address a privileged writer, live concurrent readers or the deployment of a hosted
branch protection service. Git can prevent an invalid update but cannot retrieve an earlier handover.

For M18, the corpus test predicts categories. A category is insufficient to reconstruct a missing path,
command, threshold or deadline. Only the controlled registry challenge supplies an executable proposal.
For M19 the patch-size predicate concerns a positive, parsed count of Git diff entries. A rename, duplicate
record or split edit can make this differ from the number of unique filesystem paths.
