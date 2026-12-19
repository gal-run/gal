"""Expose the same external striker twice, once to contact and once with a gap."""

import argparse
import json
import math
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bell_stage import CENTER, SHOTS, room, bar, assign, finish


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--shots",
        nargs="+",
        choices=["threshold", "verdict"],
        default=["threshold", "verdict"],
    )
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    a.out.mkdir(parents=True, exist_ok=True)
    room()
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            ob.is_holdout = True
    silver = finish("Hammer head", (0.51, 0.32, 0.16), 0.81, 0.23, 35)
    wood = finish("Ebonized hardwood", (0.055, 0.075, 0.067), 0.27, 0.32, 8)
    pivot = Vector((CENTER + 3.0, -0.49, -0.18))

    def point(s):
        phi = math.radians(72 + 75.66 * s)
        return pivot + Vector((1.889 * math.cos(phi), 0, 1.889 * math.sin(phi)))

    end = point(0)
    h = bar("Striker shaft", tuple(pivot), tuple(end), 0.046, wood)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48, ring_count=24, radius=0.188, location=end
    )
    head = assign(bpy.context.object, "Striking face", silver)
    for poly in head.data.polygons:
        poly.use_smooth = True
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.render.film_transparent = True
    scene.render.resolution_x = 3840
    scene.render.resolution_y = 2160
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    for shot in a.shots:
        at, aim, f = SHOTS[shot]
        cam.location = at
        cam.rotation_euler = (
            (Vector(aim) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.lens = f
        bpy.context.view_layer.update()
        positions = []
        for i in range(13):
            v = point(i / 12)
            positions.append(v)
        border = []
        for pos in [pivot] + positions:
            for dx in (-0.23, 0.23):
                for dy in (-0.23, 0.23):
                    for dz in (-0.23, 0.23):
                        border.append(
                            world_to_camera_view(scene, cam, pos + Vector((dx, dy, dz)))
                        )
        x0 = max(0, int(min(v.x for v in border) * 3840) - 10)
        x1 = min(3840, int(max(v.x for v in border) * 3840) + 11)
        y0 = max(0, int(min(v.y for v in border) * 2160) - 10)
        y1 = min(2160, int(max(v.y for v in border) * 2160) + 11)
        scene.render.use_border = True
        scene.render.use_crop_to_border = True
        scene.render.border_min_x = x0 / 3840
        scene.render.border_max_x = x1 / 3840
        scene.render.border_min_y = y0 / 2160
        scene.render.border_max_y = y1 / 2160
        (a.out / (shot + ".json")).write_text(
            json.dumps([x0, 2160 - y1, x1, 2160 - y0])
        )
        for i, v in enumerate(positions):
            h.location = (pivot + v) / 2
            h.rotation_euler = (v - pivot).to_track_quat("Z", "Y").to_euler()
            head.location = v
            scene.render.filepath = str(a.out / f"{shot}-{i:02d}.png")
            bpy.ops.render.render(write_still=True)
        print("STRIKER", shot, x0, y0, x1, y1, flush=True)


if __name__ == "__main__":
    main()
