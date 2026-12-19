"""Headless OpenGL cinematography for the growth instrument."""

from math import radians, tan
import numpy as np
import moderngl
from PIL import Image, ImageDraw
from pathlib import Path
from film_geometry import build_stage, jaw, path_point, unit, world_x, world_y

VERT = """
#version 330
in vec3 p;
in vec3 normal;
in float material;
in vec2 uv;
uniform mat4 vp, lamp;
uniform vec3 offset;
out vec3 pos, n, lightPos;
out vec2 texUV;
flat out int mat;
void main() {
    pos=p+offset; n=normal; texUV=uv; mat=int(material+.5);
    vec4 l=lamp*vec4(pos,1); lightPos=l.xyz/l.w*.5+.5;
    gl_Position=vp*vec4(pos,1);
}
"""
FRAG = """
#version 330
in vec3 pos, n, lightPos;
in vec2 texUV;
flat in int mat;
out vec4 outputColor;
uniform sampler2D plate, shade, page, photograph;
uniform vec3 eye;
uniform vec2 resolution;
uniform float reader, readerOn;
float hash(vec2 p){return fract(sin(dot(p,vec2(41.31,27.73)))*7331.31);}
float shadow(){
    if(any(lessThan(lightPos,vec3(0)))||any(greaterThan(lightPos,vec3(1))))return 1.;
    float s=0.;
    for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
        float d=texture(shade,lightPos.xy+vec2(i,j)*.00085).r;
        s+=step(lightPos.z-.0016,d);
    }
    return s/9.;
}
void main(){
    vec3 N=normalize(n), V=normalize(eye-pos), R=reflect(-V,N);
    const vec3 L=vec3(-.428,.369,.825);
    vec3 ivory=vec3(1.,.89,.70);
    float micro=hash(floor(pos.xy*850.+pos.z*74.));
    vec3 c=vec3(.036,.102,.112); float metal=.12; float rough=.5;
    if(mat==1){
        float warp=pos.y+.075*sin(pos.x*.68+pos.y*.7)+.032*sin(pos.x*1.83+pos.y);
        float grain=sin(warp*84.+sin(warp*20.)*2.6+sin(pos.x*.28+pos.y*5.));
        float seam=smoothstep(.015,.05,abs(sin((pos.y+.7)*1.2)));
        c=mix(vec3(.19,.110,.071),vec3(.32,.20,.13),.48+.065*grain+.13*sin(warp*7.)+micro*.07)*(.6+.4*seam);
    }
    if(mat==2){c=vec3(.70,.47,.225);metal=.86;rough=.29;}
    if(mat==3){c=vec3(.10,.17,.17);metal=.38;rough=.42;}
    if(mat==4){c=vec3(.36,.395,.38);metal=.87;rough=.24;}
    if(mat==5){c=vec3(.87,.49,.25);metal=.70;rough=.22;}
    if(mat==6){c=vec3(.25,.72,.70);metal=.54;rough=.22;}
    if(mat==8){c=texture(plate,texUV).rgb;metal=.15;rough=.62;}
    if(mat==9){c=vec3(.80,.72,.56);metal=.02;rough=.92;}
    if(mat==10){c=texture(page,texUV).rgb;metal=.03;rough=.85;}
    if(mat==11){c=texture(photograph,texUV).rgb;metal=.04;rough=.62;}
    float nl=max(dot(N,L),0.), sunlight=shadow();
    float grazing=pow(1.-max(dot(N,V),0.),3.);
    // Reflections from a long warm softbox and its narrow daylight strip.
    float amber=exp(-pow((R.x+.42)/.63,2.)-pow((R.z-.79)/(.11+.22*rough),2.));
    float blue=exp(-pow((R.x-.72)/.27,2.)-pow((R.z-.25)/(.16+.22*rough),2.));
    float bar=exp(-pow((R.y+.68)/(.035+.10*rough),2.))*smoothstep(-.22,.7,R.z);
    float streak=.5+.5*sin(pos.x*262.+pos.y*49.+pos.z*37.);
    float field=.76+.20*smoothstep(-2.,2.,pos.x*.36+pos.y*.7);
    vec3 diffuse=c*(vec3(.48,.55,.62)+vec3(.83,.78,.68)*nl*(.24+.76*sunlight))*field;
    vec3 reflectance=mix(vec3(.18),c+.055,metal);
    vec3 color=diffuse*(1.-.20*metal)+reflectance*(ivory*amber*(.55+metal)+vec3(.52,.83,.97)*blue+bar*.60)
               +vec3(.14,.18,.20)*grazing*(.35+metal)+metal*.018*streak+(micro-.5)*.013;
    if(mat==5||mat==6){
        float spot=exp(-pow((pos.x-reader)/.13,2.))*readerOn;
        color+=spot*(mat==5?vec3(.60,.40,.22):vec3(.33,.57,.60));
    }
    vec2 uv=gl_FragCoord.xy/resolution-.5;
    color*=1.-.25*dot(uv,uv);
    outputColor=vec4(clamp(color,0.,1.),1.);
}
"""
DEPTH = """
#version 330
in vec3 p; uniform vec3 offset; uniform mat4 lamp;
void main(){gl_Position=lamp*vec4(p+offset,1);}
"""
EMPTY = "#version 330\nvoid main(){}"


