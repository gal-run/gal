# Study 002. When does an architectural rule need judgement?

30 December 2026 · Local protocol, recorded before the runs. Design and expected counts are known. These are constructed controls. The earlier RAILS pilot, study 001 and the source of the cancellation operation were available during design. This is a test of distinguishability and candidate procedures on specified cases. It cannot validate an AI judge.

## Question and convention

A booking application wants its application layer to initiate persistence and decide how a conflicting write is handled. A model may calculate a value or call a pure function. For this test, initiating a write means that the repository operation begins inside the synchronous dynamic extent of a model helper, including a callback. Handling a conflict means that this layer translates the stale result into a conflict error. A second, narrower convention leaves conflict translation unrestricted. These are candidate policies. Neither has been ratified by a maintainer.

The unit is one implementation. Cross the layer starting the write and the layer translating a conflict (application A or model M) with three ways to connect the functions. Use a direct call, callbacks supplied in the application, then callbacks supplied by a separate binding. That gives twelve cases, each with two criteria. Order for each group is AA, AM, MA, MM. The first letter concerns persistence. Under the joint rule the expected labels are clear, flag, flag, flag. Under the narrower rule they are clear, clear, flag, flag. Set these expectations separately from both the observer and the source generator.

## Observations and planned comparisons

Execute each reduced TypeScript case on fresh state for a successful cancellation, a conflicting version, a missing row and a repeat cancellation. In the conflict case place another update between the read and conditional write. Test the response, final state and count of attempted writes. This is a specified interleaving with a stand-in repository. No private examples, live services, PR code or model calls.

Group cases by exact observable value, excluding names, identifiers and labels. For each group count the errors made by its best forced answer in hindsight and the number it could answer with zero errors by declining mixed groups. Compute these bounds separately for external results, model source, model and application source, and all three source units. Under the joint rule we predict a single external result group, a collision on the model alone, another on the model and application together, and none once bindings are included. Pool both policies with and without the criterion to isolate the effect of the owner's choice.

Compare actual procedures separately from bounds. Try a literal model scan, a blanket ban on the callback as well, and a rule following the known binding syntax. Use stack observations from the runs as an independent alternative. Test the latter with only a success and then with conflict evidence. Keep a missing observation distinct from an observed application frame. Record true flags, false alarms, silent misses, correct clearances and both kinds of deferral. Count how many cases get a definite answer. No optimization on the results and no population inference.

## Failure conditions

Stop and investigate any mismatch in external results, unanticipated collision, failure to identify the controlled interleaving or failure of a full trace to recover the assigned roles. Preserve a failing negative control for an observer that treats an unseen conflict as permission to clear the change. Check the abstract decision rule independently in Lean. A finite test cannot certify real callbacks, asynchronous work, a type-aware analyzer or a statistical reviewer. If the small program suffices on these examples, report it. Do not assume an LLM is required.
