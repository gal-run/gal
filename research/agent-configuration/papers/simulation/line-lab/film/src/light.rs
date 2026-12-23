//! Light on film: points and threads of light in space, a camera with a lens, and what happens to the light on the way to a picture.
//!
//! Every element adds light; nothing is painted over anything else. A frame is summed in the same order each time, so the same inputs give the same bytes.

use std::ops::{Add, Mul, Sub};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct V(pub f32, pub f32, pub f32);

impl Add for V {
    type Output = V;
    fn add(self, o: V) -> V {
        V(self.0 + o.0, self.1 + o.1, self.2 + o.2)
    }
}
impl Sub for V {
    type Output = V;
    fn sub(self, o: V) -> V {
        V(self.0 - o.0, self.1 - o.1, self.2 - o.2)
    }
}
impl Mul<f32> for V {
    type Output = V;
    fn mul(self, k: f32) -> V {
        V(self.0 * k, self.1 * k, self.2 * k)
    }
}
impl V {
    pub fn dot(self, o: V) -> f32 {
        self.0 * o.0 + self.1 * o.1 + self.2 * o.2
    }
    pub fn cross(self, o: V) -> V {
        V(self.1 * o.2 - self.2 * o.1, self.2 * o.0 - self.0 * o.2, self.0 * o.1 - self.1 * o.0)
    }
    pub fn len(self) -> f32 {
        self.dot(self).sqrt()
    }
    pub fn unit(self) -> V {
        self * (1.0 / self.len().max(1e-9))
    }
    pub fn mix(self, o: V, k: f32) -> V {
        self + (o - self) * k
    }
    /// Turned about a unit axis.
    pub fn turn(self, axis: V, angle: f32) -> V {
        let (s, c) = angle.sin_cos();
        self * c + axis.cross(self) * s + axis * (axis.dot(self) * (1.0 - c))
    }
}

pub fn clamp(x: f32) -> f32 {
    x.clamp(0.0, 1.0)
}
pub fn ease(x: f32) -> f32 {
    let x = clamp(x);
    x * x * x * (x * (6.0 * x - 15.0) + 10.0)
}
pub fn mix(a: f32, b: f32, k: f32) -> f32 {
    a + (b - a) * k
}
/// Up over `soft` seconds from `from`, down over `soft` seconds before `to`.
#[allow(dead_code)] // Bit lab, which shares this file, does without it
pub fn within(t: f32, from: f32, to: f32, soft: f32) -> f32 {
    ease((t - from) / soft) * (1.0 - ease((t - to + soft) / soft))
}
pub fn bump(x: f32, width: f32) -> f32 {
    (-(x / width) * (x / width)).exp()
}

/// Numbers in 0..1 that depend on the seed alone.
pub struct Dice(u64);
impl Dice {
    pub fn new(seed: u64) -> Self {
        Dice(seed.wrapping_mul(0x9e37_79b9_7f4a_7c15) ^ 0x1234_5678_9abc_def1)
    }
    pub fn one(&mut self) -> f32 {
        self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        ((z ^ (z >> 31)) >> 40) as f32 / (1u64 << 24) as f32
    }
    pub fn around(&mut self, k: f32) -> f32 {
        (self.one() * 2.0 - 1.0) * k
    }
    pub fn on_ball(&mut self) -> V {
        let (z, a) = (self.around(1.0), self.one() * std::f32::consts::TAU);
        let r = (1.0 - z * z).sqrt();
        V(r * a.cos(), r * a.sin(), z)
    }
}

pub struct Camera {
    pub eye: V,
    pub right: V,
    pub up: V,
    pub ahead: V,
    /// Pixels for one unit of width at one unit of distance.
    pub zoom: f32,
    pub middle: (f32, f32),
    pub focus: f32,
    pub lens: f32,
    /// The picture's height against 1080, so that 4K looks the same, only finer.
    pub fine: f32,
}

