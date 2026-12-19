"""Shared-phase, first-order matter displacements for the observatory film."""

import argparse
import json
from pathlib import Path
import numpy as np

N = 96
LENGTH = 240.0  # Mpc/h
SMOOTH = 3.5  # Mpc/h, Gaussian radius on the linear initial density field
SEED = 261135
ROOT = Path(__file__).resolve().parents[2]
NAMES = ("octic_GR", "constant_response")


def growth(beta, gamma):
    from scipy.integrate import solve_ivp
    from survey_growth_forecast import log_growth_ratio
    from survey_prediction import MASS, RADIATION

    om = 0.31
    rad = om * RADIATION / MASS
    de = 1 - om - rad
    a0 = 1 / 50
    zs = np.array([2.0, 0.35, 0.10])

    def rhs(x, state):
        a = np.exp(x)
        m = om / a**3
        r = rad / a**4
        e2 = m + r + de * (1 + beta * (1 - a**3))
        slope = (-3 * m - 4 * r - 3 * de * beta * a**3) / (2 * e2)
        D, v = state
        return v, -(2 + slope) * v + 1.5 * (1 + gamma * a**3) * m / e2 * D

    t = -np.log1p(zs)
    sol = solve_ivp(
        rhs,
        (np.log(a0), t[-1]),
        (a0, a0),
        method="DOP853",
        t_eval=t,
        rtol=3e-10,
        atol=6e-13,
    )
    if not sol.success:
        raise ArithmeticError(sol.message)
    # Compare the velocity observable with the paper; use D itself for displacements.
    D, v = sol.y
    official = np.exp(
        log_growth_ratio(
            np.array([om]),
            np.array([beta]),
            targets=np.array([0.35, 2.0]),
            gravity_response=gamma,
        )[0]
    )
    if np.max(abs(official - v[[1, 0]] / v[-1])) > 2e-7:
        raise ArithmeticError(
            "Growth-velocity ratio disagrees with the checked paper solver"
        )
    return list(map(float, D / a0))


def deposit(displacements, factor):
    dx = LENGTH / N
    # Index zero is the first voxel centre. Its physical coordinate is dx/2.
    q = np.indices((N, N, N), dtype=np.float64).reshape(3, -1)
    pos = (q + factor * displacements.reshape(3, -1) / dx) % N
    floor = np.floor(pos).astype(np.int32)
    frac = pos - floor
    density = np.zeros(N**3, dtype=np.float64)
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                shift = np.array([[x], [y], [z]])
                cell = (floor + shift) % N
                index = np.ravel_multi_index(cell, (N, N, N))
                weight = np.prod(np.where(shift == 1, frac, 1 - frac), axis=0)
                density += np.bincount(index, weights=weight, minlength=N**3)
    density = density.reshape((N,) * 3)
    if abs(density.mean() - 1) > 1e-12 or density.min() < 0:
        raise ArithmeticError("Cloud-in-cell deposition did not conserve mass")
    return density.astype("float32")


def initial_displacement():
    import camb
    from camb import model

    pars = camb.CAMBparams()
    pars.set_cosmology(
        H0=69.0, ombh2=0.0223, omch2=0.31 * 0.69**2 - 0.0223 - 0.000644, mnu=0.06
    )
    pars.InitPower.set_params(As=2.1e-9, ns=0.965)
    pars.WantCls = False
    pars.set_matter_power(redshifts=[49.0], kmax=4.0)
    pars.NonLinear = model.NonLinear_none
    cp = camb.get_results(pars)
    kh, _, pk = cp.get_matter_power_spectrum(minkh=0.001, maxkh=3.0, npoints=512)
    dx = LENGTH / N
    axes = [
        2 * np.pi * f(N, d=dx)
        for f in (np.fft.fftfreq, np.fft.fftfreq, np.fft.rfftfreq)
    ]
    grid = np.meshgrid(*axes, indexing="ij", sparse=True)
    k2 = sum(axis * axis for axis in grid)
    k = np.sqrt(k2)
    p = np.exp(np.interp(np.log(np.maximum(k, kh[0])), np.log(kh), np.log(pk[0])))
    p[0, 0, 0] = 0.0
    seed = np.random.Generator(np.random.PCG64(SEED)).standard_normal((N, N, N))
    modes = np.fft.rfftn(seed) * np.sqrt(p / dx**3) * np.exp(-0.5 * k2 * SMOOTH**2)
    k2[0, 0, 0] = 1.0
    displacement = []
    for i, axis in enumerate(grid):
        component = 1j * axis * modes / k2
        sl = [slice(None)] * 3
        sl[i] = N // 2
        component[tuple(sl)] = 0
        displacement.append(np.fft.irfftn(component, s=(N, N, N), axes=(0, 1, 2)).real)
    return np.asarray(displacement), camb.__version__


