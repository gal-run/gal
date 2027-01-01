# Three answers to one request

A request can run at either site. In the first possible state only A has room. In the second only B has room. Whichever state obtains, the shared service has one unit available. Each placement requires one unit there. The named assignment has to work before the state is known.

[[places]]

**Fixed now** is the largest count with one plan valid in every state. The minimum room at A is zero and so is the minimum at B. No named placement survives both checks.

**After observation** is the least of the best counts once the state is known. It gives one, provided the message arrives in time to choose. **Possible** is the largest of those counts. Here both answers are one.

**Partial information.** Add a third state in which A and B both have room. A message that distinguishes the first state alone makes it possible to choose A for that state and B for the other two. A message that identifies only the third state leaves the first two together and the guarantee at zero. Both messages have two possible replies.

**Test of the promise.** Ask the operator to name the request, the placement and every shared debit, then change the state within the declared set. Sum the same debits again. If a single constraint fails, the original promise was outside the model. A single failure is sufficient, even with an unchanged fleet total.

# The complete small experiment

Each of two machines and one shared service has zero, one or two units free. The 27 triples give 378 unordered pairs allowing equal states. We tried every pair under three menus. Each row has its own denominator of 378. The categories overlap.

[[counts]]

*Learning helps* means the worst count after observing the state beats the fixed count. *Equal maxima* counts the subset in which the two state maxima coincide. *Shared omitted* counts overstatements after dropping the shared budget. *First fit* counts shortfalls from accepting the first available option in the order below.

In **flexible**, each of two jobs can use either machine and needs a unit of service. In **pinned**, each needs a specific, different machine and a unit of service. In **mixed**, the first job needs the service plus one unit at A or two at B. The second needs only one unit at A. The third needs one unit at B and a unit of service.

In 84 of the 1,134 cases learning helped. In 70 of those cases both known states offered the same count. Dropping the shared limit overstated the fixed count in 469 cases. The 19 first-fit losses all occurred in the mixed menu. These frequencies describe the enumeration. They carry no probabilities for a real queue.

The case file indexes a triple $(a,b,s)$ by $9a+3b+s$. Row *mixed, 13, 13* gives the example in § 4. Each index encodes one unit of each resource. A plan serving the second and third requests has total cost $(1,1,1)$ and the first request cannot join it.

# From an upper bound to a decision

**Observation.** Record one generation of the decision, the clock and validity interval, the identities of the waiting requests and the unique physical constraints. Account for accepted work until confirmed return. A scenario carries a bound on concurrent protection through the entire interval. Missing coverage gives no maximum. If a required provider is absent, a positive observed subtotal cannot restore it.

**Search.** With integer budgets $m_i$, a layer can contain at most $\prod_i(1+m_i)$ distinct feasible totals and at most as many plans as there are ways to choose or skip the processed requests. Both bounds can be large. Limit the work. If the limit interrupts the search, report that fact and withhold the exact answer. A faster optimizer may supply a witness. A proof of optimality is a separate obligation.

**Decision.** Verify the total, then check the current generation, eligible options, uniqueness and remaining commitments at the owner. In a deployment with several authorities, one successful component cannot establish the whole promise. Until a complete decision exists, treat pending actions as charges and withhold dispatch. Reconcile a lost response by identity. Confirm return of the same incarnation before reusing any of its resources.

**Scope of the checks.** Lean proves the coordinate reduction, the order of the two guarantees, the family with an arbitrary gap, two rules for discarding states and elementary conservation facts. Lean also evaluates all small menus. A separate enumeration checks the construction, both controls and the intersections of optimal plans. The induction on all algorithm layers and the extension to partial messages are arguments in the article. The formal work does not verify source completeness, scheduling latency, coordinator recovery or any live service.

**What to measure.** For each decision record the fixed count and plan, the later confirmed state, any change during observation, the actual claims, service delay, completion and release. Compare with the existing allocator under the same obligations. A larger opportunity count alone gives no estimate of completion time, queue fairness or operational value.
