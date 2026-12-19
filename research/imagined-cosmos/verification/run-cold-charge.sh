#!/usr/bin/env bash
# Reproduce the frozen homogeneous scalar, collisionless and number-state tests.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
dest=${1:?Supply an output directory}
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
py=${SCI_PYTHON:-python3}
plot=${FIGURE_PYTHON:-$py}
src="$root/python"
input="$root/inputs/cold-charge-inputs.json"
kernel="$dest/cold-charge-cone"
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Werror -pedantic "$root/native/cold_charge_cone.cpp" -o "$kernel"
"$py" "$src/cold_charge_particles.py" "$dest/cold-charge-particles.json"
for name in field window overlap kernel number; do
    "$py" "$src/cold_charge_$name.py" "$input" "$kernel" "$dest/cold-charge-$name.json"
done
"$py" "$src/cold_charge_mixing.py" "$dest/cold-charge-kernel.json" "$root/results/one-baryon-geometry.json" "$input" "$dest/cold-charge-mixing.json"
"$py" "$src/cold_charge_gluing.py" "$dest/cold-charge-gluing.json"
"$plot" "$src/cold_charge_figure.py" "$dest" "$dest/cold-charge.svg"
