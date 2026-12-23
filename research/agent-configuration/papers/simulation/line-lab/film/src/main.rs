//! "Line lab": what you write for an agent is advice and locks, and mostly the advice comes along to another agent.
//!
//!   film WORDS.bin WIDTH HEIGHT FPS FROM TO > frames.rgb      every frame from FROM to TO seconds, 8 bits for red, green and blue
//!
//! WORDS.bin comes from words.py and holds the agents of lines-20261214.json too. A frame depends on its time alone.
//! The clock is the music's, 120 beats a minute: 0 an agent; 4 the page; 10 advice; 14 a lock; 18 another agent; 20 who reads the advice; 24 who takes the lock; 28 two questions.
//!
//! Data: which of the 27 agents turn violet (they read the advice; fainter with limits) and which get a shell (they can use the lock). Everything else is a drawing.

mod light;
use light::*;
use std::f32::consts::{PI, TAU};
use std::io::Write;

const PAGE: f32 = 4.0;
const SOFT: f32 = 10.0;
const HARD: f32 = 14.0;
const OTHER: f32 = 18.0;
const READ: f32 = 20.0;
const TAKE: f32 = 24.0;
const END: f32 = 28.0;
const LAST: f32 = 34.0;
/// From the page to an agent, in seconds.
const FLY: f32 = 0.8;

const ADVICE: V = V(0.40, 0.20, 1.0);
const LOCK: V = V(0.22, 0.68, 1.0);
const LOST: V = V(1.0, 0.22, 0.07);
const PALE: V = V(0.46, 0.66, 1.0);
const GOLD: V = V(1.0, 0.70, 0.30);

const SHEET: V = V(-2.72, 0.0, 0.0);
const HOME: V = V(0.42, 0.0, 0.0);
const BODY: f32 = 1.22;
const SECRET: V = V(2.86, -0.05, 0.2);
const SHELL: f32 = 0.82;

struct Said {
    from: f32,
    to: f32,
    x: usize,
    y: usize,
    w: usize,
    h: usize,
    color: [f32; 3],
    mask: Vec<u8>,
}

/// Words as points of light, in heights of a line, and how wide they are.
struct Written {
    wide: f32,
    points: Vec<(f32, f32)>,
}

struct Agent {
    advice: f32,
    lock: f32,
    advice_at: f32,
    lock_at: f32,
    at: V,
}

struct Scene {
    wide: bool,
    fine: f32,
    said: Vec<Said>,
    written: Vec<Written>,
    agents: Vec<Agent>,
    big: Ball,
    small: Ball,
    sky: Vec<(V, f32, f32)>,
}

/// A ball of triangles: its corners and its edges.
struct Ball {
    edges: Vec<(V, V)>,
}

impl Ball {
    fn new(times: usize) -> Self {
        let g = (1.0 + 5f32.sqrt()) / 2.0;
        let mut corners: Vec<V> = Vec::new();
        for (a, b) in [(1.0, g), (-1.0, g), (1.0, -g), (-1.0, -g)] {
            corners.extend([V(0.0, a, b), V(a, b, 0.0), V(b, 0.0, a)].map(V::unit));
        }
        let side = corners.iter().map(|c| (*c - corners[0]).len()).filter(|d| *d > 0.01).fold(9.0, f32::min) * 1.01;
        let near = |a: V, b: V| (a - b).len() < side;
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
        let mut edges: Vec<(V, V)> = Vec::new();
        for [a, b, c] in faces {
            for (p, q) in [(a, b), (b, c), (c, a)] {
                // Two faces share an edge: keep the one that runs upwards.
                if (p.1, p.0, p.2).partial_cmp(&(q.1, q.0, q.2)) == Some(std::cmp::Ordering::Less) {
                    edges.push((p, q));
                }
            }
        }
        Ball { edges }
    }
}

struct Reader(std::vec::IntoIter<u8>);
impl Reader {
    fn four(&mut self) -> [u8; 4] {
        std::array::from_fn(|_| self.0.next().expect("the words file ends too early"))
    }
    fn n(&mut self) -> usize {
        u32::from_le_bytes(self.four()) as usize
    }
    fn f(&mut self) -> f32 {
        f32::from_le_bytes(self.four())
    }
}

