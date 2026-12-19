"""Survey response to a band-limited Weyl/velocity shape on a common background."""

import json
import numpy as np
import camb
from scipy.interpolate import RegularGridInterpolator, CubicSpline
from scipy.special import jv
from common_inputs import LENSES, THETA
from gravity_bench import designer, shape
from same_note_growth import posterior
from velocity_neutrinos import H, MATTER, OBH, AS, NS

ZEFF = (0.31, 0.56, 0.57, 0.32)
# The authors' CosmoLSS.f90 uses a theory grid anchored at zero, convolves,
# then interpolates the convolved multipoles to the measured bin centres.
NODES = 0.05 * np.arange(10)


def fields(root):
    r = root / "verification/results"
    amp = -json.loads((r / "velocity-theory.json").read_text())["f_R0"]
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    m, _, w = posterior(bao, 80, False)
    profile = shape(m)
    z = np.unique(np.r_[np.linspace(0.05, 2.31, 92), 0.10, 2.0, ZEFF])
    ks = np.linspace(0.03, 0.10, 57)
    ix = list(z).index(0.10)
    acc = [[], []]
    for modes in np.array_split(ks, 7):

        def tile(x):
            return [np.tile(s, (len(modes),) + (1,) * (s.ndim - 1)) for s in profile(x)]

        v, e = designer(np.tile(m, len(modes)), [amp], np.repeat(modes, len(m)), tile)(
            z
        )
        for a, g in zip(acc, (v * e * (1 + z), v)):
            g = g.reshape(len(modes), len(m), len(z))
            a.append(np.einsum("kmz,m->kz", g / g[:, :, ix, None], w))
    logs = [np.log(q / q[:1]) for q in map(np.concatenate, acc)]
    funcs = [RegularGridInterpolator((ks, z), g) for g in logs]
    target = float(np.exp((logs[0] - logs[1])[-1, list(z).index(2.0)]))
    assert abs(target - 1.0466509) < 1e-6
    end = {
        str(z0): float(np.exp((f((0.10, z0)) - v((0.10, z0))).item()))
        for z0 in ZEFF
        for f, v in [funcs]
    }
    return funcs, target, end


def cosmology():
    p = camb.CAMBparams()
    p.WantCls = False
    p.WantTransfer = True
    p.set_cosmology(
        H0=100 * H, ombh2=OBH, omch2=MATTER * H**2 - OBH, mnu=0, nnu=3.044, TCMB=2.7255
    )
    p.InitPower.set_params(As=AS, ns=NS)
    p.set_matter_power(
        redshifts=np.linspace(0, 0.85, 24)[::-1], kmax=10, nonlinear=True, silent=True
    )
    p.NonLinearModel.set_params(halofit_version="takahashi")
    bg = camb.get_results(p)
    return (
        bg,
        bg.get_matter_power_interpolator(nonlinear=True),
        bg.get_matter_power_interpolator(nonlinear=False),
    )


def active(k):
    return (k >= 0.03 - 1e-12) & (k <= 0.10 + 1e-12)


def weights(size):
    return np.eye(size)


