# When could waiting work have started?

## The missing coincidence

A calculation waits through four ticks of a clock. It needs two workers to start together. Two machines can each supply a worker on two ticks. Could the calculation have begun?

If the machines had room at the same time, there were two opportunities. If each had room only while the other was occupied, there were none. The totals are identical.

[Figure 1. Two arrangements](data/cases-20270101.csv)

A tick here records a chance to **begin** a calculation. Each offered place already includes the resources and time needed to honour its commitments. Counting these ticks asks how often an opportunity existed along the recorded path. Acting on one opportunity could change the rest of the path.

**Abstract.** We derive the least and greatest number of selected ticks attaining a common threshold from bounded integer totals for each source. A construction realizes both endpoints. Across 7,340 constructed inputs with exact totals, keeping each source separate narrowed the answer in 2,124. In a second comparison, retaining two halves of a window gave a unique count in 409 of 675 cases, up from 144. These are counts of cases under a stated design. They give no rate for an operating cloud.

## What the record contains

Choose one question, one unit and one time window. Split the window into $n$ equal ticks and mark the $m$ ticks of interest. The marks could be times when a particular request was ready and waiting. They could also select a load condition, which answers a different question. Only the number of marks is needed in the model below.

Source $i$ contributes an integer $x_{it}$ in $[0,c_i]$ at tick $t$. We know bounds on its total. A tick is a hit if the sum reaches $q$.

$$l_i\leq \sum_t x_{it}\leq u_i,\qquad 0\leq l_i\leq u_i\leq n c_i.$$

$$C=\sum_i c_i,\qquad 1\leq q\leq C,\qquad 0\leq m\leq n.$$

Take positive integer $n$ and positive capacities. Admit every matrix meeting these restrictions. In particular, there are no extra ordering constraints. A permutation of columns can move the marks to the first $m$ positions. This explains why their identities drop out. The assumption is about the information retained. It makes no claim of statistical independence.

**Which ticks can reach the threshold?** Define the greatest number of hits possible on the marks as

$$H(q,u)=\max\left\{k\in\{0,\ldots,m\}:\; kq\leq\sum_i\min(u_i,k c_i)\right\}.$$

The lower and upper endpoints for the observed count are

$$\boxed{\quad m-H(C-q+1,nc-l)\quad\text{and}\quad H(q,u).\quad}$$

Here $nc-l$ denotes the vector with entries $n c_i-l_i$. The next page proves attainability. Zero marks give zero hits by convention. The absence of any waiting time leaves performance under waiting untested.

**Reading the answer.** A positive lower endpoint forces an opportunity somewhere among the marks. A zero upper endpoint rules one out. A range from zero to a positive number leaves that distinction unresolved. Even a unique number need not identify the ticks. A count of opportunities alone does not identify a person or policy responsible for a delay.

## Why the limits are exact

**Necessity.** Pick any $k$ marked ticks on which the threshold was met. They took at least $kq$ units. Source $i$ could have contributed at most its entire budget $u_i$ and at most $k c_i$. This gives the test inside $H$. When $k>0$, dividing the available sum by $k$ gives a sum of nonincreasing functions. Binary search therefore suffices.

**Sufficiency.** Suppose $k>0$ passes. Set $b_i=\min(u_i,k c_i)$ and $a_i=\sum_{h < i} b_h$. Number the chosen columns $j=0,\ldots,k-1$. Give row $i$ the entries

$$x_{ij}=\left\lfloor\frac{a_i+b_i+j}{k}\right\rfloor-
          \left\lfloor\frac{a_i+j}{k}\right\rfloor.$$

Each entry lies between zero and $c_i$, since $b_i\leq k c_i$. For any nonnegative integer $a$, the sum of $\lfloor(a+j)/k\rfloor$ over these columns is $a$. Write $a=kd+r$ with $0\leq r < k$. Each column receives $d$, and exactly $r$ columns receive one extra unit. Thus row $i$ contributes exactly $b_i$.

Now sum down column $j$. Consecutive terms cancel. The load is $\lfloor(\sum_i b_i+j)/k\rfloor$, at least $q$. The remaining $u_i-b_i$ units fit in the other $n-k$ columns because their combined capacity in that row is $(n-k)c_i$. Distribute them by the same rule with a fresh offset of zero. Empty blocks take no units. For $k=0$ put the entire total in the remaining columns. In every case the total equals the permitted upper limit and hence meets the lower one.

**The other endpoint.** Replace every entry by $c_i-x_{it}$. Its total lies between $n c_i-u_i$ and $n c_i-l_i$. Missing the original cutoff is equivalent to reaching $C-q+1$ in this complementary matrix. The extra unit matters at equality. Apply the construction to these misses, then reverse the substitution. Both endpoint histories exist for the same evidence.

**A shorter wait.** Return to Figure 1. Suppose the work needs only one worker and waits for the first three ticks. The two rows still each have a total of two. To put all three ticks above the cutoff we need three units and have four, so $H=3$. A miss requires two absent workers. Four absent worker-ticks allow at most two such misses. Hence at least one, and at most three, of the waiting ticks admit a start. Moving the two offers of both machines to the final two columns attains the lower endpoint. Staggering the offers attains the upper one.

## What is lost by aggregation?

Keeping the same unit but merging sources changes the available sum from $\sum_i\min(u_i,k c_i)$ to $\min(\sum_i u_i,kC)$. The latter is at least as large. Apply the same comparison to the complementary counters. Forgetting identity can only widen the range or leave it unchanged.

