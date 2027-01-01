# Cloud Computing Research

*When can a cloud lend capacity safely?*

Two computers have the same number of idle processors. They serve identical requests. The owners of both have agreed to lend their spare processors to a waiting calculation. On one computer the calculation can give back a processor at the next reading of the clock. On the other it must finish writing a record first.

May the two owners lend the same amount?

The question arises wherever one activity can make use of a resource until another needs it. The resource might be room in a memory, service on a link or time on a processor. Even the work of measuring the available supply makes a demand upon it.

We shall ask how much one may promise on the strength of an observation. We start with a promise small enough to describe exactly. We shall see where it ceases to describe a cloud.

## § 1. The place of an observation

Suppose a machine can furnish two processors but has no free memory. Another has two GiB of free memory but no free processor. A program needs both processors and both GiB at the same place. Its requirements fit the sum. They fit neither machine.

Write $E$ for the places where the work is allowed and able to run. At each such place $i$ write $f_i$ for the free amounts of its resources and $q_i$ for the amounts the work would need there. To admit the program as one indivisible operation we must find

$$i\in E\quad\text{such that}\quad q_i\leq f_i.$$

Each resource has its own inequality. A program may have a usable version for either of two processor architectures and yet take different amounts of time and memory on them. A copy of its data may exist at only one place. The cost of making another copy belongs in the calculation. If the program can be divided, the new operations and the work of putting their results together change the question.[^graphene]

The same processor time may be reported by a physical host, a virtual machine and a process inside it. We take the supply from the physical source once. Reports inside it help assign the cost. A change of names alone must leave the answer unchanged.

*An amount called free needs both a place and a time.* Let us now stay at one place.

## § 2. A promise that expires

Let a provider supply $C$ units at every tick. A protected activity requires $d(t)$ units at tick $t$. This is the demand which must be served. If the activity is throttled, its measured use can be less than its demand.

We make four assumptions. All quantities are whole numbers. At tick zero we know $d(0)=x$. The demand cannot exceed $P$, where $x\leq P\leq C$. In one tick the demand can increase by at most $g$. It may fall by any amount consistent with nonnegative demand.

A borrower wishes to hold $b$ units through tick $H$, inclusive. We call the loan safe if every demand allowed by the assumptions fits beside it at every tick from zero through $H$. This definition says nothing yet about response time or the cost of pausing a borrower.

The clock starts at the observation. If a report is old when it arrives, that time has already passed. Include the time for a decision, the longest interval before the next review, the delay in giving the resource back and the time needed to confirm its return. Choose $H$ to cover the last tick on which the old loan can still occupy the resource. A mean delay is insufficient for this promise.

Limiting what can arrive in an interval is a familiar method in the analysis of networks.[^calculus] Here we bound the level of simultaneous demand. A falling level is allowed. We do not identify the level with a cumulative count of arrivals.

## § 3. The largest safe loan

After one tick the owner may need $x+g$ units, unless the maximum intervenes. Repeating the argument gives

$$d(t)\leq \min(P,x+gt).$$

This bound is greatest at the end of our interval. The following amount can therefore remain with the borrower throughout it.

$$B(H)=C-\min(P,x+gH).$$

To see whether more can be lent, choose a demand which rises by $g$ at every tick until it reaches $P$, taking a smaller last step if necessary. It starts at the observed level. Every step is legal. At tick $H$ this demand and the loan $B(H)$ occupy the whole provider. One additional unit would exceed its capacity.

*For the promises just stated, a constant loan is safe if and only if it is at most* $B(H)$.

This argument needs both directions. An estimate of what the owner will probably use would answer a different question. With an accurate forecast one could take a specified risk. Here the increasing path remains possible however rarely it has occurred.

If $k$ units have already been lent through the same horizon, the most one may newly promise is $B(H)-k$, provided $k\leq B(H)$. If this premise fails, the old promise itself needs attention. Offering zero additional units cannot repair it. Two borrowers who apply at once must see their claims settled in some order.

A request to shrink a guest is an event at the beginning of the return. It can take time for the guest to release pages and for the host to make them available again. A delay extending beyond our assumed horizon invalidates the promise. A controller that may disappear needs an independently enforced expiry or a separate bound on recovery.

## § 4. The cost visible at the first tick

Assume now that the observation is fresh and that there is enough eligible work to use every unit lent immediately. After the largest safe loan has been made, the number of idle units at that instant is

$$I=C-x-B(H)=\min(P-x,gH).$$

If the owner has reached its maximum, it cannot ask for more. If the owner may grow but can recover the loan at once, no interval of growth needs covering. Between these cases the idle amount can increase each time the return is delayed.

Consider a target of at least 95% busy while work waits. On one provider with positive capacity it requires $20I\leq C$. Thus, while the maximum is still far away, the product of the growth bound and the time to return must fit in one twentieth of capacity. Faster observation can help only if it shortens that time.

For several independent providers, the idle amounts add, subject to the same assumptions. The comparison becomes $20\sum_i I_i\leq\sum_i C_i$. The units must be commensurable. Counting seconds of occupancy across unlike processors can describe activity. Predicting completions also requires knowing the speed of each operation on each processor.

