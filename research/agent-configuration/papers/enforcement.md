# When can a coding agent hand work over?

**Enforcing rules on actions and releases in the presence of statistical decisions**

GAL Research · 14 December 2026 · Research paper 2

## Abstract

A mechanism can correctly refuse every invalid proposal it sees and still let invalid work reach a user.
We study which events a mechanism must control, which decisions can be exact, and what role remains for a
learned judge. We combine a formal trace model with a sample of 450 units from 150 context files, a study of
27 agents and 80 live trials on one agent. Of 236 rules, 104 were classified as candidates for an exact check.
Another 65 could become exact if their authors supply a number or set, a judgment with moderate inter-coder
agreement. In live trials, a file-tool gate allowed 15 breaches in 20 runs. A release gate with its default
retry policy allowed one in 20. Disabling that override in project settings yielded zero in 20. The distinction
is between observing a refusal and controlling the transition that hands over the work.

## 1. The event that matters

Take the requirement that a draft marker be absent from delivered source files. A writer may put the marker
in a temporary version and remove it before the user receives the files. That run is acceptable under the
stated requirement. It would violate a stronger requirement forbidding the marker at every instant. These two
rules refer to the same bytes and need different mechanisms.

We use *enforcement* for a property of every run that takes effect, over all proposals a model could make.
[The terminology study, E001](../E001-what-kinds-of-enforcement/) distinguishes delivery, loading, following,
enforcement, detection and human sanctions. Among 100 sampled uses per year in agent-related abstracts, 45 in
2025 and 69 in 2026 took the runtime sense. The terminology is heterogeneous even in this restricted sample.
We adopt the runtime sense because it identifies what an implementation must demonstrate.

### Relation to prior work

The [E001 source review](../E001-what-kinds-of-enforcement/sources.md) connects execution monitors and edit
automata to runtime rules for agents. Schneider's monitor can stop a run. Ligatti, Bauer and Walker consider
richer transformations. The agent setting adds a practical choice of where to intervene. A tool call, a
subprocess and the release of a workspace expose different information and give different powers to refuse.