impl Scene {
    fn new(words: Vec<u8>, w: usize, h: usize) -> Self {
        let mut r = Reader(words.into_iter());
        let said = (0..r.n()).map(|_| {
            let (from, to, x, y, w, h) = (r.f(), r.f(), r.n(), r.n(), r.n(), r.n());
            let color = [r.f(), r.f(), r.f()];
            Said { from, to, x, y, w, h, color, mask: r.0.by_ref().take(w * h).collect() }
        }).collect();
        let written = (0..r.n()).map(|_| {
            let (n, wide) = (r.n(), r.f());
            Written { wide, points: (0..n).map(|_| (r.f(), r.f())).collect() }
        }).collect();
        let mut dice = Dice::new(27);
        let n = r.n();
        let agents = (0..n).map(|i| {
            // The seeds of a sunflower: evenly spread, without rows.
            let (far, angle) = (2.42 * ((i as f32 + 0.35) / n as f32).sqrt(), i as f32 * 2.399_963 + 0.6);
            Agent { advice: r.f(), lock: r.f(), advice_at: r.f(), lock_at: r.f(), at: V(1.6 + far * angle.cos() * 0.92, far * angle.sin() * 1.1, dice.around(1.2)) }
        }).collect();
        let mut dice = Dice::new(5);
        let sky = (0..1700).map(|i| {
            if i < 1500 {
                (V(dice.around(46.0), dice.around(28.0), -14.0 - 40.0 * dice.one()), 0.02 + dice.one().powi(9), dice.one() * TAU)
            } else {
                (V(dice.around(8.0), dice.around(5.0), dice.around(4.0)), 0.04 + 0.2 * dice.one().powi(4), dice.one() * TAU)
            }
        }).collect();
        let wide = w > h;
        Scene { wide, fine: if wide { h as f32 / 1080.0 } else { w as f32 / 1080.0 }, said, written, agents, big: Ball::new(2), small: Ball::new(1), sky }
    }

    /// One slow move: around the page and the agent, back when the others come, and close to the page for the two questions.
    fn camera(&self, t: f32, w: usize, h: usize) -> Camera {
        let (back, close) = (ease((t - OTHER + 0.4) / 2.6), ease((t - END + 0.3) / 3.2));
        let yaw = mix(-0.30, 0.24, clamp(t / LAST)) + 0.02 * (t * 0.35).sin();
        let lift = mix(0.16, 0.05, clamp(t / LAST)) + 0.015 * (t * 0.27).sin();
        let far = mix(mix(mix(11.6, 14.3, ease((t - PAGE + 1.6) / 2.4)), 14.8, back), 10.4, close);
        let start = ease((t - PAGE + 1.0) / 2.4);
        let at = V(mix(mix(HOME.0, 0.0, start), 0.1, back), 0.0, 0.0).mix(SHEET + V(0.35, 0.0, 0.0), close);
        let eye = at + V(yaw.sin() * lift.cos(), lift.sin(), yaw.cos() * lift.cos()) * far;
        let focus = HOME.mix(SHEET, ease((t - PAGE) / 1.6) * (1.0 - ease((t - SOFT - 0.2) / 1.2))).mix(SECRET, 0.6 * within(t, HARD + 0.6, OTHER + 0.4, 1.0)).mix(V(0.4, 0.0, 0.3), back).mix(SHEET, close);
        let (unit, middle) = if self.wide { (138.0, (0.332, 0.5)) } else { (117.0, (0.5, 0.34)) };
        Camera::look(eye, at, unit * 14.0 * self.fine, (middle.0 * w as f32, middle.1 * h as f32), focus, mix(0.055, 0.10, close), self.fine)
    }

