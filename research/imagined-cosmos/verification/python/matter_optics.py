"""Direct volume rendering of the two VTK-verified matter grids with a shared transfer function."""

import argparse
from pathlib import Path
from math import cos, sin
import numpy as np
import moderngl
from PIL import Image

VERT = """#version 330
out vec2 uv;
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0,1);}
"""
FRAG = """#version 330
in vec2 uv; out vec4 col;
uniform sampler3D a,b;
uniform vec3 eye,aim;
uniform float wipe,aspect;
uniform int steps;
float rnd(vec2 v){return fract(sin(dot(v,vec2(27.1683,73.734)))*14371.341);}
void main(){
    vec3 f=normalize(aim-eye);
    vec3 right=normalize(cross(f,vec3(0,1,0))), up=cross(right,f);
    vec2 p=(uv*2.-1.)*vec2(aspect,1.);
    vec3 ray=normalize(f+.43*(right*p.x+up*p.y));
    vec3 lo=(vec3(0)-eye)/ray, hi=(vec3(1)-eye)/ray;
    vec3 near3=min(lo,hi),far3=max(lo,hi);
    float near=max(0.,max(max(near3.x,near3.y),near3.z)),far=min(min(far3.x,far3.y),far3.z);
    vec3 sum=vec3(0);float tr=1.;
    if(far>near){
        float ds=(far-near)/float(steps);
        vec3 pos=eye+(near+ds*(.35+.30*rnd(gl_FragCoord.xy)))*ray;
        bool other=uv.x>=wipe;
        for(int i=0;i<220;i++){
            if(i>=steps)break;
            float density=other?texture(b,pos).r:texture(a,pos).r;
            vec3 margins=min(pos,1.-pos);
            float edge=smoothstep(.001,.047,min(min(margins.x,margins.y),margins.z));
            float fil=max(0.,density-.83);
            float core=max(0.,density-2.15);
            float hot=max(0.,density-4.4);
            float mass=fil*fil*.59 + core*core*.62;
            vec3 emission=vec3(.065,.145,.34)*fil*fil
                 +vec3(.53,.285,.145)*core*core*1.13
                 +vec3(.99,.67,.34)*hot*hot*1.38;
            sum+=tr*emission*edge*ds*.75;
            tr*=exp(-mass*ds*edge*.66);
            pos+=ds*ray;
        }
    }
    vec3 base=vec3(.002,.003,.009);
    vec3 rgb=pow(1.-exp(-base-sum),vec3(.86,.89,.90));
    rgb*=1.-.10*dot(uv-.5,uv-.5);
    col=vec4(rgb,1.);
}
"""

POINTS = """#version 330
in vec3 pos;in float luminosity;
uniform sampler3D a,b;uniform vec3 eye,aim;uniform float wipe,aspect,pixels;
out vec3 glow;out float intensity;
void main(){
 vec3 f=normalize(aim-eye),r=normalize(cross(f,vec3(0,1,0))),up=cross(r,f),v=pos-eye;
 float z=dot(v,f);
 vec2 ndc=vec2(dot(v,r)/(aspect*.43),dot(v,up)/.43)/max(.001,z);
 gl_Position=vec4(ndc,z<.06?2.:0.,1.);
 float d=(ndc.x*.5+.5>=wipe)?texture(b,pos).r:texture(a,pos).r;
 float edge=smoothstep(.006,.064,min(min(min(pos.x,1.-pos.x),min(pos.y,1.-pos.y)),min(pos.z,1.-pos.z)));
 float signal=smoothstep(.95,3.8,d)*(.16+.84*pow(luminosity,3.));
 intensity=signal*(.16+.65*luminosity)*edge;
 glow=mix(vec3(.34,.56,.83),vec3(1.,.78,.51),smoothstep(1.6,4.2,d));
 gl_PointSize=clamp((.83+2.2*signal/max(.33,z))*pixels,1.0,7.*pixels);
}
"""
DOTS = """#version 330
in vec3 glow;in float intensity;out vec4 c;
void main(){float k=dot(gl_PointCoord-.5,gl_PointCoord-.5);if(k>.25)discard;
 c=vec4(glow*intensity*exp(-k*14.),1.);}
"""


