//! "What sets the number?": the dark energy paper as a film. Measurements stay where telescopes found them, 16.7 million points move as gravity moved them, and the rest is a drawing and says so.
//!
//!   film SCENE.bin UNIVERSES WIDTH HEIGHT FPS FROM TO [EVERY] > frames.rgb      the frames from FROM to TO seconds, or one in EVERY, 8 bits for red, green and blue
//!
//! SCENE.bin comes from words.py, and UNIVERSES is the folder that gravity.py filled and tested. A frame depends on its time alone.

#[path = "../../../../agent-configuration/papers/simulation/line-lab/film/src/light.rs"]
#[allow(dead_code)]
mod light;
mod matter;
use light::*;
use matter::{Universe, View};
use std::f32::consts::{PI, TAU};
use std::io::Write;
use std::path::Path;

/// When each scene begins, in seconds, and the end.
const AT: [f32; 11] = [0.0, 16.0, 40.0, 54.0, 70.0, 112.0, 130.0, 158.0, 176.0, 194.0, 212.0];

const PALE: V = V(0.46, 0.66, 1.0);
const VIOLET: V = V(0.42, 0.22, 1.0);
const BLUE: V = V(0.22, 0.68, 1.0);
const GREEN: V = V(0.20, 1.0, 0.42);
const ORANGE: V = V(1.0, 0.34, 0.10);
const GOLD: V = V(1.0, 0.70, 0.30);
const GREY: V = V(0.42, 0.46, 0.55);

struct Said {
    from: f32,
    to: f32,
    x: usize,
    y: usize,
    w: usize,
    h: usize,
    still: bool,
    size: f32,
    color: [f32; 3],
    mask: Vec<u8>,
}

/// Words as points of light, in heights of a line, and how wide they are.
struct Written {
    wide: f32,
    points: Vec<(f32, f32)>,
}

/// Rows of numbers from words.py.
struct Table {
    wide: usize,
    cells: Vec<f32>,
}

impl Table {
    fn rows(&self) -> std::slice::ChunksExact<'_, f32> {
        self.cells.chunks_exact(self.wide)
    }
    fn len(&self) -> usize {
        self.cells.len() / self.wide
    }
    fn row(&self, i: usize) -> &[f32] {
        &self.cells[i * self.wide..(i + 1) * self.wide]
    }
    /// Column `y` where column 0 is `x`; the rows are in the order of column 0, up or down.
    fn at(&self, x: f32, y: usize) -> f32 {
        let up = self.row(0)[0] < self.row(self.len() - 1)[0];
        let i = self.rows().position(|r| if up { r[0] >= x } else { r[0] <= x }).unwrap_or(self.len() - 1).max(1);
        let (a, b) = (self.row(i - 1), self.row(i));
        mix(a[y], b[y], clamp((x - a[0]) / (b[0] - a[0])))
    }
}

struct Reader(std::io::BufReader<std::fs::File>);
impl Reader {
    fn take(&mut self, n: usize) -> Vec<u8> {
        let mut out = vec![0; n];
        std::io::Read::read_exact(&mut self.0, &mut out).expect("the scene file ends too early");
        out
    }
    fn n(&mut self) -> usize {
        self.f().to_bits() as usize
    }
    fn f(&mut self) -> f32 {
        self.many(1)[0]
    }
    fn many(&mut self, n: usize) -> Vec<f32> {
        self.take(4 * n).chunks_exact(4).map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect()
    }
}

struct Scene {
    wide: bool,
    fine: f32,
    said: Vec<Said>,
    written: Vec<Written>,
    stars: Table,
    with_dark: Table,
    star_bins: Table,
    ruler: Table,
    rising: [Table; 2],
    stones: Table,
    stones_without: Table,
    clock: [Table; 2],
    growth: Table,
    worlds: Table,
    ideas: Table,
    sky: Table,
    far: Vec<(V, f32, f32)>,
    net: Vec<(V, V)>,
    universe: [Universe; 2],
}

/// The edges of a ball of triangles.
fn ball(times: usize) -> Vec<(V, V)> {
    let g = (1.0 + 5f32.sqrt()) / 2.0;
    let corners: Vec<V> = [(1.0, g), (-1.0, g), (1.0, -g), (-1.0, -g)].iter().flat_map(|&(a, b)| [V(0.0, a, b), V(a, b, 0.0), V(b, 0.0, a)].map(V::unit)).collect();
    let near = |a: V, b: V| (a - b).len() < 1.1;
    let mut faces = Vec::new();
    for i in 0..12 {
        for j in i + 1..12 {
            for k in j + 1..12 {
                if near(corners[i], corners[j]) && near(corners[j], corners[k]) && near(corners[i], corners[k]) {
                    faces.push([corners[i], corners[j], corners[k]]);
                }
            }
        }
    }
    for _ in 0..times {
        faces = faces.into_iter().flat_map(|[a, b, c]| {
            let (d, e, f) = ((a + b).unit(), (b + c).unit(), (c + a).unit());
            [[a, d, f], [d, b, e], [f, e, c], [d, e, f]]
        }).collect();
    }
    // Two faces share an edge: keep it once.
    let mut edges: Vec<(V, V)> = faces.iter().flat_map(|&[a, b, c]| [(a, b), (b, c), (c, a)]).map(|(p, q)| if (p.0, p.1, p.2) < (q.0, q.1, q.2) { (p, q) } else { (q, p) }).collect();
    let key = |e: &(V, V)| [e.0 .0, e.0 .1, e.0 .2, e.1 .0, e.1 .1, e.1 .2].map(|x| (x * 1e4).round() as i32);
    edges.sort_by_key(key);
    edges.dedup_by_key(|e| key(e));
    edges
}