    fn draw(&self, t: f32, film: &mut Film) {
        let cam = self.camera(t, film.w, film.h);
        let eye = cam.eye;
        let mut parts: Vec<Part> = Vec::new();
        for some in self.sky.chunks(250) {
            parts.push(Box::new(move |pen| {
                for (p, bright, phase) in some {
                    let near = p.2 > -10.0;
                    let drift = if near { V((t * 0.11 + phase).sin() * 0.7, (t * 0.09 + phase * 2.0).sin() * 0.5, 0.0) } else { V::default() };
                    let shine = 0.75 + 0.25 * (t * 1.3 + phase * 7.0).sin();
                    let light = V(0.8, 0.88, 1.0) * (bright * shine * ease((t + 0.6) / 1.5));
                    if near { pen.dot(*p + drift, 0.0, light) } else { pen.star(*p, light * 4.5) }
                }
            }));
        }

        // The page, and its three lines.
        let sheet = ease((t - PAGE) / 1.3);
        let sway = 0.24 + 0.05 * (t * 0.4).sin();
        let on_page = move |x: f32, y: f32| SHEET + V(x * sway.cos(), y + 0.05 * (t * 0.55).sin(), x * sway.sin() - 3.0 * (1.0 - sheet));
        if sheet > 0.0 {
            parts.push(Box::new(move |pen| page(pen, on_page, sheet, t, 1.52, 1.12)));
        }
        let rows = [0.52, 0.0, -0.52];
        let ends: Vec<V> = (0..3).map(|i| on_page(-1.26 + self.written[i].wide * 0.2 + 0.06, rows[i])).collect();
        // How much of its colour a line has: all of it while the text speaks of it.
        let told = move |i: usize| {
            if i < 2 { within(t, SOFT, HARD, 0.7) + within(t, READ, TAKE, 0.7) + ease((t - END - 0.9) / 0.7) } else { within(t, HARD, OTHER, 0.7) + within(t, TAKE, END, 0.7) + ease((t - END - 1.9) / 0.7) }
        };
        for i in 0..3 {
            let (words, row, hue) = (&self.written[i], rows[i], if i < 2 { ADVICE } else { LOCK });
            let come = t - PAGE - 1.0 - i as f32 * 0.75;
            if come <= 0.0 {
                continue;
            }
            let (own, quiet) = (told(i), mix(1.0, 0.36, ease((t - SOFT + 0.2) / 0.8)));
            for (piece, some) in words.points.chunks(3000).enumerate() {
                parts.push(Box::new(move |pen| {
                    let mut dice = Dice::new(900 + i as u64 * 40 + piece as u64);
                    for (x, y) in some {
                        // The points fall into place from left to right, like a line that is being written.
                        let there = ease((come - x / words.wide * 0.55) / 0.5);
                        let from = V(dice.around(0.5), dice.around(0.4), dice.one() * 0.9) * ((1.0 - there) * (1.0 - there));
                        let color = V(0.85, 0.9, 1.0).mix(hue * 1.5, clamp(own)) * mix(quiet, 1.25, clamp(own));
                        let spark = if dice.one() < 0.02 { 1.0 + 2.5 * clamp(own) * (0.5 + 0.5 * (t * 5.0 + dice.one() * TAU).sin()) } else { 1.0 };
                        pen.dot(on_page(-1.26 + x * 0.2, row + y * 0.2 - 0.03) + from, 0.0024, color * (0.34 * there * spark));
                    }
                }));
            }
        }

        // The agent, alone.
        let gone = ease((t - OTHER) / 1.1);
        let born = ease(t / 1.4);
        let soft = within(t, SOFT + 0.7, HARD + 0.2, 0.9);
        if gone < 1.0 {
            let (at, r) = (HOME.mix(self.agents[0].at, gone), mix(BODY, 0.32, gone) * mix(0.86, 1.0, born) * (1.0 + 0.012 * (t * 1.9).sin()));
            let tint = PALE.mix(ADVICE, 0.75 * soft);
            orb(&mut parts, at, r, eye, t, 1, born * (1.0 - gone), tint, 0.75 + 1.6 * soft, (2600, 9000));
            let label = born * (1.0 - ease((t - PAGE + 0.2) / 0.6));
            if label > 0.0 {
                parts.push(self.label(4, V(HOME.0, BODY + 0.42, 0.0), 0.24, PALE, label));
            }
        }

        // Advice: the light of two lines. Some of it goes in, and some goes past.
        let flow = within(t, SOFT + 0.15, HARD + 0.5, 0.6);
        if flow > 0.0 {
            for i in 0..2 {
                let from = ends[i];
                for piece in 0..4 {
                    parts.push(Box::new(move |pen| {
                        let mut dice = Dice::new(100 + (i * 10 + piece) as u64);
                        for k in 0..52 {
                            let into = k % 5 != 0 && k % 7 != 0;
                            let (d, late, speed) = (dice.on_ball(), dice.one(), 0.55 + 0.3 * dice.one());
                            let to = if into { HOME + d * (BODY * (0.15 + 0.6 * dice.one())) } else { V(5.6 + dice.one(), d.1 * 3.0, d.2 * 2.4) };
                            let (a, b) = (from + V(0.9, d.1 * 0.35 + (0.5 - i as f32) * 0.5, d.2 * 0.5), if into { to + V(-1.1, d.1 * 0.7, d.2 * 0.8) } else { HOME + V(0.0, d.1, d.2).unit() * (BODY * (1.25 + 0.7 * late)) });
                            let front = (t - SOFT - 0.15 - late * 0.5) * 1.1;
                            pen.thread(44, bend(from, a, b, to), 0.0016, ADVICE, |u| {
                                let fade = ease(u / 0.08) * if into { 1.0 - 0.6 * u } else { (1.0 - u).powi(2) * 1.4 };
                                flow * fade * ease((front - u) / 0.15) * (0.055 + 1.0 * pulse(u, t * speed + late))
                            });
                        }
                    }));
                }
            }
        }

        // A lock: the light of the third line closes around what it protects, and the agent runs into it six times.
        let hold = within(t, HARD - 0.6, OTHER + 0.5, 0.8);
        if hold > 0.0 {
            let dots = &self.written[3];
            parts.push(Box::new(move |pen| {
                let glow = 0.8 + 0.2 * (t * 2.2).sin();
                for (x, y) in &dots.points {
                    pen.dot(SECRET + V((x - dots.wide / 2.0) * 0.21, y * 0.21 - 0.01, 0.0), 0.004, GOLD * (0.9 * hold * glow));
                }
                pen.thread(80, |u| SECRET + frame(u, 0.60, 0.19), 0.003, GOLD, |_| 0.55 * hold);
            }));
            parts.push(self.label(5, SECRET + V(0.0, -SHELL - 0.30, 0.0), 0.19, GOLD, hold));
            let from = ends[2];
            let reach = ease((t - HARD - 0.2) / 0.9);
            let door = SECRET + V(-SHELL, 0.12, 0.0);
            parts.push(Box::new(move |pen| {
                let mut dice = Dice::new(300);
                for _ in 0..90 {
                    let (d, late) = (dice.on_ball(), dice.one());
                    let to = SECRET + (V(-1.0, 0.1, 0.0) + d * 0.55).unit() * SHELL;
                    pen.thread(56, bend(from, from + V(1.4, -1.0 - 0.4 * late, 0.5 + d.2 * 0.4), V(1.6, -2.3 + d.1 * 0.35, 0.8 + d.2 * 0.5), to), 0.0016, LOCK, |u| {
                        hold * ease(u / 0.06) * ease((reach * 1.2 - u) / 0.2) * (0.06 + 0.8 * pulse(u, t * 0.6 + late))
                    });
                }
            }));
            let hits: Vec<(f32, V)> = (0..6).map(|k| (HARD + 1.5 + k as f32 * 0.5, (V(-1.0, [0.35, -0.4, 0.05, 0.62, -0.15, 0.2][k], [0.3, 0.5, -0.1, 0.2, 0.6, 0.45][k])).unit())).collect();
            let round = ease((t - HARD - 0.75) / 0.9);
            let struck = hits.clone();
            shell(&mut parts, &self.big, SECRET, SHELL, eye, t, round, (door - SECRET).unit(), LOCK, 0.95 * hold, move |d| {
                struck.iter().filter(|(at, _)| t > *at).map(|(at, way)| {
                    let (since, angle) = (t - at, d.dot(*way).clamp(-1.0, 1.0).acos());
                    5.0 * bump(angle - since * 2.4, 0.16) * (-since * 2.6).exp() + 2.0 * bump(angle, 0.4) * (-since * 6.0).exp()
                }).sum()
            });
            for (k, (at, way)) in hits.into_iter().enumerate() {
                let (way_in, since) = ((t - at + 0.42) / 0.42, t - at);
                let hit = SECRET + way * SHELL;
                let out = HOME + (hit - HOME).unit() * (BODY * 0.7);
                let arc = V(0.0, [0.7, -0.6, 0.35, 0.9, -0.8, 0.2][k], 0.4);
                if way_in > 0.0 && way_in < 1.25 {
                    parts.push(Box::new(move |pen| {
                        for j in 0..24 {
                            let side = V(0.0, (j as f32 - 11.5) * 0.008, ((j * 7) % 24) as f32 * 0.008);
                            pen.thread(50, |u| bend(out, out.mix(hit, 0.33) + arc, out.mix(hit, 0.7) + arc, hit)(u) + side * (1.0 - u), 0.0025, LOST, |u| {
                                if u > way_in { 0.0 } else { 2.6 * (-(way_in - u) * 3.5).exp() * (1.0 - ease((way_in - 1.0) / 0.25)) }
                            });
                        }
                    }));
                }
                if since > 0.0 && since < 1.6 {
                    parts.push(Box::new(move |pen| {
                        let mut dice = Dice::new(700 + k as u64);
                        for _ in 0..150 {
                            let v = (way * 1.3 + dice.on_ball()).unit() * (0.6 + 2.6 * dice.one());
                            let place = |s: f32| hit + v * ((1.0 - (-3.2 * s).exp()) / 3.2) + V(0.0, -0.18 * s * s, 0.0);
                            let left = (-since * (2.0 + 2.0 * dice.one())).exp();
                            pen.thread(3, |u| place((since - 0.05 * (1.0 - u)).max(0.0)), 0.002, LOST.mix(V(1.0, 0.85, 0.6), left), |u| 1.9 * left * u);
                        }
                        pen.dot(hit, 0.05, V(1.0, 0.62, 0.36) * (700.0 * (-since * 11.0).exp()));
                        pen.dot(hit, 0.26, V(1.0, 0.36, 0.13) * (1500.0 * (-since * 6.0).exp()));
                    }));
                }
            }
        }

        // Another agent: 27 of them. The advice reaches 26, and the lock closes around 7 of the 26 others.
        let come = ease((t - OTHER - 0.3) / 1.4);
        if come > 0.0 {
            let away = ease((t - END + 0.2) / 3.0);
            let rest = 1.0 - away;
            for (i, a) in self.agents.iter().enumerate() {
                let show = ease((t - OTHER - 0.3 - i as f32 * 0.03) / 0.9) * rest;
                let place = a.at + V(0.0, 0.06 * (t * 0.7 + i as f32).sin(), 0.0) + V(0.0, 0.0, -2.0 * (1.0 - come)) + V(-15.0 + 4.6 * a.at.0, 0.5 + 3.4 * a.at.1, -30.0) * away;
                // With limits: the same colour, half the light.
                let much = if a.advice > 1.5 { 1.0 } else { 0.4 };
                let read = if a.advice > 0.0 { ease((t - a.advice_at - FLY) / 0.35) * mix(1.0, 0.55, ease((t - TAKE) / 0.8)) } else { 0.0 };
                let lit = read * much;
                let flash = if a.advice > 0.0 { bump(t - a.advice_at - FLY - 0.12, 0.16) * much } else { 0.0 };
                orb(&mut parts, place, 0.32, eye, t, 40 + i as u64, show * (0.95 + 0.6 * lit), PALE.mix(ADVICE, read), 0.35 + 1.7 * lit + 3.4 * flash, (150, 700));
                // Two lines of advice for each agent.
                let sent = (t - a.advice_at) / FLY;
                let still = within(t, READ, TAKE + 0.9, 0.9);
                if sent > 0.0 && still > 0.0 {
                    let (one, two) = (ends[0], ends[1]);
                    parts.push(Box::new(move |pen| {
                        let mut dice = Dice::new(2000 + i as u64);
                        for k in 0..if a.advice > 1.5 { 20 } else { 9 } {
                            let (d, late, from) = (dice.on_ball(), dice.one(), if k % 2 == 0 { one } else { two });
                            let to = if a.advice > 0.0 { place + d * 0.2 } else { place + V(1.6, 0.9 + d.1, d.2) };
                            let (b1, b2) = (from + V(1.0, d.1 * 0.2, d.2 * 0.5), to + V(-1.0, d.1 * 0.5 + (from.1 - to.1) * 0.15, d.2 * 0.5));
                            pen.thread(40, bend(from, b1, b2, to), 0.0014, ADVICE, |u| {
                                let past = if a.advice > 0.0 { 1.0 - 0.4 * u } else { 1.0 - ease((u - 0.45) / 0.4) };
                                let head = sent * 1.1 - late * 0.1;
                                still * past * ease(u / 0.06) * (if u < head { 1.5 * (-(head - u) * 7.0).exp() } else { 0.0 } + ease((head - u) / 0.1) * (0.022 + 0.55 * pulse(u, t * 0.7 + late)))
                            });
                        }
                    }));
                }
                // The lock: written for the first agent, so that one has it already.
                let sent = (t - a.lock_at) / FLY;
                let still = within(t, TAKE, END + 0.9, 0.9);
                if a.lock >= 0.0 && sent > 0.0 && still > 0.0 {
                    let from = ends[2];
                    let takes = a.lock > 0.0;
                    parts.push(Box::new(move |pen| {
                        let mut dice = Dice::new(3000 + i as u64);
                        for _ in 0..if takes { 18 } else { 7 } {
                            let (d, late) = (dice.on_ball(), dice.one());
                            let to = place + d * 0.36;
                            let stop = if takes { 1.0 } else { 0.34 + 0.22 * late };
                            let way = bend(from, from + V(1.1, d.1 * 0.2 - 0.2, d.2 * 0.5), to + V(-1.0, d.1 * 0.4 + (from.1 - to.1) * 0.2, d.2 * 0.5), to);
                            let head = (sent * 1.1 - late * 0.1).min(stop);
                            let broken = if takes { 1.0 } else { (-(sent - stop).max(0.0) * 1.8).exp() };
                            pen.thread(40, &way, 0.0014, LOCK, |u| {
                                still * broken * ease(u / 0.06) * if u < head { 1.4 * (-(head - u) * 7.0).exp() * (1.0 - ease(sent - 1.2)) + if takes { 0.035 + 0.6 * pulse(u, t * 0.6 + late) } else { 0.05 } } else { 0.0 }
                            });
                            if !takes && sent > stop {
                                // It doesn't get there: the light falls apart on the way.
                                let (s, end) = ((sent - stop) * FLY, way(stop));
                                for _ in 0..7 {
                                    let v = dice.on_ball();
                                    pen.dot(end + v * (0.55 * (1.0 - (-1.8 * s).exp())) + V(0.12 * s, -0.10 * s * s, 0.0), 0.003, LOCK.mix(PALE, 0.4) * (1.7 * still * (-s * 1.7).exp()));
                                }
                            }
                        }
                    }));
                }
                let has = if a.lock < 0.0 { 0.35 * ease((t - TAKE) / 1.0) } else if a.lock > 0.0 { if a.lock > 1.5 { 1.0 } else { 0.7 } } else { 0.0 };
                let closed = if a.lock < 0.0 { 1.0 } else { ease((t - a.lock_at - FLY + 0.1) / 0.6) };
                if has > 0.0 && closed > 0.0 {
                    let since = t - a.lock_at - FLY - 0.3;
                    shell(&mut parts, &self.small, place, 0.45, eye, t, closed, V(-1.0, 0.0, 0.2).unit(), LOCK, 0.85 * has * rest, move |_| if since > 0.0 { 2.0 * (-since * 3.5).exp() } else { 0.0 });
                }
            }
        }

        film.expose(&cam, &parts);
        drop(parts);
        film.glow(0.17);
        // A little air, so that the space around the light isn't empty. It takes the colour of what is told.
        let air = V(0.10, 0.16, 0.34).mix(ADVICE * 0.45, 0.75 * clamp(told(0))).mix(LOCK * 0.36, 0.75 * clamp(told(2)));
        film.haze(cam.middle, 620.0 * self.fine, air * (0.021 * ease(t / 2.0)));
    }

