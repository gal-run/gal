"""Blender scene for simulation 001, "Layer lab": what 27 coding agents read, drawn as one instrument. The guidance each
agent reads converges on the open standards; the controls each agent enforces scatter to 25 separate settings paths.

Run inside Blender 5.3 (render.sh pins it), from research/agent-configuration:
  blender -b -P 001-what-is-it-called/simulation/layer-lab/scene.py -- AGENTS WORK_DIR [--samples N] [--frames 1,241]

What is data and what is not:
  data          one sector of the ring per agent of AGENTS, in the order of sources.md, with the agent's name. A
                bundle of strands runs from an agent to a standard's hub (AGENTS.md, Agent Skills, MCP, Agent Plugins)
                only if the agent supports that standard (on the standard's own list or described in its
                documentation, M4), to a short stub only if it names an instruction file of its own besides AGENTS.md,
                and out to a settings path only if its documentation names one; agents that give the same name share
                its end point. Each agent is scanned once, in order, and its bundles grow out
                of the ring as it is; nothing an agent sets up shows before its scan.
  illustrative  the number of strands in a bundle, every position, height, depth, curve and colour, the ring's wall and
                the grid beneath it, the packets that travel along the strands, the camera (two shots, cut on the drop)
                and the timing.

Writes WORK_DIR/stage/NNNN.png (1080 x 800; frames already there are kept, so an interrupted render resumes), or with
--frames the review stills WORK_DIR/review/NNNN.png, and WORK_DIR/overlay.json for finish.py: the timing and where the
hubs, the settings paths and the agents are on screen in each frame. With --supersample N each frame is rendered N
times wider and taller into WORK_DIR/large/ and averaged down in linear light.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ap = argparse.ArgumentParser(prog="scene.py")
ap.add_argument("agents")
ap.add_argument("work")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--percent", type=int, default=100, help="resolution scale, for quick looks")
ap.add_argument("--frames", help="comma-separated frame numbers to render as review stills; default: every frame")
ap.add_argument("--supersample", type=int, default=1,
                help="render each frame N times wider and taller, then average it down in linear light (finer lines)")
ARGS = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
DATA = json.load(open(ARGS.agents, encoding="utf-8"))
AGENTS = DATA["agents"]
N = len(AGENTS)
OUT = Path(ARGS.work)
MONO = Path(os.environ.get("MONO_DIR", "/usr/share/fonts/truetype/jetbrains-mono"))
FPS, DURATION = 30, 18.0
NF = int(FPS * DURATION)
W, H = 1080, 800              # the stage; finish.py puts it in the 1080 x 1350 frame

# ---- timing (seconds), on a 120 BPM beat; written to overlay.json for finish.py and music.py ----
BEAT = 0.5
SCAN0 = -0.06                 # agent k is scanned at SCAN0 + k * BEAT: the first is already growing in frame 1
DROP = SCAN0 + N * BEAT       # the beat after the last scan: the music drops and the camera cuts in
T_CONTROLS = (DROP, 17.0)     # then every controls bundle flares, top to bottom, one each sixteenth note, and stays
CONTROL_DIM, CONTROL_LIT = 0.06, 0.26   # lit: the half no standard covers; before, it glows as its agent is scanned
GROW = 0.4                    # an agent's strands grow out from the ring over this long once it is scanned
STANDARDS = ["AGENTS.md", "Agent Skills", "MCP", "Agent Plugins"]

# ---- layout (Blender units, the ring in the x-y plane) ----
CX, CY, R, BW = -3.4, 0.0, 4.2, 0.4        # ring centre, radius and half width: only its right-hand arc is in view
ARC = math.radians(25.0)                    # the agents sit between +ARC (top) and -ARC (bottom)
BAND_ARC = math.radians(36.0)               # the band runs on past the top and bottom of the frame
HUBS = {"AGENTS.md": (-1.05, 1.15), "Agent Skills": (-1.45, 0.4), "MCP": (-1.45, -0.4), "Agent Plugins": (-1.05, -1.15)}
K_GUIDE, K_STUB, K_CONTROL = 18, 7, 22      # strands per bundle (illustrative)
SEG = 22                                    # segments per strand
WALL, FLOOR = 0.9, 1.35                     # the ring's wall drops this far; a polar grid lies this far below
DOME = (0.2, 0.65)                         # guidance strands rise this high between the ring and the hubs
TARGET = (Vector((0.5, 0.05, -0.2)), Vector((0.54, 0.0, -0.2)))  # the camera looks from here to there, tilting
TILT = (math.radians(46.0), math.radians(24.0))  # from TILT[0] to TILT[1] above the plane, turning by YAW and
YAW = (math.radians(-20.0), math.radians(10.0))  # moving in by DIST, already moving in frame 1 and still moving at
DIST = (10.4, 8.6)                               # the drop
CLOSE = (math.radians(26.0), 5.4, math.radians(31.0), Vector((1.15, 0.12, -0.3)))  # at the drop it cuts in close on
PULL = 2.6                    # the controls (yaw, distance, tilt, target), then pulls back to rest over PULL seconds,
                              # so the answer holds on a still shot

# ---- look. Standard view transform: a pixel is colour x strength ----
WHITE = (0.86, 0.9, 0.95)                    # the agents: their names and sectors
DIM = (0.55, 0.58, 0.62)
# The GAL mark's colours, by what each part stands for, as light tints (linear values of #b9a4f5 and #8fdcff): the
# model's purple for guidance, text the model reads; the harness's cyan for controls, values the harness enforces.
GUIDE = (0.485, 0.371, 0.913)
CONTROL = (0.275, 0.716, 1.0)
GUIDE_GAIN = 1.2        # the lavender carries about half of white's luminance: guidance stays fine, not a mass


def smooth(a: float, b: float, t: float) -> float:
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def camera(t: float) -> tuple[Vector, Vector]:
    """Two shots, cut on the drop. The first: a dolly in while the camera turns about the target and lowers, so the
    depth shows as parallax, under way in the first frame (the ease starts 4 s before it) and still moving at the cut.
    The second: close on the controls as the wave starts, then pulling back and easing to rest where the first was
    heading."""
    rest = (YAW[1], DIST[1], TILT[1], TARGET[1])
    if t < DROP:
        w0 = smooth(-4.0, DROP + 3.0, 0.0)
        w = (smooth(-4.0, DROP + 3.0, t) - w0) / (1 - w0)
        start = (YAW[0], DIST[0], TILT[0], TARGET[0])
    else:
        w = smooth(DROP, DROP + PULL, t)
        start = CLOSE
    yaw, dist, tilt = (a + (b - a) * w for a, b in zip(start[:3], rest[:3]))
    off = Vector((math.sin(tilt) * math.sin(yaw), -math.sin(tilt) * math.cos(yaw), math.cos(tilt))) * dist
    target = start[3].lerp(rest[3], w)
    return target + off, target


CAM_REF = camera(DURATION / 2)[0]          # ribbons are built facing the camera at mid-shot


def fr(t: float) -> int:
    return round(t * FPS) + 1


def angle(k: int) -> float:
    return ARC - 2 * ARC * k / (N - 1)


def on_ring(a: float, r: float, z: float = 0.0) -> Vector:
    return Vector((CX + r * math.cos(a), CY + r * math.sin(a), z))


def unit(seed: str) -> float:
    """A stable number in [0, 1) from a string."""
    return int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16) / 2**32


def bezier(p0: Vector, p1: Vector, p2: Vector, p3: Vector, n: int = SEG) -> list[Vector]:
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append(u**3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t**3 * p3)
    return pts


class Strands:
    """Ribbons in one mesh, lying flat where they run across the plane and turned to face the camera where they climb
    or drop steeply; UV u runs 0 to 1 along a strand, UV v is the strand's own random number."""

    def __init__(self) -> None:
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def add(self, pts: list[Vector], width: float, v: float, z: float = 0.0) -> None:
        left, right = [], []
        for i, p in enumerate(pts):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            t = (b - a).normalized()
            flat = Vector((-t.y, t.x, 0.0))
            side = flat if flat.length > 0.35 else t.cross(CAM_REF - p)
            nrm = side.normalized() * (width / 2)
            q = p + Vector((0.0, 0.0, z))
            left.append(self.bm.verts.new(q + nrm))
            right.append(self.bm.verts.new(q - nrm))
        last = len(pts) - 1
        for i in range(last):
            f = self.bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
            for loop, u in zip(f.loops, (i, i, i + 1, i + 1)):
                loop[self.uv].uv = (u / last, v)

    def circle(self, c: Vector, r: float, width: float, v: float = 0.0, n: int = 48) -> None:
        self.add([Vector((c.x + r * math.cos(2 * math.pi * i / n), c.y + r * math.sin(2 * math.pi * i / n), c.z))
                  for i in range(n + 1)], width, v)

    def object(self, name: str, mat) -> bpy.types.Object:
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(mat)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def keys(sock, pairs) -> None:
    for t, v in pairs:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=fr(t))


