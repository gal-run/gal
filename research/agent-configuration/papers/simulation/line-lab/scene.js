// "Line lab": draws every frame from the time alone, out of lines-20261214.json (as window.LINES). HyperFrames seeks it with "hf-seek" events.
// The clock is the music's, 120 beats a minute: 0 s an agent; 4 s the page; 10 s advice; 14 s a lock; 18 s another agent; 20 s who reads the advice; 24 s who takes the lock; 28 s two questions.
(() => {
  const { count: COUNT, agents: AGENTS } = window.LINES
  const root = document.getElementById('stage'), canvas = document.getElementById('picture'), ctx = canvas.getContext('2d')
  const W = +root.dataset.width, H = +root.dataset.height, wide = W > H, scale = window.devicePixelRatio || 1
  canvas.width = W * scale
  canvas.height = H * scale

  const ADVICE = '#a88bff', LOCK = '#8fdcff', LOST = '#ff8a66', IDEA = '#8df0a8', TEXT = '#f2f2f2', DIM = '#8b8d94', FONT = '"JetBrains Mono"'
  const PAGE = 4, SOFT = 10, HARD = 14, OTHER = 18, READ = 20, TAKE = 24, END = 28
  const L = wide
    ? { cx: 606, cy: 520, unit: 73, label: 27, text: [1236, 404], size: 58, line: 76, note: [70, 1020], foot: [1236, 1020] }
    : { cx: 536, cy: 440, unit: 63, label: 24, text: [70, 930], size: 50, line: 64, note: [70, 1272], foot: [70, 1306] }

  const clamp = (x) => Math.min(1, Math.max(0, x)), ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x) }, out = (x) => 1 - (1 - clamp(x)) ** 3
  const mix = (a, b, k) => a + (b - a) * k, blend = (p, q, k) => p.map((v, i) => mix(v, q[i], k)), within = (t, from, to, soft = 0.5) => ease((t - from) / soft) * (1 - ease((t - to + soft) / soft))
  // a small generator for whatever carries no data: the stars and the shape of the threads
  const noise = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296 }

  // ---- the camera ----
  let view
  function look(t) {
    const yaw = -0.2 + 0.16 * Math.sin(t * 0.21) + 0.22 * ease((t - OTHER) / 9), pitch = 0.1 + 0.06 * Math.sin(t * 0.17 + 1), roll = 0.018 * Math.sin(t * 0.13)
    view = { cy: Math.cos(yaw), sy: Math.sin(yaw), cp: Math.cos(pitch), sp: Math.sin(pitch), cr: Math.cos(roll), sr: Math.sin(roll), near: 1 + 0.02 * Math.sin(t * 0.19) }
  }
  function at([x, y, z = 0]) {
    const x1 = x * view.cy + z * view.sy, z1 = z * view.cy - x * view.sy, y1 = y * view.cp - z1 * view.sp, z2 = z1 * view.cp + y * view.sp
    const k = (28 / (28 - z2)) * L.unit * view.near, x2 = x1 * view.cr - y1 * view.sr, y2 = x1 * view.sr + y1 * view.cr
    return [L.cx + x2 * k, L.cy - y2 * k, k / L.unit]
  }

  // ---- drawing ----
  function line(points, color, width, alpha, glow = 0) {
    if (alpha <= 0.002 || points.length < 2) return
    ctx.beginPath()
    points.forEach((p, i) => { const [x, y] = at(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y) })
    ctx.strokeStyle = color
    if (glow) { ctx.globalAlpha = alpha * 0.16; ctx.lineWidth = width + glow; ctx.stroke() }
    ctx.globalAlpha = alpha
    ctx.lineWidth = width
    ctx.stroke()
  }
  function dot(p, r, color, alpha) {
    if (alpha <= 0.002) return
    const [x, y, k] = at(p)
    ctx.globalAlpha = alpha
    ctx.beginPath()
    ctx.arc(x, y, r * k, 0, 7)
    ctx.fillStyle = color
    ctx.fill()
  }
  function write(words, x, y, size, color, alpha, align = 'left', weight = 400) {
    if (alpha <= 0) return
    ctx.globalAlpha = alpha
    ctx.font = `${weight} ${size}px ${FONT}`
    ctx.textAlign = align
    ctx.fillStyle = color
    ctx.fillText(words, x, y)
  }
  /** Words that lie on a surface of the space, so that they turn with it. */
  function print(words, p, size, color, alpha) {
    const o = at(p), a = at([p[0] + 1, p[1], p[2]]), b = at([p[0], p[1] + 1, p[2]]), u = 100
    ctx.save()
    ctx.transform((a[0] - o[0]) / u, (a[1] - o[1]) / u, (o[0] - b[0]) / u, (o[1] - b[1]) / u, o[0], o[1])
    write(words, 0, 0, size * u, color, alpha, 'left', 500)
    ctx.restore()
  }

  // ---- what never changes ----
  const star = noise(3), stars = Array.from({ length: 520 }, () => [mix(-26, 20, star()), mix(-13, 13, star()), mix(-16, 9, star()), star(), star()])
  const ball = (n) => Array.from({ length: n }, (_, i) => { const y = 1 - (2 * i + 1) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996; return [r * Math.cos(a), y, r * Math.sin(a)] })
  const BIG = ball(360), SMALL = ball(64), STEPS = 30
  const HOME = [1, 0, 0], KEYS = [5.6, 0, 0], RIGHT = -2.15, ROW = [1.15, 0.05, -1.05]
  const spot = AGENTS.map((_, i) => { const r = 4 * Math.sqrt((i + 0.4) / AGENTS.length), a = i * 2.39996 + 0.6; return [2.75 + r * Math.cos(a) * 0.94, r * Math.sin(a) * 1.28, 0.9 * Math.sin(i * 1.7)] })
  const shape = noise(41)
  /** One thread from a to b: a curve with a bend of its own. */
  function thread(a, b, spread, sink = 0) {
    const up = (shape() - 0.5) * spread, deep = (shape() - 0.5) * spread * 1.3
    return Array.from({ length: STEPS + 1 }, (_, i) => { const s = i / STEPS, bow = Math.sin(Math.PI * s), k = s * s * (3 - 2 * s); return [mix(a[0], b[0], s), mix(a[1], b[1], k) + up * bow - sink * bow, mix(a[2] || 0, b[2] || 0, k) + deep * bow] })
  }
  const near = (p, r) => { const a = shape() * 6.283, d = r * Math.sqrt(shape()); return [p[0] - 0.25 * r, p[1] + d * Math.sin(a), p[2] + d * Math.cos(a)] }
  const bundle = (n, make) => Array.from({ length: n }, (_, i) => ({ points: make(i), late: shape(), bright: 0.45 + 0.55 * shape() }))
  const told = ROW.map((y) => bundle(22, () => thread([RIGHT, y, 0], near(HOME, 1.25), 1.5)))
  const missed = [0, 1].map((r) => bundle(9, (i) => thread([RIGHT, ROW[r], 0], [7.6 + 2 * shape(), (r ? -1 : 1) * (2.6 + 1.6 * shape()), (shape() - 0.5) * 3], 1.8)))
  const tries = Array.from({ length: 6 }, (_, k) => bundle(16, () => thread(near([HOME[0] + 1, 0, 0], 1), near(KEYS, 0.8), 0.9)))
  const reach = spot.map((p) => bundle(8, (i) => thread([RIGHT, ROW[i % 2], 0], near(p, 0.3), 1.6)))
  const carry = spot.map((p) => bundle(8, () => thread([RIGHT, ROW[2], 0], near(p, 0.3), 1.6)))
  const upTo = (points, from, to) => {
    const a = clamp(from) * STEPS, b = clamp(to) * STEPS, cut = (k) => { const n = Math.min(STEPS - 1, Math.floor(k)); return points[n].map((v, d) => mix(v, points[n + 1][d], k - n)) }
    return b <= a ? [] : [cut(a), ...points.slice(Math.floor(a) + 1, Math.floor(b) + 1), cut(b)]
  }

  /** Threads that grow from `from` and then carry light, again and again. */
  function stream(set, t, from, color, alpha, { speed = 0.9, every = 1.6 } = {}) {
    for (const s of set) {
      const grown = clamp((t - from - s.late * 0.5) / speed)
      line(upTo(s.points, 0, grown), color, 1.1, 0.4 * s.bright * alpha)
      if (grown < 0.02) continue
      const p = grown < 1 ? grown : ((t - from + s.late * every) % every) / speed
      if (p <= 1.15) line(upTo(s.points, p - 0.16, p), '#fff', 1.5, 0.8 * s.bright * alpha, 3)
    }
  }

  /** An agent: a turning ball of points. */
  function agent(p, r, t, points, color, alpha, light = 0) {
    if (alpha <= 0.002) return
    const [x, y, k] = at(p), radius = r * L.unit * k, turn = t * 0.45 + p[1], c = Math.cos(turn), s = Math.sin(turn)
    const glow = ctx.createRadialGradient(x, y, 0, x, y, radius * 1.55)
    glow.addColorStop(0, color); glow.addColorStop(1, 'rgba(0,0,0,0)')
    ctx.globalAlpha = (0.13 + 0.3 * light) * alpha; ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(x, y, radius * 1.55, 0, 7); ctx.fill()
    for (const [a, b, d] of points) {
      const z = d * c - a * s
      dot([p[0] + r * (a * c + d * s), p[1] + r * b, p[2] + r * z], (points === BIG ? 1.5 : 1.15) + 0.9 * (z + 1) / 2, color, (0.16 + 0.42 * (z + 1)) * alpha)
    }
  }
  const ring = (p, r, tilt, from = 0, n = 60) => Array.from({ length: n + 1 }, (_, i) => { const a = from + (i / n) * 6.2832; return [p[0] + r * Math.cos(a), p[1] + r * Math.sin(a) * Math.cos(tilt), p[2] + r * Math.sin(a) * Math.sin(tilt)] })

  const WORDS = ['Keep answers short.', 'Write tests first.', 'Never open passwords.']
  function page(t, show) {
    const left = -7.45, right = RIGHT, top = 2.35, low = -2.1, fold = 0.7, edge = (z) => [[left, top, z], [right - fold, top, z], [right, top - fold, z], [right, low, z], [left, low, z], [left, top, z]]
    for (let i = 7; i > 0; i--) line(edge(-i * 0.13), '#fff', 1, 0.12 * show)
    ctx.beginPath()
    edge(0).forEach((p, i) => { const [x, y] = at(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y) })
    ctx.fillStyle = '#000'; ctx.globalAlpha = 0.75 * show; ctx.fill()
    line(edge(0), '#fff', 2, 0.9 * show, 5)
    line([[right - fold, top, 0], [right - fold, top - fold, 0], [right, top - fold, 0]], '#fff', 1.5, 0.75 * show)
    const lock = t >= TAKE && t < END ? 1 : within(t, HARD, OTHER), soft = Math.max(within(t, SOFT, HARD), within(t, READ, TAKE)), kinds = ease((t - SOFT) / 0.6)
    WORDS.forEach((words, i) => {
      const mine = i < 2 ? ADVICE : LOCK, shown = Math.floor(clamp((t - PAGE - 0.5 - i * 0.7) / 0.6) * words.length), off = i < 2 ? lock : soft
      const color = kinds > 0.5 && (i < 2 || t >= HARD) ? mine : TEXT
      print(words.slice(0, shown), [left + 0.36, ROW[i] - 0.13, 0.02], 0.38, color, show * (1 - 0.72 * off))
    })
  }

  /** The lock: a curved wall between the agent and what it may not open. */
  function wall(t, show) {
    const grown = out((t - HARD - 0.5) / 0.6), k = grown * show, r = 2.75, span = 0.62, bow = (z) => Array.from({ length: 41 }, (_, i) => { const a = mix(-span, span * mix(-1, 1, grown), i / 40); return [HOME[0] + r * Math.cos(a), r * Math.sin(a) * 1.25, z] })
    if (k <= 0) return
    for (let i = 12; i >= 0; i--) line(bow(mix(1.4, -1.4, i / 12)), LOCK, i ? 1.1 : 2.6, (i ? 0.22 : 1) * k, i ? 0 : 9)
    for (let a = -span; a <= span + 0.001; a += span / 9) line([1.4, -1.4].map((z) => [HOME[0] + r * Math.cos(a), r * Math.sin(a) * 1.25, z]), LOCK, 1, 0.3 * k)
  }
  function secret(t, show) {
    const w = 0.85, h = 1.1, box = (z) => [[-w, h], [w, h], [w, -h], [-w, -h], [-w, h]].map(([x, y]) => [KEYS[0] + x, KEYS[1] + y, z])
    for (let i = 6; i > 0; i--) line(box(-i * 0.12), '#fff', 1, 0.13 * show)
    line(box(0), '#fff', 2, 0.9 * show, 4)
    for (let i = 0; i < 3; i++) for (let j = 0; j < 5; j++) dot([KEYS[0] - 0.5 + j * 0.25, KEYS[1] + 0.5 - i * 0.5, 0], 3.4, TEXT, 0.85 * show)
    const [x, y] = at([KEYS[0], h + 0.4, 0])
    write('passwords', x, y, L.label, TEXT, show, 'center', 500)
  }

  /** Faint circles and rays behind everything, as in the films before this one. */
  function space(show) {
    const circle = (r, n = 90) => Array.from({ length: n + 1 }, (_, i) => { const a = (i / n) * 6.2832; return [1.4 + r * Math.cos(a), r * Math.sin(a) * 0.72, -3.2] })
    for (let r = 2.2; r <= 13; r += 1.2) line(circle(r), '#fff', 1, 0.085 * show)
    for (let a = 0; a < 6.283; a += 0.1309) line([2.2, 13].map((r) => [1.4 + r * Math.cos(a), r * Math.sin(a) * 0.72, -3.2]), '#fff', 1, 0.055 * show)
  }

  function one(t) {                                                      // the first agent, and what one page does to it
    const show = ease((t - 0.2) / 1.6), go = ease((t - OTHER) / 1.1), alone = 1 - go, soft = within(t, SOFT, HARD), hard = within(t, HARD, OTHER + 0.4)
    if (alone <= 0) return
    const tint = soft > 0.5 ? ADVICE : TEXT
    ctx.globalCompositeOperation = 'lighter'
    if (t >= PAGE) for (let i = 0; i < 3; i++) {
      const base = within(t, PAGE + 1 + i * 0.7, SOFT + 0.3), mine = i < 2 ? soft : 0
      stream(told[i], t, PAGE + 1 + i * 0.7, TEXT, 0.75 * base)
      if (mine > 0) stream(told[i], t, PAGE + 1 + i * 0.7, ADVICE, mine)
    }
    if (soft > 0) for (const set of missed) stream(set, t, SOFT + 1.6, ADVICE, 0.9 * soft, { speed: 1.4, every: 1.8 })
    ctx.globalCompositeOperation = 'source-over'
    agent(HOME, 1.62 * (1 + 0.02 * Math.sin(t * 2)) * mix(1, 0.35, go), t, BIG, tint, show * alone, soft * 0.6 + 0.25 * within(t, 5, SOFT))
    if (t < PAGE + 0.6) { const [x, y] = at([HOME[0], 2.2, 0]); write('AI agent', x, y, L.label, TEXT, show * (1 - ease((t - PAGE) / 0.5)), 'center', 500) }
    if (hard <= 0) return
    secret(t, hard)
    ctx.globalCompositeOperation = 'lighter'
    tries.forEach((set, k) => {
      const from = HARD + 1.2 + k * 0.5
      for (const s of set) {
        const p = (t - from - s.late * 0.12) / 0.75, stop = 0.36
        if (p <= 0) continue
        line(upTo(s.points, 0, Math.min(stop, p)), TEXT, 1.1, 0.34 * s.bright * hard * (1 - 0.6 * ease((p - stop) / 1.6)))
        if (p < stop + 0.2) line(upTo(s.points, Math.min(stop, p) - 0.16, Math.min(stop, p)), '#fff', 1.6, 0.85 * s.bright * hard, 3)
        const spark = (p - stop) / 0.6
        if (spark > 0 && spark < 1) { const e = upTo(s.points, 0, stop).at(-1); dot([e[0] - 0.12 * spark, e[1] + (s.late - 0.5) * 2.2 * out(spark), e[2]], 2.3, LOCK, (1 - spark) * hard) }
      }
    })
    ctx.globalCompositeOperation = 'source-over'
    wall(t, hard)
  }

  function many(t) {                                                     // the other agents, and what the same page does to them
    const k = out((t - OTHER) / 1.5)
    if (k <= 0) return
    const read = 1 - ease((t - TAKE + 0.3) / 0.6), last = t >= TAKE - 0.3, dim = 1 - 0.35 * ease((t - END) / 1)
    ctx.globalCompositeOperation = 'lighter'
    AGENTS.forEach((a, i) => {
      if (a.advice && read > 0) for (const s of reach[i]) {
        const p = (t - a.advice_at - s.late * 0.15) / 0.8, strong = (a.advice === 2 ? 1 : 0.6) * s.bright * read
        line(upTo(s.points, 0, p), ADVICE, 1.1, mix(0.5, 0.2, ease((p - 1) / 1)) * strong)
        if (p < 1.2) line(upTo(s.points, p - 0.2, p), '#fff', 1.5, 0.8 * strong, 3)
      }
      if (!last || a.lock === null) return
      for (const s of carry[i]) {
        const p = (t - a.lock_at - s.late * 0.15) / 0.8, end = a.lock ? 1 : 0.42 + 0.2 * s.late, head = Math.min(p, end), gone = a.lock ? 0 : ease((p - end) / 1.1)
        line(upTo(s.points, 0, head), a.lock ? LOCK : LOST, 1.1, (a.lock ? mix(0.6, 0.34, ease(p - 1)) : 0.34 * (1 - 0.72 * gone)) * s.bright * dim)
        if (p < end + 0.2) line(upTo(s.points, head - 0.2, head), '#fff', 1.5, 0.8 * s.bright, 3)
        if (!a.lock && gone > 0 && gone < 1) { const e = upTo(s.points, 0, end).at(-1); dot([e[0], e[1] - 0.9 * gone, e[2]], 2, LOST, (1 - gone) * 0.9) }
      }
    })
    ctx.globalCompositeOperation = 'source-over'
    AGENTS.forEach((a, i) => {
      const p = blend(HOME, spot[i], k), advice = ease((t - a.advice_at - 0.75) / 0.35) * (a.advice ? 1 : 0) * read, lock = last && a.lock !== null ? ease((t - a.lock_at - 0.75) / 0.35) * (a.lock ? 1 : 0) : 0
      const color = lock > 0.5 ? LOCK : advice > 0.5 ? ADVICE : '#d5d7de', bright = Math.max(advice, lock), mine = a.lock === null && last ? 0.55 : 1
      agent(p, mix(0.2, 0.52, k) * (1 + 0.12 * bright), t, SMALL, color, k * mix(0.8, 1, bright) * mine, 0.75 * bright)
      if (lock > 0) for (const tilt of [0.5, -0.5]) line(ring(p, 0.8, tilt + 0.15 * Math.sin(t + i), t * 0.4).slice(0, 2 + Math.round(59 * lock)), LOCK, 1.7, 0.9 * lock, 4)
    })
  }

  /** A block of large lines, each coming in a little after the one before. */
  function headline(lines, t, from, to) {
    const [x, y] = L.text, leave = 1 - ease((t - to + 0.3) / 0.3)
    let row = 0
    for (const [words, tint, start = from] of lines) {
      const k = out((t - start - row * 0.07) / 0.5)
      if (words) write(words, x, y + row * L.line + 14 * (1 - k), L.size, tint, k * leave, 'left', 500)
      row += words ? 1 : 0.6
    }
  }

  function draw(t) {
    ctx.setTransform(scale, 0, 0, scale, 0, 0)
    ctx.globalAlpha = 1
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, W, H)
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'
    look(t)
    for (const [x, y, z, size, twinkle] of stars) dot([((x + t * 0.06 + 26) % 46) - 26, y, z], 0.8 + size * 1.5, '#fff', 0.12 + 0.55 * size * (0.5 + 0.5 * Math.sin(t * 0.8 + twinkle * 40)))
    space(ease(t / 2))
    one(t)
    many(t)
    page(t, ease((t - PAGE) / 0.8))

    // the text stays readable where a thread or a star passes behind it
    const [x0, y0, x1, y1] = wide ? [1130, 0, 1220, 0] : [0, 800, 0, 860], shade = ctx.createLinearGradient(x0, y0, x1, y1)
    shade.addColorStop(0, 'rgba(0,0,0,0)'); shade.addColorStop(1, '#000'); ctx.globalAlpha = 1; ctx.fillStyle = shade; ctx.fillRect(x0, y0, W - x0, H - y0)

    headline([['An AI agent', TEXT], ['writes code', TEXT], ['for you.', TEXT]], t, 0.4, PAGE)
    headline([['You write down', TEXT], ['how it should', TEXT], ['work.', TEXT], ['', TEXT], ['That page is its', IDEA, 7.4], ['configuration.', IDEA, 7.4]], t, PAGE + 0.2, SOFT)
    headline([['Some lines are', TEXT], ['advice.', ADVICE], ['', TEXT], ['The agent can', TEXT, SOFT + 1.8], ['ignore them.', TEXT, SOFT + 1.8]], t, SOFT + 0.1, HARD)
    headline([['Some lines are', TEXT], ['locks.', LOCK], ['', TEXT], ['It can\u2019t get past', TEXT, HARD + 1.5], ['a good one.', TEXT, HARD + 1.5]], t, HARD + 0.1, OTHER)
    headline([['Now change', TEXT], ['the agent.', TEXT]], t, OTHER + 0.1, READ)
    headline([['The advice', ADVICE], ['comes along.', ADVICE], ['', TEXT], [`${COUNT.advice} of ${COUNT.agents} agents`, TEXT, READ + 1.6], ['can read it.', TEXT, READ + 1.6]], t, READ + 0.1, TAKE)
    headline([['Most locks', LOCK], ['stay behind.', LOCK], ['', TEXT], [`${COUNT.lock} of ${COUNT.others} others`, TEXT, TAKE + 1.6], ['can use them.', TEXT, TAKE + 1.6]], t, TAKE + 0.1, END)
    headline([['So ask of', TEXT], ['every line:', TEXT], ['', TEXT], ['Does it arrive?', IDEA, END + 1], ['Does it hold?', IDEA, END + 2]], t, END + 0.1, 99)

    const [nx, ny] = L.note, [fx, fy] = L.foot, small = wide ? 19 : 17
    write(wide ? 'What the makers\u2019 own pages say, December 2026. Advice: AGENTS.md. Locks: hooks written for Claude Code.' : 'The makers\u2019 own pages, December 2026. AGENTS.md; Claude Code hooks.', nx, ny, small, DIM, within(t, READ + 0.4, END + 0.6))
    write('gal.run/research/configurations', wide ? fx : nx, wide ? fy : ny, wide ? 21 : 19, TEXT, ease((t - END - 2.6) / 0.8))

    const black = Math.max(1 - ease(t / 0.4), ease((t - 33.4) / 0.6))
    if (black > 0) { ctx.globalAlpha = black; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H) }
    ctx.globalAlpha = 1
  }

  let now = 0
  window.addEventListener('hf-seek', (event) => draw((now = event.detail.time)))
  window.drawLineLab = draw
  draw(0)
  document.fonts.ready.then(() => Promise.all([400, 500].map((w) => document.fonts.load(`${w} 20px ${FONT}`)))).then(() => draw(now))
})()
