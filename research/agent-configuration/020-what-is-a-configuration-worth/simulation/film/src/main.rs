//! "Bit lab": every missing bit halves the chance that an agent does what you want.
//!
//!   film WORDS.bin WIDTH HEIGHT FPS FROM TO > frames.rgb      every frame from FROM to TO seconds, 8 bits for red, green and blue
//!
//! WORDS.bin comes from words.py: the text, the equation as points, and the clock. A frame depends on its time alone.
//!
//! What is exact: 1,024 points, and each fact that arrives puts out half of those that are left. What is data: how many of the projects lose something. Everything else is a drawing.

#[path = "../../../../papers/simulation/line-lab/film/src/light.rs"]
mod light;
use light::*;
use std::f32::consts::{PI, TAU};
use std::io::Write;

const PALE: V = V(0.46, 0.66, 1.0);
const GOLD: V = V(1.0, 0.66, 0.24);
const FACT: V = V(0.42, 0.24, 1.0);
const LOST: V = V(1.0, 0.16, 0.05);
const BITS: usize = 10;
const MIND: f32 = 2.25;
/// How long a fact is on its way, in seconds.
const FLY: f32 = 1.1;

struct Said { from: f32, to: f32, x: usize, y: usize, w: usize, h: usize, color: [f32; 3], mask: Vec<u8> }

/// The times of the film, in seconds, as words.py gives them.
struct Clock { many: f32, facts: f32, each: f32, again: f32, second: f32, pick: f32, real: f32, lose: f32, law: f32, last: f32 }

/// One possible decision: where it floats, and in which half it is at each of the ten cuts.
struct Point { at: V, code: u32, bright: f32, phase: f32 }

struct Scene {
    wide: bool,
    fine: f32,
    said: Vec<Said>,
    law: Vec<(f32, f32)>,
    clock: Clock,
    points: Vec<Point>,
    wanted: usize,
    /// Whether each fact arrives the second time.
    arrives: [bool; BITS],
    projects: Vec<(V, bool, f32)>,
    edges: Vec<(V, V)>,
    sky: Vec<(V, f32, f32)>,
}

struct Reader(std::vec::IntoIter<u8>);
impl Reader {
    fn four(&mut self) -> [u8; 4] { std::array::from_fn(|_| self.0.next().expect("the words file ends too early")) }
    fn n(&mut self) -> usize { u32::from_le_bytes(self.four()) as usize }
    fn f(&mut self) -> f32 { f32::from_le_bytes(self.four()) }
}

/// Cuts the points in two equal halves along their longest side, again and again, so that every cut can be seen.
fn cut(points: &mut [Point], level: usize) {
    if level == BITS { return }
    let side = |p: &Point, k: usize| [p.at.0, p.at.1 * 1.05, p.at.2 * 0.8][k];
    let long = |k: usize| points.iter().map(|p| side(p, k)).fold(f32::MIN, f32::max) - points.iter().map(|p| side(p, k)).fold(f32::MAX, f32::min);
    let k = (0..3).max_by(|a, b| long(*a).total_cmp(&long(*b))).unwrap();
    points.sort_by(|a, b| side(a, k).total_cmp(&side(b, k)));
    let (low, high) = points.split_at_mut(points.len() / 2);
    for p in high.iter_mut() { p.code |= 1 << level }
    cut(low, level + 1);
    cut(high, level + 1);
}

/// The edges of a ball of triangles.
fn ball(times: usize) -> Vec<(V, V)> {
    let g = (1.0 + 5f32.sqrt()) / 2.0;
    let corners: Vec<V> = [(1.0, g), (-1.0, g), (1.0, -g), (-1.0, -g)].into_iter().flat_map(|(a, b)| [V(0.0, a, b), V(a, b, 0.0), V(b, 0.0, a)].map(V::unit)).collect();
    let mut faces = Vec::new();
    for i in 0..12 { for j in i + 1..12 { for k in j + 1..12 {
        if [(i, j), (j, k), (i, k)].iter().all(|(a, b)| (corners[*a] - corners[*b]).len() < 1.1) { faces.push([corners[i], corners[j], corners[k]]) }
    } } }
    for _ in 0..times {
        faces = faces.into_iter().flat_map(|[a, b, c]| { let (d, e, f) = ((a + b).unit(), (b + c).unit(), (c + a).unit()); [[a, d, f], [d, b, e], [f, e, c], [d, e, f]] }).collect();
    }
    // Two faces share an edge: keep the one that runs upwards.
    faces.into_iter().flat_map(|[a, b, c]| [(a, b), (b, c), (c, a)]).filter(|(p, q)| (p.1, p.0, p.2) < (q.1, q.0, q.2)).collect()
}