For instance, one source can supply one worker per tick and another two. Over four ticks the first supplies four worker-ticks and the second none. Two workers can never start together. The pooled total permits a history with two simultaneous workers on each of two ticks.

Splitting a window also preserves information. If the parts have separate constraints and no cross-boundary restrictions, add the lower endpoints and add the upper endpoints. Concatenating the two witnesses attains each sum. Forgetting the split admits all those histories and perhaps others.

[Figure 2. Precision of the counts](data/split-20270101.csv)

**Finite check.** We enumerated 13,954 labelled matrices. For every input we compared independent column counts, the Lean calculation, an integer search and two constructed histories. All 11,111 comparisons agreed. Of these, 3,771 allowed a nontrivial interval for at least one source. The rest fixed the totals exactly.

| Exact totals | Cases | Interpretation |
|---|---:|---|
| Upper endpoint zero | 2,918 | No marked hit possible |
| Lower endpoint positive | 2,342 | At least one marked hit required |
| Zero and a positive count possible | 2,080 | The totals do not decide |

The first row includes 1,718 empty selections. Among inputs with exact totals, 4,268 fixed the number of hits exactly. The three rows classify existence, which can be known even when the count varies.

## The measurement needed for a decision

**A launch opportunity.** Fix a class of work. On each physical site, first deduct commitments to accepted work, the operation of the cloud and its recovery. For protected demand $x$, maximum $P$, growth bound $g$ and hard horizon $h$, study 002 reserves $\min(P,x+gh)$ under its assumptions. The horizon includes observation age and verified return. For a positive per-job cost on each required resource, take the smallest whole-job quotient at that site. Use the appropriate costs for each processor architecture. An ineligible site contributes zero. Only disjoint, interchangeable places can then be added.

The job may require several places. A single machine needing two cores is a different request from two workers that may run on separate hosts. A shared link or storage provider must be accounted for once before counting places. An unresolved dependency, an unverified release or an unknown owner prevents a complete estimate. The model neither issues a claim nor serializes competing writers.

**A utilization target.** Measure busy physical time in a common unit with fixed available capacity $C$ per tick. For a target of 95%, use $q=\lceil 95C/100\rceil$. With $m>0$, an upper endpoint below $m$ excludes uninterrupted attainment. Only a lower endpoint of $m$ forces it. This says nothing about the amount of *useful* work. For a target of 90% useful reservation efficiency, repeat the test only if the denominator is known and constant and useful units can be attributed. Otherwise split by reservation or retain the paired numerator and denominator. A zero denominator supplies no ratio.

**A concurrency target.** To test forty useful simultaneous workers, record distinct overlapping worker identities, their executing jobs and accepted outcomes. Forty possible places do not establish forty workers. A lower bound for each of several separate objectives cannot establish that all held at once unless their timing also forces overlap. Preserve joint observations whenever a decision depends on coincidence.

**What to collect next.** Split on a change in readiness, eligibility, capacity or reservation. Record a release only when the allocating layer confirms reuse. Mark waiting after other accepted claims have been deducted. Compare the whole fleet and the compatible subset separately. An unserved opportunity remains important even if both ratios pass.

## Evidence, limits and prior work

**Design.** The local protocol preceded enumeration. We used one to four ticks and capacity vectors $(1,1)$, $(1,2)$, $(2,2)$ and $(1,1,1)$. We enumerated every threshold and prefix length. For $(1,2)$ up to three ticks we also used all ranges of totals. The separate time comparison used four ticks, capacities $(1,2)$ and every pair of two-tick summaries. Splitting narrowed 321 of 675 intervals. Equal weight per input is an enumeration convention. These data contain no operational traces.

**Relation to prior work.** For binary sources and a uniformly selected tick the question is closely related to extremal bounds for sums of Bernoulli variables. [Padmanabhan and Natarajan, §1.2](https://doi.org/10.1287/ijoo.2019.0038) review tight bounds under marginal information and study extra dependence constraints. The filling argument is related to [McNaughton's preemptive scheduling construction](https://doi.org/10.1287/mnsc.6.1.1). Here the rows describe possible observed histories on a finite grid. We make no priority claim and propose no preemptive runtime.

**Measurement design.** [OpenStack Placement](https://docs.openstack.org/api-ref/placement/) distinguishes candidate allocations from claims. Its [provider model](https://docs.openstack.org/placement/latest/user/provider-tree.html) allows shared resources. Use those identities to reconcile physical scope. [OpenTelemetry](https://opentelemetry.io/docs/specs/otel/metrics/data-model/) distinguishes gaps and overlapping time ranges. [Prometheus](https://prometheus.io/docs/prometheus/latest/querying/basics/) may supply a previous sample within a lookback period. Keep source times and reject unsupported joins. A common display timestamp is insufficient.

**Limits.** The endpoints are sharp for the stated observation model. Physical ramps, affinity changes, nonpreemptible phases or shared failure domains can rule out the witnesses. Finer resolution can increase overhead. Test it first by retaining transitions on existing read-only streams. Compare missing coverage, interval widths and collection cost on equal traffic. Never manufacture load to improve a ratio.

**Reproduction.** The accompanying protocol, proofs, test source and dated tables reproduce the figures. The formal argument covers the finite model. It leaves observation quality, provider behaviour and service continuity to independent verification. This draft received AI assistance and awaits author review.