def theory(
    root,
    data,
    funcs,
    bg,
    pk,
    linear,
    angle="annulus",
    spline="natural",
    resolution=1,
    bias=(1.7, 2.0, 2.0, 1.8),
):
    # Construct a linear map from independent log Weyl and velocity perturbations
    # at each physical mode to the observed vectors. Field derivatives use one
    # Weyl factor for galaxy–shear cross-correlation and full Kaiser angular powers.
    k = np.unique(np.r_[np.geomspace(0.0001, 10, 3200 * resolution), 0.03, 0.1])
    zs = data["source_1"][:, 0]
    chis = bg.comoving_radial_distance(zs) * H
    th = THETA * np.pi / (180 * 60)
    # Geometric centres and contiguous logarithmic angular bins.
    a = np.sqrt(THETA[1] / THETA[0])
    observed_k = np.array([0.075, 0.125])
    interp = CubicSpline(NODES, weights(10), axis=0, bc_type=spline)(observed_k)
    planes = []
    lensref = []
    rsdref = []
    rsddensity = []
    src_unc = []
    for i, (lens, z0, b) in enumerate(zip(LENSES, ZEFF, bias)):
        zd, nl = data["lens_" + lens].T
        dw = nl / nl.sum()
        chi = bg.comoving_radial_distance(zd) * H
        g = np.maximum(1 - chi[:, None] / chis, 0)
        sources = []
        boot = []
        for j in range(4):
            nz = data["source_" + str(j + 1)][:, 1]
            sources.append(g @ (nz / nz.sum()))
            nb = data["source_bootstrap"][j]
            boot.append((nb / nb.sum(axis=1, keepdims=True)) @ g.T)
        eff = np.array(sources)
        bw = np.array(boot)
        power = pk.P(zd, k)
        geom = 1.5 * MATTER * (100 / 299792.458) ** 2 * chi * (1 + zd) * dw * b
        # Area-weighted annular Hankel transform, using exact antiderivative of x J2(x).
        x = chi[:, None, None] * th[None, :, None] * k[None, None, :]
        if angle == "center":
            J = jv(2, x)
        else:

            def primitive(t):
                return -2 * jv(0, t) - t * jv(1, t)

            J = 2 * (primitive(x * a) - primitive(x / a)) / (x * x * (a * a - a**-2))
            small = x < 0.001
            J[small] = x[small] ** 2 * (a * a + a**-2) / 16
        dk = np.gradient(k)
        dk[[0, -1]] *= 0.5
        angular = (
            J
            * power[:, None, :]
            * (k * dk / (2 * np.pi))[None, None, :]
            * geom[:, None, None]
        )
        lensref.append(np.einsum("sz,ztk->st", eff, angular))
        varying = np.einsum("sbz,zt->sbt", bw, angular.sum(axis=-1))
        src_unc.append(varying)
        v0 = float(
            (MATTER * (1 + z0) ** 3 / (MATTER * (1 + z0) ** 3 + 1 - MATTER)) ** 0.55
        )
        pp = linear.P(z0, np.maximum(NODES, 1e-5))
        pp[0] = 0.0
        op = np.zeros((4, 30))
        for j in range(2):
            op[2 * j : 2 * j + 2] = (
                interp @ data["window_" + lens][10 * j : 10 * j + 10]
            )

        def rs_response(moment):
            return (op * moment.reshape(1, -1)).reshape(4, 3, 10).sum(axis=1)

        def moments(bb, v):
            return (
                np.array(
                    [
                        bb**2 + 2 * bb * v / 3 + v * v / 5,
                        4 * bb * v / 3 + 4 * v * v / 7,
                        8 * v * v / 35,
                    ]
                )[:, None]
                * pp
            )

        base = moments(b, v0)
        rsdref.append(op @ base.ravel())
        rv = rs_response(
            np.array(
                [
                    2 * b * v0 / 3 + 2 * v0 * v0 / 5,
                    4 * b * v0 / 3 + 8 * v0 * v0 / 7,
                    16 * v0 * v0 / 35,
                ]
            )[:, None]
            * pp
        )
        rg = rs_response(
            np.array([2 * b * b + 2 * b * v0 / 3, 4 * b * v0 / 3, 0])[:, None] * pp
        )
        rsddensity.append(rg.sum(axis=1))
        valid = active(k)
        lnk = k[valid]
        gW, gV = funcs
        K, Z = np.meshgrid(lnk, zd)
        optical = gW((np.clip(K, 0.03, 0.10), Z))
        vel = gV((np.clip(K, 0.03, 0.10), Z))
        dns = active(NODES)

        def sample(f):
            vv = np.zeros_like(NODES)
            vv[dns] = f((np.clip(NODES[dns], 0.03, 0.10), np.full(dns.sum(), z0)))
            return vv

        q = sample(gW) - sample(gV)
        planes.append(
            dict(
                lr=np.einsum("sz,ztk->stzk", eff, angular[:, :, valid]).reshape(
                    16, len(zd), -1
                ),
                rv=rv,
                k=lnk,
                zd=zd,
                opt=optical,
                vel=vel,
                q=q,
                v=sample(gV),
                w=sample(gW),
                op=op,
                base=base,
            )
        )
    return (
        planes,
        np.array(lensref).reshape(4, 16),
        np.array(rsdref),
        np.array(rsddensity),
        np.array(src_unc),
    )
