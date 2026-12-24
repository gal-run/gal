/* Orthographic celestial geometry. Coordinates are equatorial; shell angles carry no catalog directions. */
const RAD = Math.PI / 180,
  TAU = 2 * Math.PI,
  LAST = 1090;
const colors = {
  BAO: "#eeb185",
  Supernovae: "#f5d998",
  "Microwave background": "#8ebfee",
  Growth: "#91d8c5",
  Lensing: "#b69ddc",
  "Global constraints": "#b4bbc2",
  Predictions: "#ee8398",
};
const rgb = (hex) =>
  [1, 3, 5].map((j) => parseInt(hex.slice(j, j + 2), 16) / 255);
const distanceTable = (() => {
  const t = [0],
    dl = Math.log1p(1100) / 8192;
  function kernel(x) {
    const a = Math.exp(x);
    return (
      ((299792.458 / 67.4) * a) /
      Math.sqrt(0.000092 * a ** 4 + 0.315 * a ** 3 + 1 - 0.315 - 0.000092)
    );
  }
  for (let i = 1; i <= 8192; i++)
    t.push(t[i - 1] + ((kernel((i - 1) * dl) + kernel(i * dl)) * dl) / 2);
  return { t, dl };
})();
function chi(z) {
  const q = Math.min(8192, Math.max(0, Math.log1p(z) / distanceTable.dl)),
    i = Math.min(8191, Math.floor(q));
  return (
    distanceTable.t[i] + (q - i) * (distanceTable.t[i + 1] - distanceTable.t[i])
  );
}
function direction(ra, dec) {
  const a = ra * RAD,
    d = dec * RAD;
  return [Math.cos(d) * Math.cos(a), Math.sin(d), Math.cos(d) * Math.sin(a)];
}
class ObservedScene {
  constructor(canvas, overlay, data, selection) {
    this.canvas = canvas;
    this.overlay = overlay;
    this.data = data;
    this.select = selection;
    this.visible = new Set(Object.keys(colors));
    this.sample = "pantheonplus";
    this.scale = "near";
    this.zmin = 0;
    this.zmax = 1100;
    this.yaw = -0.35;
    this.pitch = 0.31;
    this.zoom = 1;
    this.opacity = 0.6;
    this.marker = null;
    this.inspectSky = false;
    const encoded = atob(data.sky.values);
    const bytes = Uint8Array.from(encoded, (c) => c.charCodeAt(0));
    const view = new DataView(bytes.buffer);
    this.surface = Int16Array.from({ length: bytes.length / 2 }, (_, i) =>
      view.getInt16(i * 2, true),
    );
    this.gl = canvas.getContext("webgl", {
      alpha: true,
      antialias: true,
      preserveDrawingBuffer: true,
    });
    if (this.gl) this.init();
    this.events();
    new ResizeObserver(() => this.draw()).observe(canvas);
  }
  init() {
    const gl = this.gl,
      vs =
        "attribute vec3 pos;attribute vec4 col;attribute float size;uniform vec4 rot;uniform vec2 scale;uniform float px;varying vec4 c;varying float depth;void main(){float x=rot.x*pos.x+rot.y*pos.z;float z=-rot.y*pos.x+rot.x*pos.z;float y=rot.z*pos.y-rot.w*z;depth=rot.w*pos.y+rot.z*z;gl_Position=vec4(x*scale.x,y*scale.y,-depth*.4,1.);gl_PointSize=size*px;c=col;}";
    const fs =
      "precision mediump float;uniform float kind;uniform float opacity;varying vec4 c;varying float depth;void main(){if(kind>1.5&&depth>.015)discard;float a=c.a*(kind>1.5?opacity:1.);if(kind>.5&&kind<1.5){float r=length(gl_PointCoord-vec2(.5));if(r>.5)discard;a*=1.-smoothstep(.23,.51,r);}gl_FragColor=vec4(c.rgb,a);}";
    const compile = (type, source) => {
      const sh = gl.createShader(type);
      gl.shaderSource(sh, source);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS))
        throw Error(gl.getShaderInfoLog(sh));
      return sh;
    };
    this.program = gl.createProgram();
    gl.attachShader(this.program, compile(gl.VERTEX_SHADER, vs));
    gl.attachShader(this.program, compile(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(this.program);
    if (!gl.getProgramParameter(this.program, gl.LINK_STATUS))
      throw Error(gl.getProgramInfoLog(this.program));
    this.locations = {};
    for (const k of ["pos", "col", "size"])
      this.locations[k] = gl.getAttribLocation(this.program, k);
    for (const k of ["rot", "scale", "px", "kind", "opacity"])
      this.locations[k] = gl.getUniformLocation(this.program, k);
    this.buffers = {};
    this.counts = {};
    for (const k of ["sky", "lines", "dots"])
      this.buffers[k] = gl.createBuffer();
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const w = this.data.sky.width,
      h = this.data.sky.height;
    // Sampling vertices coincide with angular cell centres. Two cap rows close the poles.
    const vertices = new Float32Array(w * (h + 2) * 8),
      indices = new Uint16Array((h + 1) * w * 6);
    let cursor = 0;
    for (let j = 0; j < h + 2; j++)
      for (let i = 0; i < w; i++) {
        const row = Math.max(0, Math.min(h - 1, j - 1)),
          dec = j === 0 ? 90 : j === h + 1 ? -90 : 89.5 - row;
        const m = this.surface[row * w + i],
          u = Math.min(1, Math.abs(m) / 220),
          mid = [0.82, 0.84, 0.81],
          end = m < 0 ? [0.15, 0.37, 0.64] : [0.82, 0.35, 0.16];
        const col =
          m === -32768
            ? [0.23, 0.27, 0.3]
            : mid.map((x, k) => x + (end[k] - x) * u);
        vertices.set(
          [...direction(i + 0.5, dec), ...col, m === -32768 ? 0.42 : 1, 1],
          (j * w + i) * 8,
        );
        if (j < h + 1) {
          const a = j * w + i,
            b = j * w + ((i + 1) % w),
            c = b + w,
            d = a + w;
          indices.set([a, b, c, a, c, d], cursor);
          cursor += 6;
        }
      }
    this.setBuffer("sky", vertices);
    this.skyIndices = gl.createBuffer();
    this.skyIndexCount = indices.length;
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.skyIndices);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indices, gl.STATIC_DRAW);
  }
  setBuffer(key, arr) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffers[key]);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      arr instanceof Float32Array ? arr : new Float32Array(arr),
      gl.STATIC_DRAW,
    );
    this.counts[key] = arr.length / 8;
  }
  r(z) {
    const v = chi(z);
    return this.scale === "linear"
      ? v / chi(LAST)
      : Math.log1p(v / 550) / Math.log1p(chi(LAST) / 550);
  }
  hasZ(z) {
    return z >= this.zmin && z <= this.zmax;
  }
  transform(p) {
    const cy = Math.cos(this.yaw),
      sy = Math.sin(this.yaw),
      cp = Math.cos(this.pitch),
      sp = Math.sin(this.pitch);
    const x = cy * p[0] + sy * p[2],
      z = -sy * p[0] + cy * p[2];
    return [x, cp * p[1] - sp * z, sp * p[1] + cp * z];
  }
  xy(p) {
    const q = this.transform(p);
    return [
      this.w / 2 + q[0] * this.radius,
      this.h / 2 - q[1] * this.radius,
      q[2],
    ];
  }
  build() {
    this.hit = [];
    this.rings = [];
    const lines = [],
      dots = [];
    const pl = (p, c, a, s = 1) => [...p, ...c, a, s];
    const circle = (radius, color, alpha, orientation = 0) => {
      for (let i = 0; i < 128; i++) {
        const vert = (j) => {
          const a = (j * TAU) / 128,
            x = radius * Math.cos(a),
            y = radius * Math.sin(a);
          if (orientation === 1) return [0, x, y];
          if (orientation === 2) return [x, y, 0];
          return [x, 0, y];
        };
        lines.push(
          ...pl(vert(i), color, alpha),
          ...pl(vert(i + 1), color, alpha),
        );
      }
    };
    const visible = (g) => this.visible.has(g.family);
    const selected = this.active?.group;
    if (this.visible.has("Microwave background") && this.hasZ(LAST)) {
      circle(1, rgb("#accadd"), 0.22, 0);
      circle(1, rgb("#accadd"), 0.13, 1);
    }
    for (const g of this.data.groups) {
      if (!visible(g)) continue;
      const c = rgb(colors[g.family]);
      if (g.family === "Supernovae" && g.key !== this.sample) continue;
      if (g.geometry === "sky") {
        g.rows.forEach((r, i) => {
          if (!Number.isFinite(r.ra) || !this.hasZ(r.z)) return;
          const point = direction(r.ra, r.dec).map((x) => x * this.r(r.z));
          dots.push(...pl(point, c, 0.88, 3.8));
          this.hit.push({ g, i, point });
        });
      } else if (g.geometry === "shell" || g.geometry === "radial") {
        const by = new Map();
        g.rows.forEach((r, i) => {
          if (!this.hasZ(r.z)) return;
          const bin =
            g.geometry === "radial" && g.rows.length > 80
              ? Math.floor(Math.log1p(r.z) * 38)
              : r.z;
          if (!by.has(bin)) by.set(bin, []);
          by.get(bin).push(i);
        });
        for (const ids of by.values()) {
          const i = ids[Math.floor(ids.length / 2)],
            r = g.rows[i],
            rad = this.r(r.z);
          let a =
            g.family === "BAO" ? 0.4 : g.family === "Predictions" ? 0.23 : 0.2;
          if (g.geometry === "radial")
            a = Math.min(0.58, 0.15 + Math.log1p(ids.length) * 0.065);
          circle(rad, c, a);
          this.rings.push({ g, i, rad });
        }
      } else if (g.geometry === "kernel") {
        const detailed = selected?.key === "shear",
          bins = detailed ? this.active.row.bins : [1, 4];
        for (const bin of new Set(bins)) {
          const ns = g.distributions,
            peak = Math.max(...ns.map((x) => x[bin]));
          for (let i = 2; i < ns.length; i += detailed ? 12 : 30) {
            const row = ns[i];
            if (this.hasZ(row[0]) && row[bin] / peak > 0.075)
              circle(
                this.r(row[0]),
                c,
                (detailed ? 0.14 : 0.055) +
                  ((detailed ? 0.46 : 0.22) * row[bin]) / peak,
                1,
              );
          }
        }
      } else if (
        g.geometry === "integral" &&
        (selected?.key === g.key || g.key === "lens4")
      ) {
        const a = direction(40, 26),
          lo = this.r(this.zmin),
          hi = this.r(Math.min(this.zmax, LAST));
        lines.push(
          ...pl(
            a.map((x) => x * lo),
            c,
            selected?.key === g.key ? 0.8 : 0.33,
          ),
          ...pl(
            a.map((x) => x * hi),
            c,
            selected?.key === g.key ? 0.8 : 0.33,
          ),
        );
      }
    }
    this.guide = null;
    if (this.active && visible(this.active.group)) {
      const { group: g, row: r } = this.active;
      const c = rgb("#fff1ce");
      const angle =
        r.label === "D_M / r_d"
          ? 1 / r.v
          : Number.isFinite(r.ell)
            ? Math.PI / r.ell
            : Number.isFinite(r.theta)
              ? (r.theta * RAD) / 60
              : null;
      const guideZ = Number.isFinite(r.z) ? r.z : LAST;
      if (
        angle &&
        this.hasZ(guideZ) &&
        (g.geometry !== "kernel" || this.hasZ(LAST))
      ) {
        const radius = this.r(guideZ),
          points = [];
        for (let i = 0; i <= 32; i++) {
          const lon = -0.92 + angle * (i / 32 - 0.5);
          points.push([radius * Math.cos(lon), 0, radius * Math.sin(lon)]);
        }
        for (let i = 1; i < points.length; i++)
          lines.push(...pl(points[i - 1], c, 1), ...pl(points[i], c, 1));
        for (const point of [points[0], points[32]])
          dots.push(...pl(point, c, 1, 5));
        this.guide = {
          at: points[16],
          text:
            (r.label === "D_M / r_d"
              ? "BAO angle "
              : Number.isFinite(r.theta)
                ? "Pair separation "
                : "Angular scale ") +
            (angle / RAD < 1
              ? ((60 * angle) / RAD).toFixed(2) + "′"
              : (angle / RAD).toFixed(2) + "°"),
        };
      }
      if (
        r.label === "D_H / r_d" &&
        g.key === "bao" &&
        this.hasZ(r.z + 1 / r.v)
      ) {
        const radius = this.r(r.z + 1 / r.v);
        circle(radius, c, 0.7);
        this.guide = {
          at: [radius, 0, 0],
          text: "BAO interval  Δz ≈ " + (1 / r.v).toFixed(4),
        };
      }
      if (Number.isFinite(r.z) && this.hasZ(r.z)) {
        if (Number.isFinite(r.ra)) {
          const p = direction(r.ra, r.dec).map((x) => x * this.r(r.z));
          dots.push(...pl(p, c, 1, 9));
          lines.push(...pl([0, 0, 0], c, 0.65), ...pl(p, c, 0.65));
          this.marker = p;
        } else {
          circle(this.r(r.z), c, 0.91);
          this.marker = null;
        }
      } else this.marker = null;
      if (g.geometry === "global")
        dots.push(...pl([0, 0, 0], rgb(colors[g.family]), 1, 10));
    }
    dots.push(...pl([0, 0, 0], rgb("#f6f5e9"), 1, 7));
    if (this.gl) {
      this.setBuffer("lines", lines);
      this.setBuffer("dots", dots);
    }
    this.canvas.dataset.sightlines = String(this.hit.length);
    this.canvas.dataset.shells = String(this.rings.length);
    this.draw();
  }
  draw() {
    const canvas = this.canvas,
      b = canvas.getBoundingClientRect();
    if (!b.width || !b.height) return;
    this.w = b.width;
    this.h = b.height;
    this.radius = 0.417 * Math.min(this.w, this.h) * this.zoom;
    const dpr = Math.min(window.devicePixelRatio || 1, 2),
      w = Math.round(this.w * dpr),
      h = Math.round(this.h * dpr);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      this.overlay.width = w;
      this.overlay.height = h;
    }
    const gl = this.gl;
    if (gl) {
      gl.viewport(0, 0, w, h);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(this.program);
      const l = this.locations;
      gl.uniform4f(
        l.rot,
        Math.cos(this.yaw),
        Math.sin(this.yaw),
        Math.cos(this.pitch),
        Math.sin(this.pitch),
      );
      gl.uniform2f(
        l.scale,
        (2 * this.radius) / this.w,
        (2 * this.radius) / this.h,
      );
      gl.uniform1f(l.px, dpr);
      gl.uniform1f(l.opacity, this.opacity);
      const paint = (key, mode, kind) => {
        gl.bindBuffer(gl.ARRAY_BUFFER, this.buffers[key]);
        for (const [a, n, o] of [
          ["pos", 3, 0],
          ["col", 4, 12],
          ["size", 1, 28],
        ]) {
          gl.enableVertexAttribArray(l[a]);
          gl.vertexAttribPointer(l[a], n, gl.FLOAT, false, 32, o);
        }
        gl.uniform1f(l.kind, kind);
        if (key === "sky") {
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.skyIndices);
          gl.drawElements(mode, this.skyIndexCount, gl.UNSIGNED_SHORT, 0);
        } else gl.drawArrays(mode, 0, this.counts[key] || 0);
      };
      if (this.visible.has("Microwave background") && this.hasZ(LAST))
        paint("sky", gl.TRIANGLES, 2);
      paint("lines", gl.LINES, 0);
      paint("dots", gl.POINTS, 1);
    }
    const ctx = this.overlay.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, this.w, this.h);
    ctx.font = "12px system-ui";
    ctx.lineJoin = "round";
    ctx.lineWidth = 3;
    ctx.strokeStyle = "#0a131ce8";
    const text = (s, x, y, c) => {
      if (x < 4 || x > this.w - 36 || y < 18 || y > this.h - 10) return;
      ctx.strokeText(s, x, y);
      ctx.fillStyle = c;
      ctx.fillText(s, x, y);
    };
    text("Observer", this.w / 2 + 8, this.h / 2 - 5, "#f8e7ca");
    if (!gl) {
      text(
        "WebGL is unavailable here. Use the measurement inspector.",
        20,
        60,
        "#efc398",
      );
    }
    if (this.visible.has("BAO"))
      for (const [z, a] of [0, 3, 6].map((i, j) => [
        [...new Set(this.data.groups[0].rows.map((r) => r.z))][i],
        [2.6, 1, 4.45][j],
      ])) {
        if (!this.hasZ(z)) continue;
        const r = this.r(z),
          xy = this.xy([r * Math.cos(a), 0, r * Math.sin(a)]);
        text("z " + z, xy[0] + 5, xy[1] - 4, "#ffe0ba");
      }
    if (this.visible.has("Microwave background") && this.hasZ(LAST))
      text(
        "Last scattering  ·  z ≈ 1090",
        this.w / 2 - this.radius * 0.54,
        this.h / 2 - this.radius * 0.84,
        "#ebf3fa",
      );
    const callout = (label, at, dx, dy, color) => {
      let [x, y] = this.xy(at),
        tx = Math.max(
          8,
          Math.min(this.w - ctx.measureText(label).width - 9, x + dx),
        ),
        ty = Math.max(35, Math.min(this.h - 38, y + dy));
      ctx.strokeStyle = color;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(tx, ty + 3);
      ctx.stroke();
      const width = ctx.measureText(label).width;
      ctx.fillStyle = "#0b1525d9";
      ctx.fillRect(tx - 4, ty - 11, width + 8, 16);
      ctx.fillStyle = color;
      ctx.fillText(label, tx, ty);
    };
    if (this.hit.length) {
      const target = this.hit.reduce((a, b) =>
        this.xy(b.point)[0] > this.xy(a.point)[0] ? b : a,
      );
      callout("Type Ia supernovae", target.point, 23, -23, "#f5d998");
    }
    if (this.visible.has("Lensing") && this.hasZ(0.7)) {
      const r = this.r(0.7);
      callout(
        "Galaxy shear · source distribution",
        [0, r * 0.7, r * 0.71],
        -100,
        -30,
        "#dbc3ed",
      );
    }
    if (this.guide) callout(this.guide.text, this.guide.at, 28, 34, "#f9ead1");
    if (this.marker) {
      const [x, y] = this.xy(this.marker);
      ctx.strokeStyle = "#fff5d7";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(x, y, 8, 0, TAU);
      ctx.stroke();
    }
    this.canvas.dataset.rotation = [this.yaw, this.pitch]
      .map((v) => v.toFixed(3))
      .join(",");
  }
  sampleSky(x, y) {
    const a = (x - this.w / 2) / this.radius,
      b = (this.h / 2 - y) / this.radius,
      t = 1 - a * a - b * b;
    if (t < 0) return;
    const zz = -Math.sqrt(t),
      cp = Math.cos(this.pitch),
      sp = Math.sin(this.pitch),
      cy = Math.cos(this.yaw),
      sy = Math.sin(this.yaw),
      y0 = cp * b + sp * zz,
      z0 = -sp * b + cp * zz;
    const ra =
        (Math.atan2(sy * a + cy * z0, cy * a - sy * z0) / RAD + 360) % 360,
      dec = Math.asin(Math.max(-1, Math.min(1, y0))) / RAD;
    const col = Math.floor(ra),
      row = Math.min(179, Math.floor(90 - dec)),
      temp = this.surface[row * 360 + col];
    return { ra, dec, temp };
  }
  pick(x, y) {
    if (!this.inspectSky) {
      let best = null,
        bestD = 10;
      for (const h of this.hit) {
        const p = this.xy(h.point),
          d = Math.hypot(x - p[0], y - p[1]);
        if (d < bestD) {
          bestD = d;
          best = h;
        }
      }
      if (best) {
        this.select(best.g, best.i);
        return;
      }
      bestD = 6;
      for (const h of this.rings) {
        for (let a = 0; a < TAU; a += 0.055) {
          const p = this.xy([h.rad * Math.cos(a), 0, h.rad * Math.sin(a)]),
            d = Math.hypot(x - p[0], y - p[1]);
          if (d < bestD) {
            bestD = d;
            best = h;
          }
        }
      }
      if (best) {
        this.select(best.g, best.i);
        return;
      }
    }
    if (this.visible.has("Microwave background") && this.hasZ(LAST)) {
      const c = this.sampleSky(x, y);
      if (c)
        document.querySelector("#skyread").textContent =
          "Planck PR3  ·  RA " +
          c.ra.toFixed(1) +
          "°  Dec " +
          c.dec.toFixed(1) +
          "°  ·  " +
          (c.temp === -32768 ? "masked" : c.temp + " µK");
    }
  }
  events() {
    const c = this.canvas;
    let drag = null;
    c.addEventListener("pointerdown", (e) => {
      drag = { x: e.clientX, y: e.clientY, u: this.yaw, v: this.pitch };
      c.setPointerCapture(e.pointerId);
    });
    c.addEventListener("pointermove", (e) => {
      if (!drag) return;
      this.yaw = drag.u + (e.clientX - drag.x) * 0.007;
      this.pitch = Math.max(
        -1.4,
        Math.min(1.4, drag.v + (e.clientY - drag.y) * 0.007),
      );
      this.draw();
    });
    c.addEventListener("pointerup", (e) => {
      if (drag && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 5) {
        const b = c.getBoundingClientRect();
        this.pick(e.clientX - b.left, e.clientY - b.top);
      }
      drag = null;
    });
    c.addEventListener("pointercancel", () => {
      drag = null;
    });
    c.addEventListener("keydown", (e) => {
      const k = e.key;
      if (
        ![
          "ArrowRight",
          "ArrowLeft",
          "ArrowUp",
          "ArrowDown",
          "+",
          "-",
          "Home",
        ].includes(k)
      )
        return;
      e.preventDefault();
      if (k === "ArrowRight") this.yaw += 0.1;
      if (k === "ArrowLeft") this.yaw -= 0.1;
      if (k === "ArrowUp") this.pitch = Math.min(1.4, this.pitch + 0.1);
      if (k === "ArrowDown") this.pitch = Math.max(-1.4, this.pitch - 0.1);
      if (k === "+") this.zoomBy(1.12);
      if (k === "-") this.zoomBy(1 / 1.12);
      if (k === "Home") this.reset();
      this.draw();
    });
    c.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        this.zoomBy(Math.exp(-e.deltaY * 0.001));
      },
      { passive: false },
    );
  }
  zoomBy(f) {
    this.zoom = Math.max(0.6, Math.min(3, this.zoom * f));
    this.draw();
  }
  reset() {
    this.yaw = -0.35;
    this.pitch = 0.31;
    this.zoom = 1;
    this.draw();
  }
}
