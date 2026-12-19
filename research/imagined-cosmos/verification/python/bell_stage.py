"""Photograph the bronze witness bell in a purpose-built observatory using Blender Cycles."""

import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

TAU = 2 * math.pi
CENTER = 0.95


def finish(name, color, metallic, roughness, grain=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bs = nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if grain:
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 2.4
        ramp = nodes.new("ShaderNodeValToRGB")
        for element, f in zip(ramp.color_ramp.elements, (0.65, 1.35)):
            v = min(0.97, roughness * f)
            element.color = (v, v, v, 1)
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.002
        links = m.node_tree.links
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bs.inputs["Roughness"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def assign(obj, name, material):
    obj.name = name
    obj.data.materials.append(material)
    return obj


def turn(name, profile, mat):
    vertices = []
    faces = []
    steps = 256
    for z, r in profile:
        for i in range(steps):
            a = TAU * i / steps
            vertices.append((CENTER + r * math.cos(a), r * math.sin(a), z))
    for j in range(len(profile) - 1):
        for i in range(steps):
            h = (i + 1) % steps
            faces.append(
                (j * steps + i, j * steps + h, (j + 1) * steps + h, (j + 1) * steps + i)
            )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for face in mesh.polygons:
        face.use_smooth = True
    return assign(obj, name, mat)


def bar(name, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=r, depth=(b - a).length, location=(a + b) / 2
    )
    ob = assign(bpy.context.object, name, mat)
    ob.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    for poly in ob.data.polygons:
        poly.use_smooth = True
    return ob


def hoop(name, center, r, tube, mat, tilt=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=144,
        minor_segments=12,
        major_radius=r,
        minor_radius=tube,
        location=center,
        rotation=tilt,
    )
    obj = assign(bpy.context.object, name, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def light(name, at, target, color, power, size, size_y=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "RECTANGLE" if size_y else "DISK"
    data.size = size
    if size_y:
        data.size_y = size_y
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (
        (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
    )


def room():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bronze = finish("Bell bronze, hand burnished", (0.46, 0.185, 0.053), 0.84, 0.29, 27)
    edge = finish("Polished strike edge", (0.78, 0.40, 0.105), 0.92, 0.20, 110)
    dark = finish("Blackened bell interior", (0.081, 0.036, 0.023), 0.46, 0.36, 24)
    steel = finish("Pale nickel", (0.29, 0.36, 0.39), 0.86, 0.22, 73)
    patina = finish("Oxidised frame", (0.027, 0.096, 0.10), 0.69, 0.39, 8)
    stone = finish("Honed charcoal basalt", (0.043, 0.054, 0.062), 0.27, 0.37, 5)
    outer = [
        (0.72, 1.28),
        (0.748, 1.305),
        (0.79, 1.32),
        (0.83, 1.30),
        (0.874, 1.22),
        (0.965, 1.07),
        (1.09, 0.94),
        (1.28, 0.82),
        (1.52, 0.72),
        (1.78, 0.65),
        (2.00, 0.61),
        (2.19, 0.56),
        (2.34, 0.48),
        (2.44, 0.36),
        (2.48, 0.22),
        (2.50, 0.075),
    ]
    turn("Bell shell", outer, bronze)
    inner = [(z + 0.005, max(0.036, r - 0.10)) for z, r in reversed(outer)]
    turn("Inside the casting", inner, dark)
    turn(
        "Turned bronze lip",
        [(0.747, 1.305), (0.718, 1.28), (0.705, 1.24), (0.718, 1.18)],
        edge,
    )
    for z, r in [
        (0.855, 1.253),
        (0.882, 1.211),
        (1.196, 0.875),
        (2.15, 0.58),
        (2.21, 0.546),
        (2.42, 0.383),
    ]:
        hoop("Cast moulding", (CENTER, 0, z), r, 0.012, edge)
    for a in range(36):
        ang = TAU * a / 36
        x, y = math.cos(ang), math.sin(ang)
        bar(
            "Divisions on throat",
            (CENTER + 1.285 * x, 1.285 * y, 0.748),
            (CENTER + 1.304 * x, 1.304 * y, 0.784 if a % 3 else 0.803),
            0.006,
            steel,
        )
    bar("Clapper rod", (CENTER, 0, 0.82), (CENTER, 0, 2.41), 0.049, steel)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48, ring_count=32, radius=0.197, location=(CENTER, 0, 0.73)
    )
    assign(bpy.context.object, "Clapper", dark)
    for x in (CENTER - 0.69, CENTER + 0.69):
        bar("Suspension", (x, 0, 2.84), (x, 0, 5.3), 0.032, patina)
    bar("Yoke", (CENTER - 0.83, 0, 2.79), (CENTER + 0.83, 0, 2.79), 0.071, patina)
    hoop("Crown", (CENTER, 0, 2.62), 0.174, 0.042, bronze, (math.pi / 2, 0, 0))
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.36))
    assign(bpy.context.object, "Observatory floor", stone)
    for r in (1.46, 1.52, 2.65, 3.5, 3.53, 5.2):
        hoop("Meridian engraved in floor", (CENTER, 0, -0.354), r, 0.009, edge)
    for n in range(48):
        a = TAU * n / 48
        d = 0.21 if n % 4 == 0 else 0.085
        bar(
            "Floor scale",
            (CENTER + 3.55 * math.cos(a), 3.55 * math.sin(a), -0.35),
            (CENTER + (3.55 + d) * math.cos(a), (3.55 + d) * math.sin(a), -0.35),
            0.009,
            steel,
        )
    for j, y in enumerate((3.8, 6.4, 9.0, 12.0)):
        hoop(
            "Observatory vault",
            (CENTER, y, 0.30),
            4.3,
            0.15,
            patina,
            (math.pi / 2, 0, 0),
        )
        hoop(
            "Vault inner trim",
            (CENTER, y, 0.30),
            4.14,
            0.025,
            edge,
            (math.pi / 2, 0, 0),
        )
    for sign in [-1, 1]:
        for h in (0.05, 1.12, 2.2):
            bar(
                "Recalling gallery rail",
                (CENTER + sign * 3.92, -1, h),
                (CENTER + sign * 3.92, 12, h),
                0.041,
                patina,
            )
    light("North window", (-4, -2, 5), (CENTER, 0, 1.1), (0.56, 0.82, 1), 940, 4.6, 2.4)
    light(
        "Lantern ribbon",
        (4.2, 1.2, 3.1),
        (CENTER, 0, 1.6),
        (1, 0.51, 0.22),
        1500,
        0.42,
        4.8,
    )
    light("Roof panel", (0, 1, 6.2), (CENTER, 0, 0), (1, 0.84, 0.60), 1050, 2.8)
    light(
        "Pale strike glint",
        (1.7, -4.2, 0.85),
        (CENTER, 0, 1.2),
        (0.39, 0.63, 1),
        175,
        0.23,
        2.4,
    )
    light("Distant arch", (-1, 8, 3.4), (1, 2, 0.3), (0.36, 0.61, 0.68), 950, 2.7)
    world = bpy.context.scene.world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.085, 0.11, 0.15, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.25


SHOTS = {
    "threshold": ((3.1, -7.8, 1.24), (0.05, 0, 1.50), 53),
    "lip": ((2.33, -3.15, 0.69), (0.48, -0.36, 1.22), 52),
    "mouth": ((1.12, -2.09, 0.065), (0.83, 0.08, 1.73), 32),
    "gallery": ((-2.52, -8.2, 1.03), (0.40, 0.65, 1.54), 43),
    "verdict": ((2.45, -6.65, 0.96), (0.76, 0, 1.26), 49),
}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("output", type=Path)
    a.add_argument("--width", type=int, default=3840)
    a.add_argument("--samples", type=int, default=16)
    a.add_argument("--shots", nargs="+", choices=SHOTS, default=list(SHOTS))
    args = a.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    args.output.mkdir(exist_ok=True, parents=True)
    room()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = (
        False  # Denoise the exposures with the shared Open Image Denoise finisher.
    )
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.width * 9 // 16
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    for key in args.shots:
        at, look, focal = SHOTS[key]
        cam.location = at
        cam.rotation_euler = (
            (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.lens = focal
        scene.render.filepath = str(args.output / (key + ".png"))
        bpy.ops.render.render(write_still=True)
        if not (args.output / (key + ".png")).is_file():
            raise RuntimeError(key)
        print("BELL_EXPOSURE", key, args.width, flush=True)


if __name__ == "__main__":
    main()
