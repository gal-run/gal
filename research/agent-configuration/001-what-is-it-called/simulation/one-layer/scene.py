"""Blender scene for simulation 001, "27 agents, one layer": the files people write for 27 coding agents, the two halves
they fall into, what the open standards cover, and the one layer they make together.

Run inside Blender 5.3 (render.sh pins it), from research/agent-configuration:
  blender -b -P 001-what-is-it-called/simulation/one-layer/scene.py -- AGENTS WORK_DIR [--samples N] [--frames 60,400]

What is data and what is not:
  data          one card per agent of AGENTS (prepare.py), in the order of sources.md. A card's upper panel is the
                agent's guidance (its instruction files), its lower panel its controls (its settings file); a panel
                whose file the agent's documentation does not name is drawn as an empty grey outline. A bright line
                crosses the upper panel of every agent that supports a standard (AGENTS.md, Agent Skills, MCP: green;
                Agent Plugins: violet), and only of those.
  illustrative  the sizes and colours of the panels, the layout in one row, the camera and the timing.

Writes WORK_DIR/frames/NNNN.png (frames already there are kept, so an interrupted render resumes), or with --frames
the review stills WORK_DIR/review/NNNN.png, and WORK_DIR/overlay.json for finish.py (the story timing and where each
card's labels go in each frame).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ap = argparse.ArgumentParser(prog="scene.py")
ap.add_argument("agents")
ap.add_argument("work")
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--percent", type=int, default=100, help="resolution scale, for quick looks")
ap.add_argument("--frames", help="comma-separated frame numbers to render as review stills; default: every frame")
ARGS = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
DATA = json.load(open(ARGS.agents, encoding="utf-8"))
AGENTS = DATA["agents"]
N = len(AGENTS)
OUT = Path(ARGS.work)
FPS, DURATION = 30, 41.0
NF = int(FPS * DURATION)

# ---- story timing (seconds); written to overlay.json for finish.py ----
T_PAN = (0.6, 14.0)      # the camera rides along the row, close enough to read every agent's files
T_PULL = (13.6, 16.8)    # it pulls back until all the agents are in view
T_SPLIT = (17.4, 18.6)   # each agent's files part into the two halves
T_BANDS = (23.0, 1.5)    # the first standard's line starts at 23.0 s, the next ones 1.5 s apart
SWEEP = 1.3              # seconds a standard's line takes to cross the row
T_FUSE = (32.0, 35.0)    # the cards widen until they touch: one layer
T_GAP = (37.0, 41.0)     # the controls half pulses: the part no standard covers yet
STANDARDS = ["AGENTS.md", "Agent Skills", "MCP", "Agent Plugins"]

# ---- layout (Blender units) ----
SP, CW = 1.0, 0.74            # card spacing and width
G0, G1 = 0.05, 1.25           # guidance panel, bottom and top
C0, C1 = -0.05, -0.85         # controls panel, top and bottom
DROP = 0.2                    # how far the controls panel moves down when the halves part
BAND_Z = [1.04, 0.83, 0.62, 0.41]  # one line per standard, inside the guidance panel
RING = 0.014                  # outline thickness
NAME_Z = G1 + 0.2             # where the agent's name goes
RIDE_X, RIDE_D = 9.8, 7.0     # the close ride: from -RIDE_X to RIDE_X, at this distance from the row

# ---- look. Standard view transform: a pixel is colour x strength, so strengths stay near 1 to keep the hue ----
GUIDE = (0.205, 0.651, 0.973)    # sky #7dd3fc: guidance
CONTROL = (0.965, 0.521, 0.017)  # amber #fbbf24: controls
GREY = (0.147, 0.168, 0.216)     # #6b7280: a file the documentation does not name
GREEN = (0.02, 1.0, 0.09)        # #28ff5a: AGENTS.md, Agent Skills, MCP
VIOLET = (0.386, 0.258, 0.955)   # #a78bfa: Agent Plugins
FILL, EDGE = 0.13, 1.1           # emission strength of a panel's fill and of its outline


def x_of(i: int) -> float:
    return (i - (N - 1) / 2) * SP


def smooth(a: float, b: float, t: float) -> float:
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def camera(t: float):
    """Camera position and target at time t: a close ride along the row, then the whole row, front on."""
    ride = smooth(*T_PAN, t)
    xc = -RIDE_X + 2 * RIDE_X * ride
    p_ride, tg_ride = Vector((xc, -RIDE_D, 0.37)), Vector((xc, 0.0, 0.37))
    drift = 0.25 * (t - T_PULL[1]) / (DURATION - T_PULL[1])
    p_wide, tg_wide = Vector((-0.25 + drift, -29.0, 0.6)), Vector((-0.25 + drift, 0.0, 0.25))
    w = smooth(*T_PULL, t)
    return p_ride.lerp(p_wide, w), tg_ride.lerp(tg_wide, w)


def panel_mesh(name: str, w: float, h: float):
    """A filled rectangle in the x-z plane, centred on the origin, facing the camera (-y)."""
    bm = bmesh.new()
    vs = [bm.verts.new((sx * w / 2, 0.0, sz * h / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def ring_mesh(name: str, w: float, h: float, r: float = RING):
    """A rectangular outline of thickness r, centred on the origin, in the x-z plane."""
    bm = bmesh.new()
    for cx, cz, bw, bh in ((0, h / 2, w + r, r), (0, -h / 2, w + r, r), (-w / 2, 0, r, h + r), (w / 2, 0, r, h + r)):
        vs = [bm.verts.new((cx + sx * bw / 2, -0.002, cz + sz * bh / 2))
              for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def emitter(name: str, mesh, location, colour, strength: float):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    em.inputs["Color"].default_value = (*colour, 1.0)
    em.inputs["Strength"].default_value = strength
    ob = bpy.data.objects.new(name, mesh.copy())  # its own mesh copy, so its own material
    ob.data.materials.append(mat)
    ob.location = location
    bpy.context.scene.collection.objects.link(ob)
    return ob, em.inputs["Strength"]


def show_from(ob, t: float) -> None:
    """Keep ob out of the render until time t (an unlit emitter would still hide what is behind it)."""
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=fr(t))


def key(sock, frame: int, value: float) -> None:
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def fr(t: float) -> int:
    return round(t * FPS) + 1


# ---- build the scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = ARGS.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 0
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = ARGS.percent
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, NF
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
scene.render.use_persistent_data = True
scene.render.use_overwrite = False   # resume: frames already rendered are kept
scene.render.use_placeholder = False
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUT / "frames" / "####")
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
world = bpy.data.worlds.new("Night")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)

GH, CH = G1 - G0, C0 - C1
meshes = {"gfill": panel_mesh("gfill", CW, GH), "gring": ring_mesh("gring", CW, GH),
          "cfill": panel_mesh("cfill", CW, CH), "cring": ring_mesh("cring", CW, CH),
          "band": panel_mesh("band", SP, 0.045)}
gz, cz = (G0 + G1) / 2, (C0 + C1) / 2
cards = []
for i, a in enumerate(AGENTS):
    x = x_of(i)
    has_g, has_c = bool(a["instruction"]), bool(a["settings"])
    card = {"g": [], "c": [], "x": x}
    for half, has, z, colour in (("g", has_g, gz, GUIDE), ("c", has_c, cz, CONTROL)):
        fill, fs = emitter(f"{a['id']}-{half}-fill", meshes[half + "fill"], (x, 0.0, z), colour if has else GREY, 0.0)
        ring, rs = emitter(f"{a['id']}-{half}-ring", meshes[half + "ring"], (x, 0.0, z), colour if has else GREY, 0.0)
        card[half] = [(fill, fs, FILL if has else 0.0), (ring, rs, EDGE if has else 0.45)]
    cards.append(card)

# the standards: a line segment across the guidance panel of each agent that supports one
bands = []
for k, std in enumerate(STANDARDS):
    colour = VIOLET if std == "Agent Plugins" else GREEN
    t0 = T_BANDS[0] + k * T_BANDS[1]
    for i, a in enumerate(AGENTS):
        if std in a["standards"]:
            ob, s = emitter(f"{a['id']}-{std}", meshes["band"], (x_of(i), -0.004, BAND_Z[k]), colour, 0.0)
            bands.append((ob, s, t0 + SWEEP * i / (N - 1)))

# the one layer: an outline around all the guidance panels and one around all the controls panels
width = (N - 1) * SP + SP
outer = []
for half, z, h, colour in (("g", gz, GH, GUIDE), ("c", cz - DROP, CH, CONTROL)):
    ob, s = emitter(f"layer-{half}", ring_mesh(f"layer-{half}", width, h, 0.03), (0.0, -0.003, z), colour, 0.0)
    outer.append((ob, half, s))

cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 35
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# ---- animate ----
prev = None
for f in range(1, NF + 1):
    p, tg = camera((f - 1) / FPS)
    cam.location = p
    q = (tg - p).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
    prev = cam.rotation_euler.copy()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

for i, card in enumerate(cards):
    # a card lights up as it enters the frame during the ride (the first ones fade in from black)
    half_view = RIDE_D * 18 / 35  # half the width the camera sees on the ride (35 mm lens, 36 mm sensor)
    t_on = next(((f - 1) / FPS for f in range(1, NF + 1)
                 if camera((f - 1) / FPS)[0].x + half_view - 0.2 >= card["x"]), 0.0)
    for half in ("g", "c"):
        for ob, s, v in card[half]:
            key(s, 1, 0.0)
            key(s, fr(t_on), 0.0)
            key(s, fr(t_on + 0.25), v * 1.8)   # a short flash as it appears
            key(s, fr(t_on + 0.7), v)
            if ob.name.endswith("ring"):
                key(s, fr(T_FUSE[0] + 0.6), v)
                key(s, fr(T_FUSE[1]), 0.25 * v)  # the separate outlines give way to one outline
            if half == "c":
                ob.location.z = cz
                ob.keyframe_insert("location", index=2, frame=fr(T_SPLIT[0]))
                ob.location.z = cz - DROP
                ob.keyframe_insert("location", index=2, frame=fr(T_SPLIT[1]))
            ob.scale.x = 1.0
            ob.keyframe_insert("scale", index=0, frame=fr(T_FUSE[0]))
            ob.scale.x = SP / CW + 0.002  # the cards widen until they touch
            ob.keyframe_insert("scale", index=0, frame=fr(T_FUSE[1]))

for ob, s, t0 in bands:
    show_from(ob, t0)
    key(s, 1, 0.0)
    key(s, fr(t0), 0.0)
    key(s, fr(t0 + 0.12), 2.6)
    key(s, fr(t0 + 0.6), 1.4)

for ob, half, s in outer:
    show_from(ob, T_FUSE[0] + 0.8)
    key(s, 1, 0.0)
    key(s, fr(T_FUSE[0] + 0.8), 0.0)
    key(s, fr(T_FUSE[1]), 1.3)
    if half == "c":  # the controls half pulses: the part no open standard covers
        for j, t in enumerate(range(int(T_GAP[0] * 2), int(T_GAP[1] * 2) + 1)):
            key(s, fr(t / 2), 2.2 if j % 2 else 1.0)

# ---- for finish.py: the story timing and where each card's labels go in each frame ----
OUT.mkdir(parents=True, exist_ok=True)


def screen(v: Vector) -> list[float]:
    sc = world_to_camera_view(scene, cam, v)
    return [round(sc.x, 4), round(1 - sc.y, 4)]  # fraction of the frame from the left and from the top


labels = []
for f in range(1, NF + 1):
    scene.frame_set(f)
    drop = DROP * smooth(*T_SPLIT, (f - 1) / FPS)
    row = []
    for card in cards:
        x = card["x"]
        row.append([screen(Vector((x, 0, NAME_Z))), screen(Vector((x, 0, gz))), screen(Vector((x, 0, cz - drop))),
                    screen(Vector((x + CW / 2, 0, 0)))])
    labels.append({"cards": row, "guide": screen(Vector((0, 0, gz))), "control": screen(Vector((0, 0, cz - drop))),
                   "top": screen(Vector((0, 0, G1))), "bottom": screen(Vector((0, 0, C1 - drop)))})
overlay = {"fps": FPS, "frames": NF, "pan": T_PAN, "pull": T_PULL, "split": T_SPLIT, "bands": T_BANDS,
           "sweep": SWEEP, "fuse": T_FUSE, "gap": T_GAP, "standards": STANDARDS, "labels": labels}
(OUT / "overlay.json").write_text(json.dumps(overlay) + "\n")
print(f"scene ready: {N} agents, {len(bands)} standard segments, {NF} frames, {ARGS.samples} samples", flush=True)

if ARGS.frames:
    for f in (int(x) for x in ARGS.frames.split(",")):
        t0 = time.time()
        scene.frame_set(f)
        scene.render.filepath = str(OUT / "review" / f"{f:04d}")
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} rendered in {time.time() - t0:.1f} s", flush=True)
else:
    bpy.ops.render.render(animation=True)