def strand_material(name: str, colour, base: float, flares: list[float], flow: float = 0.7, sparkle: float = 1.6,
                    rise: tuple[float, float] | None = None, appear: float = 0.0):
    """Emission mixed with transparency, so crossing strands add up. Nothing shows before `appear` (the agent's scan);
    then the strands grow from the ring (u = 0) to their far end over GROW seconds, a bright front at their tips. A
    packet travels along each strand (u rising with time); `flares` are the moments the bundle lights up (its agent's
    scan, and for controls the closing wave). With rise = (moment, level) the bundle's resting glow steps up from
    `base` to `level` at that moment."""
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    n = nt.nodes.new
    uvn = n("ShaderNodeUVMap")
    sep = n("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs[0], sep.inputs[0])
    clock = n("ShaderNodeValue")
    clock.label = "time"
    keys(clock.outputs[0], [(0.0, 0.0), (DURATION, DURATION)])
    flare = n("ShaderNodeValue")
    flare.label = "flare"
    pairs = [(0.0, 0.0)]
    for t in sorted(flares):
        pairs += [(max(t - 0.06, 0.0), 0.0), (t + 0.06, 1.0), (t + 0.9, 0.0)]
    keys(flare.outputs[0], pairs)
    if rise:
        rest = n("ShaderNodeValue")
        keys(rest.outputs[0], [(0.0, base), (max(rise[0] - 0.06, 0.0), base), (rise[0] + 0.3, rise[1])])
        base = rest.outputs[0]

    def op(kind: str, a, b=None, value=None):
        m = n("ShaderNodeMath")
        m.operation = kind
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                m.inputs[i].default_value = x
            else:
                nt.links.new(x, m.inputs[i])
        return m.outputs[0]

    # packet = max(0, 1 - 6 * fract(1.5 u - flow * time + 5 v))^2: one short bright packet per strand, moving along it
    phase = op("ADD", op("SUBTRACT", op("MULTIPLY", sep.outputs[0], 1.5), op("MULTIPLY", clock.outputs[0], flow)),
               op("MULTIPLY", sep.outputs[1], 5.0))
    packet = op("POWER", op("MAXIMUM", op("SUBTRACT", 1.0, op("MULTIPLY", op("FRACT", phase), 6.0)), 0.0), 2.0)
    strength = op("ADD", op("MULTIPLY", base, op("ADD", 1.0, op("MULTIPLY", packet, sparkle))),
                  op("MULTIPLY", flare.outputs[0], op("ADD", 1.1, op("MULTIPLY", packet, 3.0))))
    # growth: shown where u < reach, reach running 0 to past 1 from `appear`; the front glows while the flare lasts
    reach = n("ShaderNodeValue")
    reach.label = "reach"
    keys(reach.outputs[0], [(0.0, 0.0), (max(appear - 0.06, 0.0), 0.0), (appear + GROW, 1.05)] if appear > 0.06 else
         [(0.0, min(1.05, (0.06 - appear) / (GROW + 0.06) * 1.05)), (appear + GROW, 1.05)])
    shown = op("LESS_THAN", sep.outputs[0], reach.outputs[0])
    front = op("MAXIMUM", op("SUBTRACT", 1.0, op("MULTIPLY", op("ABSOLUTE", op("SUBTRACT", sep.outputs[0],
                                                                                reach.outputs[0])), 14.0)), 0.0)
    strength = op("MULTIPLY", op("ADD", strength, op("MULTIPLY", op("MULTIPLY", front, flare.outputs[0]), 5.0)), shown)
    em = n("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*colour, 1.0)
    nt.links.new(strength, em.inputs["Strength"])
    tr = n("ShaderNodeBsdfTransparent")
    mix = n("ShaderNodeMixShader")
    nt.links.new(op("MULTIPLY", shown, 0.6), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    out = n("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def flat_material(name: str, colour, strength: float, flares: list[float] = (), peak: float = 0.0,
                  rise: tuple[float, float] | None = None, appear: float | None = None):
    """Emission only. Each flare rises to `peak` and falls back to rest: `strength`, or from rise = (moment, level)
    on, `level`; before `appear`, if given, it is dark."""
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*colour, 1.0)
    em.inputs["Strength"].default_value = strength
    if flares:
        def rest(x: float) -> float:
            if appear is not None and x < appear - 0.06:
                return 0.0
            return rise[1] if rise and x >= rise[0] else strength
        pairs = [(0.0, rest(0.0))]
        if appear is not None and appear > 0.12:    # dark until then: the keys would otherwise fade in from 0 s
            pairs.append((appear - 0.12, 0.0))
        for t in sorted(flares):
            pairs += [(max(t - 0.06, 0.0), rest(t - 0.06)), (t + 0.06, peak), (t + 0.9, rest(t + 0.9))]
        keys(em.inputs["Strength"], pairs)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return mat


def label(text: str, size: float, location: Vector, rot: float, mat, font) -> None:
    cu = bpy.data.curves.new(f"t-{text}", "FONT")
    cu.body = text
    cu.font = font
    cu.size = size
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(f"t-{text}", cu)
    ob.location = location
    ob.rotation_euler = (0.0, 0.0, rot)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)


# ---- the scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"  # the clocks must run at constant speed
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = ARGS.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = False          # denoising smears hairlines
scene.cycles.max_bounces = 4
scene.cycles.transparent_max_bounces = 96
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = ARGS.percent
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, NF
scene.render.use_persistent_data = True
scene.render.use_overwrite = False         # resume: frames already rendered are kept
scene.render.use_placeholder = False
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUT / "stage" / "####")
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
world = bpy.data.worlds.new("Night")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
font_name = bpy.data.fonts.load(str(MONO / "JetBrainsMono-Medium.ttf"))
rng = random.Random(1)
stubs = 0
scan = [SCAN0 + k * BEAT for k in range(N)]
wave = [DROP + k * BEAT / 4 for k in range(N)]

