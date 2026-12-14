# Sensitivity of M21 to the set of available operators

The predeclared comparison changes two things together. The recursive search can choose from more
operators and its next proposal depends on the operator it retained. A difference against uniform
one-cell search could arise from either. This sensitivity analysis was added after inspecting the
fitting scores and after transfer collection started. It is exploratory. The controls use only the
fitting table and are saved before scoring the withheld responses. The primary lock remains unchanged.

Use the same seeds, witness start, initial one-cell edit, training acceptance, visited-table selection
and budget as M21. After the first edit compare three controls.

- Always target the highest aggregate loss.
- Always change two cells.
- Draw from the same uniform menu of all three operators independently of whether the preceding
  proposal was accepted. Pair the random draws with the recursive arm.

The third arm can be implemented by keeping the proposed operator on a rejection as well as an
acceptance, while the policy table still changes only on an accepted update. A difference between
these arms is the effect of coupling the next operator to acceptance under this specific sampling
rule. The operators can differ on a step only after at least one rejection. Their choice can cause
subsequent random draws to be consumed differently. The two constant controls assess whether holding
one alternative operator fixed is already sufficient. Use all controls and every seed without picking
a winner on transfer. Report per-repository paired effects and leave-one-site-out means.