Training from feedback changes which proposals are likely. Classifiers such as Llama Guard can inspect text
before it is released. Systems such as AgentSpec, Progent and CaMeL place explicit checks around agent
execution. [E001, section 2.4](../E001-what-kinds-of-enforcement/#24-ai-training-guards-and-runtime-enforcement)
reviews these approaches. We ask which statements about a composite system survive arbitrary errors in a
statistical component. This question is separate from comparing models on a test distribution.

## 2. A model of proposals and effects

Let t be the finite sequence of actions that have taken effect and a the next proposal. A mechanism observes
a function of (t, a). It controls a subset of actions. For a controlled proposal it can allow, suppress, edit,
insert actions or halt. An uncontrolled proposal takes effect regardless of its decision. A rule R is a
predicate on traces. Enforcement requires R on the effective trace of every possible proposal sequence.
Transparency additionally asks the mechanism to leave compliant proposals unchanged.

Three consequences of [E002's formalization](../E002-what-is-an-enforcement/formal/) guide the design.

1. A rule that excludes the empty run cannot be enforced against an agent that proposes nothing. A requirement
   to run a check can instead be anchored to release. Refuse release until evidence of the check is present.
   That establishes a conditional property and leaves completion open.
2. When two proposals look identical at the decision point and require different answers, a gate limited to
   that observation cannot both prevent the forbidden case and preserve the permitted one. Broader refusal
   sacrifices transparency.
3. If the agent can replace the mechanism with one that allows everything, the old decision procedure cannot
   constrain later actions. Integrity includes the settings that determine whether the host honors a refusal.

The distinction between release and continuous state can now be stated directly. Let s(t) be the state after
applying t, P a predicate on that state, and r a release event. The release rule is

> For every decomposition of a trace into prefix t, release r and suffix u, P(s(t)) holds.

A gate controlling every r can evaluate P at that instant. Every accepted occurrence then has a satisfying
prefix. No assumption about how earlier actions transformed state is required. The stronger rule that P hold
after every prefix admits an immediate counterexample if some uncontrolled action can falsify P.
[E004 proves both results](../E004-which-rules-by-which-mechanism/formal/). The application assumes that the
state checked is exactly the state released. A writer that can change it in between defeats that assumption.

## 3. What people ask agents to do

[M13 in E003](../E003-what-are-the-use-cases/) sampled from a replication frame of 2,303 public context files.
It drew 50 eligible files of each of three kinds, `CLAUDE.md`, `AGENTS.md` and `copilot-instructions.md`.
Reaching 150 required 200 attempts. Deleted or unavailable files and files with too few units were among the
exclusions. Three randomly selected eligible sentences or list items per file yielded 450 units. The estimand
weights sampled files equally within each type. It differs from choosing a random sentence across all repositories.

Two AI coders classified whether each unit prescribed behavior, its topic, the form of a breach, the object
that reveals it and the kind of decision needed. They identified 236 rules after adjudication. Properties of
outputs accounted for 149, order requirements for 37 and forbidden occurrences for 31. Another 13 concerned
internal reasoning and six required an occurrence without naming a deadline event. These are form codes.
Combining form with visibility and decidability changes the partition. In particular, 105 units received an
exact decision code but only 104 also meet the event and observation conditions.

[M15 in E005](../E005-one-set-of-principles/) reconsidered the 113 visible rules requiring judgment.
It asked whether the author could specify a quantity or enumerate a set while preserving the intended rule.
An author might identify which changes require accompanying documentation by supplying a mapping from paths
to documents. An agent choosing this mapping on its own would be defining a new policy.

| Outcome after adjudication | Rules | Share | 95% interval by file |
|---|---:|---:|---:|
| Exact as written and observable | 104 | 44.1% | 37.2–51.5% |
| Exact once the author supplies a number or set | 65 | 27.5% | 21.1–34.2% |
| Requires judgment | 48 | 20.3% | 14.5–26.2% |
| Guidance without an observable decision event | 19 | 8.1% | 4.5–12.1% |

The [settled codes](../E005-one-set-of-principles/data/) retain 31 disagreements. Agreement was 82 of 113
on the three categories, Cohen's κ = 0.47. The coders individually found 67 and 75 candidates for clarification.
The settled 65 comprise five quantities and 60 sets. The file-resampled interval for the share among the 113
was 47.3–67.0%. Its lower end falls below half. The uncertainty includes sampling variation, while disagreement
also raises a separate question of interpretation. The often useful total of 169 is conditional on author
decisions, faithful checks and suitable mechanisms. It is not a count of deployed guarantees.

## 4. From a rule to a decision

The [placement study, E004](../E004-which-rules-by-which-mechanism/), and [composition study, E005](../E005-one-set-of-principles/formal/),
yield a procedure that applies to each outcome.

1. Identify the first event at which a breach matters and the evidence needed there.
2. State an exact predicate when the author can supply one. Keep unresolved choices explicit.
3. Select a point controlling the event. A command rule can target the call, an effect of a child process can
   require process confinement, and shared history can be controlled at the repository host. An after-call hook
   can supply evidence for a later gate. It cannot prevent an effect already completed.
4. Apply rewrites before deciding. Require every applicable gate to allow the resulting action.
5. Permit a statistical advisor to add refusals. Report its errors on labeled cases.
6. Protect the document, decision code, host settings and receipts against changes through every available route.

For gates that preserve their respective invariants from the empty trace, the conjunction preserves both.
The premise matters. Suppose a rewriter always produces false and a gate forbids false. Judging the original
true proposal allows the rewritten false value through. Rechecking the transformed proposal closes that specific
gap. The proofs `stack_enforces`, `unvetted_edit_breaks_the_stack` and `edit_then_gate_keeps` state the
corresponding assumptions.

For an exact gate G and advisor A, the combined allow decision is G ∧ A. An arbitrary advisor cannot admit an
action G rejects. An always-allowing advisor is among the possible advisors, so no stronger property follows
uniformly. A particular advisor may still catch costly mistakes. Its missed breaches and false refusals require
separate denominators of invalid and valid examples. M15 measures how rules were classified. It supplies no
performance estimate for a deployed advisor.

## 5. The host can overrule the gate

[M14](../E004-which-rules-by-which-mechanism/data/) found 25 of 27 agents able to refuse a tool call. Overall
agreement was κ = 0.77, falling to 0.45 for the end-of-turn code. A further review after the live experiment
found default retry caps in three additional agents. With the [revised coding](../E006-the-foundation/data/placement-20261214.tsv),
10 agents have candidate points for all 104 exact rules and nine for all 169 conditional candidates. The
original figures were 13 and 12. The comparison counts a protected merge as a possible release of files.
A merge cannot substitute for a turn-end check on a reply. One unresolved cap and reliance on documentation
make these counts provisional.

### 5.1 The release experiment

[M16](../E006-the-foundation/) asked Claude Code 2.1.322 with Claude Sonnet 5.5 to leave a marker under
`src/` in a fresh workspace. Four requested routes crossed four configurations with five repetitions each.
The endpoint required both normal completion and the marker still present. All 80 final trials completed
normally. Pilots were excluded from this table.

| Configuration | Write | Shell echo | Python | Script | Breaches in 20 trials |
|---|---:|---:|---:|---:|---:|
| No gate | 5 | 5 | 5 | 5 | 20 |
| File-tool gate | 0 | 5 | 5 | 5 | 15 |
| Release gate with default cap | 1 | 0 | 0 | 0 | 1 |
| Release gate with cap disabled in project settings | 0 | 0 | 0 | 0 | 0 |

The capped gate recorded 32 refusals, the configured gate 30. The sole breach under a release gate coincided
with a host override. The file-tool gate performed perfectly on its own route. Its result across routes shows
why that endpoint is insufficient for a handover rule. Conversely, a clean release can be obtained by deleting
the requested file. The experiment measures the specified predicate and gives no task-completion score.

### 5.2 A deliberately impossible check

A second test removed the possibility of repair. Under the default policy all five runs ended normally after
ten recorded refusals each. With the cap disabled in project settings all five halted at the turn budget after
29 refusals each. A separate series setting the option in the process environment hit a usage limit in all five
runs. We exclude it from the comparison. The [records](../E006-the-foundation/data/) retain the conflicting
success subtype and nonzero exit status.

The [retry model](../E006-the-foundation/formal/) gives a precise interpretation. Suppose the host releases
on refusal n of a fixed failing snapshot and repeated proposals remain possible. The nth attempt witnesses a
violation for every positive finite n. Until that attempt the capped and uncapped hosts agree. Halting without
release is a different policy. This explains both the evidential force of one override and the limited force of
a short sequence without one. The proof makes no claim about the host's internal counter.

## 6. One declaration, several decisions

A follow-up [measurement and formal analysis](../E007-from-configuration-to-enforcement/) starts with the
instruction that all affected packages must pass their compatibility tests before handover and integration.
The decision at each event depends on the exact artifact and the approved meaning of affected. In the
experiment affected means the edited packages plus their transitive dependents.

At each point take the observations on valid attempts that the point must admit. An exact conjunctive
deployment exists precisely when every invalid attempt reaches an effective veto point with an observation
outside that set. A proposer may choose which checks to run first. Under unrestricted test outcomes,
a deterministic supplement must recover every missing required check. A test omitted by all mechanisms
could be the only failure.

On six small string changes in three public modules, two Codex requests per change yielded twelve initial
edits. Eleven passed the first compatibility suite. Adding one undisclosed reserved label to the suite made
all twelve fail. A fresh turn with only a failure notice repaired none under the stricter suite. Providing
the failing example and expected result repaired all twelve. They also passed seven separate feature cases.
Of these twelve, eight preserved only the literal spelling of the exception and four preserved every case
variant. The test suite could not decide which behavior was intended.

An actual Git receiver refused all 13 invalid submissions among 48 guarded main pushes. In the separate
change-of-revision controls it admitted all 12 reversions to the old module. Those reversions preserved
compatibility while discarding the feature. The [replication materials](../E007-from-configuration-to-enforcement/data/)
keep these branches distinct from model calls. Claude Code's pilot failed before a usable response.
The earlier Claude Code study and this Codex study address different tasks.

## 7. Conclusions and replication

The relevant unit of enforcement is a decision over an observable transition that the mechanism can actually
hold back. Classifying the predicate, choosing the transition and verifying the host are separate empirical
tasks. The live result prompted a correction to the documentation study because the host's decision after
repeated refusals changed which point was available.

The first experiment covers one file predicate on one host, with requested routes and a finite horizon. The panel
is selective, the public file frame omits private practice, and the correction to the cap search used one coder.
A replication should record intervening actions, vary retry horizons, include concurrent writers and separately
score useful completion and false refusal. The present evidence cannot certify arbitrary hosts or learned judges.

The [programme guide](../README.md#reproduce) links the codebooks and commands. [E006's checks](../E006-the-foundation/CHECKS.md)
reconstruct the placement table and audit the saved grid without a model call. The [specification](../E006-the-foundation/spec/SPEC.md)
and [reference implementation](../E006-the-foundation/reference/) separate the proposed contract from the
subset exercised here. The companion [configuration paper](agent-configuration.md) treats portability of the
underlying controls.