# the band: edges, faint echoes, fine ticks, and a separator between agents
band = Strands()
for r, wdt in ((R - BW, 0.006), (R + BW, 0.006), (R - BW + 0.05, 0.002), (R + BW - 0.05, 0.002)):
    band.add([on_ring(-BAND_ARC + 2 * BAND_ARC * i / 160, r) for i in range(161)], wdt, 0.0)
for r in (R - 1.9, R - 3.0):
    band.add([on_ring(-BAND_ARC + 2 * BAND_ARC * i / 160, r) for i in range(161)], 0.0018, 0.0)
steps = 288
for i in range(steps + 1):
    a = -BAND_ARC + 2 * BAND_ARC * i / steps
    long = i % 8 == 0
    band.add([on_ring(a, R - BW), on_ring(a, R - BW + (0.06 if long else 0.03))], 0.0022, 0.0)
    band.add([on_ring(a, R + BW - (0.06 if long else 0.03)), on_ring(a, R + BW)], 0.0022, 0.0)
for k in range(N + 1):
    a = ARC + ARC / (N - 1) - 2 * ARC * k / (N - 1)
    band.add([on_ring(a, R - BW), on_ring(a, R + BW)], 0.0016, 0.0)
band.object("band", flat_material("band", DIM, 0.55))