impl Camera {
    pub fn look(eye: V, at: V, zoom: f32, middle: (f32, f32), focus: V, lens: f32, fine: f32) -> Self {
        let ahead = (at - eye).unit();
        let right = ahead.cross(V(0.0, 1.0, 0.0)).unit();
        Camera { eye, right, up: right.cross(ahead), ahead, zoom, middle, focus: (focus - eye).dot(ahead), lens, fine }
    }
    fn see(&self, p: V) -> Option<(f32, f32, f32)> {
        let d = p - self.eye;
        let far = d.dot(self.ahead);
        (far > 0.4).then(|| (self.middle.0 + d.dot(self.right) * self.zoom / far, self.middle.1 - d.dot(self.up) * self.zoom / far, far))
    }
    /// How far a point's light spreads in the picture, in pixels; below 0 when the lens spreads it more than its own size.
    fn spread(&self, size: f32, far: f32) -> f32 {
        let (own, blur) = (size * self.zoom / far, self.lens * self.zoom * (1.0 / far - 1.0 / self.focus));
        let s = (own * own + blur * blur + 0.38).sqrt();
        if blur.abs() > own && s > 1.7 { -s } else { s }
    }
}

#[derive(Clone, Copy)]
struct Splat {
    x: f32,
    y: f32,
    s: f32,
    c: V,
}

const BAND: usize = 40;

/// What one element adds to a frame, kept by the bands of the picture it falls on.
pub struct Pen<'a> {
    cam: &'a Camera,
    size: (usize, usize),
    bands: Vec<Vec<Splat>>,
}

impl Pen<'_> {
    fn put(&mut self, x: f32, y: f32, s: f32, c: V) {
        let reach = 2.6 * s.abs() + 1.0;
        if x + reach < 0.0 || x - reach > self.size.0 as f32 || y + reach < 0.0 || y - reach >= self.size.1 as f32 {
            return;
        }
        let (from, to) = (((y - reach).max(0.0) as usize) / BAND, ((y + reach) as usize / BAND).min(self.bands.len() - 1));
        for band in from..=to {
            self.bands[band].push(Splat { x, y, s, c });
        }
    }
    /// A point of light. Its light is the same however far the lens spreads it.
    pub fn dot(&mut self, p: V, size: f32, c: V) {
        if let Some((x, y, far)) = self.cam.see(p) {
            self.put(x, y, self.cam.spread(size, far), c * (self.cam.fine * self.cam.fine));
        }
    }
    /// A light so far away that the lens keeps it a point.
    pub fn star(&mut self, p: V, c: V) {
        if let Some((x, y, _)) = self.cam.see(p) {
            self.put(x, y, 0.62 * self.cam.fine.max(1.0).sqrt(), c * self.cam.fine);
        }
    }
    /// A thread of light through `at(0..1)`, as bright as `light(0..1)` along the way.
    pub fn thread(&mut self, parts: usize, at: impl Fn(f32) -> V, size: f32, c: V, light: impl Fn(f32) -> f32) {
        let mut last: Option<(f32, f32, f32, f32)> = None;
        for i in 0..=parts {
            let u = i as f32 / parts as f32;
            let here = self.cam.see(at(u)).map(|(x, y, far)| (x, y, self.cam.spread(size, far), light(u)));
            if let (Some(a), Some(b)) = (last, here) {
                if a.3 > 1e-4 || b.3 > 1e-4 {
                    let long = (a.0 - b.0).hypot(a.1 - b.1);
                    // A wide thread needs fewer steps to look whole.
                    let steps = (long / (0.7 * a.2.abs().min(b.2.abs())).max(0.7)).ceil().clamp(1.0, 4000.0) as usize;
                    let each = long / steps as f32 * self.cam.fine;
                    for k in 0..steps {
                        let v = (k as f32 + 0.5) / steps as f32;
                        self.put(mix(a.0, b.0, v), mix(a.1, b.1, v), if v < 0.5 { a.2 } else { b.2 }, c * (each * mix(a.3, b.3, v)));
                    }
                }
            }
            last = here;
        }
    }
}

/// One element of the picture.
pub type Part<'a> = Box<dyn Fn(&mut Pen) + Sync + 'a>;

pub struct Film {
    pub w: usize,
    pub h: usize,
    pub light: Vec<V>,
    crew: usize,
}

impl Film {
    pub fn new(w: usize, h: usize) -> Self {
        Film { w, h, light: vec![V::default(); w * h], crew: std::thread::available_parallelism().map_or(4, |n| n.get()) }
    }

    /// Runs `job(i)` for each i below `n`, on all processors.
    fn share(&self, n: usize, job: impl Fn(usize) + Sync) {
        let next = AtomicUsize::new(0);
        std::thread::scope(|s| {
            for _ in 0..self.crew {
                s.spawn(|| loop {
                    let i = next.fetch_add(1, Ordering::Relaxed);
                    if i >= n {
                        return;
                    }
                    job(i);
                });
            }
        });
    }