impl Scene {
    fn new(file: &str, universes: &Path, w: usize, h: usize) -> Self {
        let mut r = Reader(std::io::BufReader::new(std::fs::File::open(file).expect("the scene file")));
        let said = (0..r.n()).map(|_| {
            let (from, to) = (r.f(), r.f());
            let (x, y, w, h, still, size) = (r.n(), r.n(), r.n(), r.n(), r.n() == 1, r.f());
            let color = [r.f(), r.f(), r.f()];
            Said { from, to, x, y, w, h, still, size, color, mask: r.take(w * h) }
        }).collect();
        let written = (0..r.n()).map(|_| {
            let (n, wide) = (r.n(), r.f());
            Written { wide, points: r.many(2 * n).chunks_exact(2).map(|c| (c[0], c[1])).collect() }
        }).collect();
        let mut tables: Vec<Table> = (0..r.n()).map(|_| {
            let (rows, wide) = (r.n(), r.n());
            Table { wide, cells: r.many(rows * wide) }
        }).collect();
        let mut next = || tables.remove(0);
        let (stars, with_dark, star_bins, ruler, rising, stones, stones_without, clock) = (next(), next(), next(), next(), [next(), next()], next(), next(), [next(), next()]);
        let (growth, worlds, ideas, sky) = (next(), next(), next(), next());
        let times = |c: &Table| c.rows().skip(1).map(|r| (r[0], r[2])).collect::<Vec<_>>();
        let universe = [Universe::open(&universes.join("constant"), times(&clock[0])), Universe::open(&universes.join("octic"), times(&clock[1]))];
        let mut dice = Dice::new(5);
        let far = (0..1800).map(|_| (dice.on_ball() * 60.0, 0.02 + dice.one().powi(9), dice.one() * TAU)).collect();
        let wide = w > h;
        Scene { wide, fine: if wide { h as f32 / 1080.0 } else { w as f32 / 1080.0 }, said, written, stars, with_dark, star_bins, ruler, rising, stones, stones_without, clock, growth, worlds, ideas, sky, far, net: ball(2), universe }
    }

    /// A camera at `far` from `at`. `wide` units of width fit the part of the picture beside the text.
    #[allow(clippy::too_many_arguments)]
    fn look(&self, film: &Film, at: V, yaw: f32, lift: f32, far: f32, wide: f32, lens: f32, middle: Option<(f32, f32)>) -> Camera {
        let eye = at + V(yaw.sin() * lift.cos(), lift.sin(), yaw.cos() * lift.cos()) * far;
        let (room, spot) = if self.wide { (1180.0, middle.unwrap_or((0.655, 0.5))) } else { (980.0, (middle.map_or(0.5, |m| m.0), 0.36)) };
        Camera::look(eye, at, room / wide * far * self.fine, (spot.0 * film.w as f32, spot.1 * film.h as f32), at, lens, self.fine)
    }

