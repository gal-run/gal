# What the study establishes

**Abstract.** A resource can appear idle long before it can safely be reassigned. We derive the largest constant loan against a protected demand with a known peak and a bound on growth. A demand path attaining the bound proves its necessity. An exhaustive calculation on two interchangeable providers shows that even a small delay can make a concurrency objective incompatible with a utilization objective. The safety result concerns capacity through a specified tick. It establishes no service latency or stability guarantee.

**Question.** What would a perfect decision maker have to withhold, even with a backlog of compatible work? We separate that loss from a failure to schedule, a mistaken forecast and an architecture restriction. The experiment uses deliberately small integers so that a reader can enumerate every case.

**Design.** Each provider has 24 units and keeps a protected maximum of eight. Starting levels range from zero through eight. Demand can rise by one unit per tick or fall to any nonnegative level. With horizons of one, two, four and eight ticks there are 36 starting cases for one provider. For each, enumerate all distinct possible peaks. The peak determines whether the constant loan ever fails. Two paths attaining the same peak therefore have the same answer to this question. Their durations of overload can differ.

**Comparators.** One policy keeps the entire protected maximum. One lends all the capacity idle at the reading. The bounded policy uses the promise in § 3. A fourth decision is made with hindsight, after learning the true peak. Hindsight provides a comparison unavailable to the other three.

| Horizon | Distinct peak cases | Idle policy shortfalls | Fixed policy unused | Bounded policy unused |
|---:|---:|---:|---:|---:|
| 1 | 17 | 8 | 64 | 8 |
| 2 | 24 | 15 | 85 | 22 |
| 4 | 35 | 26 | 110 | 60 |
| 8 | 45 | 36 | 120 | 120 |

The third column counts peak cases with a shortfall. The last two add unused loan units relative to hindsight, once per peak case. Compare within a row. The number of cases differs across rows. These sums are neither elapsed time nor expected loss. Neither the fixed nor the bounded decision exceeded capacity on any admissible path. Lending everything idle can fail from eight of nine starting levels at each horizon.

**Contrary result.** At eight ticks even an initially idle owner can reach its maximum. The bounded policy has no advantage over holding the full peak for this horizon. Without a defensible growth or return bound, this limiting case matters more than a favourable short run.

# Which targets can coexist?

Give both providers the same return horizon. Each ordered pair of owner demands occurs once in each eligibility group. The maps show work that can use either provider. Every borrower takes one unit and is busy immediately. Each square represents one possible reading, with A along the bottom and B at the left. A tick has no assigned wall-clock duration.

[Read all the plotted states as a table](data/pairs-20270101.csv)

| Ticks | Most jobs | At least 40 | At least 95% busy | Both |
|---:|---:|---:|---:|---:|
| 1 | 46 | 28 | 81 | 28 |
| 2 | 44 | 15 | 18 | 0 |
| 4 | 40 | 1 | 6 | 0 |
| 8 | 32 | 0 | 6 | 0 |

**The denominator is 81 states in each row.** At two ticks fifteen states permit forty borrowers, and eighteen reach the utilization target. The two groups do not intersect. Reporting each target separately would hide this result. Section 5 gives an independent count. The general characterization for every positive whole horizon was derived after enumeration.

**Eligibility control.** When only A can run the job, the maximum counts at the four horizons are 23, 22, 20 and 16. B's activity still belongs in the total busy fraction. The 648 rows include both eligibility rules. No group estimates how often any workload occurs.

**Scope of the figures.** The two targets refer to the admission instant with a fresh reading. The safety argument covers the entire horizon. The 90% reservation objective in § 6 requires an additional observation of useful time. A coloured square cannot establish it.

# Related evidence and alternatives

**Why compare these systems?** We selected primary papers and project documentation addressing prediction, resource sharing, placement, resizing or recovery. The comparison is targeted. We did not conduct a systematic review or benchmark the projects. It establishes prior work and testable differences. It cannot establish that an independently maintained scheduler is necessary.