SCREEN_VERT = """
#version 330
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}
"""
OPTICS = """
#version 330
in vec2 uv;out vec4 result;
uniform sampler2D picture,depthField;
uniform vec2 pixel;
uniform float aperture,focus;
void main(){
    float depth=texture(depthField,uv).r;
    float dist=.045*110./(110.-depth*(110.-.045));
    float blur=clamp(aperture*abs(dist-focus)/max(.01,dist),0.,5.4);
    vec3 c=texture(picture,uv).rgb*.22;
    for(int i=0;i<10;i++){
        float angle=float(i)*2.399963;
        vec2 shift=vec2(cos(angle),sin(angle))*sqrt((float(i)+.6)/10.)*blur;
        c+=texture(picture,clamp(uv+pixel*shift,vec2(.001),vec2(.999))).rgb*.078;
    }
    vec2 q=uv-.5;
    c=(c-.34)*1.045+.34;
    c*=1.-.29*dot(q,q);
    result=vec4(c,1.);
}
"""


def camera(eye, target, fov, aspect):
    e = np.asarray(eye)
    forward = unit(np.subtract(target, e))
    side = unit(np.cross(forward, [0, 0, 1]))
    up = np.cross(side, forward)
    look = np.eye(4)
    look[:3, :3] = np.array([side, up, -forward])
    look[:3, 3] = -look[:3, :3] @ e
    q = 1 / tan(radians(fov) / 2)
    near, far = 0.045, 110
    proj = np.array(
        [
            [q / aspect, 0, 0, 0],
            [0, q, 0, 0],
            [0, 0, (far + near) / (near - far), 2 * near * far / (near - far)],
            [0, 0, -1, 0],
        ]
    )
    return proj @ look


def mix(a, b, u):
    return np.asarray(a) + (np.asarray(b) - a) * u


