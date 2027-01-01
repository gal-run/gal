# The same forty requests

Each of twenty hosts has one place. Each of two requests at a host has exactly one placement. That placement takes the host and one unit from the same service. The old method retains every attainable vector of resource totals. The first experiment compares residual budgets up to the remaining demand. The follow-up also groups requests when the width and work bounds permit.

[[pairs]]

[[table]]

The middle two columns give the peak number of retained records using the first experiment. A dash means the calculation stopped at the width limit. The last two columns show the peak and attempted extensions for the certified order starting from the interleaved batch. The count is the attainable optimum.

For the grouped order the bound is forty records at a time and 660 attempts per budget. The experiment also reserved work for sixteen possible states plus a fixed comparison. Actual attempts are for one budget. The proposed implementation can reuse a solution when two budgets coincide.

All the shuffled inputs were permutations of the same batch. Their common result checks name independence on this family. The follow-up was designed after seeing the failure of the first method on the interleaved order. It gives no estimate of the frequency of such inputs.

# Reproduction and counterexamples

[[summary]]

The small experiment used three successive requests. Each had one of six menus, including the empty menu. Each of three budgets took an integer value from zero to three. The cases use every ordered menu combination and budget. An exhaustive Lean calculation tries omission and all feasible alternatives recursively. A separate Go program compares the two search methods and independently sums the original costs of each selected plan. Neither program calls GAL Capacity.

The first error control understates remaining demand by one, never going below zero. It fails on menu 19 and room 21. These mean no option for the first request, either site with a service unit for the second, and a placement only at the first site for the last. One unit remains on each of the three resources. A bad comparison can keep the second request on the first site, lose the second site as an alternative, and miss a feasible pair. A separate control drops a possible value from the order bound. Its forecast is contradicted on the small grid.

**Limits.** A hundred requests can each choose either of two sites with a hundred places apiece. The original method exhausts its work allowance. Comparing by future demand needs only one record and 200 attempts. Fifteen distinct powers of two fit together within 32,767 units. They too need just one record when compared this way.

Adding a last request for all 32,767 units makes every earlier attainable total distinct before that final step. The width limit still stops the calculation. In a separate case 128 requests have sixteen named options apiece on four sites. That calculation exhausts 250,000 attempts. A refusal gives no estimate of the feasible count.

**Scope of the proofs.** Lean checks the bound on a continuation, replacement at any one boundary, permutation invariance and the integer encoding behind the forecast. The iteration argument assumes a complete transition and a feasible representative for every key. It does not prove the compiler, input completeness, the search implementation or any cloud's atomicity. The experiments measure counts of operations. They supply no time or memory limit on a live service.
