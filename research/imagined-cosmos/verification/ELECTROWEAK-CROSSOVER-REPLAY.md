# Replay the paired-universe electroweak test

The fixed-input experiment reproduces the thermal response and compares a fixed local action with an idealized passive retention channel. The real thermal input is the [Laine and Meyer author table](http://www.laine.itp.unibe.ch/eos15/) accompanying [JCAP 07 (2015) 035](https://doi.org/10.1088/1475-7516/2015/07/035), including the December 2019 update for low-temperature neutrino decoupling. The bundled gzip preserves the complete published table byte for byte after decompression. The loader checks the original SHA-256 and interprets the first column in MeV. Gravity is in reduced Planck units derived from the NIST values. Lattice input for the crossover location and primordial input for the conditional $R^2$ normalization are recorded in the manifest. [CODATA](https://physics.nist.gov/cuu/pdf/wall_2022.pdf) · [Electroweak lattice study](https://doi.org/10.1103/PhysRevD.93.025003) · [Planck inflation](https://doi.org/10.1051/0004-6361/201833887).

From the research directory with NumPy, SciPy and mpmath installed, run the following commands in order.

```sh
python3 verification/python/electroweak_crossover.py \
  verification/inputs/electroweak-crossover.json \
  verification/inputs/laine-meyer-standardmodel.dat.gz \
  /tmp/imagined-cosmos-electroweak-prediction.json

python3 verification/python/compare_electroweak.py \
  /tmp/imagined-cosmos-electroweak-prediction.json \
  verification/inputs/electroweak-crossover.json \
  verification/inputs/electroweak-late-comparison.json \
  /tmp/imagined-cosmos-electroweak-comparison.json
```

The first command checks the thermal table's pressure and energy columns against its independently tabulated $w$. The trace is interpolated over $\log T$ with a shape-preserving cubic, so the extrema over each window are determined by tabulated nodes and exact window endpoints. The time integral is split at the thermal knots. An adaptive solver and a small-step analytic passive update independently reproduce the optimum at each rate cap. The primordial slow-roll integral is cross-checked by high-precision quadrature. Each local equilibrium is verified in a rational-arithmetic auxiliary formulation and an independent metric formulation. The geodesic trajectories are solved independently from their hyperbolic-cosine expression. The plain-data and bundled-gzip replays give identical prediction bytes.

The local branch and passive controls are documented in [ElectroweakCrossover.lean](lean/ElectroweakCrossover.lean). From the Lean directory, run `lake env lean ElectroweakCrossover.lean` with its checked Mathlib environment. The comparison uses [Pantheon+ and SH0ES, Table 3](https://doi.org/10.3847/1538-4357/ac8e04) only after the prediction is written. The rectangular error sensitivity varies the two reported marginals to their lower-density corner. It carries no joint coverage interpretation. The alternative inflationary tilt diagnostic holds the measured amplitude fixed and uses the reported tilt marginal only.

The passive schedule is phenomenological. The optimal bounded-rate result places an upper bound within its law, including schedules whose timing adapts to the driver, and gives an explicit requirement for a dynamical completion. The late calculation assumes the same integration constant and Einstein coefficient in both universes. The reference Higgs-well offset is a stress-test magnitude applied as a hypothetical constant. It is independent both of the thermal equation of state and of the observed late-time acceleration. [Klinkhamer and Volovik](https://doi.org/10.1103/PhysRevD.80.083001) · [Registered protocol](ELECTROWEAK-CROSSOVER-PROTOCOL.md).
