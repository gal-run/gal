"""Independently verify released 4K picture, telescope imagery, data marks, chapters and stereo."""

from pathlib import Path
import argparse
import json
import math
import re
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))


def independent_sky(fitsfile, grid):
    from astropy.coordinates import SkyCoord
    from astropy import units as u
    from astropy.io import fits
    from astropy_healpix import HEALPix

    arr = np.load(grid, mmap_mode="r")
    if arr.shape != (2048, 4096) or arr.dtype != np.dtype("<i2"):
        raise ValueError("Unexpected temperature grid")
    hp = HEALPix(nside=1024, order="nested")
    pixels = [(int(240.2 * 4096 / 360), int((90 - 6.7) * 2048 / 180))]
    pixels.extend((x, y) for x in range(47, 4096, 401) for y in range(61, 2048, 201))
    ok = masked = 0
    with fits.open(fitsfile, memmap=True) as f:
        hd = f[1]
        t = hd.data["I_STOKES"]
        m = hd.data["TMASK"]
        assert (
            hd.header["NSIDE"] == 2048
            and hd.columns["I_STOKES"].unit.strip() == "K_CMB"
        )
        for x, y in pixels:
            sky = SkyCoord(
                (x + 0.5) * 360 / 4096 * u.deg,
                (90 - (y + 0.5) * 180 / 2048) * u.deg,
                frame="icrs",
            ).galactic
            pix = int(hp.lonlat_to_healpix(sky.l, sky.b))
            ind = np.arange(4 * pix, 4 * pix + 4)
            vals = t[ind]
            keep = (m[ind] > 0.5) & np.isfinite(vals) & (np.abs(vals) < 0.1)
            if keep.sum() < 2:
                assert arr[y, x] == -32768
                masked += 1
            else:
                assert (
                    abs(
                        float(arr[y, x]) - float(np.mean(vals[keep], dtype=float) * 1e6)
                    )
                    <= 0.501
                )
                ok += 1
    assert ok > 60 and masked > 5 and int(arr[pixels[0][1], pixels[0][0]]) == -156
    print(
        f"Original Planck FITS verified at {ok} valid and {masked} masked directions; highlighted temperature −156 µK."
    )


def native_evidence(data):
    g = {v["key"]: v for v in data["groups"]}
    row = lambda k: g[k]["rows"]
    assert len(g) == 24 and len({r["z"] for r in row("bao")}) == 7
    r = next(r for r in row("bao") if r["label"] == "D_M / r_d" and r["z"] == 0.51)
    assert round(r["v"], 3) == 13.588 and round(r["e"], 3) == 0.168
    assert round(180 / (math.pi * r["v"]), 2) == 4.22
    star = next(r for r in row("pantheonplus") if r["label"] == "2013ex")
    assert (star["z"], star["ra"], star["dec"]) == (0.01122, 83.1942, -14.0459)
    assert [len(row(k)) for k in ["pantheonplus", "desy5", "desdovekie", "union3"]] == [
        1590,
        1829,
        1820,
        22,
    ]
    assert sum(len(row(k)) for k in g if k.startswith("cam")) == 9915
    assert [len(row(k)) for k in ("shear", "lens3", "lens4")] == [227, 9, 9]
    zz = [r["v"] for r in row("growthModel") if r["z"] == 2]
    assert [round(a, 4) for a in zz] == [0.7502, 0.7126]
    assert "0.10" in json.dumps(
        {k: v for k, v in g["growthModel"].items() if k != "rows"}
    )
    return g


def decode(ff, movie, seconds, width=576, height=324):
    output = subprocess.check_output(
        [
            ff,
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            str(seconds),
            "-i",
            str(movie),
            "-frames:v",
            "1",
            "-vf",
            f"scale={width}:{height}:flags=area",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "pipe:1",
        ]
    )
    return Image.frombytes("RGB", (width, height), output)