    /// Forgets the last frame and takes the light of every element.
    pub fn expose(&mut self, cam: &Camera, parts: &[Part]) {
        let (w, h, bands) = (self.w, self.h, self.h.div_ceil(BAND));
        let drawn: Vec<Mutex<Vec<Vec<Splat>>>> = parts.iter().map(|_| Mutex::new(Vec::new())).collect();
        self.share(parts.len(), |i| {
            let mut pen = Pen { cam, size: (w, h), bands: vec![Vec::new(); bands] };
            parts[i](&mut pen);
            *drawn[i].lock().unwrap() = pen.bands;
        });
        let drawn: Vec<_> = drawn.into_iter().map(|d| d.into_inner().unwrap()).collect();
        let mut light = std::mem::take(&mut self.light);
        light.fill(V::default());
        {
            let rows: Vec<Mutex<&mut [V]>> = light.chunks_mut(BAND * w).map(Mutex::new).collect();
            self.share(rows.len(), |band| {
                let mut rows = rows[band].lock().unwrap();
                for part in &drawn {
                    for splat in &part[band] {
                        lay(&mut rows, w, band * BAND, splat);
                    }
                }
            });
        }
        self.light = light;
    }

    /// Bright light spreads a little in the lens: the picture, halved six times, each half smoothed and added back.
    pub fn glow(&mut self, strength: f32) {
        const SHARE: [f32; 6] = [0.30, 0.22, 0.17, 0.13, 0.10, 0.08];
        let mut levels: Vec<(usize, usize, Vec<V>)> = Vec::new();
        for i in 0..SHARE.len() {
            let (w, h, from) = levels.last().map_or((self.w, self.h, &self.light), |(w, h, p)| (*w, *h, p));
            let (nw, nh) = (w.div_ceil(2), h.div_ceil(2));
            let mut out = vec![V::default(); nw * nh];
            {
                let rows: Vec<Mutex<&mut [V]>> = out.chunks_mut(nw).map(Mutex::new).collect();
                self.share(nh, |y| {
                    let mut row = rows[y].lock().unwrap();
                    for (x, cell) in row.iter_mut().enumerate() {
                        let mut sum = V::default();
                        for (dy, wy) in [(-1i32, 1.0f32), (0, 3.0), (1, 3.0), (2, 1.0)] {
                            let yy = (2 * y as i32 + dy).clamp(0, h as i32 - 1) as usize * w;
                            for (dx, wx) in [(-1i32, 1.0f32), (0, 3.0), (1, 3.0), (2, 1.0)] {
                                sum = sum + from[yy + (2 * x as i32 + dx).clamp(0, w as i32 - 1) as usize] * (wx * wy / 64.0);
                            }
                        }
                        // One very bright point must not flood the frame.
                        *cell = if i == 0 { sum * (1.0 / (1.0 + 0.06 * sum.0.max(sum.1).max(sum.2))) } else { sum };
                    }
                });
            }
            levels.push((nw, nh, out));
        }
        // From the smallest up: what is gathered so far is smoothed to the next size and takes that size's share.
        let mut gathered: Option<(usize, usize, Vec<V>)> = None;
        for (i, (w, h, level)) in levels.into_iter().enumerate().rev() {
            gathered = Some((w, h, self.over(level, w, SHARE[i], gathered.as_ref(), 1.0)));
        }
        let light = std::mem::take(&mut self.light);
        self.light = self.over(light, self.w, 1.0, gathered.as_ref(), strength);
    }

    /// `picture * keep`, with half-size light smoothed and added.
    fn over(&self, mut picture: Vec<V>, w: usize, keep: f32, half: Option<&(usize, usize, Vec<V>)>, add: f32) -> Vec<V> {
        {
            let rows: Vec<Mutex<&mut [V]>> = picture.chunks_mut(w).map(Mutex::new).collect();
            self.share(rows.len(), |y| {
                for (x, cell) in rows[y].lock().unwrap().iter_mut().enumerate() {
                    *cell = *cell * keep;
                    if let Some((hw, hh, from)) = half {
                        *cell = *cell + smooth(from, *hw, *hh, (x as f32 - 0.5) / 2.0, (y as f32 - 0.5) / 2.0) * add;
                    }
                }
            });
        }
        picture
    }