# depth: the band's wall drops below it, ring lines fading level by level, with a rib at every agent's edge; a polar
# grid lies under everything
for level in range(1, 7):
    z = -WALL * level / 6
    wall = Strands()
    for r in (R - BW, R + BW):
        wall.add([on_ring(-BAND_ARC + 2 * BAND_ARC * i / 160, r, z) for i in range(161)], 0.0022, 0.0)
    wall.object(f"wall-{level}", flat_material(f"wall-{level}", DIM, 0.42 * 0.72 ** level))
ribs = Strands()
for k in range(N + 1):
    a = ARC + ARC / (N - 1) - 2 * ARC * k / (N - 1)
    for r in (R - BW, R + BW):
        ribs.add([on_ring(a, r), on_ring(a, r, -WALL)], 0.0016, 0.0)
ribs.object("ribs", flat_material("ribs", DIM, 0.16))
grid = Strands()
for i in range(13):
    grid.add([on_ring(-BAND_ARC + 2 * BAND_ARC * j / 120, R - 3.4 + 0.45 * i, -FLOOR) for j in range(121)], 0.002, 0.0)
for i in range(25):
    a = -BAND_ARC + 2 * BAND_ARC * i / 24
    grid.add([on_ring(a, R - 3.4, -FLOOR), on_ring(a, R + 2.0, -FLOOR)], 0.002, 0.0)
