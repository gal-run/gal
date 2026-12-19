"""A sculptural pressure-wave diagram photographed at the scale of the observatory metalwork."""

import argparse
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bell_stage import finish, light

TAU = 2 * math.pi


def height(x, y):
    r = math.hypot(x, y)
    envelope = (1 - math.exp(-r * 0.82)) * math.exp(-r * 0.068)
    phase = (
        5.05 * r
        + 0.36 * math.sin(2.3 * math.atan2(y, x) + 0.31 * r)
        + 0.19 * math.sin(x * 0.91 + y * 0.45)
    )
    return envelope * (
        0.29 * math.cos(phase) + 0.071 * math.cos(2 * phase + 0.18)
    ) + 0.032 * math.sin(0.77 * x + 0.71 * y)


def surface():
    mats = [
        finish("Petrol and bronze", (0.095, 0.195, 0.200), 0.76, 0.29, 17),
        finish("Copper wave crests", (0.46, 0.205, 0.091), 0.85, 0.25, 23),
    ]
    v = []
    faces = []
    ids = []
    nx, ny = 481, 322
    for j in range(ny):
        y = -7.8 + 15.6 * j / (ny - 1)
        for i in range(nx):
            x = -11 + 22 * i / (nx - 1)
            v.append((x, y, height(x, y)))
            if i and j:
                k = j * nx + i
                faces.append((k - nx - 1, k - nx, k, k - 1))
                ids.append(1 if math.cos(5.05 * math.hypot(x, y)) > 0.92 else 0)
    mesh = bpy.data.meshes.new("Turned pressure surface")
    mesh.from_pydata(v, [], faces)
    mesh.update()
    ob = bpy.data.objects.new("Pressure relief", mesh)
    bpy.context.collection.objects.link(ob)
    for m in mats:
        mesh.materials.append(m)
    for poly, i in zip(mesh.polygons, ids):
        poly.use_smooth = True
        poly.material_index = i
    # Hairline indexed concentric ridges catch the thin studio softboxes.
    wire = finish("Crest glints", (0.70, 0.43, 0.20), 0.88, 0.22, 50)
    for k in range(1, 27):
        r = k * 0.38
        cu = bpy.data.curves.new("Wave engraving", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.006 if k % 3 else 0.011
        cu.bevel_resolution = 2
        spline = cu.splines.new("POLY")
        spline.points.add(360)
        for j, pt in enumerate(spline.points):
            a = TAU * j / 360
            x = r * math.cos(a)
            y = r * math.sin(a)
            pt.co = (x, y, height(x, y) + 0.008, 1)
        obj = bpy.data.objects.new("Circular crest", cu)
        bpy.context.collection.objects.link(obj)
        cu.materials.append(wire)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    a.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    surface()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 10
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = False
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (
        0.12,
        0.17,
        0.23,
        1,
    )
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.30
    light(
        "Travelling amber slit",
        (3.2, 4.5, 3.9),
        (0, 0, 0),
        (1, 0.48, 0.16),
        2600,
        0.35,
        8.5,
    )
    light(
        "Cold northern sky",
        (-3.5, 1.1, 4),
        (0, 0, 0),
        (0.44, 0.80, 1.0),
        1800,
        5.8,
        1.6,
    )
    light(
        "Pale reflection", (0, -3.5, 5.8), (0, 0, 0), (1, 0.93, 0.79), 1550, 4.2, 0.42
    )
    light("Far edge", (5.4, -3.0, 1.5), (0, 1, 0), (0.29, 0.66, 0.93), 620, 1.3, 4.9)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    sc.camera = cam
    sc.render.resolution_x = 3840
    sc.render.resolution_y = 2160
    sc.render.resolution_percentage = 100
    for k, (at, aim, f) in enumerate(
        (
            ((2.7, -7.9, 2.1), (-0.12, 0.72, 0.02), 38),
            ((1.84, -6.4, 3.82), (-0.43, 0.35, 0), 35),
            ((1.20, -4.75, 5.72), (-0.80, 0.29, 0), 32),
        )
    ):
        cam.location = at
        cam.rotation_euler = (
            (Vector(aim) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.lens = f
        sc.render.filepath = str(a.output / f"pressure-{k}.png")
        bpy.ops.render.render(write_still=True)
        print("ACOUSTIC_RELIEF", k, flush=True)


if __name__ == "__main__":
    main()