    /// Faint light in the air around one place.
    pub fn haze(&mut self, (x, y): (f32, f32), wide: f32, c: V) {
        let (w, mut light) = (self.w, std::mem::take(&mut self.light));
        {
            let rows: Vec<Mutex<&mut [V]>> = light.chunks_mut(w).map(Mutex::new).collect();
            self.share(rows.len(), |row| {
                let dy = (row as f32 - y) / wide;
                for (i, cell) in rows[row].lock().unwrap().iter_mut().enumerate() {
                    let dx = (i as f32 - x) / wide;
                    *cell = *cell + c * (-(dx * dx * 0.55 + dy * dy * 1.3)).exp();
                }
            });
        }
        self.light = light;
    }

    /// The picture as a screen shows it: a soft shoulder for bright light, a darker edge, and grain so that no dark sweep shows steps.
    pub fn develop(&self, frame: u32, dark: f32, out: &mut [u8]) {
        let (w, h) = (self.w, self.h);
        let rows: Vec<Mutex<&mut [u8]>> = out.chunks_mut(w * 3).map(Mutex::new).collect();
        self.share(h, |y| {
            let mut row = rows[y].lock().unwrap();
            let mut dice = Dice::new((frame as u64) << 32 | y as u64);
            let v = y as f32 / h as f32 - 0.5;
            for x in 0..w {
                let u = x as f32 / w as f32 - 0.5;
                let c = self.light[y * w + x] * (1.35 * dark * (1.0 - 0.35 * (u * u + v * v)));
                let film = dice.one() - dice.one();
                for (i, value) in [c.0, c.1, c.2].into_iter().enumerate() {
                    let shown = screen(shoulder(value));
                    row[x * 3 + i] = (shown * 255.0 + film * (0.9 + 1.8 * shown * (1.0 - shown)) + 0.5).clamp(0.0, 255.0) as u8;
                }
            }
        });
    }
}

fn lay(rows: &mut [V], w: usize, top: usize, p: &Splat) {
    let h = rows.len() / w;
    // In focus a point is a small bell; out of focus it is the disc of the lens, a little brighter at its rim.
    let (bell, s) = (p.s > 0.0, p.s.abs());
    let reach = 2.6 * s;
    let (x0, x1) = ((p.x - reach).ceil().max(0.0) as usize, (p.x + reach).floor().min(w as f32 - 1.0));
    let (y0, y1) = ((p.y - reach).ceil().max(top as f32) as usize, (p.y + reach).floor().min((top + h) as f32 - 1.0));
    if x1 < 0.0 || y1 < top as f32 {
        return;
    }
    let (x1, y1, wide) = (x1 as usize, y1 as usize, 1.8 * s);
    let share = if bell { 0.159_155 / (s * s) } else { 1.0 / (std::f32::consts::PI * wide * wide * 1.02) };
    for y in y0..=y1 {
        let dy = y as f32 - p.y;
        let row = (y - top) * w;
        for x in x0..=x1 {
            let dx = x as f32 - p.x;
            let d2 = dx * dx + dy * dy;
            let k = if bell {
                (-0.5 * d2 / (s * s)).exp()
            } else {
                let d = d2.sqrt();
                clamp((wide - d) / (0.35 * wide).max(1.0) + 0.5) * (0.85 + 0.4 * d2 / (wide * wide))
            };
            rows[row + x] = rows[row + x] + p.c * (share * k);
        }
    }
}

fn smooth(from: &[V], w: usize, h: usize, x: f32, y: f32) -> V {
    let (x0, y0) = (x.floor(), y.floor());
    let (fx, fy) = (x - x0, y - y0);
    let at = |dx: i32, dy: i32| from[(y0 as i32 + dy).clamp(0, h as i32 - 1) as usize * w + (x0 as i32 + dx).clamp(0, w as i32 - 1) as usize];
    at(0, 0).mix(at(1, 0), fx).mix(at(0, 1).mix(at(1, 1), fx), fy)
}

/// Bright light bends towards white instead of stopping at once.
fn shoulder(x: f32) -> f32 {
    let x = x.max(0.0);
    x * (1.0 + x / 16.0) / (1.0 + 0.85 * x)
}

fn screen(x: f32) -> f32 {
    if x <= 0.003_130_8 {
        12.92 * x
    } else {
        1.055 * x.min(1.0).powf(1.0 / 2.4) - 0.055
    }
}