impl Scene {
    fn new(words: Vec<u8>, w: usize, h: usize) -> Self {
        let mut r = Reader(words.into_iter());
        let said = (0..r.n()).map(|_| {
            let (from, to, x, y, w, h) = (r.f(), r.f(), r.n(), r.n(), r.n(), r.n());
            Said { from, to, x, y, w, h, color: [r.f(), r.f(), r.f()], mask: r.0.by_ref().take(w * h).collect() }
        }).collect();
        let law = (0..r.n()).map(|_| (r.f(), r.f())).collect();
        let clock = Clock { many: r.f(), facts: r.f(), each: r.f(), again: r.f(), second: r.f(), pick: r.f(), real: r.f(), lose: r.f(), law: r.f(), last: r.f() };
        let arrives = std::array::from_fn(|_| r.n() == 1);
        let (all, lose) = (r.n(), r.n());

        // The possible decisions fill the agent's mind, none too close to another.
        let mut dice = Dice::new(1024);
        let mut points: Vec<Point> = Vec::new();
        while points.len() < 1 << BITS {
            let best = (0..12).map(|_| dice.on_ball() * (MIND * 0.93 * dice.one().cbrt())).map(|p| (points.iter().map(|q| (q.at - p).len()).fold(9.0, f32::min), p)).max_by(|a, b| a.0.total_cmp(&b.0)).unwrap().1;
            points.push(Point { at: best, code: 0, bright: 0.75 + 0.5 * dice.one(), phase: dice.one() });
        }
        cut(&mut points, 0);
        // The wanted one: well inside, to the right and in front, so that it is seen.
        let wanted = (0..points.len()).min_by(|a, b| { let d = |i: usize| (points[i].at - V(0.75, 0.5, 0.9)).len(); d(*a).total_cmp(&d(*b)) }).unwrap();

        // The projects: the seeds of a sunflower. Which of them lose something is drawn; how many is data.
        let mut order: Vec<usize> = (0..all).collect();
        for i in (1..all).rev() { order.swap(i, (dice.one() * (i + 1) as f32) as usize % (i + 1)) }
        let mut projects: Vec<(V, bool, f32)> = (0..all).map(|i| {
            let (far, a) = (2.45 * ((i as f32 + 0.5) / all as f32).sqrt(), i as f32 * 2.399_963);
            (V(far * a.cos(), far * a.sin(), 0.0), false, dice.one())
        }).collect();
        for i in &order[..lose] { projects[*i].1 = true }

        let mut dice = Dice::new(5);
        let sky = (0..1700).map(|i| if i < 1500 {
            (V(dice.around(46.0), dice.around(28.0), -14.0 - 40.0 * dice.one()), 0.02 + dice.one().powi(9), dice.one() * TAU)
        } else {
            (V(dice.around(8.0), dice.around(5.0), dice.around(4.0)), 0.04 + 0.2 * dice.one().powi(4), dice.one() * TAU)
        }).collect();
        let wide = w > h;
        Scene { wide, fine: if wide { h as f32 / 1080.0 } else { w as f32 / 1080.0 }, said, law, clock, points, wanted, arrives, projects, edges: ball(2), sky }
    }

    /// When fact `k` reaches the agent, the first time and the second.
    fn at(&self, run: usize, k: usize) -> f32 {
        if run == 0 { self.clock.facts + k as f32 * self.clock.each } else { self.clock.second + k as f32 * self.clock.each * 0.5 }
    }