    /// Words inside the picture. They face the camera.
    fn label(&self, cam: &Camera, words: usize, at: V, high: f32, color: V, show: f32) -> Part<'_> {
        let (words, right, up) = (&self.written[words], cam.right, cam.up);
        Box::new(move |pen| {
            if show > 0.001 {
                for (x, y) in &words.points {
                    pen.dot(at + right * ((x - words.wide / 2.0) * high) + up * (y * high), 0.002, color * (high * high * 13.0 * show));
                }
            }
        })
    }

    fn stars_behind<'a>(&'a self, parts: &mut Vec<Part<'a>>, eye: V, t: f32, show: f32) {
        for some in self.far.chunks(300) {
            parts.push(Box::new(move |pen| {
                for (p, bright, phase) in some {
                    pen.star(eye + *p, V(0.8, 0.88, 1.0) * (4.0 * bright * show * (0.8 + 0.2 * (t * 1.3 + phase * 7.0).sin())));
                }
            }));
        }
    }

    /// Two stones that start with the same speed. With dark energy they part faster and faster.
    fn two_stones<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease(t / 1.6) * (1.0 - ease((t - 15.2) / 0.8));
        let gone = 24.0 * ease((t - 1.0) / 26.0) / ease(14.5 / 26.0);                      // billion years from now on
        let cam = self.look(film, V(0.0, 0.0, 0.0), -0.35 + 0.035 * t, 0.16, 16.0, 11.6, 0.03, None);
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, cam.eye, t, show);
        let half = 1.05;
        let without = ease((t - 5.6) / 1.2);
        for (table, up, color, k) in [(&self.stones, 0.55, BLUE, 1.0), (&self.stones_without, -1.05, ORANGE, without)] {
            let to = table.at(gone, 1);
            for side in [-1.0f32, 1.0] {
                let at = move |years: f32| V(side * half * table.at(years, 1), up, 0.0);
                parts.push(Box::new(move |pen| {
                    // One mark for every two billion years: marks that grow apart are speed.
                    for i in 0..=(gone / 2.0) as usize {
                        let p = at(i as f32 * 2.0);
                        pen.dot(p, 0.035, color * (9.0 * show * k));
                        pen.thread(6, |u| p + V(0.0, 0.14 * (u - 0.5), 0.0), 0.004, color, |_| 0.35 * show * k);
                    }
                    pen.thread(60, |u| at(gone * u), 0.004, color, |u| (0.10 + 0.5 * u * u) * show * k);
                }));
                stone(&mut parts, V(side * half * to, up, 0.0), 0.33, cam.eye, t, if side < 0.0 { 3 } else { 4 }, color, show * k);
            }
        }
        parts.push(self.label(&cam, 2, V(0.0, 1.35, 0.0), 0.30, BLUE, show * ease((t - 10.6) / 1.0)));
        parts.push(self.label(&cam, 14, V(0.0, -1.85, 0.0), 0.30, ORANGE, show * without));
        film.expose(&cam, &parts);
    }

    /// 1,543 exploding stars where they were seen, and then in a diagram: how far away against how faint.
    fn exploding<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 16.0) / 1.0) * (1.0 - ease((t - 39.2) / 0.8));
        let flat = ease((t - 27.2) / 2.6);
        let yaw = mix(0.5 + 0.085 * (t - 16.0), 0.0, flat);
        let far = mix(mix(5.0, 21.0, ease((t - 16.5) / 9.0)), 17.0, flat);
        let cam = self.look(film, V(0.0, 0.0, 0.0), yaw + flat * 0.05 * ((t - 30.0) * 0.25).sin(), mix(0.32, 0.03, flat), far, mix(far * 0.72, 11.2, flat), 0.02, None);
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, cam.eye, t, show * 0.5 * (1.0 - flat));
        const REACH: f32 = 6.6;
        let across = |z: f32| 9.4 * ((z / 0.01).ln() / 230f32.ln() - 0.5);
        let faint = |m: f32| -1.5 + 3.4 * m;
        for (piece, some) in self.stars.cells.chunks(self.stars.wide * 120).enumerate() {
            parts.push(Box::new(move |pen| {
                for (i, r) in some.chunks_exact(self.stars.wide).enumerate() {
                    let when = 17.2 + 8.0 * (r[4] / 1.3).powf(0.5);
                    if t < when {
                        continue;
                    }
                    let old = t - when;
                    let there = V(r[0], r[1], r[2]) * (r[4] * REACH);
                    let shown = r[3] > 0.01;
                    let k = ease((flat * 1.5 - 0.5 * ((piece * 120 + i) % 97) as f32 / 97.0).min(1.0));
                    let p = there.mix(V(across(r[3].max(0.01)), faint(r[5]), 0.0), k);
                    // Its own error decides how much it says, and so how bright it is in the diagram.
                    let sure = (0.15 / r[6]).powi(2).min(1.6);
                    let light = (1.0 + 26.0 * (-old * 3.2).exp()) * mix(1.0, if shown { 0.55 * sure } else { 0.0 }, k);
                    pen.dot(p, 0.012, V(0.72, 0.84, 1.0).mix(GREEN, 0.55 * k) * (2.6 * show * light));
                }
            }));
        }
        let earth = show * (1.0 - flat);
        parts.push(Box::new(move |pen| {
            pen.dot(V(0.0, 0.0, 0.0), 0.05, BLUE * (40.0 * earth));
            // Spheres of one, two and three gigaparsecs (z is the way into the picture).
            for (i, r) in [0.25f32, 0.5, 0.75, 1.0].into_iter().enumerate() {
                let on = earth * ease((t - 18.0 - i as f32 * 1.2) / 1.5);
                pen.thread(120, |u| V((u * TAU).cos(), 0.0, (u * TAU).sin()) * (r * REACH), 0.004, PALE, |_| 0.05 * on);
            }
        }));
        parts.push(self.label(&cam, 0, V(0.0, -0.62, 0.0), 0.24, BLUE, earth * (1.0 - ease((t - 21.0) / 1.5))));
        // The diagram.
        let line = ease((t - 29.4) / 1.4) * show;
        let curve = ease((t - 33.8) / 2.2);
        parts.push(Box::new(move |pen| {
            pen.thread(80, |u| V(mix(-4.7, 4.9, u), faint(0.0), 0.0), 0.007, ORANGE, |u| 1.5 * line * ease((line * 1.3 - u) / 0.3));
            pen.thread(120, |u| { let z = 0.01 * 230f32.powf(u); V(across(z), faint(self.with_dark.at(z, 1)), 0.0) }, 0.008, BLUE, |u| 1.9 * show * ease((curve * 1.25 - u) / 0.25));
            for (i, b) in self.star_bins.rows().enumerate() {
                let on = show * ease((t - 31.2 - 0.12 * i as f32) / 0.5);
                let (x, y) = (across(b[0]), faint(b[1]));
                pen.dot(V(x, y, 0.02), 0.06, V(1.0, 1.0, 1.0) * (34.0 * on));
                pen.thread(20, |u| V(x, y + 3.4 * b[2] * (2.0 * u - 1.0), 0.02), 0.008, V(1.0, 1.0, 1.0), |_| 1.6 * on);
            }
        }));
        parts.push(self.label(&cam, 1, V(3.4, faint(0.0) - 0.38, 0.0), 0.30, ORANGE, line));
        parts.push(self.label(&cam, 2, V(2.0, faint(0.62), 0.0), 0.30, BLUE, show * curve));
        parts.push(self.label(&cam, 3, V(3.9, -3.3, 0.0), 0.28, GREY, line));
        parts.push(self.label(&cam, 4, V(-4.1, 2.6, 0.0), 0.28, GREY, line));
        film.expose(&cam, &parts);
    }

    /// The length that sound left among the galaxies, and thirteen distances measured with it.
    fn ruler<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 40.0) / 0.9) * (1.0 - ease((t - 53.3) / 0.7));
        let flat = ease((t - 45.6) / 1.6);
        let mut parts: Vec<Part> = Vec::new();
        let rings = show * (1.0 - flat);
        let cam = self.look(film, V(0.0, 0.0, 0.0), mix(0.4 + 0.05 * (t - 40.0), 0.0, flat), mix(0.3, 0.02, flat), 17.0, mix(11.5, 11.0, flat), mix(0.10, 0.02, flat), None);
        self.stars_behind(&mut parts, cam.eye, t, show * 0.6);
        for i in 0..11u64 {
            if rings <= 0.001 {
                break;
            }
            parts.push(Box::new(move |pen| {
                let mut dice = Dice::new(60 + i);
                let at = if i == 0 { V(0.0, 0.0, 0.6) } else { V(dice.around(5.4), dice.around(3.2), dice.around(4.5) - 1.0) };
                let grown = ease((t - 40.3 - 0.25 * i as f32) / 2.6);
                let r = 1.75 * grown;
                let main = if i == 0 { 1.0 } else { 0.38 };
                for _ in 0..700 {
                    let p = at + dice.on_ball() * (0.30 * dice.one().powi(2));
                    pen.dot(p, 0.004, GOLD * (0.5 * rings * main));
                }
                for _ in 0..5200 {
                    let (d, off) = (dice.on_ball(), dice.around(1.0) * dice.one());
                    pen.dot(at + d * (r + 0.13 * off), 0.004, PALE * (0.16 * rings * main));
                }
                if i == 0 {
                    pen.thread(60, |u| at + V(0.9, 0.43, 0.0).unit() * (r * u), 0.012, GREEN, |_| 2.0 * rings * ease((t - 42.6) / 0.8));
                }
            }));
        }
        let on = show * flat;
        let (across, high) = (|z: f32| 9.6 * (z / 2.5 - 0.5), |ratio: f32| 46.0 * (ratio - 1.0));
        parts.push(Box::new(move |pen| {
            pen.thread(80, |u| V(mix(-4.8, 4.9, u), 0.0, 0.0), 0.007, BLUE, |u| 1.5 * on * ease((flat * 1.3 - u) / 0.3));
            let second = on * ease((t - 48.8) / 1.2);
            for table in &self.rising {
                pen.thread(100, |u| { let z = mix(0.12, 2.45, u); V(across(z), high(table.at(z, 1)), 0.0) }, 0.007, VIOLET, |_| 1.7 * second);
            }
            for (i, r) in self.ruler.rows().enumerate() {
                let k = on * ease((t - 46.9 - 0.14 * i as f32) / 0.5);
                let x = across(r[0]) + 0.07 * (r[3] - 0.5);
                pen.dot(V(x, high(r[1]), 0.02), 0.06, V(1.0, 1.0, 1.0) * (30.0 * k));
                pen.thread(30, |u| V(x, high(r[1]) + 46.0 * r[2] * (2.0 * u - 1.0), 0.02), 0.008, GREEN, |_| 1.4 * k);
            }
        }));
        parts.push(self.label(&cam, 5, V(2.75, -0.42, 0.0), 0.29, BLUE, on * ease((t - 48.8) / 1.2)));
        parts.push(self.label(&cam, 6, V(2.6, 1.55, 0.0), 0.29, VIOLET, on * ease((t - 49.2) / 1.2)));
        parts.push(self.label(&cam, 3, V(3.9, -3.0, 0.0), 0.28, GREY, on));
        film.expose(&cam, &parts);
    }

    /// The microwave sky, first from where we are, then from outside.
    fn oldest_light<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 54.0) / 1.4) * (1.0 - ease((t - 69.4) / 2.2));
        let out = ease((t - 59.0) / 6.0);
        let shrink = 1.0 - 0.25 * ease((t - 68.6) / 3.0);
        let far = mix(0.02, 30.0, out);
        let turn = 0.6 + 0.06 * (t - 54.0);
        let mut cam = self.look(film, V(0.0, 0.0, 0.0), turn, 0.22 * out + 0.05, far.max(0.02), 1.0, 0.0, None);
        // From inside, a wide lens; from outside, the whole ball.
        cam.zoom = mix(0.0, 1180.0 / 29.0 * 30.0, out).max(780.0) * self.fine;
        cam.focus = 1e6;
        let mut parts: Vec<Part> = Vec::new();
        for some in self.sky.cells.chunks(4 * 6000) {
            let (eye, ahead) = (cam.eye, cam.ahead);
            parts.push(Box::new(move |pen| {
                for r in some.chunks_exact(4) {
                    let d = V(r[0], r[1], r[2]);
                    let p = d * (11.0 * shrink);
                    // Outside, the near half is what one sees; the far half shines through faintly.
                    let side = -d.dot(ahead);
                    let near = 1.0 - ease(far / 6.0) + ease((far - 12.5) / 6.0);
                    let beyond = 1.0 - 0.92 * ease((far - 6.0) / 12.0);
                    let front = mix(beyond, near, ease(0.5 + 2.2 * side)) * mix(1.0, 0.04 + 1.1 * side.abs(), ease((far - 9.0) / 10.0));
                    let heat = (r[3] / 0.18).clamp(-1.0, 1.0);
                    let c = if heat < 0.0 { V(0.10, 0.15, 0.52).mix(V(0.10, 0.52, 1.0), -heat) } else { V(0.10, 0.15, 0.52).mix(V(1.0, 0.42, 0.12), heat) };
                    let way = (p - eye).len();
                    pen.dot(p, 0.030, c * (show * front * 27.0 / (0.35 + way * way / 121.0) * (0.55 + 0.9 * heat.abs())));
                }
            }));
        }
        film.expose(&cam, &parts);
    }

    /// The two universes of gravity.py.
    fn matter(&mut self, film: &mut Film, t: f32) {
        let x = if t < 96.5 { 1.0 - (1.0 - clamp((t - 71.0) / 23.0)).powf(1.5) } else { 0.45 + 0.55 * ease((t - 98.0) / 7.0) };
        let z = 21f32.powf(1.0 - x) - 1.0;
        let grow = |clock: &Table| {
            // Between two saved moments, the growing mode follows ln(1+z) almost as a straight line.
            let i = clock.rows().position(|r| r[0] <= z).unwrap_or(clock.len() - 1).max(2);
            let (a, b) = (clock.row(i - 1), clock.row(i));
            let k = clamp(((1.0 + z) / (1.0 + a[0])).ln() / ((1.0 + b[0]) / (1.0 + a[0])).ln());
            (a[2].ln() * (1.0 - k) + b[2].ln() * k).exp()
        };
        let grow = [grow(&self.clock[0]), grow(&self.clock[1])];
        // The box repeats itself, so the ball of matter that is drawn moves with the camera when it flies.
        if t < 96.5 {
            let show = ease((t - 69.6) / 2.4) * (1.0 - ease((t - 95.6) / 0.9));
            let into = ease((t - 73.0) / 9.5);
            let fly = (t - 73.0).max(0.0);
            let path = V(3.0 + 0.55 * fly * into, 2.0 + 0.9 * (0.10 * fly).sin(), 1.0 - 0.25 * fly * into);
            let yaw = 0.6 + 0.06 * (t - 54.0);
            let far = mix(30.0, 8.6, into);
            let mut cam = self.look(film, path, yaw, 0.27 - 0.10 * into, far, mix(26.0, 15.0, into), mix(0.0, 0.010, into), if self.wide { Some((mix(0.655, 0.56, into), 0.5)) } else { None });
            cam.focus = far * 0.92;
            let light = 1.9 * show * mix(3.0, 1.0, into) * mix(1.0, 0.8, x);
            self.universe[0].shine(grow[0], &cam, &View { middle: path, radius: 11.9, from: 0.0, to: 1.0, light }, film);
        } else {
            let show = ease((t - 96.6) / 1.2) * (1.0 - ease((t - 111.2) / 0.8));
            for side in 0..2 {
                let mut cam = self.look(film, V(9.0, 3.0, 5.0), 1.1 + 0.05 * (t - 97.0), 0.2, 30.0, if self.wide { 47.0 } else { 52.0 }, 0.0, Some(if self.wide { ([0.50, 0.815][side], 0.46) } else { ([0.26, 0.74][side], 0.36) }));
                cam.focus = 1e6;
                let view = if self.wide { [(0.33, 0.6575), (0.6575, 1.0)][side] } else { [(0.0, 0.5), (0.5, 1.0)][side] };
                self.universe[side].shine(grow[side], &cam, &View { middle: V(9.0, 3.0, 5.0), radius: 11.9, from: view.0, to: view.1, light: 1.5 * show * if self.wide { 1.0 } else { 1.6 } }, film);
            }
        }
    }

    /// From the natural guess to the measured weight of empty space: 123 divisions by ten.
    fn hundred_and_twenty_three<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 112.0) / 1.2) * (1.0 - ease((t - 129.2) / 0.8));
        let x = clamp((t - 117.8) / 6.2);
        let ring = 123.0 * x;
        let gap = 1.55;
        let rock = 0.05 * (t * 0.6).sin();
        let eye = V(0.35 * (t * 0.5).sin(), 0.25 * (t * 0.37).cos(), 8.4 - ring * gap);
        let mut cam = self.look(film, V(0.0, 0.0, 0.0), 0.0, 0.0, 10.0, 8.6, 0.02, None);
        let aim = Camera::look(eye, eye + V(rock, 0.02, -1.0), cam.zoom, cam.middle, eye + V(0.0, 0.0, -9.0), 0.02, self.fine);
        cam = aim;
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, cam.eye, t, show * 0.6);
        let first = (ring - 7.0).max(0.0) as usize;
        for i in first..(first + 60).min(124) {
            let z = -(i as f32) * gap;
            let hue = ORANGE.mix(VIOLET, clamp(i as f32 / 62.0)).mix(BLUE, clamp(i as f32 / 62.0 - 1.0));
            // Inside each ring, as much light as is left: ten times less can't be shown, so the light falls to nothing within a few rings.
            let near = 1.0 / (1.0 + 0.004 * (eye.2 - z).powi(2));
            parts.push(Box::new(move |pen| {
                let mark = if i % 10 == 0 { 2.0 } else { 1.0 };
                pen.thread(150, |u| V((u * TAU).cos(), (u * TAU).sin(), 0.0) * 2.5 + V(0.0, 0.0, z), 0.010, hue, |u| show * mark * near * (0.55 + 0.4 * bump((u - 0.13 * t - 0.07 * i as f32).rem_euclid(1.0) - 0.5, 0.12)));
                if i < 5 {
                    let mut dice = Dice::new(500 + i as u64);
                    for _ in 0..(16000 / 10usize.pow(i as u32)) {
                        let (a, r) = (dice.one() * TAU + 0.1 * t, 2.4 * dice.one().sqrt());
                        pen.dot(V(a.cos() * r, a.sin() * r, z + dice.around(0.7)), 0.004, ORANGE.mix(V(1.0, 0.9, 0.7), dice.one()) * (1.5 * show));
                    }
                }
            }));
        }
        // At the end, a cubic metre with three and a half atoms of hydrogen.
        let end = show * ease((t - 124.0) / 1.0);
        if end > 0.0 {
            let at = V(0.0, 0.0, -123.0 * gap - 0.4);
            let spin = 0.35 + 0.10 * (t - 124.0);
            let turn = move |p: V| at + p.turn(V(0.0, 1.0, 0.0), spin).turn(V(1.0, 0.0, 0.0), 0.32);
            parts.push(Box::new(move |pen| {
                for a in 0..4 {
                    let (p, q) = (if a & 1 == 0 { -1.0 } else { 1.0 }, if a & 2 == 0 { -1.0 } else { 1.0 });
                    for k in 0..3 {
                        pen.thread(30, |u| { let r = 2.0 * u - 1.0; turn([V(r, p, q), V(p, r, q), V(p, q, r)][k] * 1.25) }, 0.010, PALE, |_| 1.2 * end);
                    }
                }
                for (i, p) in [V(-0.55, 0.5, 0.35), V(0.7, -0.35, -0.5), V(-0.1, -0.7, 0.6), V(0.45, 0.72, 0.1)].into_iter().enumerate() {
                    let whole = if i < 3 { 1.0 } else { 0.49 };
                    let p = turn(p + V((t * 0.7 + i as f32).sin(), (t * 0.6 + 2.0 * i as f32).cos(), (t * 0.5 + i as f32).sin()) * 0.12);
                    pen.dot(p, 0.05, GREEN * (150.0 * end * whole));
                    pen.dot(p, 0.20, GREEN * (120.0 * end * whole));
                }
            }));
        }
        film.expose(&cam, &parts);
        if t < 119.5 {
            film.haze(cam.middle, 330.0 * self.fine, ORANGE * (0.34 * show * (1.0 - ease((t - 117.6) / 1.6))));
        }
    }

    /// The 48 ideas around the number none of them explains.
    fn forty_eight<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 130.0) / 1.0) * (1.0 - ease((t - 157.2) / 0.8));
        let cam = self.look(film, V(0.0, 0.0, 0.0), 0.10 * (t - 144.0) * 0.6, 0.42, 18.0, 12.6, 0.05, None);
        let eye = cam.eye;
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, eye, t, show * 0.8);
        parts.push(Box::new(move |pen| {
            pen.dot(V(0.0, 0.0, 0.0), 0.09, GOLD * (190.0 * show));
            pen.dot(V(0.0, 0.0, 0.0), 0.34, GOLD * (150.0 * show * (0.9 + 0.1 * (t * 2.0).sin())));
        }));
        parts.push(self.label(&cam, 15, V(0.0, -0.75, 0.0), 0.30, GOLD, show));
        let when = [135.2, 139.8, 145.8, 152.2];
        let mut seen = [0usize; 4];
        for (i, r) in self.ideas.rows().enumerate() {
            let (group, own) = (r[0] as usize, r[2] > 0.0);
            let a = i as f32 * 2.399_963;
            let far = 2.6 + 3.3 * ((i as f32 + 0.5) / 48.0).sqrt();
            let at = V(a.cos() * far, 0.9 * (a * 1.7).sin() + 0.1 * (t * 0.8 + a).sin(), a.sin() * far);
            let turn = seen[group] as f32;
            seen[group] += 1;
            let told = ease((t - when[group] - turn * [0.06, 0.09, 0.22, 0.2][group]) / 0.5);
            let hue = PALE.mix([GREY * 0.7, VIOLET, ORANGE, GREEN][group], told);
            let come = show * ease((t - 130.3 - i as f32 * 0.05) / 0.7);
            let light = come * mix(1.0, [0.45, 1.25, 1.35, 1.1][group], told);
            stone(&mut parts, at, if own { 0.30 } else { 0.21 }, eye, t, 100 + i as u64, hue, light);
            parts.push(Box::new(move |pen| {
                let mut dice = Dice::new(4000 + i as u64);
                let head = ease((t - 131.6 - i as f32 * 0.05) / 1.4);
                match group {
                    // Sorted, not tested: a dotted way that nobody has walked.
                    0 => pen.thread(90, |u| at.mix(V(0.0, 0.0, 0.0), 0.92 * u), 0.004, hue, |u| light * 0.35 * if (u * 14.0).fract() < 0.35 { 1.0 } else { 0.0 } * ease((head - u) / 0.1)),
                    // The number goes in by hand: it comes from outside, through the idea.
                    1 => {
                        let hand = at.unit() * 13.0 + V(0.0, 5.0 + 3.0 * dice.one(), 0.0);
                        for _ in 0..3 {
                            let side = dice.on_ball() * 0.08;
                            pen.thread(60, |u| at.mix(V(0.0, 0.0, 0.0), 0.95 * u) + side * (PI * u).sin(), 0.004, hue, |u| light * (0.13 + 0.4 * told * pulse(u, t * 0.5 + i as f32 * 0.13)) * ease((head - u) / 0.1));
                            pen.thread(60, |u| hand.mix(at, u) + side * (PI * u).sin(), 0.005, GOLD, |u| come * told * (0.05 + 1.1 * pulse(u, t * 0.5 + i as f32 * 0.13)) * ease(u / 0.5));
                        }
                    }
                    // It says something that can be checked, and it's wrong: the way bends off and breaks.
                    2 => {
                        for _ in 0..5 {
                            let (d, late) = (dice.on_ball(), dice.one());
                            let miss = at * 0.18 + V(d.0, d.1 + 1.6, d.2) * 0.95;
                            pen.thread(60, |u| at.mix(V(0.0, 0.0, 0.0), u).mix(at.mix(miss, u), told * u), 0.004, hue, |u| light * ease((head - u) / 0.1) * mix(0.14, 0.75 * (1.0 - u).powf(0.6), told) * (0.6 + 0.7 * pulse(u, t * 0.6 + late)));
                        }
                    }
                    _ => pen.thread(90, |u| at.mix(V(0.0, 0.0, 0.0), 0.8 * u), 0.006, hue, |u| light * (0.10 + 0.5 * told * (0.5 + 0.5 * (t * 3.0).sin()) * (1.0 - u)) * ease((head - u) / 0.1)),
                }
            }));
        }
        film.expose(&cam, &parts);
    }

    /// Our own idea: two worlds of quantum pieces with one start, and strengths one and two.
    fn two_worlds<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 158.0) / 1.0) * (1.0 - ease((t - 175.2) / 0.8));
        let split = ease((t - 168.4) / 1.4);
        let cam = self.look(film, V(0.0, 0.0, 0.0), 0.15 * (t * 0.2).sin(), 0.12, 18.0, 12.4, 0.03, None);
        let eye = cam.eye;
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, eye, t, show * 0.8);
        let time = 1.9 * ease((t - 169.6) / 5.4);
        let ends = [self.worlds.at(time, 1), self.worlds.at(time, 2)];
        for side in 0..2 {
            let there = if side == 0 { 1.0 } else { split };
            let at = V([-2.9, 2.9][side] * split, 0.0, 0.0);
            // Three times, six neighbours act together, and space jumps a little.
            let acts: [f32; 3] = std::array::from_fn(|k| t - 163.8 - 1.5 * k as f32);
            let jump: f32 = acts.iter().map(|s| 0.06 * ease(s / 0.5)).sum();
            let r = 0.52 * ends[side] * mix(4.0 * (1.0 + jump), 1.0, split);
            let hue = PALE.mix([BLUE, VIOLET][side], split);
            let turn = move |d: V| d.turn(V(0.2, 0.96, 0.1).unit(), t * 0.14 + side as f32);
            parts.push(Box::new(move |pen| {
                for (i, (a, b)) in self.net.iter().enumerate() {
                    let (a, b) = (turn(*a), turn(*b));
                    let mid = (a + b).unit();
                    let front = mid.dot((eye - at).unit());
                    let born = ease((t - 158.4 - 2.6 * ((i * 37) % 480) as f32 / 480.0) / 0.6);
                    let hit: f32 = acts.iter().enumerate().filter(|(_, s)| **s > 0.0).map(|(k, s)| {
                        let place = [V(-0.35, 0.30, 0.9), V(0.45, -0.1, 0.9), V(-0.05, -0.45, 0.9)][k].unit();
                        1.4 * bump((mid - place).len(), 0.24) * (-s * 1.3).exp()
                    }).sum();
                    let light = show * there * born * (0.16 + 0.42 * clamp(front) + 0.7 * (1.0 - front.abs()).powi(3));
                    pen.thread(8, |u| at + a.mix(b, u).unit() * r, 0.005, hue.mix(GOLD, clamp(hit)), |_| light * (1.0 + 9.0 * hit));
                    pen.dot(at + a * r, 0.018, hue * (light * 3.0));
                }
                // How big it was at each quarter of the time so far.
                for k in 1..8 {
                    let past = time * k as f32 / 8.0;
                    let r = 0.52 * self.worlds.at(past, side + 1);
                    pen.thread(90, |u| at + V((u * TAU).cos() * r, (u * TAU).sin() * r, 0.0), 0.003, hue, |_| 0.16 * show * split * ease(time / 0.4));
                }
            }));
            parts.push(self.label(&cam, 8 + side, at + V(0.0, -3.05, 0.0), 0.30, hue, show * split));
        }
        film.expose(&cam, &parts);
    }

    /// What could decide: how fast structure grew. Then the prediction, locked.
    fn what_decides<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 176.0) / 0.9) * (1.0 - ease((t - 193.3) / 0.7));
        let lock = ease((t - 187.0) / 1.4);
        let cam = self.look(film, V(0.0, 0.0, 0.0), 0.06 * (t * 0.25).sin() + 0.5 * lock, 0.04 + 0.12 * lock, 17.0, 11.2, 0.02, None);
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, cam.eye, t, show * 0.6);
        let on = show * (1.0 - lock);
        // Up and down: percent above or below a constant with Einstein's gravity.
        let (across, high) = (|z: f32| 8.8 * (z / 2.0 - 0.5) - 0.4, |percent: f32| 0.5 + 1.15 * percent);
        let draw = ease((t - 176.8) / 3.0);
        parts.push(Box::new(move |pen| {
            pen.thread(80, |u| V(mix(-4.6, 4.7, u), high(0.0), 0.0), 0.007, BLUE, |u| 1.6 * on * ease((draw * 1.3 - u) / 0.3));
            let k = clamp(draw * 1.4 - 0.4);
            pen.thread(140, |u| { let z = 0.1 + 1.9 * u; V(across(z), high(self.growth.at(z, 1)), 0.0) }, 0.009, VIOLET, |u| 2.2 * on * ease((k * 1.2 - u) / 0.2));
            // A constant with another law of gravity, from the paper. The law has two free numbers: it meets the violet curve where it was fitted, and stays near it at redshift 2.
            for (z, percent) in [(0.35, self.growth.at(0.35, 1)), (0.8, self.growth.at(0.8, 1)), (2.0, 100.0 * (0.758_57 / 0.746_60 - 1.0))] {
                pen.thread(80, |u| V(across(z) + 0.15 * (u * TAU).cos(), high(percent) + 0.15 * (u * TAU).sin(), 0.0), 0.007, GOLD, |_| 1.8 * on * ease((t - 184.5) / 0.6));
            }
        }));
        parts.push(self.label(&cam, 18, V(-3.4, high(0.0) + 0.36, 0.0), 0.29, BLUE, on * ease((t - 177.6) / 1.0)));
        parts.push(self.label(&cam, 10, V(1.7, high(-1.75), 0.0), 0.29, VIOLET, on * ease((t - 179.0) / 1.0)));
        parts.push(self.label(&cam, 12, V(2.6, high(1.6) + 0.42, 0.0), 0.29, GOLD, on * ease((t - 184.5) / 0.6)));
        parts.push(self.label(&cam, 3, V(3.9, -3.35, 0.0), 0.28, GREY, on));
        // The prediction: a light inside a shell that closes, and stays closed until the telescope answers.
        let sealed = show * lock;
        if sealed > 0.0 {
            let closed = ease((t - 187.8) / 1.6);
            let toward = cam.eye.unit();
            parts.push(Box::new(move |pen| {
                pen.dot(V(0.0, 0.0, 0.0), 0.10, GREEN * (170.0 * sealed));
                pen.dot(V(0.0, 0.0, 0.0), 0.42, GREEN * (230.0 * sealed));
                let clang = bump(t - 189.5, 0.25);
                for (a, b) in &self.net {
                    let turn = |d: V| d.turn(V(0.2, 0.96, 0.1).unit(), t * 0.12);
                    let (a, b) = (turn(*a), turn(*b));
                    let mid = (a + b).unit();
                    let angle = mid.dot(V(-1.0, 0.0, 0.2).unit()).clamp(-1.0, 1.0).acos();
                    let there = ease((closed * 1.15 * PI - angle) / 0.5);
                    let front = mid.dot(toward);
                    let light = sealed * there * (0.14 + 0.30 * clamp(front) + 0.8 * (1.0 - front.abs()).powi(3) + 1.6 * clang);
                    pen.thread(8, |u| a.mix(b, u).unit() * 2.5, 0.006, BLUE, |_| light);
                    pen.dot(a * 2.5, 0.016, BLUE * (light * 4.0));
                }
            }));
            parts.push(self.label(&cam, 16, V(0.0, -0.95, 0.0), 0.30, GREEN, sealed));
        }
        film.expose(&cam, &parts);
    }

    /// One light for each study, in the order in which they were made, around the number.
    fn what_is_open<'a>(&'a self, film: &mut Film, t: f32) {
        let show = ease((t - 194.0) / 1.0);
        let away = ease((t - 201.0) / 8.0);
        let cam = self.look(film, V(0.0, 0.0, 0.0), -0.5 + 0.07 * (t - 194.0), 0.28, mix(16.0, 24.0, away), 12.4, 0.03, None);
        let mut parts: Vec<Part> = Vec::new();
        self.stars_behind(&mut parts, cam.eye, t, show);
        let place = move |i: usize| {
            let u = (i as f32 + 0.5) / 108.0;
            let (z, a) = (1.0 - 2.0 * u, i as f32 * 2.399_963);
            let r = (1.0 - z * z).sqrt();
            V(r * a.cos(), z, r * a.sin()) * (4.1 + 0.5 * (i as f32 * 1.9).sin())
        };
        for i in 0..108usize {
            let on = show * ease((t - 194.4 - i as f32 * 0.05) / 0.5);
            let hue = [BLUE, VIOLET, GREEN, PALE][i % 4];
            stone(&mut parts, place(i), 0.13, cam.eye, t, 200 + i as u64, hue, on);
            parts.push(Box::new(move |pen| {
                if i > 0 {
                    let (a, b) = (place(i - 1), place(i));
                    pen.thread(40, |u| a.mix(b, u).unit() * mix(a.len(), b.len(), u), 0.003, hue, |u| on * (0.03 + 0.25 * pulse(u, t * 0.4 + i as f32 * 0.21)));
                }
            }));
        }
        parts.push(Box::new(move |pen| {
            let glow = show * (0.9 + 0.1 * (t * 1.7).sin()) * mix(0.75, 1.25, away);
            pen.dot(V(0.0, 0.0, 0.0), 0.11, GOLD * (240.0 * glow));
            pen.dot(V(0.0, 0.0, 0.0), 0.46, GOLD * (300.0 * glow));
        }));
        film.expose(&cam, &parts);
    }

    fn draw(&mut self, t: f32, film: &mut Film) {
        film.light.fill(V::default());
        match AT[1..].iter().position(|a| t < *a).unwrap_or(9) {
            0 => self.two_stones(film, t),
            1 => self.exploding(film, t),
            2 => self.ruler(film, t),
            3 => self.oldest_light(film, t),
            4 => {
                if t < 71.6 {
                    self.oldest_light(film, t);
                }
            }
            5 => self.hundred_and_twenty_three(film, t),
            6 => self.forty_eight(film, t),
            7 => self.two_worlds(film, t),
            8 => self.what_decides(film, t),
            _ => self.what_is_open(film, t),
        }
        if t > 69.6 && t < AT[5] {
            self.matter(film, t);
        }
        film.glow(0.17);
        let air = V(0.10, 0.16, 0.34) * (0.016 * ease(t / 2.0));
        film.haze((if self.wide { 0.655 } else { 0.5 } * film.w as f32, 0.45 * film.h as f32), 620.0 * self.fine, air);
        self.shade(t, film);
    }

    /// Where words stand, the picture behind them is darker.
    fn shade(&self, t: f32, film: &mut Film) {
        let mut much = 0f32;
        for s in self.said.iter().filter(|s| t > s.from - 0.4 && t < s.to + 0.4) {
            much = much.max(ease((t - s.from + 0.4) / 0.6) * (1.0 - ease((t - s.to) / 0.4)));
        }
        let (w, h) = (film.w as f32, film.h as f32);
        let wide = self.wide;
        let rows: Vec<std::sync::Mutex<&mut [V]>> = film.light.chunks_mut(film.w).map(std::sync::Mutex::new).collect();
        matter::share(rows.len(), |y| {
            let v = y as f32 / h;
            // In the tall picture the line that says what is measured stands at the foot, and has to be readable on any scene.
            let foot = if wide { 1.0 } else { 1.0 - 0.97 * ease((v - 0.87) / 0.06) };
            for (x, cell) in rows[y].lock().unwrap().iter_mut().enumerate() {
                let u = x as f32 / w;
                let dark = if wide { 0.80 * (1.0 - ease((u - 0.20) / 0.26)) } else { 0.86 * ease((v - 0.56) / 0.14) };
                *cell = *cell * ((1.0 - dark * much) * foot);
            }
        });
    }

    /// The text, on top of the picture, written from left to right.
    fn print(&self, t: f32, w: usize, dark: f32, out: &mut [u8]) {
        for s in self.said.iter().filter(|s| t >= s.from && t < s.to) {
            let leave = if s.still { 1.0 } else { 1.0 - ease((t - s.to + 0.45) / 0.4) };
            for y in 0..s.h {
                for x in 0..s.w {
                    let m = s.mask[y * s.w + x];
                    if m > 0 {
                        let come = if s.still { 1.0 } else { ease(((t - s.from) * 2.0 - x as f32 / (s.size * 9.0)) / 0.5) };
                        let k = m as f32 / 255.0 * leave * dark * come;
                        let i = ((s.y + y) * w + s.x + x) * 3;
                        for c in 0..3 {
                            // Mixed as light, so that the edges of the letters are as wide as they were drawn.
                            let under = (out[i + c] as f32 / 255.0).powf(2.2);
                            out[i + c] = (mix(under, s.color[c], k).powf(1.0 / 2.2) * 255.0 + 0.5) as u8;
                        }
                    }
                }
            }
        }
    }
}

