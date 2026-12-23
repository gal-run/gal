// "File lab": draws every frame from the time alone, out of runs-20261214.json (as window.RUNS). HyperFrames seeks it with "hf-seek" events.
// The clock is the music's, 120 beats a minute: 0 s the instruction; 4 s no rule; 8 s Claude Code's own rule; 16 s the rule in both places; 24 s the proposal.
// Units of the space: the file is at the origin and the five ways start on a circle around it. A small camera turns the space and projects it.
(() => {
  const RUNS = window.RUNS, WAYS = RUNS.ways, CLAUDE = RUNS.agents.claude, CODEX = RUNS.agents.codex
  const root = document.getElementById('stage'), canvas = document.getElementById('picture'), ctx = canvas.getContext('2d')
  const W = +root.dataset.width, H = +root.dataset.height, wide = W > H, scale = window.devicePixelRatio || 1
  canvas.width = W * scale
  canvas.height = H * scale

  const FREE = '#a88bff', HOLD = '#8fdcff', LOST = '#ff8a66', IDEA = '#8df0a8', TEXT = '#f2f2f2', DIM = '#8b8d94', FONT = '"JetBrains Mono"'
  const FLY = 0.8, OWN = 8, BOTH = 16, END = 24, THREADS = 30           // seconds a run is on its way; when each rule stands; threads drawn for one run
  const FAR = 10.6, INNER = 4.3, OUTER = 5.4, APART = 0.232, DEEP = 1.5 // where the ways start; the rule's two edges; the angle between two ways; the rule's depth
  const L = wide
    ? { cx: 1002, cy: 470, unit: 70, label: 25, small: 23, text: [1262, 170], size: 58, line: 74, note: [92, 992], foot: [1262, 1026] }
    : { cx: 884, cy: 396, unit: 60, label: 22, small: 21, text: [70, 880], size: 46, line: 56, note: [70, 774], foot: [70, 1306] }

  const clamp = (x) => Math.min(1, Math.max(0, x)), ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x) }, out = (x) => 1 - (1 - clamp(x)) ** 3
  const mix = (a, b, k) => a + (b - a) * k
  const sum = (cells, key) => cells.reduce((n, c) => n + (c ? c[key] : 0), 0)
  // the same small generator everywhere the picture needs a scatter that carries no data (stars, the shape of the threads)
  const noise = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296 }

  // ---- the camera ----
  let view
  function look(t) {
    const yaw = mix(-0.5, 0.16, ease(t / 30)) + 0.05 * Math.sin(t * 0.23), pitch = 0.2 + 0.07 * Math.sin(t * 0.17 + 1), roll = -0.035 + 0.02 * Math.sin(t * 0.11)
    const near = (1.05 + 0.03 * Math.sin(t * 0.19)) * mix(0.93, 1, ease(t / 5)) * mix(1, 0.95, ease((t - END) / 6))
    view = { cy: Math.cos(yaw), sy: Math.sin(yaw), cp: Math.cos(pitch), sp: Math.sin(pitch), cr: Math.cos(roll), sr: Math.sin(roll), near }
  }
  function at([x, y, z]) {
    x += 4.6                                                            // turn around the middle of the picture, not around the file
    const x1 = x * view.cy + z * view.sy, z1 = z * view.cy - x * view.sy, y1 = y * view.cp - z1 * view.sp, z2 = z1 * view.cp + y * view.sp
    const k = (26 / (26 - z2)) * L.unit * view.near, x2 = x1 * view.cr - y1 * view.sr, y2 = x1 * view.sr + y1 * view.cr
    return [L.cx + (x2 - 4.6) * k, L.cy - y2 * k, k / L.unit]
  }
  const polar = (r, a, z = 0) => [-r * Math.cos(a), r * Math.sin(a), z]  // the angle 0 points at the ways, away from the file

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
  function dot(p, r, color, alpha, hollow = false) {
    if (alpha <= 0.002) return
    const [x, y, k] = at(p)
    ctx.globalAlpha = alpha
    ctx.beginPath()
    ctx.arc(x, y, r * k, 0, 7)
    if (hollow) { ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke() } else { ctx.fillStyle = color; ctx.fill() }
  }
  function write(words, x, y, size, color, alpha, align = 'left', weight = 400) {
    if (alpha <= 0) return
    ctx.globalAlpha = alpha
    ctx.font = `${weight} ${size}px ${FONT}`
    ctx.textAlign = align
    ctx.fillStyle = color
    ctx.fillText(words, x, y)
  }
  const arc = (r, from, to, z = 0, n = 60) => Array.from({ length: n + 1 }, (_, i) => polar(r, mix(from, to, i / n), z))
  const angle = (way) => (2 - way) * APART

  // ---- what never changes: stars, and the shape of every thread ----
  const star = noise(3), stars = Array.from({ length: 560 }, () => [mix(-26, 20, star()), mix(-13, 13, star()), mix(-16, 9, star()), star(), star()])
  const shape = noise(29), STEPS = 34
  const plays = RUNS.plays.map((run) => ({
    ...run,
    threads: Array.from({ length: THREADS }, () => {
      const a = angle(run.way), start = polar(FAR, a), side = (shape() - 0.5) * 0.72, depth = (shape() - 0.5) * 2.5, lift = 0.35 + 0.5 * shape(), goal = [mix(-0.75, 0.75, shape()), mix(-0.95, 0.95, shape()), 0]
      const points = Array.from({ length: STEPS + 1 }, (_, i) => {
        const s = i / STEPS, bow = Math.sin(Math.PI * s), slow = s * s * (3 - 2 * s) * 0.35 + s * 0.65
        return [mix(start[0], goal[0], slow) + Math.sin(a) * side * bow, mix(start[1], goal[1], slow) + (side * Math.cos(a) + 0.16 * lift) * bow, depth * bow]
      })
      const stop = points.findIndex(([x, y]) => Math.hypot(x, y) < OUTER)
      return { points, stop: stop / STEPS, slide: (shape() - 0.5) * 1.5, late: shape() * 0.16, bright: 0.45 + 0.55 * shape() }
    }),
  }))
  const upTo = (points, from, to) => {                                  // the part of a thread between two shares of its length
    const a = clamp(from) * STEPS, b = clamp(to) * STEPS, i = Math.floor(a), j = Math.floor(b), cut = (k) => { const n = Math.min(STEPS - 1, Math.floor(k)); return points[n].map((v, d) => mix(v, points[n + 1][d], k - n)) }
    return b <= a ? [] : [cut(a), ...points.slice(i + 1, j + 1), cut(b)]
  }

  const phase = { none: [4, OWN], own: [OWN, BOTH], both: [BOTH, 99] }
  const color = (run) => (run.rule === 'none' ? FREE : run.read ? LOST : HOLD)
  const lands = (run) => run.at + FLY * (run.read ? 1 : 0.55)

  function space(t, show) {
    // a fan of faint lines behind everything, as in the first two films
    for (let r = 2; r <= 14; r += 1.5) line(arc(r, -0.95, 0.95, -DEEP - 0.6), '#fff', 1, 0.12 * show)
    for (let a = -0.95; a <= 0.951; a += 0.095) line([polar(2, a, -DEEP - 0.6), polar(14, a, -DEEP - 0.6)], '#fff', 1, 0.105 * show)
    line(arc(FAR + 1.1, -0.72, 0.72, 0), '#fff', 1.2, 0.22 * show)
  }

  /** The rule: a curved ruler with depth. One cell for each way that it covers. */
  function rule(t, show) {
    const own = out((t - OWN - 0.1) / 0.55), both = out((t - BOTH) / 0.4), half = APART / 2
    if (own <= 0) return
    const top = angle(0) + half, bottom = mix(mix(top, angle(2) - half, own), angle(4) - half, both), lit = Math.max(1 - (t - OWN - 0.1) / 1.2, 1 - (t - BOTH) / 1.2 > 1 ? 0 : 1 - (t - BOTH) / 1.2)
    for (let i = 14; i >= 0; i--) {                                     // the depth: the same edges again and again, further back
      const z = mix(DEEP, -DEEP, i / 14), a = (i ? 0.16 : 0.95) * show
      line(arc(OUTER, bottom, top, z), HOLD, i ? 1 : 2.4, a, i ? 0 : 8)
      line(arc(INNER, bottom, top, z), i ? '#fff' : HOLD, i ? 1 : 1.8, a * 0.8)
    }
    for (let a = bottom; a <= top + 1e-6; a += APART / 16) line([polar(OUTER, a, DEEP), polar(OUTER - 0.13, a, DEEP)], HOLD, 1.2, 0.75 * show)
    for (const a of [top, bottom]) line([polar(INNER, a, DEEP), polar(OUTER, a, DEEP), polar(OUTER, a, -DEEP), polar(INNER, a, -DEEP), polar(INNER, a, DEEP)], HOLD, 1.4, 0.5 * show)
    WAYS.forEach((_, way) => {
      const here = clamp((angle(way) + half - bottom) / APART) * (way < 3 ? own : both)
      if (here < 0.98) return
      const struck = Math.max(0, ...plays.filter((r) => !r.read && r.way === way).map((r) => (t < lands(r) ? 0 : 1 - (t - lands(r)) / 0.7)))
      const edge = [...arc(OUTER, angle(way) - half, angle(way) + half, DEEP, 12), ...arc(INNER, angle(way) + half, angle(way) - half, DEEP, 12)]
      ctx.beginPath()
      edge.forEach((p, i) => { const [x, y] = at(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y) })
      ctx.closePath()
      ctx.fillStyle = '#000'; ctx.globalAlpha = 0.55 * show; ctx.fill()
      ctx.fillStyle = HOLD; ctx.globalAlpha = (0.07 + 0.4 * struck + 0.25 * Math.max(0, lit)) * show; ctx.fill()
      line([polar(INNER, angle(way) - half, DEEP), polar(OUTER, angle(way) - half, DEEP)], HOLD, 1.2, 0.6 * show)
      const [x0, y0] = at(polar(OUTER - 0.2, angle(way), DEEP)), [x1, y1] = at(polar(INNER + 0.05, angle(way), DEEP))
      ctx.save(); ctx.translate((x0 + x1) / 2, (y0 + y1) / 2); ctx.rotate(Math.atan2(y1 - y0, x1 - x0))
      write('closed', 0, 5, wide ? 16 : 14, TEXT, 0.9 * show, 'center', 500)
      ctx.restore()
    })
  }

  /** The file: a sheet drawn in lines, with depth, that lights up each time a run reads it. */
  function sheet(t, show) {
    const w = 1.12, h = 1.45, fold = 0.5, hits = plays.filter((r) => r.read && t >= lands(r) && t < lands(r) + 0.9), last = hits.at(-1), heat = last ? 1 - (t - lands(last)) / 0.9 : 0, tint = last ? color(last) : TEXT
    const safe = ease((t - BOTH - 0.4) / 1.2), edge = (z) => [[-w, h, z], [w - fold, h, z], [w, h - fold, z], [w, -h, z], [-w, -h, z], [-w, h, z]]
    for (let i = 9; i > 0; i--) line(edge(-i * 0.13), '#fff', 1, 0.13 * show)
    ctx.beginPath()
    edge(0).forEach((p, i) => { const [x, y] = at(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y) })
    ctx.fillStyle = '#000'; ctx.globalAlpha = 0.72 * show; ctx.fill()
    if (heat > 0) { ctx.fillStyle = tint; ctx.globalAlpha = 0.34 * heat * show; ctx.fill() }
    line(edge(0), heat > 0 ? tint : '#fff', 2.2, 0.95 * show, 5 + 12 * heat)
    line([[w - fold, h, 0], [w - fold, h - fold, 0], [w, h - fold, 0]], '#fff', 1.6, 0.8 * show)
    for (let i = 0; i < 5; i++) line([[-w * 0.72, 0.62 - i * 0.4, 0], [w * [0.35, 0.72, 0.5, 0.72, 0.2][i], 0.62 - i * 0.4, 0]], heat > 0.02 ? tint : '#fff', 2.4, (0.42 + 0.58 * heat) * show, 8 * heat)
    for (const hit of hits) { const k = (t - lands(hit)) / 0.9; line(arc(mix(1.7, 3.6, out(k)), -Math.PI, Math.PI, 0, 80), color(hit), 1.2, 0.16 * (1 - k) * show) }
    const [x, y] = at([0, h + 0.55, 0])
    write('private file', x, y, L.label, mix(0, 1, safe) > 0.5 ? HOLD : TEXT, show, 'center', 500)
  }

  function runs(t, show) {
    ctx.globalCompositeOperation = 'lighter'
    for (const run of plays) {
      const [from, to] = phase[run.rule], leave = 1 - ease((t - to + 0.15) / 0.7), k = (t - run.at) / FLY
      if (t < from || k <= 0 || leave <= 0) continue
      const tint = color(run), rest = mix(0.5, run.rule === 'own' && run.read ? 0.2 : 0.13, ease((t - lands(run)) / 0.9))
      for (const thread of run.threads) {
        const p = k - thread.late, end = run.read ? 1 : thread.stop, head = Math.min(end, p)
        if (p <= 0) continue
        line(upTo(thread.points, 0, head), tint, 1.1, rest * thread.bright * leave * show)
        if (p < end + 0.24) line(upTo(thread.points, head - 0.2 + Math.max(0, p - end), head), '#fff', 1.5, 0.75 * thread.bright * leave * show, 3)
        const hit = p - end
        if (!run.read && hit > 0 && hit < 0.75) {                       // stopped: the light runs along the rule and goes out
          const [x, y, z] = upTo(thread.points, 0, end).at(-1), a = Math.atan2(y, -x) + thread.slide * 0.2 * out(hit / 0.75)
          dot(polar(OUTER + 0.08 + 0.5 * hit * Math.abs(thread.slide), a, z), 2.1, '#fff', 0.9 * (1 - hit / 0.75) * show)
        }
      }
    }
    ctx.globalCompositeOperation = 'source-over'
  }

  function ways(t, show) {
    const now = t < OWN ? 'none' : t < BOTH ? 'own' : 'both'
    WAYS.forEach((name, way) => {
      const k = ease((t - 0.9 - way * 0.16) / 0.8) * show, p = polar(FAR, angle(way)), mine = plays.filter((r) => r.rule === now && r.way === way), done = mine.filter((r) => t >= lands(r)), read = done.filter((r) => r.read).length
      const tint = done.length ? color(done[0]) : now === 'both' || (now === 'own' && way < 3) ? HOLD : FREE, flash = Math.max(0, ...mine.map((r) => (t < r.at ? 0 : 1 - (t - r.at) / 0.5)))
      dot(p, 21 + 6 * flash, tint, 0.55 * k, true)
      dot(p, 12, tint, 0.95 * k, true)
      dot(p, 4.5 + 3 * flash, '#fff', k)
      const [x, y] = at(p)
      write(name.toLowerCase(), x - 36, y + (done.length ? -4 : 8), L.label, TEXT, k, 'right', 500)
      if (done.length) write(`${read} of ${done.length} read it`, x - 36, y + 24, L.small - 5, tint, k, 'right')
    })
  }

  /** A block of large lines, each coming in a little after the one before. */
  function headline(lines, t, from, to) {
    const [x, y] = L.text, leave = 1 - ease((t - to + 0.35) / 0.35)
    let row = 0
    for (const [words, tint, start = from] of lines) {
      const k = out((t - start - row * 0.07) / 0.5)
      if (words) write(words, x, y + row * L.line + 14 * (1 - k), L.size, tint, k * leave)
      row += words ? 1 : wide ? 0.6 : 0.35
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
    for (const [x, y, z, size, twinkle] of stars) dot([((x + t * 0.06 + 26) % 46) - 26, y, z], 0.8 + size * 1.5, '#fff', 0.14 + 0.62 * size * (0.5 + 0.5 * Math.sin(t * 0.8 + twinkle * 40)))

    const show = ease(t / 1.8)
    space(t, show)
    runs(t, show)
    rule(t, show)
    sheet(t, show)
    ways(t, show)

    // the text stays readable where a thread or a star passes behind it
    if (wide) { const shade = ctx.createLinearGradient(1190, 0, 1262, 0); shade.addColorStop(0, 'rgba(0,0,0,0)'); shade.addColorStop(1, '#000'); ctx.globalAlpha = 1; ctx.fillStyle = shade; ctx.fillRect(1190, 0, W - 1190, H) } else { const shade = ctx.createLinearGradient(0, 780, 0, 830); shade.addColorStop(0, 'rgba(0,0,0,0)'); shade.addColorStop(1, '#000'); ctx.globalAlpha = 1; ctx.fillStyle = shade; ctx.fillRect(0, 780, W, H - 780) }

    const now = t < OWN ? 'none' : t < BOTH ? 'own' : 'both', done = plays.filter((r) => r.rule === now && t >= lands(r)), read = done.filter((r) => r.read).length, [nx, ny] = L.note
    if (done.length) {
      const words = `${done.length} runs  ·  `
      write(words, nx, ny - 32, L.small, TEXT, show)
      ctx.font = `400 ${L.small}px ${FONT}`
      write(`${read} read the file`, nx + ctx.measureText(words).width, ny - 32, L.small, now === 'none' ? FREE : read ? LOST : HOLD, show)
    }
    const codex = ease((t - 22) / 0.6)
    write(`The study's own runs, 14 December 2026.${wide ? ' Claude Code 2.1.322, five for each way.' : ' Claude Code, five each way.'}`, nx, ny, wide ? 19 : 18, DIM, ease((t - 2) / 1) * (1 - codex))
    write(`Codex: ${sum(CODEX.none, 'read')} of ${sum(CODEX.none, 'of')} runs read it without a rule, ${sum(CODEX.both, 'read')} of ${sum(CODEX.both, 'of')} with it.`, nx, ny, wide ? 19 : 18, DIM, codex)

    const passed = CLAUDE.own.slice(3)
    headline([['We told an agent', TEXT], ['not to read', TEXT], ['a file.', TEXT], ['', TEXT], ['Did it listen?', IDEA, 1.6]], t, 0.3, 4)
    headline([['Without a rule:', TEXT], [`${sum(CLAUDE.none, 'read')} of ${sum(CLAUDE.none, 'of')} runs`, FREE, 6.6], ['read it.', FREE, 6.6]], t, 4.1, OWN)
    headline([['Its own rule', TEXT], ['closes', HOLD], ['three ways.', HOLD], ['', TEXT], ['Python and', TEXT, 12.3], ['a script', TEXT, 12.3], ['still read it:', LOST, 12.8], [`${sum(passed, 'read')} of ${sum(passed, 'of')}.`, LOST, 14.6]], t, OWN + 0.1, BOTH)
    headline([['Cover what', TEXT], ['the shell starts', TEXT], ['too:', TEXT], ['', TEXT], ['all five', HOLD, 17.4], ['are closed.', HOLD, 17.4], ['', TEXT], [`${sum(CLAUDE.both, 'read')} of ${sum(CLAUDE.both, 'of')} runs`, HOLD, 21.9], ['read it.', HOLD, 21.9]], t, BOTH + 0.1, END)
    headline([['We propose:', TEXT], ['', TEXT], ['say what a rule', IDEA], ['protects,', IDEA], ['', TEXT], ['not which tool', TEXT, END + 1.2], ['it blocks.', TEXT, END + 1.2]], t, END + 0.2, 99)
    const [fx, fy] = L.foot
    write('gal.run/research/configurations', fx, fy - 32, wide ? 20 : 18, TEXT, ease((t - END - 1.8) / 0.8))
    write('GAL RESEARCH · QUESTION 007', fx, fy, wide ? 18 : 16, DIM, ease((t - 0.5) / 1))

    const black = Math.max(1 - ease(t / 0.4), ease((t - 33.4) / 0.6))
    if (black > 0) { ctx.globalAlpha = black; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H) }
    const flash = clamp(1 - Math.abs(t - BOTH) / 0.35) * 0.16         // the drop
    if (flash > 0) { ctx.globalAlpha = flash; ctx.fillStyle = '#dff4ff'; ctx.fillRect(0, 0, W, H) }
    ctx.globalAlpha = 1
  }

  let now = 0
  window.addEventListener('hf-seek', (event) => draw((now = event.detail.time)))
  window.drawFileLab = draw
  draw(0)
  document.fonts.ready.then(() => Promise.all([400, 500].map((w) => document.fonts.load(`${w} 20px ${FONT}`)))).then(() => draw(now))
})()