grid.object("grid", flat_material("grid", DIM, 0.07))

# the hubs: one per standard, inside the ring
hub_pos = {s: Vector((x, y, 0.0)) for s, (x, y) in HUBS.items()}
for s, c in hub_pos.items():
    hb = Strands()
    hb.circle(c, 0.075, 0.004)
    hb.circle(c, 0.12, 0.002)
    users = [k for k, a in enumerate(AGENTS) if s in a["standards"]]
    hb.object(f"hub-{s}", flat_material(f"hub-{s}", GUIDE, 1.4 * GUIDE_GAIN, [scan[k] + GROW for k in users], 3.2))

# the settings paths: one end point per distinct path, outside the ring, along the first agent that names it
ends: dict[str, Vector] = {}
for k, a in enumerate(AGENTS):
    for p in a["settings"]:
        if p not in ends:
            d = 0.45 + 0.75 * unit(p)
            ends[p] = on_ring(angle(k) + (unit(p + "/a") - 0.5) * 0.8 * ARC / (N - 1), R + BW + d,
                              -0.15 - 0.95 * unit(p + "/z"))
for p, c in ends.items():
    users = [k for k, a in enumerate(AGENTS) if p in a["settings"]]
    eb = Strands()
    eb.circle(c, 0.022, 0.006, n=24)
    eb.object(f"end-{p}", flat_material(f"end-{p}", CONTROL, 0.55,
                                        [scan[k] + GROW for k in users] + [wave[k] for k in users], 4.0,
                                        rise=(min(wave[k] for k in users), 1.6),
                                        appear=min(scan[k] for k in users) + GROW))