    fn camera(&self, t: f32, w: usize, h: usize) -> Camera {
        let c = &self.clock;
        let goal = self.points[self.wanted].at;
        let done = self.at(0, BITS - 1);
        let near = ease((t - c.facts) / (done - c.facts)) * (1.0 - ease((t - c.again + 0.3) / 1.6));
        let flat = ease((t - c.real + 0.6) / 2.2);
        let law = ease((t - c.law + 0.2) / 2.0);
        let yaw = mix(-0.42 + 0.030 * t, 0.0, flat);
        let lift = mix(0.16 + 0.03 * (t * 0.25).sin(), 0.0, flat);
        let far = mix(mix(mix(12.4, 11.0, ease(t / 6.0)), if self.wide { 6.9 } else { 11.6 }, near), 11.2, flat);
        let at = goal.turn(V(0.0, 1.0, 0.0), self.turn(t)) * (if self.wide { 0.85 } else { 0.5 } * near);
        let eye = at + V(yaw.sin() * lift.cos(), lift.sin(), yaw.cos() * lift.cos()) * far;
        let (unit, from, to) = if self.wide { (138.0, (0.330, 0.5), (0.5, 0.43)) } else { (128.0, (0.5, 0.345), (0.5, 0.40)) };
        let middle = (mix(from.0, to.0, law), mix(from.1, to.1, law));
        Camera::look(eye, at, unit * 14.0 * self.fine, (middle.0 * w as f32, middle.1 * h as f32), at, mix(0.030, 0.012, flat), self.fine)
    }

    fn turn(&self, t: f32) -> f32 { 0.055 * t }

