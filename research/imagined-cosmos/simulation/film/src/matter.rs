//! The 16.7 million points that gravity.py moved, as light.
//!
//! Between two saved moments a point follows a smooth curve through the four nearest ones, in the time that structure itself keeps (the growing mode). Every point gives the same light, so what looks bright is where matter is. Its colour is the density around it.

use crate::light::*;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

/// The box is 24 units wide: one unit is 10 Mpc/h.
pub const BOX: f32 = 24.0;
const MESH: usize = 256;
const BAND: usize = 24;
const PIECE: usize = 1 << 16;

struct Shot {
    at: Vec<[u16; 3]>,
    thick: Vec<u8>,
}

pub struct Universe {
    folder: PathBuf,
    /// Redshift and growing mode of every saved moment, the earliest first.
    times: Vec<(f32, f32)>,
    kept: Vec<(usize, Shot)>,
}

#[derive(Clone, Copy)]
struct Grain {
    x: f32,
    y: f32,
    s: f32,
    light: f32,
    thick: f32,
}

fn crew() -> usize {
    std::thread::available_parallelism().map_or(4, |n| n.get())
}

pub fn share(n: usize, job: impl Fn(usize) + Sync) {
    let next = AtomicUsize::new(0);
    std::thread::scope(|s| {
        for _ in 0..crew() {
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

fn read(path: &Path) -> Vec<[u16; 3]> {
    let raw = std::fs::read(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let head = 10 + u16::from_le_bytes([raw[8], raw[9]]) as usize;
    assert!(raw[..head].windows(3).any(|w| w == b"<u2"), "{} doesn't hold 16-bit places", path.display());
    raw[head..].chunks_exact(6).map(|c| std::array::from_fn(|i| u16::from_le_bytes([c[2 * i], c[2 * i + 1]]))).collect()
}

/// How much matter is around each point, against the mean, in steps of an eighth of a doubling.
fn thickness(at: &[[u16; 3]]) -> Vec<u8> {
    const SHIFT: u32 = 16 - MESH.trailing_zeros();
    let cell = |p: [u16; 3], d: [usize; 3]| {
        let i: [usize; 3] = std::array::from_fn(|k| ((p[k] >> SHIFT) as usize + d[k]) % MESH);
        (i[0] * MESH + i[1]) * MESH + i[2]
    };
    let part = |p: [u16; 3]| p.map(|x| (x & ((1 << SHIFT) - 1)) as f32 / (1u32 << SHIFT) as f32);
    let corners: [[usize; 3]; 8] = std::array::from_fn(|c| [c & 1, c >> 1 & 1, c >> 2 & 1]);
    let weigh = |f: [f32; 3], c: [usize; 3]| (0..3).map(|k| if c[k] == 1 { f[k] } else { 1.0 - f[k] }).product::<f32>();
    let mut mesh = vec![0f32; MESH * MESH * MESH];
    for &p in at {
        let f = part(p);
        for c in corners {
            mesh[cell(p, c)] += weigh(f, c);
        }
    }
    let mean = at.len() as f32 / mesh.len() as f32;
    let mut out = vec![0u8; at.len()];
    let rows: Vec<Mutex<&mut [u8]>> = out.chunks_mut(PIECE).map(Mutex::new).collect();
    share(rows.len(), |i| {
        for (o, &p) in rows[i].lock().unwrap().iter_mut().zip(&at[i * PIECE..]) {
            let f = part(p);
            let rho: f32 = corners.iter().map(|&c| mesh[cell(p, c)] * weigh(f, c)).sum::<f32>() / mean;
            *o = (32.0 + 16.0 * rho.max(0.02).log2()).clamp(0.0, 255.0) as u8;
        }
    });
    drop(rows);
    out
}

/// From the empty places to the crowded ones: deep blue, violet, orange, white.
fn colour(thick: f32) -> V {
    const STEPS: [(f32, V); 7] = [
        (0.0, V(0.014, 0.040, 0.20)),
        (24.0, V(0.030, 0.085, 0.40)),
        (40.0, V(0.150, 0.170, 0.86)),
        (62.0, V(0.40, 0.17, 0.78)),
        (100.0, V(0.90, 0.29, 0.32)),
        (142.0, V(1.0, 0.56, 0.22)),
        (200.0, V(1.0, 0.86, 0.66)),
    ];
    let i = STEPS.iter().rposition(|s| s.0 <= thick).unwrap_or(0).min(STEPS.len() - 2);
    let ((a, p), (b, q)) = (STEPS[i], STEPS[i + 1]);
    p.mix(q, clamp((thick - a) / (b - a)))
}

/// Which part of the picture the points may touch, and where the ball of matter is.
pub struct View {
    pub middle: V,
    pub radius: f32,
    pub from: f32,
    pub to: f32,
    pub light: f32,
}

impl Universe {
    pub fn open(folder: &Path, times: Vec<(f32, f32)>) -> Self {
        Universe { folder: folder.into(), times, kept: Vec::new() }
    }

    fn shot(&mut self, i: usize) -> usize {
        if let Some(k) = self.kept.iter().position(|s| s.0 == i) {
            return k;
        }
        let at = read(&self.folder.join(format!("z{:05.2}.npy", self.times[i].0)));
        let thick = thickness(&at);
        self.kept.push((i, Shot { at, thick }));
        self.kept.len() - 1
    }

    /// Adds the light of all points at growing mode `grow` to `film`.
    pub fn shine(&mut self, grow: f32, cam: &Camera, view: &View, film: &mut Film) {
        let n = self.times.len();
        let i = self.times.iter().rposition(|t| t.1 <= grow).unwrap_or(0).min(n - 2);
        let need = [i.saturating_sub(1), i, i + 1, (i + 2).min(n - 1)];
        self.kept.retain(|s| need.contains(&s.0));
        let at = need.map(|j| self.shot(j));
        let g = need.map(|j| self.times[j].1);
        let (h0, h1, h2) = (g[1] - g[0], g[2] - g[1], g[3] - g[2]);
        let u = clamp((grow - g[1]) / h1);
        let (b10, b01, b11) = (u * (1.0 - u) * (1.0 - u), u * u * (3.0 - 2.0 * u), u * u * (u - 1.0));
        // The speeds at the two ends, in terms of the three moves between four moments.
        let start = if h0 > 0.0 { (h1 * h1 / h0 / (h0 + h1), h0 / (h0 + h1)) } else { (0.0, 1.0) };
        let end = if h2 > 0.0 { (h2 / (h1 + h2), h1 * h1 / h2 / (h1 + h2)) } else { (1.0, 0.0) };
        let k = [b10 * start.0, b01 + b10 * start.1 + b11 * end.0, b11 * end.1].map(|x| x * BOX / 65536.0);
        let shots = at.map(|j| &self.kept[j].1);
        let count = shots[1].at.len();
        let (w, h) = (film.w, film.h);
        let bands = h.div_ceil(BAND);
        let drawn: Vec<Mutex<Vec<Vec<Grain>>>> = (0..count.div_ceil(PIECE)).map(|_| Mutex::new(Vec::new())).collect();
        let (left, right) = (view.from * w as f32, view.to * w as f32);
        let beside = 0.5 * BOX / (count as f32).cbrt() * (1.0 - ease((grow / self.times[n - 1].1 - 0.10) / 0.45));
        let bright = view.light * cam.fine * cam.fine;
        share(drawn.len(), |piece| {
            let mut out: Vec<Vec<Grain>> = vec![Vec::with_capacity(PIECE / bands * 2); bands];
            for j in piece * PIECE..((piece + 1) * PIECE).min(count) {
                let p: [[u16; 3]; 4] = shots.map(|s| s.at[j]);
                let place: [f32; 3] = std::array::from_fn(|c| {
                    let step = |a: u16, b: u16| b.wrapping_sub(a) as i16 as f32;
                    let x = p[1][c] as f32 * (BOX / 65536.0) + k[0] * step(p[0][c], p[1][c]) + k[1] * step(p[1][c], p[2][c]) + k[2] * step(p[2][c], p[3][c]);
                    // The box repeats itself: take the copy nearest to the middle of the view.
                    let d = x - [view.middle.0, view.middle.1, view.middle.2][c];
                    d - (d / BOX).round() * BOX
                });
                // The points began on a grid. The eye finds it at once, so each is drawn a little beside its place, by less than the way to its neighbour, until gravity has moved it.
                let mut dice = Dice::new(j as u64);
                let d = V(place[0], place[1], place[2]) + V(dice.around(1.0), dice.around(1.0), dice.around(1.0)) * beside;
                let out_there = d.len() / view.radius;
                if out_there >= 1.0 {
                    continue;
                }
                let q = d + view.middle - cam.eye;
                let far = q.dot(cam.ahead);
                if far < 0.25 {
                    continue;
                }
                let (x, y) = (cam.middle.0 + q.dot(cam.right) * cam.zoom / far, cam.middle.1 - q.dot(cam.up) * cam.zoom / far);
                if x < left || x >= right || y < -4.0 || y >= h as f32 + 4.0 {
                    continue;
                }
                let blur = cam.lens * cam.zoom * (1.0 / far - 1.0 / cam.focus);
                let s = (blur * blur + 0.42).sqrt().min(12.0);
                // Light thins out with the square of the way; the edge of the ball and the nearest points fade.
                let light = bright / (far * far) * ease((1.0 - out_there) / 0.22) * ease((far - 0.25) / 1.1);
                let reach = 2.4 * s;
                let grain = Grain { x, y, s, light, thick: mix(shots[1].thick[j] as f32, shots[2].thick[j] as f32, u) };
                let (a, b) = ((y - reach).max(0.0) as usize / BAND, ((y + reach).max(0.0) as usize / BAND).min(bands - 1));
                for band in &mut out[a.min(bands - 1)..=b] {
                    band.push(grain);
                }
            }
            *drawn[piece].lock().unwrap() = out;
        });
        let drawn: Vec<_> = drawn.into_iter().map(|d| d.into_inner().unwrap()).collect();
        let hues: Vec<V> = (0..256).map(|i| colour(i as f32)).collect();
        let rows: Vec<Mutex<&mut [V]>> = film.light.chunks_mut(BAND * w).map(Mutex::new).collect();
        share(rows.len(), |band| {
            let mut rows = rows[band].lock().unwrap();
            let (top, tall) = ((band * BAND) as f32, rows.len() / w);
            for piece in &drawn {
                for g in &piece[band] {
                    let reach = 2.4 * g.s;
                    let (x0, x1) = ((g.x - reach).ceil().max(left) as usize, (g.x + reach).floor().min(right - 1.0));
                    let (y0, y1) = ((g.y - reach - top).ceil().max(0.0) as usize, (g.y + reach - top).floor().min(tall as f32 - 1.0));
                    if x1 < x0 as f32 || y1 < y0 as f32 {
                        continue;
                    }
                    let (x1, y1) = (x1 as usize, y1 as usize);
                    let fall = -0.5 / (g.s * g.s);
                    let c = hues[g.thick as usize] * (g.light * 0.159_155 / (g.s * g.s));
                    let mut bell = [0f32; 64];
                    let wide = (x1 - x0 + 1).min(64);
                    for (i, b) in bell[..wide].iter_mut().enumerate() {
                        let dx = (x0 + i) as f32 - g.x;
                        *b = (dx * dx * fall).exp();
                    }
                    for y in y0..=y1 {
                        let dy = y as f32 + top - g.y;
                        let c = c * (dy * dy * fall).exp();
                        for (cell, b) in rows[y * w + x0..y * w + x0 + wide].iter_mut().zip(&bell) {
                            *cell = *cell + c * *b;
                        }
                    }
                }
            }
        });
    }
}