/// Light that travels: short bright pieces on a thread.
fn pulse(u: f32, t: f32) -> f32 {
    bump((u * 1.6 - t).rem_euclid(1.0) - 0.5, 0.055)
}

/// A small ball of points, lit from one side, with a light inside.
#[allow(clippy::too_many_arguments)]
fn stone<'a>(parts: &mut Vec<Part<'a>>, at: V, r: f32, eye: V, t: f32, seed: u64, hue: V, show: f32) {
    if show <= 0.001 {
        return;
    }
    let toward = (eye - at).unit();
    let lamp = V(-0.55, 0.62, 0.56).unit();
    parts.push(Box::new(move |pen| {
        let mut dice = Dice::new(seed * 1000);
        let (spin, many) = (t * 0.25 + seed as f32, (9000.0 * (r / 0.26)).min(12000.0) as usize);
        for _ in 0..many {
            let d = dice.on_ball();
            let high = 1.0 + 0.05 * (5.0 * d.0 + seed as f32).sin() * (4.0 * d.1 + 1.0).sin() + 0.02 * dice.one();
            let d = d.turn(V(0.12, 0.99, 0.05).unit(), spin);
            let (front, lit) = (d.dot(toward), 0.5 + 0.5 * d.dot(lamp));
            let near = if front > 0.0 { 1.0 } else { 0.06 };
            pen.dot(at + d * (r * high), 0.003, hue.mix(V(1.0, 1.0, 1.0), 0.18) * (show * near * r * r * (0.25 + 2.4 * lit * lit * lit)));
        }
        pen.dot(at, 0.75 * r, hue * (55.0 * show * r * r));
    }));
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() < 7 {
        eprintln!("film SCENE.bin UNIVERSES WIDTH HEIGHT FPS FROM TO [EVERY] > frames.rgb");
        std::process::exit(2);
    }
    let number = |i: usize| args[i].parse::<f32>().expect("a number");
    let (w, h, fps) = (number(2) as usize, number(3) as usize, number(4));
    let mut scene = Scene::new(&args[0], Path::new(&args[1]), w, h);
    let mut film = Film::new(w, h);
    let mut picture = vec![0u8; w * h * 3];
    let mut out = std::io::stdout().lock();
    let every = args.get(7).map_or(1, |e| e.parse().expect("a number"));
    for frame in ((number(5) * fps).round() as u32..(number(6) * fps).round() as u32).step_by(every) {
        let t = frame as f32 / fps;
        let begun = std::time::Instant::now();
        let dark = 1.0 - ease((t - AT[10] + 1.3) / 1.2);
        scene.draw(t, &mut film);
        film.develop(frame, dark, &mut picture);
        scene.print(t, w, dark, &mut picture);
        out.write_all(&picture).expect("the reader of the frames is gone");
        if every > 1 {
            eprintln!("{t:6.2} s: {:.2} s", begun.elapsed().as_secs_f32());
        }
    }
}