# per agent: its sector, its name and file, and its bundles
for k, a in enumerate(AGENTS):
    ak = angle(k)
    radial = Vector((math.cos(ak), math.sin(ak), 0.0))
    tangent = Vector((-math.sin(ak), math.cos(ak), 0.0))
    half = ARC / (N - 1) * R * 0.85
    sector = Strands()
    sector.add([on_ring(ak, R - BW + 0.07), on_ring(ak, R + BW - 0.07)], 2 * half, 0.0, -0.002)
    sector.object(f"sector-{k}", flat_material(f"sector-{k}", WHITE, 0.0, [scan[k]], 0.22))
    name_mat = flat_material(f"name-{k}", WHITE, 0.3, [scan[k]], 2.4, rise=(scan[k], 1.0))   # dim until scanned
    label(a["name"], 0.07, on_ring(ak, R - BW + 0.07), ak, name_mat, font_name)
    own_files = [f for f in a["instruction"] if f != "AGENTS.md"]

    inner, outer = on_ring(ak, R - BW), on_ring(ak, R + BW)
    for s in STANDARDS:
        if s not in a["standards"]:
            continue
        hub = hub_pos[s]
        bundle = Strands()
        for j in range(K_GUIDE):
            p0 = inner + tangent * rng.uniform(-half, half)
            p3 = hub + Vector((rng.gauss(0, 0.025), rng.gauss(0, 0.025), 0))
            lift = Vector((0.0, 0.0, rng.uniform(*DOME)))
            p1 = p0 - radial * rng.uniform(0.35, 0.75) + tangent * rng.gauss(0, 0.06) + lift
            p2 = p3 + (p0 - p3).normalized() * rng.uniform(0.25, 0.5) + lift * 0.8
            p2 += Vector((rng.gauss(0, 0.08), rng.gauss(0, 0.08), 0))
            bundle.add(bezier(p0, p1, p2, p3), 0.0015, rng.random(), rng.uniform(-0.01, 0.01))
        bundle.object(f"guide-{k}-{s}", strand_material(f"guide-{k}-{s}", GUIDE, 0.055 * GUIDE_GAIN, [scan[k]], sparkle=5.0,
                                                        appear=scan[k]))
    if own_files:
        stubs += 1
        stub = Strands()
        for j in range(K_STUB):
            p0 = inner + tangent * rng.uniform(-half, half)
            p3 = inner - radial * rng.uniform(0.32, 0.42) + tangent * rng.gauss(0, 0.02)
            stub.add(bezier(p0, p0 - radial * 0.12, p3 + radial * 0.12, p3, 8), 0.0026, rng.random())
        stub.circle(inner - radial * 0.44, 0.014, 0.005)
        stub.object(f"stub-{k}", strand_material(f"stub-{k}", GUIDE, 0.4 * GUIDE_GAIN, [scan[k]], 0.5, appear=scan[k]))
    for p in a["settings"]:
        end = ends[p]
        bundle = Strands()
        for j in range(K_CONTROL):
            p0 = outer + tangent * rng.uniform(-half, half)
            p3 = end + Vector((rng.gauss(0, 0.012), rng.gauss(0, 0.012), 0))
            p1 = p0 + radial * rng.uniform(0.2, 0.45) + tangent * rng.gauss(0, 0.05)
            p2 = p3 - (p3 - p0).normalized() * rng.uniform(0.15, 0.35)
            p2 += Vector((rng.gauss(0, 0.05), rng.gauss(0, 0.05), rng.uniform(0.0, 0.15)))
            bundle.add(bezier(p0, p1, p2, p3), 0.0022, rng.random(), rng.uniform(-0.01, 0.01))
        bundle.object(f"control-{k}", strand_material(f"control-{k}", CONTROL, CONTROL_DIM, [scan[k], wave[k]],
                                                      rise=(wave[k], CONTROL_LIT), appear=scan[k]))

# ---- camera: tilted above the plane, dollying in and turning (camera() above) ----
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam_data.sensor_fit = "HORIZONTAL"
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


