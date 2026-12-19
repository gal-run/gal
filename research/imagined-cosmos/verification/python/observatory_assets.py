"""Prepare the instrument geometry, original camera path and print surfaces for Blender."""

import argparse
from pathlib import Path
import json
from PIL import Image, ImageDraw
from film_geometry import build_stage, jaw, path_point
from film_stage import make_plate, shot
from growth_instrument_film import font, ROOT


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    r = json.loads((ROOT / "verification/results/growth-response.json").read_text())
    z = r["targets"]
    v = r["variants"]["0.5"]
    curves = [v["octic_GR"], v["reference_with_response"]]
    for name, geo in [
        ("bed", build_stage(z, curves)),
        ("octic-jaw", jaw(0)),
        ("response-jaw", jaw(1)),
    ]:
        (out / (name + ".f32")).write_bytes(geo.vertex_bytes())
    make_plate(font).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out / "plate.png")
    paper = Image.new("RGB", (1200, 700), (87, 111, 106))
    d = ImageDraw.Draw(paper)
    d.rectangle((38, 35, 1162, 663), outline=(133, 146, 126), width=3)
    d.text((86, 95), "Observatory notes", font=font("serif", 86), fill=(190, 187, 152))
    d.line((91, 243, 1106, 243), fill=(166, 155, 122), width=2)
    d.text(
        (95, 313), "fσ₈(z) / fσ₈(0.10)", font=font("serif", 53), fill=(170, 183, 160)
    )
    for i in range(7):
        d.line((96, 427 + 23 * i, 784, 427 + 23 * i), fill=(108, 129, 115), width=1)
    paper.save(out / "folio.png")
    photo = Image.open(ROOT / "whitepaper/figures/m74-webb.webp").convert("RGB")
    photo.thumbnail((1200, 720))
    photo.save(out / "contact.jpg", quality=95)
    cameras = {}
    for frame in range(12 * 24, 37 * 24):
        eye, aim, fov = shot(frame / 24, z, curves)
        cameras[str(frame)] = [eye.tolist(), aim.tolist(), float(fov)]
    meta = dict(
        camera=cameras,
        anchor=path_point(0.35, z, curves[0]).tolist(),
        ends=[path_point(2.0, z, c).tolist() for c in curves],
    )
    (out / "set.json").write_text(json.dumps(meta, separators=(",", ":")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    export(ap.parse_args().output)