def smooth(x):
    u = float(np.clip(x, 0, 1))
    return u * u * (3 - 2 * u)


class MatterLens:
    def __init__(self, path, w, h):
        for i in range(3):
            try:
                self.ctx = moderngl.create_standalone_context(
                    backend="egl", device_index=i
                )
                break
            except Exception:
                if i == 2:
                    raise
        c = self.ctx
        self.size = (w, h)
        self.prog = c.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.vao = c.vertex_array(self.prog, [])
        self.fbo = c.simple_framebuffer((w, h), components=3)
        self.textures = []
        with np.load(path) as d:
            for n, key in enumerate(("octic_GR", "constant_response")):
                values = d[key]
                packed = np.ascontiguousarray(values.T, dtype=np.float16)
                tex = c.texture3d(values.shape, 1, packed.tobytes(), dtype="f2")
                tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
                tex.repeat_x = tex.repeat_y = tex.repeat_z = False
                tex.use(n)
                self.textures.append(tex)
        self.prog["a"] = 0
        self.prog["b"] = 1
        self.prog["aspect"] = w / h
        self.dots = c.program(vertex_shader=POINTS, fragment_shader=DOTS)
        self.dots["a"] = 0
        self.dots["b"] = 1
        self.dots["aspect"] = w / h
        self.dots["pixels"] = w / 1440.0
        rng = np.random.Generator(np.random.PCG64(44711))
        self.tracers = c.buffer(rng.random((380000, 4)).astype("f4").tobytes())
        self.dot_vao = c.vertex_array(
            self.dots, [(self.tracers, "3f 1f", "pos", "luminosity")]
        )

    def frame(self, travel, wipe, steps=144):
        # The same camera position, target, phase seed and exposure are used by both histories.
        u = smooth(travel)
        theta = 0.36 + 0.53 * u
        self.prog["eye"].value = (
            0.5 + (0.87 - 0.13 * u) * sin(theta),
            0.60 + 0.095 * u,
            0.5 + (0.88 - 0.15 * u) * cos(theta),
        )
        self.prog["aim"].value = (0.47 + 0.04 * u, 0.46, 0.39 + 0.05 * u)
        self.prog["wipe"].value = wipe
        self.prog["steps"].value = steps
        self.fbo.use()
        self.vao.render(vertices=3)
        for key in ("eye", "aim", "wipe"):
            self.dots[key].value = self.prog[key].value
        self.ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE)
        self.dot_vao.render(mode=moderngl.POINTS)
        self.ctx.disable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        im = Image.frombytes(
            "RGB",
            self.size,
            self.fbo.read(components=3, alignment=1),
            "raw",
            "RGB",
            0,
            -1,
        )
        return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("fields", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--sequence", action="store_true")
    ap.add_argument("--width", type=int, default=1280)
    args = ap.parse_args()
    w = args.width
    args.out.mkdir(parents=True, exist_ok=True)
    lens = MatterLens(args.fields, w, round(w * 9 / 16))
    if args.stills:
        for key, wipe in [("octic", 1.1), ("response", -0.1)]:
            im = lens.frame(0.75, wipe, 190)
            im.save(args.out / f"growth-{key}.webp", quality=97, method=4)
        data = np.asarray(im)
        print("OPTICS_LEVELS", np.percentile(data.max(axis=2), [5, 50, 90, 99, 100]))
    if args.sequence:
        # A shot of eleven seconds. Switch histories with the camera locked for the last comparison.
        for i in range(11 * 24):
            t = i / 24
            travel = 0.75 * smooth(t / 5.0)
            wipe = 1.01 if t < 5 else 1.01 - 1.02 * smooth((t - 5) / 3.0)
            im = lens.frame(travel, wipe, 136)
            im.save(args.out / f"{i:04d}.jpg", quality=97, subsampling=0)