prev = None
for f in range(1, NF + 1):
    p, tg = camera((f - 1) / FPS)
    cam.location = p
    q = (tg - p).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
    prev = cam.rotation_euler.copy()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

# ---- for finish.py and music.py: the timing, and where things are on screen in each frame ----
OUT.mkdir(parents=True, exist_ok=True)


def screen(v: Vector) -> list[float]:
    sc = world_to_camera_view(scene, cam, v)
    return [round(sc.x * W, 1), round((1 - sc.y) * H, 1)]


frames = []
for f in range(1, NF + 1):
    scene.frame_set(f)
    frames.append({"hubs": {s: screen(c) for s, c in hub_pos.items()},
                   "ends": {p: screen(c) for p, c in ends.items()},
                   "agents": [screen(on_ring(angle(k), R + BW + 0.02)) for k in range(N)]})
overlay = {"fps": FPS, "frames": NF, "duration": DURATION, "beat": BEAT, "scan": scan, "wave": wave, "grow": GROW,
           "controls": T_CONTROLS, "stage": [W, H], "standards": STANDARDS, "screen": frames}
(OUT / "overlay.json").write_text(json.dumps(overlay) + "\n")
print(f"scene ready: {N} agents, {stubs} with a file of their own, {len(ends)} settings paths, "
      f"{len(bpy.data.objects)} objects, {NF} frames", flush=True)

def resolve(src: Path, dst: Path, n: int) -> None:
    """Average each n x n block of a rendered frame in linear light (Cycles filters pixels in linear light too), save
    it at the stage size and delete the large frame. The PNG is written under another name and then renamed, so an
    interrupted save never leaves a partial frame for a resumed render to keep."""
    big = bpy.data.images.load(str(src))
    big.colorspace_settings.name = "Non-Color"            # read the stored sRGB values unchanged
    w, h = big.size
    px = np.empty(w * h * 4, dtype=np.float32)
    big.pixels.foreach_get(px)
    bpy.data.images.remove(big)
    c = px.reshape(h, w, 4)[..., :3]
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lin = lin.reshape(h // n, n, w // n, n, 3).mean(axis=(1, 3))
    rgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    out = np.concatenate((rgb, np.ones((h // n, w // n, 1))), axis=2).astype(np.float32)
    small = bpy.data.images.new("resolved", w // n, h // n, alpha=False)
    small.colorspace_settings.name = "Non-Color"
    small.pixels.foreach_set(out.ravel())
    part = dst.with_name(dst.stem + ".part.png")
    small.filepath_raw = str(part)
    small.file_format = "PNG"
    small.save()
    bpy.data.images.remove(small)
    os.replace(part, dst)
    src.unlink()


def render_frame(f: int, dst: Path) -> None:
    scene.frame_set(f)
    if ARGS.supersample == 1:
        scene.render.filepath = str(dst.with_suffix(""))
        bpy.ops.render.render(write_still=True)
        return
    big = OUT / "large" / dst.name
    scene.render.filepath = str(big.with_suffix(""))
    bpy.ops.render.render(write_still=True)
    resolve(big, dst, ARGS.supersample)


scene.render.resolution_percentage = ARGS.percent * ARGS.supersample
if ARGS.frames:
    for f in (int(x) for x in ARGS.frames.split(",")):
        t0 = time.time()
        render_frame(f, OUT / "review" / f"{f:04d}.png")
        print(f"frame {f} rendered in {time.time() - t0:.1f} s", flush=True)
elif ARGS.supersample == 1:
    bpy.ops.render.render(animation=True)
else:
    for f in range(1, NF + 1):                             # frames already in stage/ are kept: a render resumes
        dst = OUT / "stage" / f"{f:04d}.png"
        if not dst.exists():
            t0 = time.time()
            render_frame(f, dst)
            print(f"frame {f} rendered in {time.time() - t0:.1f} s", flush=True)
