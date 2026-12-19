"""Cross-check the original Fortran operator and published data indexing."""

import sys, tarfile, re, json, hashlib
from pathlib import Path
import numpy as np
from common_inputs import fetch, LENSES
from common_physics import NODES, ZEFF

REV = "e3b2625d35cfdbda39f94f009dd4e5686adcc2e5"
ARCH = "cosmolss_onlyupdatedfiles.tar.gz"
SHA = "7e72dea78162f6a0e21673484b2987e1cd86366b850335b14a756ed58316aee1"
URL = "https://raw.githubusercontent.com/sjoudaki/CosmoLSS/" + REV + "/" + ARCH


def run(root, folder):
    fetch(folder / ARCH, URL, SHA)
    with tarfile.open(folder / ARCH) as t:
        blob = t.extractfile("cosmolss_onlyupdatedfiles/source/CosmoLSS.f90").read()
        code = blob.decode(errors="strict").lower()
        compact = "".join(re.sub(r"!.*", "", code).split())
    ns = {}
    for name, lab, z in zip(("twodfloz", "twodfhiz", "cmass", "lowz"), LENSES, ZEFF):
        prefix = "this%" + name + "_mp_overlap%"

        def val(q):
            x = re.findall(re.escape(prefix + q) + r"\s*=\s*([0-9.]+)", code)
            assert len(set(x)) == 1, (name, q, x)
            return float(x[0])

        step = val("dk_theory")
        first = val("k_min_theory")
        count = int(val("k_num_conv"))
        nodes = first + step * np.arange(count)
        np.testing.assert_allclose(nodes, NODES, rtol=0, atol=1e-12)
        assert (
            val("z_eff") == z
            and val("k_min_obs") == 0.075
            and val("k_spacing_obs") == 0.05
        )
        assert prefix + "k_min_theory+" + prefix + "dk_theory*(k_index-1.0)" in compact
        assert (
            "callmatrix_mulvec("
            + prefix
            + "convolution_matrix(:,:),theory_vec(:),p0p2p4_conv(:))"
            in compact
        )
        ns[lab] = dict(
            z_eff=z, input_nodes=nodes.tolist(), first_output=0.075, spacing=0.05
        )
    with np.load(root / "verification/assets/common-volume-inputs.npz") as d:
        idx = [i for i in range(64) if i % 4 >= 1] + list(64 + np.arange(0, 16, 2))
        cc = d["conservative_cov"]
        f = d["fiducial_cov"][np.ix_(idx, idx)]
        sig = cc.diagonal() ** 0.5
        err = float(np.max(abs(f - cc) / sig[:, None] / sig[None, :]))
    out = dict(
        source=URL,
        commit=REV,
        archive_sha256=SHA,
        fortran_sha256=hashlib.sha256(blob).hexdigest(),
        theory=ns,
        cross_cut_covariance_max_difference_in_correlation_units=err,
        implemented="Unit AP, released 30 by 30 P0/P2/P4 convolution followed by cubic interpolation at observed k. Natural vs not-a-knot boundary is tested. This response implements differential linear velocity; author likelihood includes additional noise and FoG profiles.",
    )
    (root / "verification/results/common-operator.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print("Native Fortran operator validated", ns["cmass"], err)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