    fn draw(&self, t: f32, film: &mut Film) {
        let c = &self.clock;
        let cam = self.camera(t, film.w, film.h);
        let eye = cam.eye;
        let mut parts: Vec<Part> = Vec::new();
        for some in self.sky.chunks(250) {
            parts.push(Box::new(move |pen| for (p, bright, phase) in some {
                let near = p.2 > -10.0;
                let light = V(0.8, 0.88, 1.0) * (bright * (0.75 + 0.25 * (t * 1.3 + phase * 7.0).sin()) * ease((t + 0.6) / 1.5));
                if near { pen.dot(*p + V((t * 0.11 + phase).sin() * 0.7, (t * 0.09 + phase * 2.0).sin() * 0.5, 0.0), 0.0, light) } else { pen.star(*p, light * 4.5) }
            }));
        }

        let up = V(0.0, 1.0, 0.0);
        let turned = move |p: V, a: f32| p.turn(up, a);
        let angle = self.turn(t);
        let gone = 1.0 - ease((t - c.real + 0.5) / 1.6);
        let run = if t < c.again { 0 } else { 1 };
        // How bright the agent's ball is: each fact that arrives runs through it as a wave.
        let hits: Vec<f32> = (0..BITS).filter(|k| run == 0 || self.arrives[*k]).map(|k| t - self.at(run, k)).filter(|s| *s > 0.0 && *s < 2.0).collect();
        let mind = ease((t - c.many + 0.8) / 2.0) * gone;
        // The moment when one is left: its light runs outward and fills the ball.
        let won = t - self.at(0, BITS - 1) - 0.15;
        let sun = ease(won / 0.35) * (1.0 - ease((t - c.again) / 0.9));
        let goal = turned(self.points[self.wanted].at, angle);
        let front = move |p: V| if won > 0.0 { let far = (p - goal).len(); sun * (0.35 * (-far * 0.55).exp() + 1.3 * bump(far - won * 4.2, 0.55) * (-won * 0.9).exp()) } else { 0.0 };
        if mind > 0.0 {
            let toward = (eye * (1.0 / eye.len())).unit();
            let edges = &self.edges;
            parts.push(Box::new(move |pen| for (a, b) in edges {
                let (a, b) = (turned(*a, angle * 0.6), turned(*b, angle * 0.6));
                let mid = (a + b).unit();
                let far = mid.dot(V(-1.0, 0.0, 0.1).unit()).clamp(-1.0, 1.0).acos();
                let wave: f32 = hits.iter().map(|s| 0.55 * bump(far - s * 3.4, 0.26) * (-s * 1.5).exp()).sum();
                let gold = front(mid * MIND);
                let light = mind * (0.016 + 0.24 * (1.0 - mid.dot(toward).abs()).powi(4) + 1.3 * wave + 0.75 * gold);
                pen.thread(6, |u| a.mix(b, u).unit() * MIND * 1.07, 0.0022, PALE.mix(FACT, clamp(wave * 1.5)).mix(GOLD, clamp(gold * 3.0)), |_| light);
            }));
        }

        // The possible decisions. A fact puts out the half that it rules out.
        let want = &self.points[self.wanted];
        if gone > 0.0 {
            let done = self.at(0, BITS - 1);
            for some in 0..8 {
                parts.push(Box::new(move |pen| for (i, p) in self.points.iter().enumerate().skip(some).step_by(8) {
                    let mine = i == self.wanted;
                    let from = turned(p.at, angle);
                    let show = if mine { 1.0 } else { ease((t - c.many - 1.6 * p.at.len() / MIND * 0.6 - 0.25 * p.phase) / 0.7) };
                    // The first fact that rules it out, and how long ago.
                    let out = |run: usize| (0..BITS).filter(|k| (run == 0 || self.arrives[*k]) && (p.code ^ want.code) >> k & 1 == 1).map(|k| t - self.at(run, k) - 0.10 * (p.at.0 / MIND + 1.0)).fold(-9.0, f32::max);
                    let left = |since: f32| 1.0 - ease(since / 0.45);
                    let back = ease((t - c.again - 0.35 * p.phase) / 0.9);
                    let (first, second) = (out(0), out(1));
                    let alive = if t < c.again { left(first) } else { left(first).max(back) * left(second) };
                    let since = if t < c.again + 1.0 { first } else { second };
                    let flash = if since > -0.15 { bump(since - 0.05, 0.12) } else { 0.0 };
                    // Its colour: gold while only you know it, and again when the agent knows it too.
                    let known = if mine { (1.0 - ease((t - c.many - 0.6) / 1.6)).max(ease((t - done - 0.15) / 0.4) * (1.0 - ease((t - c.again) / 0.8))) } else { 0.0 };
                    let few = if t < c.again { ease((t - self.at(0, 5)) / 3.0) } else { ease((t - self.at(1, 8)) / 1.2) };
                    let pulse = 0.85 + 0.15 * (t * 2.0 + p.phase * TAU).sin();
                    let light = show * gone * (0.30 + alive * p.bright * pulse * mix(29.0, 120.0, few) + 26.0 * flash) + known * 260.0 * gone;
                    let gold = if mine { 0.0 } else { front(from) };
                    let light = light + 9.0 * gold;
                    let color = PALE.mix(V(1.0, 1.0, 1.0), 0.10 * alive).mix(LOST, 0.75 * flash).mix(GOLD, known.max(clamp(gold * 3.0)));
                    pen.dot(from, 0.016 + 0.012 * few * alive + 0.02 * known, color * light);
                    if known > 0.0 {
                        let breath = known * gone * (0.92 + 0.08 * (t * 3.0).sin());
                        pen.dot(from, 0.12, GOLD.mix(V(1.0, 1.0, 1.0), 0.25) * (260.0 * breath));
                        pen.dot(from, 0.42, GOLD * (330.0 * breath));
                        // Fine rays, longer when the agent knows it than while only you do.
                        let mut dice = Dice::new(77);
                        for _ in 0..56 {
                            let (way, long, slow) = (dice.on_ball(), 0.35 + 0.65 * dice.one(), dice.one() * TAU);
                            let long = long * (0.8 + 1.1 * sun) * (0.88 + 0.12 * (t * 1.7 + slow).sin());
                            pen.thread(14, |u| from + way * (0.03 + long * u), 0.004, GOLD, |u| 1.5 * breath * (1.0 - u).powi(3));
                        }
                    }
                }));
            }
        }

        // The facts on their way from you to the agent.
        for run in 0..2 {
            for k in 0..BITS {
                let s = (t - self.at(run, k)) / FLY + 1.0;
                if !(0.0..2.4).contains(&s) || (run == 0) != (t < c.again + 0.2) { continue }
                let lost = run == 1 && !self.arrives[k];
                let mut dice = Dice::new(700 + k as u64);
                let (y, z) = (dice.around(1.0), dice.around(0.8));
                let far = if self.wide { -5.6 } else { -4.3 };
                let (a, d) = (V(far, y * 0.4 - 0.5, 1.0 + z), V(-MIND * 0.98, y * 0.5, z * 0.5));
                let way = move |u: f32| a.mix(d, u) + V(0.0, 0.55 * (u * PI).sin(), 0.0);
                parts.push(Box::new(move |pen| {
                    const STOP: f32 = 0.62;
                    let head = if lost { s.min(STOP) } else { s.min(1.0) };
                    let after = ((s - if lost { STOP } else { 1.0 }).max(0.0) * -2.6).exp();
                    let red = if lost { ease((s - STOP + 0.10) / 0.12) } else { 0.0 };
                    let color = FACT.mix(LOST, red);
                    pen.thread(60, way, 0.006, color, |u| if u < head { 3.4 * after * (-(head - u) * 6.0).exp() } else { 0.0 });
                    if s < head + 0.02 || lost {
                        pen.dot(way(head), 0.03, V(1.0, 1.0, 1.0).mix(color, 0.5) * (60.0 * after));
                        pen.dot(way(head), 0.19, color * (75.0 * after));
                    }
                    if lost && s > STOP {
                        // It falls apart on the way.
                        let (mut dice, since) = (Dice::new(900 + k as u64), (s - STOP) * FLY);
                        for _ in 0..90 {
                            let v = dice.on_ball() * (0.3 + 0.9 * dice.one());
                            pen.dot(way(STOP) + v * (0.8 * (1.0 - (-2.0 * since).exp())) + V(0.25 * since, -0.75 * since * since, 0.0), 0.005, LOST * (5.0 * (-since * 1.7).exp()));
                        }
                    }
                }));
            }
        }

        // The agent picks one of those that are left. All look the same to it, so it is right once in eight.
        if t > c.pick - 0.2 && t < c.real + 0.4 {
            let mut left: Vec<&Point> = self.points.iter().filter(|p| (0..BITS).all(|k| !self.arrives[k] || (p.code ^ want.code) >> k & 1 == 0)).collect();
            // Which of its picks is the right one is drawn, not measured: the fifth.
            let right = left.iter().position(|p| p.code == want.code).unwrap();
            let by = (left.len() + 4 - right) % left.len();
            left.rotate_right(by);
            let beat = (c.real - 0.6 - c.pick) / left.len() as f32;
            for (n, p) in left.iter().enumerate() {
                let since = t - c.pick - n as f32 * beat;
                if since < 0.0 { continue }
                let (at, right) = (turned(p.at, angle), p.code == want.code);
                let show = ((-since * 1.1).exp() + 0.22) * ease(since / 0.08) * gone;
                let color = if right { GOLD } else { LOST };
                let (side, high) = (cam.right, cam.up);
                parts.push(Box::new(move |pen| {
                    let r = 0.17 + 0.10 * (-since * 5.0).exp();
                    pen.thread(40, |u| at + side * (r * (u * TAU).cos()) + high * (r * (u * TAU).sin()), 0.006, color, |_| 3.2 * show);
                    pen.dot(at, 0.13, color * (if right { 120.0 } else { 26.0 } * show));
                }));
            }
        }

        // Real projects, one light each. Then the light of the whole ones becomes the equation.
        let come = t - c.real + 0.3;
        if come > 0.0 {
            let (n, m) = (self.projects.len(), self.law.len());
            let whole: Vec<V> = self.projects.iter().filter(|p| !p.1).map(|p| p.0).collect();
            for some in 0..8 {
                parts.push(Box::new(move |pen| for (i, (at, loses, k)) in self.projects.iter().enumerate().skip(some).step_by(8) {
                    let go = ease((come - 0.5 * k) / 1.5);
                    let from = turned(self.points[i * self.points.len() / n].at, angle);
                    let since = t - c.lose - 1.3 * (at.0 / 5.5 + 0.5) - 0.5 * k;
                    let hit = if *loses { ease(since / 0.4) } else { 0.0 };
                    let fall = if *loses { ease((since - 0.6) / 2.6) } else { 0.0 };
                    let away = ease((t - c.law - 0.2 * k) / 0.6);
                    let light = ease(come / 0.8) * mix(40.0, 58.0 * (1.0 - 0.45 * fall), hit) * (1.0 - away) + if *loses { 40.0 * bump(since - 0.15, 0.16) } else { 0.0 };
                    let place = from.mix(*at, go) + V(0.0, -0.22 * fall, 0.25 * fall);
                    pen.dot(place, 0.020, PALE.mix(V(1.0, 1.0, 1.0), 0.12).mix(LOST, hit) * light);
                }));
                let whole = whole.clone();
                let high = if self.wide { 1.55 } else { 0.92 };
                if t > c.law {
                    parts.push(Box::new(move |pen| for (i, (x, y)) in self.law.iter().enumerate().skip(some).step_by(8) {
                        let mut dice = Dice::new(i as u64 * 31 + 7);
                        let (k, wild) = (dice.one(), dice.on_ball());
                        let go = ease((t - c.law - 0.8 * k) / 1.9);
                        let from = whole[i * whole.len() / m];
                        let place = from.mix(V(x * high, y * high, 0.0), go) + wild * (0.55 * (go * PI).sin()) + wild * 0.006;
                        let shine = 0.8 + 0.2 * (t * (1.0 + 2.0 * k) + k * 90.0).sin();
                        pen.dot(place, 0.0045, V(1.0, 1.0, 1.0).mix(GOLD, 0.97 * go).mix(PALE, 0.8 * (1.0 - go)) * (ease((t - c.law) / 0.5) * mix(3.0, 6.5, go) * shine * (1.0 + 1.6 * bump(t - c.law - 1.5 - 0.25 * (x + 1.0), 0.22))));
                    }));
                }
            }
        }

        film.expose(&cam, &parts);
        drop(parts);
        film.glow(0.17 + 0.10 * sun + 0.12 * ease((t - c.law - 1.2) / 0.8));
        film.haze(cam.middle, 640.0 * self.fine, V(0.10, 0.15, 0.34) * (0.021 * ease(t / 2.0)));
    }

