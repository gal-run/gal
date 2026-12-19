"""Blender background entry point for the physically lit growth comparator."""

import argparse
from collections import defaultdict
import json
from math import cos, pi, radians, sin, tan
from pathlib import Path
import struct
import sys
import bpy
from mathutils import Vector

S = 0.115


def material(name, color, metal, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    return m, bs


def paper_surface(name, file, rough):
    m, bs = material(name, (0.12, 0.16, 0.13), 0.015, rough)
    bs.inputs["Specular IOR Level"].default_value = 0.14
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(file), check_existing=True)
    tex.image.pack()
    m.node_tree.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    return m


def mill(name, color, metal, rough, anisotropy):
    m, bs = material(name, color, metal, rough)
    for key in ("Anisotropic IOR Level", "Anisotropic"):
        if key in bs.inputs:
            bs.inputs[key].default_value = anisotropy
            break
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    tc = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = (230.0, 1260.0, 1860.0)
    link(tc.outputs["Object"], mapping.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 1.5
    link(mapping.outputs[0], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for elem, val in zip(
        ramp.color_ramp.elements, (max(0.08, rough - 0.10), rough + 0.12)
    ):
        elem.color = (val, val, val, 1)
    link(noise.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], bs.inputs["Roughness"])
    return m


def wood():
    m, bs = material("Oiled American walnut", (0.055, 0.026, 0.014), 0, 0.40)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    tc = nodes.new("ShaderNodeTexCoord")
    scale = nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (3.2, 74.0, 31.0)
    link(tc.outputs["Object"], scale.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.3
    noise.inputs["Detail"].default_value = 3.7
    noise.inputs["Distortion"].default_value = 0.52
    link(scale.outputs[0], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.014, 0.008, 0.005, 1)
    ramp.color_ramp.elements[1].color = (0.145, 0.068, 0.031, 1)
    link(noise.outputs["Fac"], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.00025
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.52
    bs.inputs["Specular IOR Level"].default_value = 0.21
    return m


def create_mesh(name, points, indices, mat, normals=None, uvs=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], indices)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    if normals:
        for poly in data.polygons:
            poly.use_smooth = True
        data.use_auto_smooth = True
        data.normals_split_custom_set(normals)
    if uvs:
        layer = data.uv_layers.new(name="Surface print")
        layer.data.foreach_set("uv", [k for uv in uvs for k in uv])
    return obj


def import_parts(path, materials):
    rows = list(struct.iter_unpack("<9f", path.read_bytes()))
    groups = defaultdict(list)
    for i in range(0, len(rows), 3):
        groups[round(rows[i][6])].append(rows[i : i + 3])
    objects = []
    for idx, triangles in groups.items():
        verts = []
        faces = []
        normals = []
        uv = []
        points = {}
        for triangle in triangles:
            face = []
            for row in triangle:
                key = tuple(round(value * S, 7) for value in row[:3])
                if key not in points:
                    points[key] = len(verts)
                    verts.append(key)
                face.append(points[key])
                normals.append(row[3:6])
                uv.append(row[7:9])
            faces.append(face)
        obj = create_mesh(
            path.stem + " / " + materials[idx].name,
            verts,
            faces,
            materials[idx],
            normals,
            uv,
        )
        objects.append(obj)
    return objects


def gate_bezel(anchor, brass, dark):
    x, y, z = anchor
    # Machined annulus on the camera side of the existing aperture, with readable radial divisions.
    pts = []
    faces = []
    n = 144
    for radius, offset in (
        (0.465, -0.092),
        (0.468, -0.077),
        (0.387, -0.077),
        (0.387, -0.092),
    ):
        for i in range(n):
            a = 2 * pi * i / n
            pts.append(
                ((x + offset) * S, (y + radius * cos(a)) * S, (z + radius * sin(a)) * S)
            )
    for j in range(4):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            c = ((j + 1) % 4) * n + (i + 1) % n
            d = ((j + 1) % 4) * n + i
            faces.append((a, b, c, d))
    create_mesh("Index / brass annulus", pts, faces, brass)
    pts = []
    faces = []
    for i in range(120):
        a = 2 * pi * i / 120
        half = 0.014 if i % 10 == 0 else 0.0065
        b = 0.397 if i % 10 == 0 else 0.419 if i % 5 == 0 else 0.435
        corners = [(b, a - half), (0.451, a - half), (0.451, a + half), (b, a + half)]
        idx = len(pts)
        pts.extend(
            [
                ((x - 0.0927) * S, (y + r * cos(t)) * S, (z + r * sin(t)) * S)
                for r, t in corners
            ]
        )
        faces.append((idx, idx + 1, idx + 2, idx + 3))
    create_mesh("Index / 120 inlaid divisions", pts, faces, dark)


def lamp(name, loc, aim, watts, color, width, height):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = watts
    data.color = color
    data.shape = "RECTANGLE"
    data.size = width * S
    data.size_y = height * S
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(loc) * S
    obj.rotation_euler = (
        (Vector(aim) * S - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def prepare(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Dark observatory")
    world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.11, 0.13, 0.20, 1)
    bg.inputs[1].default_value = 0.23
    mat = {
        1: wood(),
        2: mill("Machined brass", (0.64, 0.40, 0.16), 0.93, 0.27, 0.32),
        3: mill("Enamelled iron", (0.027, 0.062, 0.069), 0.38, 0.40, 0.10),
        4: mill("Satin gunmetal", (0.28, 0.32, 0.32), 0.88, 0.30, 0.28),
        5: mill("Polished copper", (0.89, 0.40, 0.17), 0.82, 0.19, 0.22),
        6: mill("Celadon enamel", (0.036, 0.43, 0.39), 0.34, 0.21, 0.13),
        8: paper_surface("Engraved enamel plate", folder / "plate.png", 0.68),
        9: material("Cotton folio leaves", (0.48, 0.43, 0.33), 0, 0.72)[0],
        10: paper_surface("Bound field notebook", folder / "folio.png", 0.65),
        11: paper_surface("M74 contact print", folder / "contact.jpg", 0.31),
    }
    meta = json.loads((folder / "set.json").read_text())
    import_parts(folder / "bed.f32", mat)
    jaws = [
        import_parts(folder / (name + ".f32"), mat)
        for name in ("octic-jaw", "response-jaw")
    ]
    gate_bezel(meta["anchor"], mat[2], mat[3])
    x, y, z = meta["anchor"]
    cap = [
        (
            (x - 0.005) * S,
            (y + 0.038 * cos(2 * pi * i / 48)) * S,
            (z + 0.038 * sin(2 * pi * i / 48)) * S,
        )
        for i in range(48)
    ]
    create_mesh("Shared datum / copper half", cap, [tuple(range(25))], mat[5])
    create_mesh("Shared datum / enamel half", cap, [(0, *range(24, 48))], mat[6])
    lamp(
        "Key / silk at camera left",
        (-3.9, -1.4, 7.2),
        (-1.5, 0.3, 0.4),
        27,
        (1, 0.76, 0.54),
        5.3,
        2.4,
    )
    lamp(
        "Cool strip / rail edge",
        (3, 3.8, 5),
        (0, -0.6, 0.6),
        16,
        (0.47, 0.76, 1),
        7.5,
        0.72,
    )
    lamp(
        "Vertical reflection / front",
        (-6.2, -2.4, 2.8),
        (-3, 1, 0.8),
        11,
        (1, 0.91, 0.76),
        0.70,
        3.6,
    )
    lamp(
        "End stop / warm rim",
        (6.7, -0.8, 3.8),
        (2, -1.5, 0.5),
        10,
        (1, 0.65, 0.40),
        1.45,
        3.7,
    )
    data = bpy.data.cameras.new("Bench lens")
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 24.0
    cam = bpy.data.objects.new("Optical bench camera", data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    data.clip_start = 0.001
    data.clip_end = 100.0
    data.dof.use_dof = True
    data.dof.aperture_blades = 9
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.065
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.sample_clamp_indirect = 2.5
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 8
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        scene.view_settings.view_transform = "Filmic"
    scene.view_settings.exposure = -0.48
    print("CYCLES_SET_READY", len(bpy.data.objects), flush=True)
    return scene, cam, meta, jaws


def pose(scene, cam, meta, jaws, frame):
    eye, aim, fov = meta["camera"][str(792 if frame >= 696 else frame)]
    eye = Vector(eye) * S
    aim = Vector(aim) * S
    cam.location = eye
    cam.rotation_euler = (aim - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = cam.data.sensor_height / (2 * tan(radians(fov) / 2))
    cam.data.dof.focus_distance = (aim - eye).length
    cam.data.dof.aperture_fstop = (
        5.6 if frame < 17 * 24 else 4.5 if frame < 23 * 24 else 7.1
    )
    u = min(1, max(0, (frame / 24 - 29.75) / 2.10))
    spread = 1 - u * u * (3 - 2 * u)
    for i, (group, end) in enumerate(zip(jaws, meta["ends"])):
        x, y, z = end
        sgn = 1 if i == 0 else -1
        for obj in group:
            obj.location = Vector((x, y + sgn * (0.065 + 0.30 * spread), z - 0.86)) * S


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--frames", required=True)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--blend", type=Path)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    scene, cam, meta, jaws = prepare(args.folder)
    args.output.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.cycles.samples = args.samples
    frames = []
    for item in args.frames.split(","):
        v = list(map(int, item.split(":")))
        frames += list(range(*v)) if len(v) > 1 else v
    for i, frame in enumerate(frames):
        pose(scene, cam, meta, jaws, frame)
        if args.blend and i == 0:
            bpy.ops.wm.save_as_mainfile(filepath=str(args.blend), compress=True)
        target = args.output / f"{frame:04d}.png"
        pending = target.with_suffix(".partial.png")
        scene.render.filepath = str(pending)
        print("CYCLES_EXPOSING", frame, flush=True)
        bpy.ops.render.render(write_still=True)
        pending.replace(target)
        print("CYCLES_FRAME", frame, args.width, args.samples, flush=True)


if __name__ == "__main__":
    main()
