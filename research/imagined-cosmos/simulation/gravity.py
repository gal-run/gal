"""Two universes under gravity: 16.7 million particles from redshift 49 to today, and the tests they have to pass.

    gravity.py run  {constant,octic} OUT [--n 256] [--mesh 512] [--steps 80]
    gravity.py test OUT

Both universes start from the same field: the linear matter spectrum of CAMB at redshift 49 for the parameters of
verification/results/paired-volume.json, with the same random phases and second-order displacements. They differ in one thing, the dark density:
    constant   rho = rho_0
    octic      rho = rho_0 (1 + beta (1 - a^3)), beta = 0.1, which galaxies, exploding stars and the oldest light allow (rising_energy_distances.py)
Gravity is Newton's in an expanding box (a particle mesh, kick-drift-kick), as in standard practice below the horizon. Gas, stars and light are left out.

`test` compares the result with things the code did not use. A film may show the particles only if every line says ok.
"""
import argparse, json, time
from pathlib import Path
import numpy as np
from numba import njit, prange, set_num_threads
from scipy import fft
from scipy.integrate import solve_ivp, quad

H0, OM, OB, AS, NS, BOX, Z0, SEED = 69.0, 0.31, 0.048, 2.1e-9, 0.965, 240.0, 49.0, 261135
OR = 4.15e-5 / (H0 / 100) ** 2
BETA = {"constant": 0.0, "octic": 0.1}
SHOTS = [20, 12, 8, 6, 5, 4, 3.5, 3, 2.6, 2.3, 2, 1.75, 1.5, 1.3, 1.1, 0.95, 0.8, 0.65, 0.5, 0.35, 0.2, 0.1, 0]
CREW = 12


def E(a, beta):
    return np.sqrt(OM * a**-3 + OR * a**-4 + (1 - OM - OR) * (1 + beta * (1 - a**3)))


def growth(beta, at):
    """The growing mode D and f = dlnD/dlna, from deep in the matter era. Matter clusters; radiation and the dark part are smooth."""
    def right(x, y):
        a = np.exp(x); e = 1e-5
        slope = (np.log(E(a * np.exp(e), beta)) - np.log(E(a * np.exp(-e), beta))) / (2 * e)
        return [y[1], -(2 + slope) * y[1] + 1.5 * OM * a**-3 / E(a, beta) ** 2 * y[0]]
    x0 = np.log(1e-3); eq = OR / OM
    y0 = [1e-3 + 2 / 3 * eq, 1e-3]                       # the exact growing mode of matter and radiation
    s = solve_ivp(right, (x0, 0.0), y0, dense_output=True, rtol=1e-9, atol=1e-13)
    d = s.sol(np.log(np.atleast_1d(at)))
    return d[0], d[1] / d[0]


def spectrum(z, nonlinear=False):
    import camb
    p = camb.CAMBparams()
    h2 = (H0 / 100) ** 2
    p.set_cosmology(H0=H0, ombh2=OB * h2, omch2=(OM - OB) * h2, mnu=0.0, omk=0)
    p.InitPower.set_params(As=AS, ns=NS)
    p.set_matter_power(redshifts=[z], kmax=30.0)
    p.NonLinear = camb.model.NonLinear_both if nonlinear else camb.model.NonLinear_none
    r = camb.get_results(p)
    k, _, pk = r.get_matter_power_spectrum(minkh=2e-3, maxkh=20.0, npoints=600)
    return lambda q: np.exp(np.interp(np.log(q), np.log(k), np.log(pk[0])))