    /// The text beside the picture, on top of it, written from left to right.
    fn print(&self, t: f32, w: usize, dark: f32, out: &mut [u8]) {
        for s in self.said.iter().filter(|s| t > s.from && t < s.to) {
            let (leave, large) = (1.0 - ease((t - s.to + 0.30) / 0.28), self.fine * 420.0);
            for y in 0..s.h { for x in 0..s.w {
                let m = s.mask[y * s.w + x];
                if m == 0 { continue }
                let k = m as f32 / 255.0 * leave * dark * ease(((t - s.from) * 2.4 - x as f32 / large) / 0.4);
                let i = ((s.y + y) * w + s.x + x) * 3;
                for c in 0..3 {
                    // Mixed as light, so that the edges of the letters are as wide as they were drawn.
                    let under = (out[i + c] as f32 / 255.0).powf(2.2);
                    out[i + c] = (mix(under, s.color[c], k).powf(1.0 / 2.2) * 255.0 + 0.5) as u8;
                }
            } }
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [words, w, h, fps, from, to] = &args[..] else {
        eprintln!("film WORDS.bin WIDTH HEIGHT FPS FROM TO > frames.rgb");
        std::process::exit(2);
    };
    let number = |s: &String| s.parse::<f32>().expect("a number");
    let (w, h, fps) = (number(w) as usize, number(h) as usize, number(fps));
    let scene = Scene::new(std::fs::read(words).expect("the words file"), w, h);
    let mut film = Film::new(w, h);
    let mut picture = vec![0u8; w * h * 3];
    let mut out = std::io::stdout().lock();
    for frame in (number(from) * fps).round() as u32..(number(to) * fps).round() as u32 {
        let t = frame as f32 / fps;
        let dark = 1.0 - ease((t - scene.clock.last + 0.9) / 0.85);
        scene.draw(t, &mut film);
        film.develop(frame, dark, &mut picture);
        scene.print(t, w, dark, &mut picture);
        out.write_all(&picture).expect("the reader of the frames is gone");
    }
}