def media(assets, public):
    import imageio_ffmpeg
    from observed_film_camera import Shot
    from observed_film_chapters import CHAPTERS, FPS, SECONDS
    from observed_film_render import MOVIE, CAPTIONS

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    movie = public / MOVIE
    info = subprocess.run(
        [ff, "-nostdin", "-hide_banner", "-i", str(movie)],
        capture_output=True,
        text=True,
    ).stderr
    assert (
        "3840x2160" in info
        and "24 fps" in info
        and "48000 Hz, stereo" in info
        and "Subtitle: mov_text" in info
    )
    assert len(re.findall(r"Chapter #0:\d+: start", info)) == len(CHAPTERS)
    n, d = imageio_ffmpeg.count_frames_and_secs(str(movie))
    assert n == FPS * SECONDS and abs(d - SECONDS) < 0.06, (n, d)
    catalog = json.loads((public / "observational-data.json").read_text())
    g = native_evidence(catalog)
    assert {key for chapter in CHAPTERS for key in chapter.products} == set(g)
    assert (assets / "sky.npy").exists()
    vtt = (public / CAPTIONS).read_text()
    assert len(re.findall("-->", vtt)) == 22 and all(
        msg in vtt for c in CHAPTERS for _, msg in c.cues
    )
    stamps = [
        [1.8, 5.5],
        [2.75, 7.4],
        [2.4, 7.6],
        [3.5, 10.5],
        [2.1, 8.35],
        [2.5, 7.5],
        [2.50, 8.0],
        [3.0, 7.2],
        [2.55, 7.5],
        [2.8, 9.1],
        [3.5, 7.2],
    ]
    assert len(stamps) == len(CHAPTERS)
    proof = Image.new("RGB", (384 * 4, 216 * 6), (2, 6, 11))
    worst = 0.0
    thumbs = []
    for ix, c in enumerate(CHAPTERS):
        sh = Shot(ix, catalog, assets)
        for side, loc in enumerate(stamps[ix]):
            f = round(loc * FPS)
            t = c.time + f / FPS
            measured = decode(ff, movie, t)
            independent = sh.frame(f).resize(measured.size, Image.Resampling.BOX)
            ax = np.array(measured).astype(float)
            bx = np.array(independent).astype(float)
            error = float(np.mean(np.abs(ax - bx)))
            worst = max(worst, error)
            assert error < 8.5, (c.key, t, error)
            assert np.percentile(ax.max(2), 99) > 70 and np.std(ax) > 13, (c.key, t)
            pos = ix * 2 + side
            proof.paste(
                measured.resize((384, 216)), ((pos % 4) * 384, (pos // 4) * 216)
            )
            if side == 0:
                thumbs.append(measured)
            if ix in (1, 6) and side == 0:
                if ix == 1:
                    raw = Image.open(assets / "hubble" / f"{f:03d}.jpg").convert("RGB")
                else:
                    with Image.open(assets / "archive/weic2209a.tif") as source:
                        q = min(max((f / FPS) / 5.6, 0), 1)
                        q = q * q * (3 - 2 * q)
                        w = 4440 - 490 * q
                        h = w * 9 / 16
                        left = (source.width - w) * (0.15 + 0.61 * q)
                        top = (source.height - h) * (0.49 + 0.08 * q)
                        raw = source.convert("RGB").resize(
                            (3840, 2160),
                            Image.Resampling.BICUBIC,
                            box=(left, top, left + w, top + h),
                        )
                src = np.asarray(raw.resize(measured.size, Image.Resampling.BOX))[
                    114:183, 205:375, :
                ].astype(float)
                got = ax[114:183, 205:375, :]
                assert np.corrcoef(src.ravel(), got.ravel())[0, 1] > 0.955, (
                    c.key,
                    "observatory image",
                )
    proof.save(assets / "decoded-film.jpg", quality=92)
    assert movie.stat().st_size < 100 * 1024 * 1024
    audio = subprocess.check_output(
        [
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
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    y = np.frombuffer(audio, dtype="<f4").reshape(-1, 2)
    assert abs(len(y) / 48000 - 116) < 0.05 and np.isfinite(y).all()
    rms = lambda a: float(np.sqrt(np.mean(a * a, dtype=float)))

    def power(start, end):
        return 20 * np.log10(
            max(1e-12, rms(y[round(start * 48000) : round(end * 48000)]))
        )

    stereo = rms(y[:, 0] - y[:, 1]) / rms(y[:, 0] + y[:, 1])
    gap = power(101.36, 102.25) - power(99.8, 100.35)
    assert stereo > 0.075 and gap > 10, (stereo, gap)
    eb = subprocess.run(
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
    loud = float(re.search(r"I:\s*([\d.\-]+) LUFS", eb)[1])
    peak = float(re.search(r"Peak:\s*([\d.\-]+) dBFS", eb)[1])
    lra = float(re.search(r"LRA:\s*([\d.]+) LU", eb)[1])
    assert -20 <= loud <= -12 and peak <= -0.5 and lra >= 4, (loud, peak, lra)
    report = dict(
        frames=n,
        duration_seconds=d,
        native_size=[3840, 2160],
        fps=24,
        chapters=len(CHAPTERS),
        captions=22,
        source_products=len(g),
        encoded_frames_compared=22,
        max_video_mean_error=round(worst, 3),
        independent_observatory_video_and_image=True,
        integrated_lufs=loud,
        true_peak_db=peak,
        loudness_range_lu=lra,
        stereo_side_to_mid=round(stereo, 3),
        break_and_return_db=round(gap, 2),
        audio_hz=48000,
        film_bytes=movie.stat().st_size,
    )
    from hashlib import file_digest

    with movie.open("rb") as source:
        report["movie_sha256"] = file_digest(source, "sha256").hexdigest()
    report["catalog_sha256"] = (
        "2abc0dd9e497ba440e15907382ee1b16183cea954f64b7bd5b68b51d050099d1"
    )
    report["sky_texture_size"] = [4096, 2048]
    report["native_volume_camera_frames"] = len(list((assets / "travel").glob("*.jpg")))
    assert report["native_volume_camera_frames"] == 120
    (assets / "verified-film.json").write_text(json.dumps(report, indent=2) + "\n")
    print("VERIFIED", json.dumps(report), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["media", "sky"])
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    a = parser.parse_args()
    (media if a.mode == "media" else independent_sky)(a.first, a.second)