def ease(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def shot(t, targets, curves):
    start = path_point(targets[0], targets, curves[0])
    end = np.mean([path_point(targets[-1], targets, s) for s in curves], axis=0)
    if t < 17:
        u = ease((t - 12) / 5)
        return (
            mix([4.2, -10.0, 8.3], [3.1, -9.15, 7.85], u),
            mix([0, -0.45, 0.30], [-0.28, -0.28, 0.43], u),
            43,
        )
    if t < 23:
        u = ease((t - 17) / 6)
        return (
            start + mix([-2.35, -1.07, 0.70], [-1.82, -1.38, 0.60], u),
            start + [0.29, 0, -0.045],
            31,
        )
    if t < 29:
        u = ease((t - 23) / 6)
        z = 0.35 + 1.65 * u
        look = np.mean([path_point(z, targets, s) for s in curves], axis=0)
        return (
            look + mix([-1.52, -2.35, 2.25], [-1.14, -1.36, 2.55], u),
            look + [0.18, 0.03, -0.13],
            37,
        )
    u = ease((t - 29) / 8)
    return (
        end + mix([-1.25, -2.15, 3.42], [-0.62, -1.78, 3.03], u),
        end + mix([0.26, -0.04, -0.09], [0.24, 0.015, -0.08], u),
        32,
    )


def make_plate(font):
    w, h = 2304, 1440
    im = Image.new("RGB", (w, h), (27, 57, 59))
    d = ImageDraw.Draw(im)

    def pt(x, y):
        return ((x + 4.5) * w / 9.0, (2.30 - y) * h / 5.62)

    def line(x1, y1, x2, y2, color, width=1):
        d.line([pt(x1, y1), pt(x2, y2)], fill=color, width=width)

    def mark(x, y, s, size=20, color=(213, 193, 153), face="mono"):
        d.text(pt(x, y), s, font=font(face, size), fill=color, anchor="la")

    minor = (38, 70, 70)
    major = (63, 91, 88)
    ink = (165, 178, 158)
    for yy in np.arange(-3.2, 2.25, 0.10):
        line(-4.37, yy, 4.39, yy, minor)
    for xx in np.arange(-4.36, 4.38, 0.12):
        line(xx, -3.2, xx, 2.19, minor)
    for z in (0.35, 0.50, 0.80, 1.10, 1.50, 2.00):
        x = world_x(z)
        line(x, -2.98, x, 1.71, major, 3)
        line(x, 1.70, x, 1.77, (177, 155, 108), 5)
        mark(x - 0.11, 1.92, f"{z:.2f}", 26, ink)
    for growth in (0.72, 0.80, 0.90, 1.00, 1.05):
        y = world_y(growth)
        line(-3.68, y, 3.67, y, major, 2)
        mark(-4.13, y + 0.023, f"{growth:.2f}", 24, ink)
    line(-4.22, 2.025, 4.20, 2.025, (137, 131, 99), 3)
    line(-4.22, -2.98, 4.20, -2.98, (137, 131, 99), 3)
    mark(-3.29, -1.82, "Growth comparator", 83, (173, 182, 155), "serif")
    mark(-3.26, -2.27, "NORMALIZED TO  z = 0.10", 24, ink)
    mark(-3.26, -2.47, "IMAGINED COSMOS   /   CALIBRATION PLATE", 20, ink)
    mark(-4.12, 2.17, "REDSHIFT", 22, ink)
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


class Stage:
    def __init__(self, w, h, targets, curves, font):
        self.size = (w, h)
        self.targets, self.curves = targets, curves
        for device in (0, 1, 2):
            try:
                self.ctx = moderngl.create_standalone_context(
                    backend="egl", device_index=device
                )
                break
            except Exception:
                if device == 2:
                    raise
        ctx = self.ctx
        self.prog = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.depth = ctx.program(vertex_shader=DEPTH, fragment_shader=EMPTY)
        self.objects = []
        for mesh in [build_stage(targets, curves), jaw(0), jaw(1)]:
            buf = ctx.buffer(mesh.vertex_bytes())
            self.objects.append(
                (
                    ctx.vertex_array(
                        self.prog,
                        [(buf, "3f 3f 1f 2f", "p", "normal", "material", "uv")],
                    ),
                    ctx.vertex_array(self.depth, [(buf, "3f 24x", "p")]),
                )
            )
        self.color = ctx.texture((w, h), 3)
        self.zbuf = ctx.depth_texture((w, h))
        self.zbuf.compare_func = ""
        self.target = ctx.framebuffer([self.color], self.zbuf)
        self.final = ctx.simple_framebuffer((w, h), components=3)
        self.optics = ctx.program(vertex_shader=SCREEN_VERT, fragment_shader=OPTICS)
        self.triangle = ctx.vertex_array(self.optics, [])
        self.optics["picture"] = 4
        self.optics["depthField"] = 5
        self.optics["pixel"] = (1 / w, 1 / h)
        source = make_plate(font)
        tex = ctx.texture(source.size, 3, source.tobytes())
        tex.build_mipmaps()
        tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        tex.use(0)
        self.tex = tex
        self.prog["plate"] = 0
        self.prog["shade"] = 1
        page = Image.new("RGB", (840, 500), (195, 182, 153))
        d = ImageDraw.Draw(page)
        d.text((57, 46), "Field notes", font=font("serif", 67), fill=(48, 61, 58))
        d.line((54, 143, 790, 143), fill=(96, 102, 86), width=2)
        for i in range(10):
            d.line((55, 180 + 28 * i, 787, 180 + 28 * i), fill=(161, 161, 134), width=1)
        d.text(
            (62, 183), "growth / redshift", font=font("mono", 23), fill=(94, 102, 84)
        )
        d.text(
            (62, 267), "fσ₈(z) / fσ₈(0.10)", font=font("serif", 39), fill=(57, 73, 69)
        )
        photo = Image.open(
            Path(__file__).resolve().parents[2] / "whitepaper/figures/m74-webb.webp"
        ).convert("RGB")
        photo.thumbnail((850, 595))
        self.inserts = []
        for slot, name, img in [(2, "page", page), (3, "photograph", photo)]:
            q = ctx.texture(
                img.size, 3, img.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
            )
            q.build_mipmaps()
            q.use(slot)
            self.inserts.append(q)
            self.prog[name] = slot
        self.prog["resolution"] = (w, h)
        self.shadow_tex = ctx.depth_texture((2048, 2048))
        self.shadow_tex.compare_func = ""
        self.shadow_tex.repeat_x = self.shadow_tex.repeat_y = False
        self.shadow_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.shadow = ctx.framebuffer(depth_attachment=self.shadow_tex)
        self.lamp = camera([-7.5, 6.3, 14.2], [0, -0.4, 0], 36, 1)
        for program in (self.prog, self.depth):
            program["lamp"].write(self.lamp.T.astype("f4").tobytes())
        ctx.enable(moderngl.DEPTH_TEST)
        self.last_shadow = None

    def frame(self, t):
        eye, target, fov = shot(t, self.targets, self.curves)
        vp = camera(eye, target, fov, self.size[0] / self.size[1])
        spread = 1 - ease((t - 29.75) / 2.10)
        ends = [path_point(2.0, self.targets, s) for s in self.curves]
        offsets = [(0, 0, 0)] + [
            tuple(end + [0, (0.065 + 0.30 * spread) * sgn, -0.86])
            for end, sgn in zip(ends, (1, -1))
        ]
        if self.last_shadow != spread:
            self.shadow.use()
            self.shadow.clear(depth=1.0)
            for (_, vao), off in zip(self.objects, offsets):
                self.depth["offset"].value = off
                vao.render()
            self.last_shadow = spread
        self.target.use()
        self.target.clear(0.11, 0.11, 0.10, depth=1)
        self.tex.use(0)
        self.shadow_tex.use(1)
        for i, tex in enumerate(self.inserts):
            tex.use(i + 2)
        self.prog["vp"].write(vp.T.astype("f4").tobytes())
        self.prog["eye"].value = tuple(eye)
        self.prog["reader"].value = world_x(0.35 + 1.65 * ease((t - 23) / 6))
        self.prog["readerOn"].value = 1.0 if 23 <= t < 29 else 0.0
        for (vao, _), off in zip(self.objects, offsets):
            self.prog["offset"].value = off
            vao.render()
        self.final.use()
        self.color.use(4)
        self.zbuf.use(5)
        self.optics["focus"].value = float(np.linalg.norm(eye - target))
        self.optics["aperture"].value = 8.5 if 17 <= t < 23 else 3.8
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.triangle.render(vertices=3)
        self.ctx.enable(moderngl.DEPTH_TEST)
        data = self.final.read(components=3, alignment=1)
        image = Image.frombytes("RGB", self.size, data, "raw", "RGB", 0, -1)

        def project(point):
            p = vp @ np.array([*point, 1.0])
            xy = p[:2] / p[3]
            return ((xy[0] + 1) * self.size[0] / 2, (1 - xy[1]) * self.size[1] / 2)

        return image, project
