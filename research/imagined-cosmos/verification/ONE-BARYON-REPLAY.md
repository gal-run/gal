# Reproduce the one-proton boundary test

The numerical inputs are the published proton gravitational form factor summaries, the measured proton mass, 1,000 configurations of two CalLat nucleon sink operators, the two pre-existing causal benchmarks and two previously inspected Planck nonflat posterior chains. The analysis uses float64 CPU arithmetic. It uses no trained network. [Main protocol](ONE-BARYON-PROTOCOL.md) · [Correlator registration](ONE-BARYON-CORRELATOR.md) · [Conditional geometry registration](ONE-BARYON-GEOMETRY.md).

## Run from the Imagined Cosmos research directory

The worker used Python 3.12.3, NumPy 2.5.5 and SciPy 1.18.1 with one BLAS thread. Start in `research/imagined-cosmos` in a checkout of this revision. The five scientific results can be regenerated directly from the tracked inputs.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=verification/python
i=verification/inputs
o=$(mktemp -d)
python "$p/one_baryon_correlator.py" "$i/one-baryon-a12m130.npy" "$o/one-baryon-correlator.json"
python "$p/one_baryon_pole.py" "$i/one-baryon-sources.json" "$o/one-baryon-pole.json"
python "$p/one_baryon_phase.py" "$o/one-baryon-phase.json"
python "$p/one_baryon_sky.py" "$i/one-baryon-sky.json" "$o/one-baryon-sky.json"
python "$p/one_baryon_geometry.py" "$i/matter-boundary-planck" "$o/one-baryon-geometry.json"
for name in correlator pole phase sky geometry; do
  cmp "$o/one-baryon-$name.json" "verification/results/one-baryon-$name.json"
done
python "$p/one_baryon_figure.py" "$o" "$o/one-baryon.svg"
~~~

The figure used Matplotlib 3.10.8. An independent scale-factor derivative, a conformal-time finite difference of the full bulk and surface action, an oriented shell count and a four-volume integral check distinct parts of the calculation. The two matter coefficients remain separate throughout. The posterior transform uses the four original chains in each data combination with their native weights. It repeats at 257 and 513 integration nodes and checks nine deterministic dust-control rows per combination and prescription against a separate solver. The two geometry datasets share measurements. A posterior transformation gives consistency diagnostics conditional on nonflat Lambda-CDM.

## Recover the upstream measurements

The tracked NPY is the entire native little-endian float64 `/proton/a12m130` slab of the authors’ HDF5 release, in configuration, time and sink order. It contains both smearings and all time slices. The upstream file also includes other ensembles and channels. The numerical source record pins all source hashes and the released commit. Re-extraction needs h5py, tested with version 3.14.0. The independent printed-table check needs pypdf.

~~~sh
python - "$i/one-baryon-sources.json" "$o" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

target = Path(sys.argv[2])
records = json.loads(Path(sys.argv[1]).read_text())["sources"]
for name, record in records.items():
    request = Request(record["url"], headers={"User-Agent": "Imagined-Cosmos-reproduction/1"})
    with urlopen(request, timeout=120) as response:
        data = response.read()
    assert sha256(data).hexdigest() == record["sha256"], name
    (target / name).write_bytes(data)
PY
python "$p/one_baryon_sources.py" "$o" "$o/recovered-sources.json"
cmp "$i/one-baryon-sources.json" "$o/recovered-sources.json"
python "$p/one_baryon_correlator.py" extract "$o/callat_gA.h5" "$o/recovered.npy"
cmp "$i/one-baryon-a12m130.npy" "$o/recovered.npy"
python "$p/one_baryon_sources.py" check-printed "$o/gff.pdf" "$o/recovered-sources.json" "$o/one-baryon-sources.json"
cmp verification/results/one-baryon-sources.json "$o/one-baryon-sources.json"
~~~

The released two-point data check the nucleon propagation energy in lattice units. The form factors check the separate energy-momentum response, including its dependence on momentum transfer. The six proton form-factor estimates and their marginal uncertainties in the authors’ source were also checked against the typeset journal table. The continuum total-stress normalization follows from translation symmetry. Neither source measures the joint cosmological clock and matter preparation. [CalLat publication](https://www.nature.com/articles/s41586-018-0161-8) · [Published proton form factors](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.132.251904) · [Source records](inputs/one-baryon-sources.json).

## Check the mathematical assumptions

In the existing Lean project run the following command.

~~~sh
(cd verification/lean && lake env lean OneBaryonPhase.lean)
~~~

Seven theorems cover additive real clock phases, oriented gluing, identical clock readings, the effective coefficient, the exact two-species degeneracy, its inverse with one species fixed, and the lower bound for a nonnegative cold response. They assume a homogeneous pressureless current and the specified form of the joint state where applicable. The test with a manufactured finite Hamiltonian illustrates the spectral and boundary algebra. The inclusive two-history trace is also tested against its energy mean and variance, including an arbitrary common final unitary. The real CalLat data and the separate gravitational form factor calculation supply the physical checks.

The cosmological benchmark uses a simplified matter/radiation split. Its constant cold density includes the remaining pressureless matter. In the Planck comparison the cold density is the sampled CDM density and the massive-neutrino contribution is handled separately. Form-factor finite-size corrections refer to a static soft lapse. Determining a cosmological phase law or the absolute vacuum scale requires additional physics. The Euclid and DESI holdouts were preserved. [Planck release provenance](inputs/matter-boundary-planck/provenance.json) · [Causal proposal](https://doi.org/10.1103/PhysRevD.83.043518).