def waves(n):
    k = 2 * np.pi / BOX * fft.fftfreq(n, 1 / n).astype(np.float32)
    kz = 2 * np.pi / BOX * np.arange(n // 2 + 1, dtype=np.float32)
    return k[:, None, None], k[None, :, None], kz[None, None, :]


def start(n):
    """The displacement field at redshift 49, to second order."""
    rng = np.random.default_rng(SEED)
    white = fft.rfftn(rng.standard_normal((n, n, n), dtype=np.float32), workers=CREW)
    kx, ky, kz = waves(n)
    k2 = kx**2 + ky**2 + kz**2; k2[0, 0, 0] = 1
    k = np.sqrt(k2)
    delta = white * np.sqrt(spectrum(Z0)(k) * n**3 / BOX**3).astype(np.float32)
    delta[0, 0, 0] = 0
    ks = (kx, ky, kz)
    back = lambda f: fft.irfftn(f, s=(n, n, n), workers=CREW).astype(np.float32)
    pot = -delta / k2
    first = [back(-1j * q * pot) for q in ks]            # displacement = -grad(phi), phi = -delta/k^2 ... so div = -delta
    d = {(i, j): back(-ks[i] * ks[j] * pot) for i in range(3) for j in range(i, 3)}
    src = d[0, 0] * d[1, 1] + d[0, 0] * d[2, 2] + d[1, 1] * d[2, 2] - d[0, 1] ** 2 - d[0, 2] ** 2 - d[1, 2] ** 2
    s2 = fft.rfftn(src, workers=CREW) / -k2
    s2[0, 0, 0] = 0
    second = [back(1j * q * s2) for q in ks]             # psi2 = -3/7 grad(phi2), laplacian(phi2) = src
    return first, second


@njit(parallel=True, fastmath=True)
def order(x, m, blocks, block, where):
    n = x.shape[0]; count = np.zeros(blocks + 1, np.int64)
    each = m // blocks
    b = np.empty(n, np.int16)
    for i in prange(n):
        b[i] = min(int(x[i, 0] * m) % m // each, blocks - 1)
    for i in range(n): count[b[i] + 1] += 1
    for i in range(blocks): count[i + 1] += count[i]
    at = count.copy()
    for i in range(n):
        where[at[b[i]]] = i; at[b[i]] += 1
    block[:] = count


@njit(parallel=True, fastmath=True)
def deposit(x, m, blocks, block, where, g):
    for i in prange(m): g[i] = 0.0
    for odd in range(2):
        for bb in prange(blocks // 2):
            b = 2 * bb + odd
            for q in range(block[b], block[b + 1]):
                p = where[q]
                u, v, w = x[p, 0] * m, x[p, 1] * m, x[p, 2] * m
                i, j, k = int(u), int(v), int(w)
                a, c, e = u - i, v - j, w - k
                i %= m; j %= m; k %= m
                i1, j1, k1 = (i + 1) % m, (j + 1) % m, (k + 1) % m
                g[i, j, k] += (1-a)*(1-c)*(1-e); g[i1, j, k] += a*(1-c)*(1-e)
                g[i, j1, k] += (1-a)*c*(1-e);    g[i, j, k1] += (1-a)*(1-c)*e
                g[i1, j1, k] += a*c*(1-e);       g[i1, j, k1] += a*(1-c)*e
                g[i, j1, k1] += (1-a)*c*e;       g[i1, j1, k1] += a*c*e


@njit(parallel=True, fastmath=True)
def gather(x, m, g, out, scale, axis):
    for p in prange(x.shape[0]):
        u, v, w = x[p, 0] * m, x[p, 1] * m, x[p, 2] * m
        i, j, k = int(u), int(v), int(w)
        a, c, e = u - i, v - j, w - k
        i %= m; j %= m; k %= m
        i1, j1, k1 = (i + 1) % m, (j + 1) % m, (k + 1) % m
        out[p, axis] += scale * (
            g[i, j, k]*(1-a)*(1-c)*(1-e) + g[i1, j, k]*a*(1-c)*(1-e) + g[i, j1, k]*(1-a)*c*(1-e) + g[i, j, k1]*(1-a)*(1-c)*e
            + g[i1, j1, k]*a*c*(1-e) + g[i1, j, k1]*a*(1-c)*e + g[i, j1, k1]*(1-a)*c*e + g[i1, j1, k1]*a*c*e)


@njit(parallel=True, fastmath=True)
def drift(x, p, k):
    for i in prange(x.shape[0]):
        for j in range(3):
            y = x[i, j] + p[i, j] * k
            y -= np.floor(y)
            x[i, j] = y if y < 1.0 else 0.0


class Mesh:
    def __init__(self, m, n):
        self.m, self.blocks = m, 32 if m >= 128 else 8
        self.g = np.empty((m, m, m), np.float32)
        self.block, self.where = np.zeros(self.blocks + 1, np.int64), np.empty(n, np.int64)

    def density(self, x):
        order(x, self.m, self.blocks, self.block, self.where)
        deposit(x, self.m, self.blocks, self.block, self.where, self.g)
        self.g *= self.m**3 / x.shape[0]
        self.g -= 1
        return self.g

    def kick(self, x, p, k, pull=1.0):
        """p += k * g, with laplacian(phi) = 1.5 OM delta and g = -grad(phi). Lengths in boxes."""
        m = self.m
        f = fft.rfftn(self.density(x), workers=CREW)
        kx, ky, kz = (2 * np.pi * q for q in (fft.fftfreq(m, 1/m).astype(np.float32)[:, None, None], fft.fftfreq(m, 1/m).astype(np.float32)[None, :, None], np.arange(m//2+1, dtype=np.float32)[None, None, :]))
        for i in range(m):                                # slab by slab, to stay small in memory
            k2 = kx[i] ** 2 + ky[0] ** 2 + kz[0] ** 2
            if i == 0: k2[0, 0] = 1
            f[i] *= -1.5 * OM * pull / k2
        # The mean pulls nothing, and the shortest wave has no slope on the mesh. The mesh's own softening is left in:
        # sharpening it amplifies the grid the particles start on.
        f[0, 0, 0] = 0; f[m // 2] = 0; f[:, m // 2] = 0; f[..., m // 2] = 0
        for axis, q in enumerate((kx, ky, kz)):
            force = fft.irfftn(-1j * q.astype(np.complex64) * f, s=(m, m, m), workers=CREW, overwrite_x=True)
            gather(x, m, force, p, np.float32(k), axis)


def power(x, m, bins):
    mesh = Mesh(m, x.shape[0]); d = mesh.density(x)
    f = fft.rfftn(d, workers=CREW)
    kx, ky, kz = waves(m)
    k = np.sqrt(kx**2 + ky**2 + kz**2)
    w = (np.sinc(kx*BOX/(2*np.pi*m)) * np.sinc(ky*BOX/(2*np.pi*m)) * np.sinc(kz*BOX/(2*np.pi*m))) ** 2
    pk = (np.abs(f) ** 2 / w**2) * BOX**3 / m**6
    twice = np.ones_like(k); twice[..., 1:m//2] = 2
    which = np.digitize(k.ravel(), bins)
    n = np.bincount(which, twice.ravel(), len(bins) + 1)[1:-1]
    mean = lambda v: np.bincount(which, (v * twice).ravel(), len(bins) + 1)[1:-1] / np.maximum(n, 1)
    return mean(k), mean(pk), n                            # no sampling noise is taken off: the particles start on a grid, not at random


def run(kind, out, n, m, steps, pull=1.0):
    beta, a0 = BETA[kind], 1 / (1 + Z0)
    out.mkdir(parents=True, exist_ok=True)
    began = time.time()
    first, second = start(n)
    _, f = growth(beta, [a0])
    grid = (np.arange(n, dtype=np.float32) + 0.5) / n
    x, p = np.empty((n**3, 3), np.float32), np.empty((n**3, 3), np.float32)
    f2 = 2 * f[0] ** (6 / 11 * 11 / 6)                    # f2 = 2 f, to the accuracy needed at redshift 49
    for i in range(3):
        shape = [1, 1, 1]; shape[i] = n
        two = -3 / 7 * second[i]
        x[:, i] = ((grid.reshape(shape) + (first[i] + two) / BOX) % 1.0).ravel()
        p[:, i] = (a0**2 * E(a0, beta) * (f[0] * first[i] + f2 * two) / BOX).ravel()
    del first, second
    mesh = Mesh(m, n**3)
    shots = [1 / (1 + z) for z in SHOTS]
    # equal steps in a mixture of a and ln a, and one exactly at each picture
    s = np.linspace(0, 1, steps + 1); la = np.log(a0) * (1 - s); lin = a0 + (1 - a0) * s
    edges = sorted(set(np.round(np.r_[np.sqrt(np.exp(la) * lin), shots], 9)))
    edges = [e for i, e in enumerate(edges) if e in np.round(shots, 9) or i == 0 or min(abs(e - q) for q in shots) > 2e-3 * e]
    step = lambda u, v, power_: quad(lambda a: 1 / (a * a**power_ * E(a, beta)), u, v)[0]
    log = []
    # The force at the end of a step is the force at the start of the next, so the two half kicks are given as one.
    halves = [edges[0]] + [np.sqrt(a * b) for a, b in zip(edges, edges[1:])]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        mesh.kick(x, p, step(halves[i], halves[i + 1], 1), pull); drift(x, p, np.float32(step(a, b, 2)))
        near = [z for z, q in zip(SHOTS, shots) if abs(q - b) < 1e-8]
        if near:
            np.save(out / f"z{near[0]:05.2f}.npy", np.minimum(x * 65536, 65535).astype(np.uint16))
            log.append(dict(z=near[0], a=b, momentum=float(np.abs(p.mean(0)).max() / p.std())))
            print(f"{kind} z={near[0]} {time.time() - began:.0f} s", flush=True)
    k, pk, count = power(x, m, np.geomspace(2 * np.pi / BOX * 0.9, np.pi * n / BOX, 24))
    json.dump(dict(kind=kind, beta=beta, n=n, mesh=m, pull=pull, steps=len(edges) - 1, box=BOX, z0=Z0, seed=SEED, seconds=round(time.time() - began), shots=log,
                   k=k.tolist(), power=pk.tolist(), modes=count.tolist()), open(out / "run.json", "w"), indent=1)


def test(out):
    runs = {k: json.load(open(out / k / "run.json")) for k in BETA if (out / k / "run.json").exists()}
    lines, load = [], lambda k, z: np.load(out / k / f"z{z:05.2f}.npy").astype(np.float32) / 65536
    def line(name, value, low, high):
        lines.append(dict(test=name, value=round(float(value), 5), low=low, high=high, ok=bool(low <= value <= high)))
    n, m = runs["constant"]["n"], runs["constant"]["mesh"]
    low = np.array([2 * np.pi / BOX * 0.9, 2 * np.pi / BOX * 3.2])
    for kind in runs:
        p20, p3, p0 = (power(load(kind, z), min(m, 256), low)[1][0] for z in (20, 3, 0))
        d, _ = growth(BETA[kind], [1 / 21, 1 / 4, 1.0])
        line(f"{kind}: the largest waves grow from redshift 20 to 3 as linear theory says (ratio)", np.sqrt(p3 / p20) / (d[1] / d[0]), 0.98, 1.02)
        line(f"{kind}: the largest waves grow from redshift 20 to today as linear theory says (ratio)", np.sqrt(p0 / p20) / (d[2] / d[0]), 0.94, 1.06)
        line(f"{kind}: no drift of the whole box (mean speed / typical speed)", max(s["momentum"] for s in runs[kind]["shots"]), 0, 1e-3)
    r = runs["constant"]; k, pk, c = (np.array(r[q]) for q in ("k", "power", "modes"))
    ref = spectrum(0.0, nonlinear=True)(np.maximum(k, 1e-3))  # a bin without waves has no k and no weight
    for a, b, lo, hi in ((0.1, 0.3, 0.85, 1.15), (0.3, 1.0, 0.85, 1.15)):
        s = (k > a) & (k < b)
        line(f"constant: clustering today against HMcode for k = {a} to {b} h/Mpc (ratio)", np.average(pk[s] / ref[s], weights=c[s]), lo, hi)
    if len(runs) == 2:
        full = np.flatnonzero(c > 0)[:3]                  # the three longest waves the bins hold
        both = np.array(runs["octic"]["power"])[full] / pk[full]
        want = (growth(BETA["octic"], [1.0])[0][0] / growth(BETA["octic"], [0.02])[0][0]) ** 2 / (growth(0, [1.0])[0][0] / growth(0, [0.02])[0][0]) ** 2
        line("octic against constant: power of the largest waves today, simulation / linear theory", np.average(both, weights=c[full]) / want, 0.98, 1.02)
    json.dump(lines, open(out / "tests.json", "w"), indent=1)
    for q in lines: print("ok  " if q["ok"] else "FAIL", q["value"], [q["low"], q["high"]], q["test"])
    raise SystemExit(0 if all(q["ok"] for q in lines) else 1)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("do", choices=["run", "test"]); p.add_argument("rest", nargs="+")
    p.add_argument("--n", type=int, default=256); p.add_argument("--mesh", type=int, default=512); p.add_argument("--steps", type=int, default=80); p.add_argument("--crew", type=int, default=CREW)
    p.add_argument("--pull", type=float, default=1.0, help="gravity's strength; anything but 1 is a wrong universe that `test` has to refuse")
    a = p.parse_args(); CREW = a.crew; set_num_threads(CREW)
    if a.do == "run": run(a.rest[0], Path(a.rest[1]) / a.rest[0], a.n, a.mesh, a.steps, a.pull)
    else: test(Path(a.rest[0]))
