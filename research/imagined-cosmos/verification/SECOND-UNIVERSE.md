# The second universe, computed again

Version 0.1.0 of [the paper](../whitepaper/energy-of-empty-space.md) computed a second universe whose dark energy was larger by one half in the past. [`rising_energy_distances.py`](python/rising_energy_distances.py) shows that the exploding stars speak against it ([results](results/rising-energy-distances.json)). So it was computed again with a smaller change.

## The rule

25 December 2026, written before the run.

- **β = 0.1.** Reason: with the 13 galaxy distances, each of the four star collections and the oldest light, the best β lies between about 0.08 and 0.18; 0.1 fits no worse than a constant in any of the eight combinations with stars (with and without the oldest light). It is chosen from distances only, not from growth.
- Everything else as in version 0.1.0: same start, 256³ points, mesh 512³, 80 steps, matter fraction 0.31.
- The same nine tests with the same limits. If one fails, the run isn't used.
- Convergence, on 128³ points: the ratio of the two universes' power today, for k = 0.1 to 1 h/Mpc, with twice the steps, twice the mesh and three other random starts. Accepted if no variation moves the ratio by more than 0.005.
- The clumping figure for the paper comes from linear theory as before (σ8 ratio), checked against the simulation.

## The result

All nine tests passed ([values](../simulation/README.md#the-universes)).

| Repeated with 128³ points | Ratio of the two in the square of the clumping, k = 0.1 to 1 h/Mpc | Less clumped, in the usual measure |
|---|---:|---:|
| As in the large run | 0.9762 | 1.1 percent |
| 1.8 times the steps | 0.9764 | 1.1 percent |
| Twice the mesh | 0.9754 | 1.1 percent |
| Three other random starts | 0.9729 to 0.9761 | 1.1 to 1.2 percent |

No variation moved the ratio by more than 0.0033. In the large run, with 256³ points, the second universe is less clumped by 1.1 percent. For equal matter and an equal start the theory of small waves says 1.0 percent.
