"""Blender scene for simulation 001, "one phrase, four meanings": one light per coded use of an umbrella phrase.

Run inside Blender 5.3 (render.sh pins it), from research/agent-configuration:
  blender -b -P 001-what-is-it-called/simulation/four-meanings/scene.py -- PARTICLES WORK_DIR [--samples N] \\
      [--frames 120,450]

What is data and what is not:
  data          one light per record of PARTICLES (prepare.py: one coded use of a phrase in an arXiv abstract). The
                moment it appears is the abstract's submission date, its final colour and galaxy are the adjudicated
                sense, each galaxy's area is proportional to its count, and the larger lights of the green galaxy are
                the uses about coding agents.
  illustrative  everything else: where in the column a light appears (its phrase picks one of six angular sectors,
                the rest is a seeded random jitter), its flight path, the layout and rotation of the galaxies, and the
                camera. The seed is fixed, so the same data renders the same frames.

Writes WORK_DIR/frames/NNNN.png (frames already there are kept, so an interrupted render resumes), or with --frames
the review stills WORK_DIR/review/NNNN.png, and WORK_DIR/overlay.json for finish.py (the story timing, when each
light appears, and where each galaxy's label goes in each frame).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ap = argparse.ArgumentParser(prog="scene.py")
ap.add_argument("particles")
ap.add_argument("work")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--percent", type=int, default=100, help="resolution scale, for quick looks")
ap.add_argument("--frames", help="comma-separated frame numbers to render as review stills; default: every frame")
ARGS = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
DATA = json.load(open(ARGS.particles, encoding="utf-8"))
OUT = Path(ARGS.work)
FPS, DURATION = 30, 26.0
NF = int(FPS * DURATION)
KEY_EVERY = 2  # frames between keyframes of the lights; Bezier interpolation fills the rest

# ---- story timing (seconds); written to overlay.json for finish.py ----
T_SWEEP = (2.5, 10.0)    # lights appear in date order while the camera rides up the time column
T_LEAVE = (10.0, 11.6)   # lights leave the column in date order
FLIGHT = 3.2             # seconds each light takes to reach its galaxy
T_WIDE = (10.0, 13.2)    # the camera pulls back to the wide shot
T_FOCUS = (17.0, 21.5)   # the other meanings dim; the camera pushes into the configuration layer

# ---- look. Standard view transform: a pixel is colour x strength, so strengths stay near 1 to keep the hue ----
SENSES = {  # linear RGB, strength
    "C": ((0.02, 1.0, 0.09), 1.5),       # research green #28ff5a: the configuration layer
    "S": ((0.212, 0.332, 0.693), 1.25),  # steel blue #8fb0f0: a setup or experimental condition
    "M": ((0.386, 0.258, 0.955), 1.1),   # violet #a78bfa: a multi-agent structure
    "O": ((0.147, 0.168, 0.216), 1.4),   # grey #6b7280: something else
}
WHITE, WHITE_STRENGTH = (1.0, 0.92, 0.82), 1.25
CENTERS = {"C": (-0.6, 3.1), "S": (-2.3, -2.5), "M": (3.3, -1.6), "O": (3.6, 3.4)}  # x, z in the wide shot
TILT = {"C": 0.95, "S": 1.05, "M": 0.9, "O": 1.0}   # disc tilt from face-on (radians)
SPIN = {"C": 0.25, "S": -0.2, "M": 0.35, "O": -0.3}  # in-plane rotation of the disc (radians)
K_AREA = 0.24            # galaxy radius = K_AREA * sqrt(count): area proportional to count
Z0, Z1 = -7.0, 7.0       # the time column, 1 Jan 2025 at Z0 to 31 Dec 2026 at Z1
SIZE = 0.04

rng = np.random.default_rng(20261210)
P = DATA["particles"]
N = len(P)
d0, d1 = dt.date(2025, 1, 1), dt.date(2026, 12, 31)
frac = np.array([(dt.date.fromisoformat(p["published"]) - d0).days / (d1 - d0).days for p in P])
phrases = sorted({p["phrase"] for p in P}, key=lambda ph: -sum(q["phrase"] == ph for q in P))
sector = np.array([phrases.index(p["phrase"]) for p in P])
sense = [p["sense"] for p in P]
coding = np.array([p["sense"] == "C" and p["coding_agent"] for p in P])

t_birth = T_SWEEP[0] + (T_SWEEP[1] - T_SWEEP[0]) * frac
t_leave = T_LEAVE[0] + (T_LEAVE[1] - T_LEAVE[0]) * frac + rng.uniform(0, 0.3, N)
theta0 = sector * 2 * np.pi / len(phrases) + rng.uniform(-0.38, 0.38, N)
radius = 0.3 + 1.1 * np.sqrt(rng.uniform(0, 1, N))
zcol = Z0 + frac * (Z1 - Z0) + rng.uniform(-0.12, 0.12, N)
bulge = rng.uniform(-1.2, 1.2, (N, 3)) * np.array([1, 0.3, 1]) + np.array([0, -2.6, 0])

# galaxy slots: sunflower spiral in a tilted disc, members in date order from the centre out
slot = {}
for s in SENSES:
    members = [i for i in range(N) if sense[i] == s]
    n = len(members)
    R = K_AREA * math.sqrt(n)
    for j, i in enumerate(members):
        r = R * math.sqrt((j + 0.5) / n)
        slot[i] = (s, r, R, j * 2.399963 + 1.4 * r / R, rng.normal(0, 0.05 * R))


def smooth(a: float, b: float, t: float) -> float:
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def column_pos(i: int, t: float) -> np.ndarray:
    th = theta0[i] + 2.2 * np.pi * frac[i] + 0.12 * t
    return np.array([radius[i] * math.cos(th), radius[i] * math.sin(th), zcol[i]])


def galaxy_axes(s: str):
    cx, cz = CENTERS[s]
    tau, psi = TILT[s], SPIN[s]
    ex = np.array([math.cos(psi), 0.0, math.sin(psi)])
    ev0 = np.array([-math.sin(psi), 0.0, math.cos(psi)])
    ev = ev0 * math.cos(tau) + np.array([0.0, 1.0, 0.0]) * math.sin(tau)
    return np.array([cx, 0.0, cz]), ex, ev, np.cross(ex, ev)


AXES = {s: galaxy_axes(s) for s in SENSES}


def slot_pos(i: int, t: float) -> np.ndarray:
    s, r, R, a, w = slot[i]
    c, ex, ev, nrm = AXES[s]
    ang = a + (0.12 + 0.18 * (1 - r / R)) * (t - T_LEAVE[0])
    return c + r * math.cos(ang) * ex + r * math.sin(ang) * ev + w * nrm


def state(i: int, t: float):
    """Position, emission colour, emission strength and scale of light i at time t."""
    if t < t_birth[i]:
        return column_pos(i, t), WHITE, 0.0, 0.0
    age = t - t_birth[i]
    pop = smooth(0.0, 0.12, age) * (1 + 1.6 * math.exp(-age / 0.3))  # appears with a flash, then settles
    if t < t_leave[i]:
        return column_pos(i, t), WHITE, WHITE_STRENGTH, pop
    col, base = SENSES[sense[i]]
    s = smooth(t_leave[i], t_leave[i] + FLIGHT, t)
    p0, p1 = column_pos(i, t_leave[i]), slot_pos(i, t)
    pc = 0.5 * (p0 + p1) + bulge[i]
    pos = (1 - s) ** 2 * p0 + 2 * (1 - s) * s * pc + s ** 2 * p1
    colour = tuple((1 - s) * w + s * c for w, c in zip(WHITE, col))
    strength = (1 - s) * WHITE_STRENGTH + s * base
    scale = pop
    f = smooth(T_FOCUS[0], T_FOCUS[0] + 1.2, t)
    if sense[i] == "C":
        strength *= 1 + 0.5 * f
        if coding[i]:  # the uses about coding agents grow and pulse
            strength *= 1 + 1.5 * f
            scale *= 1 + f * (0.7 + 0.25 * math.sin(2 * math.pi * 0.8 * (t - T_FOCUS[0])))
    else:
        strength *= 1 - 0.8 * f
    return pos, colour, strength, scale


def camera(t: float):
    f = min(max((t - T_SWEEP[0]) / (T_SWEEP[1] - T_SWEEP[0]), 0.0), 1.0)
    zn = Z0 + f * (Z1 - Z0)  # the present
    a = -1.95 + 0.9 * f
    p_sweep = np.array([9.0 * math.cos(a), 9.0 * math.sin(a), zn - 2.0])
    tg_sweep = np.array([0.0, 0.0, zn - 1.1])  # the newest lights a third of the way down, the past below them
    drift = 0.5 * math.sin(0.35 * t)
    p_wide = np.array([drift, -24.0, 0.4 + 0.2 * math.cos(0.3 * t)])
    tg_wide = np.array([0.3, 0.0, 0.3])
    c = np.array([CENTERS["C"][0], 0.0, CENTERS["C"][1]])
    p_push = c * 0.75 + np.array([0.3 * drift, -9.5, -0.4])
    w, q = smooth(*T_WIDE, t), smooth(*T_FOCUS, t)
    p = (1 - q) * ((1 - w) * p_sweep + w * p_wide) + q * p_push
    tg = (1 - q) * ((1 - w) * tg_sweep + w * tg_wide) + q * c
    return p, tg


def emission(name: str):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return mat, em


# ---- build the scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = ARGS.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.render.resolution_x, scene.render.resolution_y = 1080, 1350
scene.render.resolution_percentage = ARGS.percent
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, NF
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.6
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

bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=SIZE)
mesh = bpy.data.meshes.new("light")
bm.to_mesh(mesh)
bm.free()
mesh.materials.append(None)

lights, emitters = [], []
for i, p in enumerate(P):
    mat, em = emission(f"m{i}")
    ob = bpy.data.objects.new(f"{p['sense']}-{p['arxiv']}", mesh)
    scene.collection.objects.link(ob)
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = mat
    lights.append(ob)
    emitters.append(em)

# guide: a faint time axis through the column that grows up to the present, shown while the lights appear
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.006, radius2=0.006, depth=1.0)
bmesh.ops.translate(bm, vec=(0.0, 0.0, 0.5), verts=bm.verts)  # from z=0 to z=1, so scale.z is its length
axis_mesh = bpy.data.meshes.new("time-axis")
bm.to_mesh(axis_mesh)
bm.free()
axis = bpy.data.objects.new("time-axis", axis_mesh)
axis.location = (0.0, 0.0, Z0 - 0.5)
scene.collection.objects.link(axis)
axis_mat, axis_em = emission("time-axis")
axis.data.materials.append(axis_mat)
axis_em.inputs["Color"].default_value = (0.5, 0.6, 0.55, 1.0)
for t, v in ((2.2, 0.0), (3.0, 0.15), (9.8, 0.15), (10.8, 0.0)):
    axis_em.inputs["Strength"].default_value = v
    axis_em.inputs["Strength"].keyframe_insert("default_value", frame=round(t * FPS) + 1)

cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 5.6
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# ---- animate ----
prev = None
for fr in range(1, NF + 1):
    t = (fr - 1) / FPS
    present = Z0 + (Z1 - Z0) * min(max((t - T_SWEEP[0]) / (T_SWEEP[1] - T_SWEEP[0]), 0.0), 1.0)
    axis.scale = (1.0, 1.0, present + 0.3 - axis.location.z)
    axis.keyframe_insert("scale", frame=fr)
    p, tg = camera(t)
    cam.location = Vector(p)
    q = (Vector(tg) - Vector(p)).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
    prev = cam.rotation_euler.copy()
    cam_data.dof.focus_distance = float(np.linalg.norm(tg - p))
    cam.keyframe_insert("location", frame=fr)
    cam.keyframe_insert("rotation_euler", frame=fr)
    cam_data.keyframe_insert("dof.focus_distance", frame=fr)

frames = list(range(1, NF + 1, KEY_EVERY))
if frames[-1] != NF:
    frames.append(NF)
for i, (ob, em) in enumerate(zip(lights, emitters)):
    for fr in frames:
        pos, colour, strength, scale = state(i, (fr - 1) / FPS)
        ob.location = Vector(pos)
        ob.scale = (scale, scale, scale)
        em.inputs["Color"].default_value = (*colour, 1.0)
        em.inputs["Strength"].default_value = strength
        ob.keyframe_insert("location", frame=fr)
        ob.keyframe_insert("scale", frame=fr)
        em.inputs["Color"].keyframe_insert("default_value", frame=fr)
        em.inputs["Strength"].keyframe_insert("default_value", frame=fr)

# ---- for finish.py: the story timing, when each light appears, and where each galaxy's label goes in each frame ----
OUT.mkdir(parents=True, exist_ok=True)
labels = []
for fr in range(1, NF + 1):
    scene.frame_set(fr)
    row = {}
    for s in SENSES:
        c, ex, ev, nrm = AXES[s]
        R = K_AREA * math.sqrt(sense.count(s))
        top = c + np.array([0.0, 0.0, R * math.hypot(ex[2], ev[2]) + 0.35])  # just above the disc's highest point
        sc = world_to_camera_view(scene, cam, Vector(top))
        row[s] = [round(sc.x, 4), round(1 - sc.y, 4)]  # fraction of the frame from the left and from the top
    labels.append(row)
overlay = {"fps": FPS, "frames": NF, "sweep": T_SWEEP, "focus": T_FOCUS, "dates": [str(d0), str(d1)],
           "births": sorted(float(b) for b in t_birth), "labels": labels}
(OUT / "overlay.json").write_text(json.dumps(overlay) + "\n")
print(f"scene ready: {N} lights, {NF} frames, {ARGS.samples} samples at {ARGS.percent}%", flush=True)

if ARGS.frames:
    for fr in (int(x) for x in ARGS.frames.split(",")):
        t0 = time.time()
        scene.frame_set(fr)
        scene.render.filepath = str(OUT / "review" / f"{fr:04d}")
        bpy.ops.render.render(write_still=True)
        print(f"frame {fr} rendered in {time.time() - t0:.1f} s", flush=True)
else:
    bpy.ops.render.render(animation=True)
