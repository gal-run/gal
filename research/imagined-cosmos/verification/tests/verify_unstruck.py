"""Check the film as a decoded object and compare its claims to independent archival inputs."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from bell_picture import Shot
from bell_render import MASTER, SMALL, VTT, PROOF
from bell_story import SCENES, END, FPS, Evidence
from verify_observed_film import decode, native_evidence


def checksum(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def observations(root, out, archive):
    paper = lambda name: json.loads((root / "verification/results" / name).read_text())
    model = paper("growth-response.json")["variants"]["0.5"]
    bands = paper("unstruck-intervals.json")
    contents = json.loads((root / "public/observational-data.json").read_text())
    gr = native_evidence(contents)
    bao = json.loads((root / "data/dr2-exact/bao.json").read_text())
    ix = next(
        i
        for i, (z, k) in enumerate(zip(bao["z"], bao["kind"]))
        if z == 0.706 and "DM" in k.replace("_", "").upper()
    )
    v = bao["value"][ix]
    err = math.sqrt(bao["cov"][ix][ix])
    assert abs(v - 17.35069094) < 1e-8 and abs(err - 0.1799312207) < 1e-8
    pred = paper("survey-prediction.json")
    select = lambda series: next(r for r in series if r["z"] == 0.706)
    means = []
    for dataset in (pred["variants"]["0.5"]["folds"], pred["constant"]):
        rr = select(dataset)
        means.append(rr["mean"][rr["rows"].index(ix)])
    gap = abs(means[0] - means[1]) / err
    assert 0.067 < gap < 0.068 and max(abs(m - v) / err for m in means) < 1
    for key, expected in (
        ("A", model["octic_GR"]),
        ("B", model["reference_with_response"]),
    ):
        for row, m in zip(bands[key], expected):
            assert abs(row["mean"] - m) < 2e-6
            assert row["q025"] < row["q16"] < row["mean"] < row["q84"] < row["q975"]
    narrow = bands["future_gaussian_central95"]["0.010"]
    broad = bands["future_gaussian_central95"]["0.025"]
    assert (
        narrow["B"][0] < 0.690 < narrow["B"][1] < narrow["A"][1]
        and 0.690 < narrow["A"][0]
    )
    for key in "AB":
        assert broad[key][0] < narrow[key][0] and broad[key][1] > narrow[key][1]
    assert narrow["A"][0] < 0.733 < narrow["B"][1]
    density = {}
    for epoch in ("early", "middle", "late"):
        with np.load(out / (epoch + ".npz")) as grids:
            a = grids["octic_GR"].astype(float)
            b = grids["constant_response"].astype(float)
            assert (
                a.shape == b.shape == (96, 96, 96)
                and max(abs(a.mean() - 1), abs(b.mean() - 1)) < 1e-7
            )
            density[epoch] = float(np.sqrt(np.mean((a - b) ** 2)))
    assert 0 < density["early"] < density["middle"] < density["late"] < 0.5
    archived = paper("paired-volume.json")
    assert abs(archived["density_rms_difference"] - density["middle"]) < 1e-8
    pixels = np.load(archive / "sky.npy", mmap_mode="r")
    assert pixels[int((90 - 6.7) / 180 * 2048), int(240.2 / 360 * 4096)] == -156
    assert int((pixels != -32768).sum()) == 7123394
    return {
        "products": len(gr),
        "measured_distance": v,
        "observational_standard_error": err,
        "distance_predictions": means,
        "separation_in_observational_sigma": gap,
        "z2_mean": [bands[k][-1]["mean"] for k in "AB"],
        "posterior_predictive_95": bands["future_gaussian_central95"],
        "density_rms_by_epoch": density,
        "microwave_sample_uK": -156,
    }


def verify_audio(ff, movie):
    command = [
        ff,
        "-nostdin",
        "-loglevel",
        "error",
        "-i",
        str(movie),
        "-vn",
        "-sn",
        "-map",
        "0:a:0",
        "-ac",
        "2",
        "-ar",
        "48000",
        "-f",
        "f32le",
        "pipe:1",
    ]
    y = np.frombuffer(subprocess.check_output(command), dtype="<f4").reshape(-1, 2)
    assert abs(len(y) / 48000 - END) < 0.05 and np.isfinite(y).all()

    def p(a, b):
        x = y[round(48000 * a) : round(48000 * b)]
        return 10 * np.log10(max(1e-15, np.mean(x.astype(float) ** 2)))

    def rms(x):
        return float(np.sqrt(np.mean(x * x, dtype=float)))

    spatial = rms(y[:, 0] - y[:, 1]) / rms(y[:, 0] + y[:, 1])
    assert spatial > 0.065 and p(109, 112) - p(126, 128) > 35, (
        spatial,
        p(109, 112),
        p(126, 128),
    )
    x = y[int(109.4 * 48000) : int(112.4 * 48000)].mean(1)
    power = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freq = np.fft.rfftfreq(len(x), 1 / 48000)
    found = []
    for lo, hi in ((218, 222), (229, 234)):
        ix = np.flatnonzero((freq > lo) & (freq < hi))
        found.append(float(freq[ix[np.argmax(power[ix])]]))
    assert (
        abs(found[0] - 220) < 0.55
        and abs(found[1] - 220 * 0.750177059272223 / 0.7125500429007392) < 0.55
    ), found
    spec = subprocess.run(
        [
            ff,
            "-nostdin",
            "-nostats",
            "-hide_banner",
            "-i",
            str(movie),
            "-vn",
            "-sn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr.rsplit("Summary:", 1)[-1]
    loud = float(re.search(r"I:\s*([-\d.]+) LUFS", spec)[1])
    peak = float(re.search(r"Peak:\s*([-\d.]+) dBFS", spec)[1])
    lra = float(re.search(r"LRA:\s*([\d.]+) LU", spec)[1])
    assert -19 <= loud <= -13 and -5 < peak < -0.5 and lra >= 5, (loud, peak, lra)
    return dict(
        LUFS=loud,
        dBTP=peak,
        loudness_range_LU=lra,
        stereo_side_to_mid=spatial,
        fork_frequencies_Hz=found,
        rest_contrast_dB=float(p(109, 112) - p(126, 128)),
    )


def compare_telescope(ff, movie, archive):
    # Sample clear areas of the retimed Hubble camera and the moving Webb crop.
    def correlation(a, b):
        aa = np.asarray(a, dtype=float)[95:168, 175:360]
        bb = np.asarray(b, dtype=float)[95:168, 175:360]
        return float(np.corrcoef(aa.ravel(), bb.ravel())[0, 1])

    results = {}
    for tag, t in (("hubble", 2.0), ("webb", 3.0)):
        u = min(1, t / (6.4 if tag == "hubble" else 8))
        u = u * u * (3 - 2 * u)
        if tag == "hubble":
            src = Image.open(archive / "hubble" / f"{round(126 * u):03d}.jpg").convert(
                "RGB"
            )
            start = 13
        else:
            doc = Image.open(archive / "archive/weic2209a.tif").convert("RGB")
            w, h = doc.size
            cw = 4400 - 440 * u
            ch = cw * 9 / 16
            x = (w - cw) * (0.44 + 0.23 * u)
            y = (h - ch) * (0.53 - 0.12 * u)
            src = doc.resize(
                (3840, 2160), Image.Resampling.BILINEAR, box=(x, y, x + cw, y + ch)
            )
            start = 75
        got = decode(ff, movie, start + t)
        corr = correlation(src.resize(got.size, Image.Resampling.BOX), got)
        assert corr > 0.94, (tag, corr)
        results[tag] = corr
    return results


def main():
    import imageio_ffmpeg

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    r = args.root.resolve()
    out = args.out.resolve()
    arc = args.archive.resolve()
    pub = r / "public"
    mov = pub / MASTER
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    ev = observations(r, out, arc)
    ed = {}
    for name, pixels in ((MASTER, "3840x2160"), (SMALL, "1280x720")):
        movie = pub / name
        info = subprocess.run(
            [ff, "-hide_banner", "-i", str(movie)], capture_output=True, text=True
        ).stderr
        assert (
            pixels in info
            and "24 fps" in info
            and "48000 Hz, stereo" in info
            and "Subtitle: mov_text" in info
        )
        chapters = [
            (float(a), float(b))
            for a, b in re.findall(
                r"Chapter #0:\d+: start ([.\d]+), end ([.\d]+)", info
            )
        ]
        expected = [
            (q.time, SCENES[i + 1].time if i + 1 < len(SCENES) else END)
            for i, q in enumerate(SCENES)
        ]
        assert chapters == expected, (name, chapters)
        frames, duration = imageio_ffmpeg.count_frames_and_secs(str(movie))
        assert frames == END * FPS and abs(duration - END) < 0.06
        assert movie.stat().st_size < 100 * 1024**2
        ed[name] = dict(
            frames=frames,
            duration=duration,
            bytes=movie.stat().st_size,
            sha256=checksum(movie),
            dimensions=pixels,
        )
    cues = sum(len(q.cues) for q in SCENES)
    captions = (pub / VTT).read_text()
    assert captions.count("-->") == cues and all(
        words in captions for q in SCENES for _, words in q.cues
    )
    refs = Evidence(r)
    worst = 0.0
    samples = 0
    proof = Image.new("RGB", (1200, 1125))
    # Every cut receives an actual decode; the second pass exercises otherwise hidden edit points and the late rest.
    extra = {
        0: 1.75,
        2: 6.3,
        3: 3.1,
        4: 8.3,
        7: 0.85,
        8: 6.5,
        9: 5.9,
        11: 7.8,
        12: 2.6,
        13: 2.7,
        14: 7.25,
    }
    for i, q in enumerate(SCENES):
        s = Shot(i, refs, arc, out)
        for j, t in enumerate([PROOF[i]] + ([extra[i]] if i in extra else [])):
            t = round(t * FPS) / FPS
            actual = decode(ff, mov, q.time + t)
            theoretical = s.frame(t).resize(actual.size, Image.Resampling.BOX)
            a = np.array(actual, dtype=float)
            b = np.array(theoretical, dtype=float)
            delta = float(np.mean(abs(a - b)))
            assert delta < 7.8, (q.key, t, delta)
            assert np.std(a) > 11.0 and np.percentile(a.max(2), 99.7) > 76, (q.key, t)
            if j == 0:
                proof.paste(actual.resize((400, 225)), (400 * (i % 3), 225 * (i // 3)))
            worst = max(delta, worst)
            samples += 1
    # The camera must actually see the held striker in the final shot. Its contact pose appears only at the opening.
    final = decode(ff, mov, 137.0)
    clean = (
        Image.open(out / "hero/verdict.png")
        .convert("RGB")
        .resize(final.size, Image.Resampling.BOX)
    )
    crop = (478, 173, 570, 264)
    visible = np.mean(
        abs(np.asarray(final.crop(crop), float) - np.asarray(clean.crop(crop), float))
    )
    with Image.open(out / "striker/verdict-11.png") as layer:
        mask_pixels = int(np.sum(np.asarray(layer.getchannel("A")) > 200))
    assert visible > 4.0 and mask_pixels > 100000, (visible, mask_pixels)
    proof.save(out / "decoded-board.jpg", quality=94)
    result = dict(
        held_hammer_region_pixel_difference=float(visible),
        held_hammer_opaque_pixels=mask_pixels,
        chapters=15,
        captions=cues,
        editions=ed,
        decoded_samples=samples,
        max_mean_pixel_error=worst,
        archive_correlations=compare_telescope(ff, mov, arc),
        audio=verify_audio(ff, mov),
        evidence=ev,
    )
    (out / "verified-unstruck.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