*Even when the waiting work can use every machine, the time it takes to return a resource can oblige the owner to leave part of it idle.*

## § 5. Two machines and forty waiting calculations

Give each machine 24 units. Its owner can demand at most eight, increasing by at most one each tick. We choose these small numbers to make a change of one tick visible at the proposed thresholds. They are constructed quantities. We assume an ample backlog of unit jobs, each able to use either machine. The question is whether at least forty can run together while at least 95% of the supply is busy at the instant of admission.

Suppose each owner now needs three units. With one tick to return the loan each must be able to obtain four. Twenty can be lent on each machine. Of the 48 units, 46 are immediately busy. With two ticks to return the loan, only nineteen can be lent on each. The number immediately busy falls to 44.

Does some different starting demand rescue the second case? Let $x$ and $y$ be the two demands. To lend forty units, the two amounts kept for the owners must add to at most eight. If either amount has reached eight, a positive horizon leaves at least one to keep on the other machine. The sum is then too large.

In every remaining case each machine must withhold $H$ units beyond its current demand. At least 95% busy permits at most two whole idle units between the machines. Hence $2H\leq2$. Among positive whole horizons only one tick remains. With that horizon the two owners keep $x+y+2$ and the borrowers can obtain forty units precisely when $x+y\leq6$.

*For every positive whole horizon in this example the two targets hold together exactly when* $H=1$ *and* $x+y\leq6$.

There are seven choices of $y$ when $x=0$, six when $x=1$, and so on down to one. They give 28 pairs out of 81. These counts describe possibilities. A real service might never occupy any of those states.

If the waiting program can run only on the first machine, the number of simultaneous unit jobs cannot exceed that machine's 24 units. No improvement to the delay can overcome that restriction.

## § 6. Useful work and busy time

A busy processor can repeat a failed operation. To measure what was achieved, choose a unit of useful work before observing its cost. A request might have to finish correctly before a deadline. A retained copy might have to pass a restore test. A standby might have to take over without loss of acknowledged data. The cost of maintaining the ability to recover remains in the account during quiet periods.

For separate reservations lasting over a common interval let $r_j$ be reserved processor time and $u_j$ the measured time credited to useful work on reservation $j$. Choose disjoint reservations at a single accounting level. When the denominator is positive, define

$$\eta=\frac{\sum_j\min(r_j,u_j)}{\sum_j r_j}.$$

With equal reservations of twenty, useful times of twenty and sixteen give 90%. Useful times of twenty-one and fifteen have the same sum, but credit only thirty-five of forty. The extra unit consumed by one borrower cannot account for the idle reservation of the other. A busy fraction alone cannot establish either answer.

The calculation requires a rule for attribution. Work still in progress can cross an observation boundary. Charge the cost as it occurs, record provisional outcomes, and settle the credit under a stated rule when the result is known. Without that evidence, leave the efficiency unknown. Measure late results, repeated work and useful completions separately. A ratio can improve simply because fewer claims are accepted.

## § 7. A service which does not finish

A batch has a last task. A continuous service carries obligations from one interval to the next. Consider an operation that copies writes to another site. Assume that nothing is discarded, combined or compressed. The bytes awaiting transfer at the end equal the bytes at the beginning plus arrivals less successful transfers. If arrivals keep exceeding the service of the link, the backlog grows however much processor time is idle elsewhere.

There is a further distinction. Our bound protects enough quantity for a given demand. It cannot guarantee that an operation finishes in time. Two borrowers may share a cache or contend for a storage controller and slow the owner even when their claims fit. Experiments on sharing servers with latency-sensitive applications have accordingly measured the service itself.[^heracles]

Repeated safe loans need not produce a stable system. A borrower can spend every short interval starting up. It can be recalled every time before making any useful progress. A controller can also oscillate between growing and shrinking a guest. To claim stability one must observe completions, backlog, interruptions and the cost of each change under continuing arrivals.

## § 8. How the proposition could fail in use

Keep the measures of demand and return separate. Record the owner's need even when service is constrained. Measure the interval from the observation used in a decision until the allocation is verifiably reusable. Search for a larger increase than the declared bound and for a later return than the declared horizon. Either observation disqualifies the corresponding assumption.

A burst entirely between two readings is invisible to a test made only at those readings. If safety is required at all instants, use a bound that covers the intervening demand, or enforce one. If neither is possible, use the protected maximum for a hard promise and state the risks of any less conservative policy.

One may then put the two computers of the opening example to a test. Preserve demand, service guarantees, placement and work. Shorten only the time required to give back a processor. Before the owner's maximum intervenes, our model predicts the additional amount that could be promised. A new admissible loan need not result in a single additional useful completion.

*The quantity we have determined is how much may be promised. Whether the promise is worth making remains an experimental question.*

[^graphene]: R. Grandl and colleagues, [GRAPHENE](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/grandl_graphene), on the joint treatment of resource demands and dependencies.
[^calculus]: J.-Y. Le Boudec and P. Thiran, [Network Calculus](https://leboudec.github.io/netcal/), on deterministic bounds for traffic and service.
[^heracles]: D. Lo and colleagues, [Heracles](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/), on protecting latency-sensitive work under colocation.