    fn label(&self, words: usize, at: V, high: f32, color: V, show: f32) -> Part<'_> {
        let words = &self.written[words];
        Box::new(move |pen| {
            for (x, y) in &words.points {
                pen.dot(at + V((x - words.wide / 2.0) * high, y * high, 0.0), 0.002, color * (0.30 * show));
            }
        })
    }

    /// The text beside the picture, on top of it, written from left to right.
    fn print(&self, t: f32, w: usize, dark: f32, out: &mut [u8]) {
        for s in self.said.iter().filter(|s| t > s.from && t < s.to) {
            let (leave, large) = (1.0 - ease((t - s.to + 0.45) / 0.4), self.fine * 420.0);
            for y in 0..s.h {
                for x in 0..s.w {
                    let m = s.mask[y * s.w + x];
                    if m > 0 {
                        let k = m as f32 / 255.0 * leave * dark * ease(((t - s.from) * 1.9 - x as f32 / large) / 0.5);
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

/// A curve through space, from `a` to `d`.
fn bend(a: V, b: V, c: V, d: V) -> impl Fn(f32) -> V {
    move |u| {
        let v = 1.0 - u;
        a * (v * v * v) + b * (3.0 * v * v * u) + c * (3.0 * v * u * u) + d * (u * u * u)
    }
}

/// Light that travels: short bright pieces, three on each thread.
fn pulse(u: f32, t: f32) -> f32 {
    let x = (u * 1.6 - t).rem_euclid(1.0) - 0.5;
    bump(x, 0.055)
}

/// Once around a rectangle with round corners.
fn frame(u: f32, half: f32, tall: f32) -> V {
    let a = u * TAU;
    let (c, s) = (a.cos(), a.sin());
    let k = (c.abs().powi(8) + s.abs().powi(8)).powf(-1.0 / 8.0);
    V(c * k * half, s * k * tall, 0.0)
}

/// A sheet of glass: its edge, its thickness, and dust in it that catches the light.
fn page(pen: &mut Pen, on: impl Fn(f32, f32) -> V, show: f32, t: f32, half: f32, tall: f32) {
    const FOLD: f32 = 0.30;
    let corners = [(-half, -tall), (half, -tall), (half, tall - FOLD), (half - FOLD, tall), (-half, tall), (-half, -tall)];
    let around = |u: f32, z: f32| {
        let at = (u * 5.0).min(4.9999);
        let (i, v) = (at as usize, at.fract());
        on(mix(corners[i].0, corners[i + 1].0, v), mix(corners[i].1, corners[i + 1].1, v)) + V(0.0, 0.0, z)
    };
    let sweep = |u: f32| 0.5 + 1.6 * bump((u - t * 0.07).rem_euclid(1.0) - 0.5, 0.10);
    pen.thread(100, |u| around(u, 0.0), 0.0035, PALE, |u| 0.75 * show * sweep(u));
    pen.thread(100, |u| around(u, -0.07), 0.002, PALE, |u| 0.22 * show * sweep(u));
    pen.thread(20, |u| on(mix(half - FOLD, half, u), tall - FOLD), 0.002, PALE, |_| 0.45 * show);
    pen.thread(20, |u| on(half - FOLD, mix(tall - FOLD, tall, u)), 0.002, PALE, |_| 0.45 * show);
    let mut dice = Dice::new(77);
    for _ in 0..9000 {
        let (x, y, k) = (dice.around(half), dice.around(tall), dice.one());
        if x < half - FOLD || y < tall - FOLD {
            let sheen = 0.35 + 1.4 * bump(x * 0.8 + y * 0.35 - ((t * 0.32).rem_euclid(6.0) - 3.0), 0.45);
            pen.dot(on(x, y) + V(0.0, 0.0, -0.05 * k), 0.002, V(0.45, 0.6, 1.0) * (0.10 * show * sheen * k));
        }
    }
}

/// An agent: threads that run around a ball, points between them, and a light inside.
#[allow(clippy::too_many_arguments)]
fn orb<'a>(parts: &mut Vec<Part<'a>>, at: V, r: f32, eye: V, t: f32, seed: u64, show: f32, tint: V, inner: f32, (threads, points): (usize, usize)) {
    if show <= 0.001 {
        return;
    }
    let toward = (eye - at).unit();
    let own = seed as f32 * 1.7;
    // The far side is seen through the ball, and the rim is where most threads lie behind one another.
    let lamp = V(-0.55, 0.62, 0.56).unit();
    let seen = move |d: V| {
        let (front, lit) = (d.dot(toward), 0.5 + 0.5 * d.dot(lamp));
        let near = if front > 0.0 { 0.25 + 0.75 * front } else { 0.10 };
        near * (0.10 + 1.5 * lit * lit * lit) + (1.0 - front.abs()).powi(4) * (0.25 + 1.3 * lit * lit)
    };
    let swirl = move |p: V| V((3.1 * p.1 + 0.7 + own).sin(), (2.7 * p.2 + 1.9 + own).sin(), (3.3 * p.0 + 2.6).sin()).unit();
    let spin = move |p: V| p.turn(V(0.12, 0.99, 0.05).unit(), t * 0.16 + own);
    let big = r > 0.6;
    for piece in 0..threads.div_ceil(150) {
        parts.push(Box::new(move |pen| {
            let mut dice = Dice::new(seed * 1000 + piece as u64);
            for _ in 0..150 {
                let (p, long, phase, high) = (dice.on_ball(), 0.35 + 1.0 * dice.one(), dice.one(), dice.one());
                let axis = swirl(p);
                let k = 1.0 + 0.05 * (high - 0.5) + if high > 0.93 { 0.10 * high } else { 0.0 };
                let way = |u: f32| spin(p.turn(axis, (u - 0.5) * long + (t * 0.35 + phase * TAU).sin() * 0.2));
                let light = seen(way(0.5));
                pen.thread(if big { 14 } else { 7 }, |u| at + way(u) * (r * k), 0.0012, tint, |u| show * light * (PI * u).sin() * (0.13 + 0.95 * pulse(u, t * 0.35 + phase)) * if big { 1.0 } else { 0.9 });
            }
        }));
    }
    parts.push(Box::new(move |pen| {
        let mut dice = Dice::new(seed * 1000 + 999);
        for _ in 0..points {
            let (p, k) = (dice.on_ball(), dice.one());
            let d = spin(p.turn(swirl(p), 0.25 * (t * 0.3 + k * TAU).sin()));
            let shine = 0.5 + 0.5 * (t * (1.0 + 2.0 * k) + k * 90.0).sin();
            pen.dot(at + d * (r * (0.985 + 0.05 * k)), 0.0015, tint.mix(V(1.0, 1.0, 1.0), 0.25) * (show * seen(d) * (0.10 + 0.55 * k.powi(6) * shine)));
        }
        // The light inside. Its strength is per area, so that a small agent is as bright as a big one.
        let area = r * r;
        for i in 0..60 {
            let p = dice.on_ball() * (0.42 * dice.one());
            let turn = spin(p).turn(V(0.3, 0.2, 0.9).unit(), t * 0.5 + i as f32);
            pen.dot(at + turn * r, 0.20 * r, tint * (inner * show * area * 13.0));
        }
    }));
}

/// A shell of triangles that closes from `door` on. `struck` adds light by direction.
#[allow(clippy::too_many_arguments)]
fn shell<'a>(parts: &mut Vec<Part<'a>>, ball: &'a Ball, at: V, r: f32, eye: V, t: f32, closed: f32, door: V, color: V, show: f32, struck: impl Fn(V) -> f32 + Sync + 'a) {
    let toward = (eye - at).unit();
    let turn = move |d: V| d.turn(V(0.2, 0.96, 0.1).unit(), t * 0.12);
    parts.push(Box::new(move |pen| {
        for (a, b) in &ball.edges {
            let (a, b) = (turn(*a), turn(*b));
            let mid = (a + b).unit();
            let angle = mid.dot(door).clamp(-1.0, 1.0).acos();
            let there = ease((closed * 1.15 * PI - angle) / 0.5);
            if there <= 0.0 {
                continue;
            }
            let front = mid.dot(toward);
            let edge = bump(closed * 1.15 * PI - angle, 0.25) * (1.0 - closed) * 4.0;
            let light = show * there * (0.10 + 0.26 * clamp(front) + 0.75 * (1.0 - front.abs()).powi(3) + edge + struck(mid));
            pen.thread(6, |u| at + a.mix(b, u).unit() * r, 0.0022, color, |_| light);
            pen.dot(at + a * r, 0.004, color * (light * 1.6));
        }
    }));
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
        let dark = 1.0 - ease((t - LAST + 0.9) / 0.85);
        scene.draw(t, &mut film);
        film.develop(frame, dark, &mut picture);
        scene.print(t, w, dark, &mut picture);
        out.write_all(&picture).expect("the reader of the frames is gone");
    }
}