**Earlier guarantees.** [Davis, Tindell and Burns](https://pure.york.ac.uk/portal/en/publications/scheduling-slack-time-in-fixed-priority-pre-emptive-systems/) calculate how much processing time other tasks can take while hard deadlines remain achievable. Their model permits work to move in time. Our owner requires its full demand at every tick. A guarantee for either model does not transfer automatically to the other.

**Forecasts and promises.** [Bashir and colleagues](https://research.google/pubs/take-it-to-the-limit-peak-prediction-driven-resource-overcommitment-in-datacenters/) compare predictors with a decision maker that knows future peaks. Our hindsight comparison follows that idea. Fitting a growth bound to past data leaves its future validity uncertain.

**Elastic machines.** [Harvest VMs](https://www.usenix.org/conference/osdi20/presentation/ambati) resize as spare resources change, with predictions about survival and available cores. [Neon](https://github.com/neondatabase/autoscaling) coordinates changes to running database guests with cluster-level reservations. Its authors describe a specific deployment and limited external support. A prediction about survival, a running implementation and a proof about a bounded demand each answer a different question.

**Protecting services.** [Borg](https://research.google/pubs/large-scale-cluster-management-at-google-with-borg/) combines admission, placement and isolation. [Heracles](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/) reports 90% average server utilization in the authors' evaluated scenarios while protecting latency. That statistic cannot establish a 95% minimum in each interval with waiting work. [Koordinator](https://koordinator.sh/docs/best-practices/batch-colocation-quick-start) can throttle or evict best-effort workloads. The cost of discarded work belongs in the result.

**Allocating and returning.** [HTCondor](https://htcondor.readthedocs.io/en/lts/admin-manual/ep-policy-configuration.html) can divide capacity at admission. [Kubernetes vertical autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/) distinguishes in-place changes from modes that can replace the workload. [Firecracker](https://github.com/firecracker-microvm/firecracker/blob/main/docs/ballooning.md) exposes a target and an actual balloon size. These distinctions determine which events could bound a return. A change in desired size alone cannot do so.

**Consequence for ownership.** Test existing mechanisms first. A reusable comparison of commitments, release evidence and outcomes can be useful to several projects. Evidence for a separate allocator would require a repeated failure on supported mechanisms, a material improvement on the same obligations and an identified maintainer. The present study supplies none of those operational results.

# Method, verification and limitations

**Method.** We used the [ACM SIGSOFT quantitative simulation guidance](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/QuantitativeSimulation.md) to specify the model, scenarios, outputs, checks and validity limits. This is a deterministic enumeration with a mathematical proof. An operational trial would be needed to calibrate it. No independent replication or certification is claimed.

**Registration.** We committed the local protocol before implementing and running study 002. The one-tick example was chosen by arithmetic in advance to straddle the targets. The project records the subsequent generalization separately. This was a local record without an independent timestamp. The earlier placement study is exploratory background.

**Calculation.** Starting from the observed demand, advance all reachable pairs of current level and past peak. Retain one witness for each attainable peak. Check that no peak between the initial and maximum levels was missed. Compare the four decisions on the same 121 peak cases. For the paired experiment compute the actual joint result for each state. No random seeds, sampling estimates or confidence intervals are involved.

**Independent checks.** Lean 4.36.0 proves the general limit from the allowed paths. A separate calculation searches candidate loan sizes and emits a decision per pair. Python 3.12.3 compares all 648 rows. A smaller check explicitly enumerates continuations without combining states. Two deliberately incorrect copies shorten the horizon or admit work on an ineligible provider. The corresponding tests fail. These are computational rechecks within one study.

**Limits.** We assume known capacity, peak and rate, a common clock, an enforceable return time and work which can occupy a whole unit immediately. Bursty arrivals between readings, competing demands on a shared link, uncertain peaks, migration costs and borrower startup can all defeat that mapping. The study tests neither a running cloud nor the availability of any particular class of hardware.

**Research record.** The accompanying source includes the design, data, code, proofs, regression tests and bibliography. The headline targets are chosen objectives. Values describing external projects come from the cited publications. An AI assistant helped with the literature review, model, derivations, programs and drafting. GAL Runtime prepared this draft for author review.

# How to test a real workload

**Define coverage.** Every activity occupying a resource or requiring a promise is in scope. Include continuous demand, the work of operating the cloud, intermittent tasks, maintenance, dormant claims, delayed writes and recovery. Give every shared physical source one identity. Reconcile guests, containers and nested processes with their parent. Mark unmatched quantities unknown. Never turn missing data into a positive allocation.

**Choose an outcome.** Specify what must complete, what must stay available and how to recognise a failure. Establish the current service as the comparator. Keep concurrency, useful completions per time, response-time tails, failures, lost work, queue delay and time to recover separate. Measure cost on each eligible architecture and execution mode. Keep different service units separate.

**Measure the interval.** Use a common clock for demand, actual consumption, readiness, admission, return requests and verified reuse. Distinguish the age of the sample from time still needed. Check whether the owner is already constrained. A percentile of observed returns gives a risk estimate under stated conditions. To use the hard result one needs an enforceable upper bound.

**Compare like with like.** Hold arrivals, service promises, accepted work and eligibility fixed. Compare the current policy, a peak reserve and a bounded loan under steady demand, bursts and the loss of a provider. Test delayed observations, duplicate releases, blocked writes, failed borrowers and a controller which stops responding. Start with observations in which no decisions are enacted. Report actual and counterfactual outcomes separately.

**Define success before the trial.** For a proposed target of forty useful simultaneous jobs, count distinct executing jobs over their actual overlapping intervals. Require the stated busy and reservation ratios on every complete interval of ready waiting work. Split intervals on changes of state. An immediately safe start that was missed is a separate failure. Report the whole system and the compatible subset. If no work waits, the queue condition was untested.

**Conditions for stopping.** Reject any proposal that loses an acknowledged result, breaks isolation or reduces a required recovery allowance. Predeclare operational error and latency limits for each service before a trial. Refuse expansion on an unexplained divergence from baseline. Preserve a way to stop new loans while current work drains. A controller without a verified safe fallback is outside the argument.

# References

**Research.** The personal names below identify the first authors of multi-author papers. The accompanying bibliography gives all contributors.

R. I. Davis, K. W. Tindell and A. Burns. [Scheduling Slack Time in Fixed Priority Pre-emptive Systems](https://pure.york.ac.uk/portal/en/publications/scheduling-slack-time-in-fixed-priority-pre-emptive-systems/). IEEE Real-Time Systems Symposium, 1993, pp. 222–231.

J.-Y. Le Boudec and P. Thiran. [Network Calculus](https://leboudec.github.io/netcal/). Springer, 2001.

D. Lo et al. [Heracles. Improving Resource Efficiency at Scale](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/). International Symposium on Computer Architecture, 2015.

A. Verma et al. [Large-scale Cluster Management at Google with Borg](https://research.google/pubs/large-scale-cluster-management-at-google-with-borg/). EuroSys, 2015.

R. Grandl et al. [GRAPHENE. Packing and Dependency-Aware Scheduling for Data-Parallel Clusters](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/grandl_graphene). OSDI, 2016, pp. 81–97.

P. Ambati et al. [Providing SLOs for Resource-Harvesting VMs in Cloud Platforms](https://www.usenix.org/conference/osdi20/presentation/ambati). OSDI, 2020, pp. 735–751.

N. Bashir et al. [Take it to the Limit. Peak Prediction-driven Resource Overcommitment in Datacenters](https://research.google/pubs/take-it-to-the-limit-peak-prediction-driven-resource-overcommitment-in-datacenters/). EuroSys, 2021.

**Project documentation and methods.** Consulted 1 January 2027. These links identify living documents. A replication using particular software should pin the versions under test.

[Firecracker memory ballooning](https://github.com/firecracker-microvm/firecracker/blob/main/docs/ballooning.md) and [Neon vertical autoscaling](https://github.com/neondatabase/autoscaling) describe guest resizing.

[HTCondor execution points](https://htcondor.readthedocs.io/en/lts/admin-manual/ep-policy-configuration.html), [Koordinator batch colocation](https://koordinator.sh/docs/best-practices/batch-colocation-quick-start) and [Kubernetes vertical pod autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/) describe application-level allocation mechanisms.

[ACM SIGSOFT Empirical Standards for Quantitative Simulation](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/QuantitativeSimulation.md) informed the reporting of assumptions, comparisons and validity limits.