def compute(output, results):
    displacement, camb_version = initial_displacement()
    response = json.loads(
        (ROOT / "verification/results/growth-response.json").read_text()
    )
    gamma = response["variants"]["0.5"]["gamma"]
    g = [growth(0.5, 0.0), growth(0.0, gamma)]
    fields = {
        key: deposit(displacement, factors[1])
        for key, factors in zip(NAMES, g)
    }
    a, b = fields.values()
    diff = np.sqrt(np.mean((a.astype(float) - b) ** 2))
    if not 0 < diff < 0.5 or not np.corrcoef(a.ravel(), b.ravel())[0, 1] > 0.9:
        raise ArithmeticError("Invalid paired density response")
    np.savez_compressed(output, **fields)
    meta = dict(
        camb_version=camb_version,
        initial_z=49.0,
        render_z=0.35,
        units="comoving Mpc/h",
        box_length=LENGTH,
        grid=N,
        particles=N**3,
        seed=SEED,
        gaussian_smoothing_radius=SMOOTH,
        H0=69.0,
        omega_m=0.31,
        omega_b_h2=0.0223,
        neutrino_mass_eV=0.06,
        As=2.1e-9,
        ns=0.965,
        constant_gamma=gamma,
        fixed_octic_beta=0.5,
        D_over_Dinit=dict(zip(NAMES, g)),
        D_redshifts=[2.0, 0.35, 0.10],
        density_rms_difference=float(diff),
        density_correlation=float(np.corrcoef(a.ravel(), b.ravel())[0, 1]),
        density_ranges={
            name: [float(f.min()), float(f.max())] for name, f in fields.items()
        },
        mean_density={
            name: float(f.mean(dtype="float64")) for name, f in fields.items()
        },
        interpretation="Illustrative fixed-parameter first-order Zel’dovich density. Dimensions, phases, transfer function and exposure are shared. The two fields are not posterior mean forecasts or observed galaxy maps.",
    )
    results.write_text(json.dumps(meta, sort_keys=True, indent=2) + "\n")
    print(
        "PAIRED_FIELD",
        meta["density_rms_difference"],
        meta["density_correlation"],
        meta["D_over_Dinit"],
    )


def vtk_export(source, target):
    from vtkmodules.vtkCommonDataModel import vtkImageData
    from vtkmodules.vtkIOXML import vtkXMLImageDataWriter, vtkXMLImageDataReader
    from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy

    image = vtkImageData()
    image.SetDimensions(N, N, N)
    image.SetSpacing(*(LENGTH / N,) * 3)
    image.SetOrigin(*(LENGTH / N / 2,) * 3)
    with np.load(source) as src:
        for name in NAMES:
            values = numpy_to_vtk(np.ravel(src[name], order="F"), deep=True)
            values.SetName(name)
            image.GetPointData().AddArray(values)
        image.GetPointData().SetActiveScalars(NAMES[0])
        writer = vtkXMLImageDataWriter()
        writer.SetFileName(str(target))
        writer.SetInputData(image)
        writer.SetDataModeToBinary()
        writer.SetCompressorTypeToZLib()
        if writer.Write() != 1:
            raise IOError(target)
        reader = vtkXMLImageDataReader()
        reader.SetFileName(str(target))
        reader.Update()
        saved = reader.GetOutput()
        assert saved.GetDimensions() == (N, N, N) and saved.GetNumberOfPoints() == N**3
        for name in NAMES:
            back = vtk_to_numpy(saved.GetPointData().GetArray(name)).reshape(
                (N, N, N), order="F"
            )
            assert np.array_equal(src[name], back)
        print(
            "VTK_ROUND_TRIP", saved.GetNumberOfPoints(), list(NAMES), saved.GetSpacing()
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("compute", "vtk"))
    ap.add_argument("fields", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    if args.mode == "compute":
        compute(args.fields, args.output)
    else:
        vtk_export(args.fields, args.output)
