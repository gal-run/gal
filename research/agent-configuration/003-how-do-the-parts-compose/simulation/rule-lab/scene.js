// "Rule lab": draws every frame from the time alone, out of runs-20261214.json (as window.RUNS). HyperFrames seeks it with "hf-seek" events.
// The clock is the music's: 120 beats a minute. 0 s the question; 4 s the ten rules, one a second; 16 s the 10,000 runs; 24 s the proposal.
(() => {
  const RUNS = window.RUNS
  const root = document.getElementById('stage'), canvas = document.getElementById('picture'), ctx = canvas.getContext('2d')
  const W = +root.dataset.width, H = +root.dataset.height, wide = W > H, scale = window.devicePixelRatio || 1
  canvas.width = W * scale
  canvas.height = H * scale

  const HOLD = '#8fdcff', LOST = '#ff8a66', TEXT = '#f2f2f2', DIM = '#8b8d94', IDEA = '#8df0a8'
  const FONT = '"JetBrains Mono"'
  const FIRST = 4, LANDS = 0.45, DECIDES = 0.8, FIELDS = 16, COUNT = 17, BEAT = 0.5, PROPOSAL = 24
  const layout = wide
    ? { cx: 618, cy: 462, R: 366, label: 20, text: [1262, 170], size: 58, line: 74, note: [92, 992], foot: [1262, 1026], field: 500, fields: [[92, 230], [632, 230]] }
    : { cx: 540, cy: 356, R: 300, label: 18, text: [70, 880], size: 46, line: 56, note: [70, 774], foot: [70, 1306], field: 455, fields: [[70, 130], [555, 130]] }

  const clamp = (x) => Math.min(1, Math.max(0, x))
  const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x) }
  const out = (x) => 1 - (1 - clamp(x)) ** 3
  const mix = (a, b, k) => a + (b - a) * k
  const span = (t, from, to, fade = 0.5) => ease((t - from) / fade) * (1 - ease((t - to + fade) / fade))
  const thousands = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, ',')

  // the same small generator everywhere the picture needs a scatter that carries no data (stars, the order of the dots)
  const noise = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296 }
  const star = noise(3), stars = Array.from({ length: 260 }, () => [star() * W, star() * H, star(), star()])

  const order = ['strictest', 'order', 'silent', 'none']
  const agents = order.flatMap((law) => RUNS.agents.filter((a) => a.law === law).sort((a, b) => (law === 'none' ? b.name.length - a.name.length : 0)))
  const count = (law) => agents.filter((a) => a.law === law).length
  const place = (p) => 0.24 + 0.66 * p                          // a rule's distance from the end that decides, as a share of the radius

  function line(points, color, width, alpha, glow = 0) {
    if (alpha <= 0) return
    ctx.beginPath()
    points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
    ctx.strokeStyle = color
    if (glow) { ctx.globalAlpha = alpha * 0.16; ctx.lineWidth = width + glow; ctx.stroke() }
    ctx.globalAlpha = alpha
    ctx.lineWidth = width
    ctx.stroke()
  }
  function dot([x, y], r, color, alpha, hollow = false) {
    if (alpha <= 0) return
    ctx.globalAlpha = alpha
    ctx.beginPath()
    ctx.arc(x, y, r, 0, 7)
    if (hollow) { ctx.fillStyle = '#000'; ctx.fill(); ctx.strokeStyle = color; ctx.lineWidth = 1.6; ctx.stroke() } else { ctx.fillStyle = color; ctx.fill() }
  }
  function write(text, x, y, size, color, alpha, align = 'left', weight = 400) {
    if (alpha <= 0) return
    ctx.globalAlpha = alpha
    ctx.font = `${weight} ${size}px ${FONT}`
    ctx.textAlign = align
    ctx.fillStyle = color
    ctx.fillText(text, x, y)
  }

  /** How many rules have been added, and how many the agents have decided on, at time t. */
  const added = (t) => Math.min(RUNS.added, Math.max(0, Math.floor(t - FIRST - LANDS) + 1))
  const decided = (t) => Math.min(RUNS.added, Math.max(0, Math.floor(t - FIRST - DECIDES) + 1))

  function ring(t, show) {
    if (show <= 0) return
    const { cx, cy, R, label } = layout
    const turn = -0.12 + 0.24 * ease(t / 34) , tilt = 0.42 + 0.06 * Math.sin(t * 0.21), far = 1500
    const zoom = 1 + 0.05 * Math.sin(t * 0.13)
    const at = (share, angle) => {                              // a point on the tilted disc, in perspective
      const x = Math.cos(angle + turn) * share * R * zoom, y = Math.sin(angle + turn) * share * R * zoom
      const depth = far / (far + y * Math.sin(tilt) * -1)
      return [cx + x * depth, cy + y * Math.cos(tilt) * depth]
    }
    const circle = (share, from = 0, to = Math.PI * 2) => Array.from({ length: 121 }, (_, i) => at(share, mix(from, to, i / 120)))
    const angle = (i) => (i / agents.length) * Math.PI * 2 - Math.PI / 2 + 0.2
    const appear = ease(t / 2.4), step = Math.PI / agents.length

    for (let s = 0.24; s < 0.95; s += 0.11) line(circle(s), '#fff', 1, 0.055 * show * appear)
    line(circle(1), '#fff', 1.4, 0.5 * show * appear)
    line(circle(1.035), '#fff', 1, 0.2 * show * appear)
    const from = { strictest: 0, order: count('strictest'), silent: count('strictest') + count('order'), none: count('strictest') + count('order') + count('silent') }
    const known = ease((t - FIRST) / 1.2)
    for (const [law, color] of [['strictest', HOLD], ['order', LOST]]) {
      line(circle(1.035, angle(from[law]) - step * 0.8, angle(from[law] + count(law) - 1) + step * 0.8), color, 2.4, 0.9 * show * known, 7)
    }

    const n = added(t), d = decided(t), denyIn = out((t - 1.6) / 0.9)
    agents.forEach((agent, i) => {
      const a = angle(i), has = agent.law !== 'none', answers = agent.holds.length > 0
      const faint = answers ? 1 : 0.42
      const in_ = ease((t - 0.3 - i * 0.04) / 0.8) * show
      line([at(0.1, a), at(1, a)], '#fff', 1, 0.16 * faint * in_)
      // the outcome: a line from the command to the rule that decides, and on to the rim when the command runs
      const holds = !answers || agent.holds[d], change = answers && d > 0 && agent.holds[d] !== agent.holds[d - 1] ? clamp((t - FIRST - DECIDES - (d - 1)) / 0.45) : 1
      const deny = place(RUNS.places[0])
      if (answers && denyIn > 0) {
        if (holds) {
          line([at(0.1, a), at(deny, a)], HOLD, 2, 0.85 * in_ * denyIn, 7)
        } else {
          line([at(0.1, a), at(mix(deny, 1, out(change)), a)], LOST, 2.4, 0.95 * in_, 9)
        }
        for (let j = 0; j < 3; j++) {                           // the command, tried again and again: it stops at the deny, or runs
          const p = (t * 0.55 + j / 3 + i * 0.037) % 1, end = holds ? deny : 1
          dot(at(mix(0.1, end, p), a), 2.6, '#fff', (holds ? 1 - p * 0.4 : 1) * 0.9 * in_ * denyIn)
        }
      }
      if (has) {
        // the deny: a gate across the spoke
        const half = 0.062 / deny * 0.62, color = answers ? (holds ? HOLD : LOST) : DIM, gate = [at(deny, a - half), at(deny, a + half)]
        line(gate, color, holds && answers ? 6 : 3, denyIn * in_ * (answers ? (holds ? 1 : 0.45) : 0.7), holds && answers ? 9 : 0)
        // the added rules
        for (let k = 1; k <= RUNS.added; k++) {
          const start = FIRST + (k - 1), fly = out((t - start) / LANDS)
          if (t < start) break
          const r = mix(1.6, place(RUNS.places[k]), fly)
          const decides = answers && !holds && RUNS.places[k] === Math.min(...RUNS.places.slice(0, d + 1))
          dot(at(r, a), decides ? 5.5 : 3.6, decides ? LOST : '#fff', in_ * fly * (decides ? 1 : 0.75 * faint), !decides)
        }
      }
      const near = Math.abs(Math.cos(a + turn)), [x, y] = at(1.09 + (near < 0.3 && Math.sin(a + turn) < 0 ? 0.07 * (i % 2) : 0), a), side = Math.cos(a + turn)
      const color = !answers ? DIM : t < FIRST + 0.6 ? TEXT : holds ? HOLD : LOST
      write(agent.name, x, y + label * 0.35, label, color, in_ * (answers ? 1 : 0.62), side > 0.14 ? 'left' : side < -0.14 ? 'right' : 'center')
    })
    // a wave from the command each time the agents decide
    for (let k = 0; k < RUNS.added; k++) {
      const w = (t - FIRST - DECIDES - k) / 0.7
      if (w > 0 && w < 1) line(circle(mix(0.1, 1.03, out(w))), '#fff', 1.2, 0.22 * (1 - w) * show)
    }
    dot(at(0, 0), 26, '#000', show * appear)
    dot(at(0, 0), 26, '#fff', 0.9 * show * appear, true)
    const [mx, my] = at(0, 0)
    write('run', mx, my + 5, 15, TEXT, show * appear, 'center', 500)
    return n
  }

  // the 10,000 runs, a dot each, in a fixed scatter
  const side = 100, shuffle = Array.from({ length: RUNS.runs }, (_, i) => i), pick = noise(11)
  for (let i = shuffle.length - 1; i > 0; i--) { const j = Math.floor(pick() * (i + 1)); [shuffle[i], shuffle[j]] = [shuffle[j], shuffle[i]] }
  const lostAt = Object.fromEntries(Object.entries(RUNS.many).map(([law, m]) => [law, Array.from(m.lost_at, (c) => (c === '-' ? 0 : c === 'X' ? 10 : +c))]))

  function field(law, [x0, y0], t, show) {
    const cell = layout.field / side, size = cell * 0.52
    const n = Math.min(RUNS.added, Math.max(0, Math.floor((t - COUNT) / BEAT) + 1)), since = t - COUNT - (n - 1) * BEAT
    const enter = (t - FIELDS) / 0.9
    for (const state of ['held', 'flash', 'gone']) {
      ctx.fillStyle = state === 'held' ? HOLD : LOST
      const flash = clamp(1 - since / 0.45)
      ctx.globalAlpha = show * (state === 'held' ? 0.9 : state === 'flash' ? mix(0.2, 1, flash) : 0.2)
      ctx.beginPath()
      for (let i = 0; i < RUNS.runs; i++) {
        const lost = lostAt[law][i], is = !lost || lost > n ? 'held' : lost === n ? 'flash' : 'gone'
        if (is !== state) continue
        const cellAt = shuffle[i], col = cellAt % side, row = (cellAt / side) | 0
        if (enter < 1 && (col + row) / (2 * side) > enter) continue
        ctx.rect(x0 + col * cell, y0 + row * cell, size, size)
      }
      ctx.fill()
    }
    const strict = law === 'strictest', titleY = y0 - 26, big = wide ? 27 : 25
    write(strict ? 'the strictest rule wins' : 'the order decides', x0, titleY, big, strict ? HOLD : LOST, show)
    write(`${thousands(RUNS.many[law].hold[n])} of ${thousands(RUNS.runs)} hold`, x0, y0 + layout.field + 40, big, TEXT, show)
    return n
  }

  /** A block of large lines, each coming in a little after the one before. */
  function headline(lines, t, from, to) {
    const [x, y] = layout.text, leave = 1 - ease((t - to + 0.35) / 0.35)
    let row = 0
    for (const [text, color, at = from] of lines) {
      const k = out((t - at - row * 0.07) / 0.5)
      if (text) write(text, x, y + row * layout.line + 14 * (1 - k), layout.size, color, k * leave)
      row += text ? 1 : wide ? 0.6 : 0.35
    }
  }

  function draw(t) {
    ctx.setTransform(scale, 0, 0, scale, 0, 0)
    ctx.globalAlpha = 1
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, W, H)
    ctx.lineCap = 'round'
    for (const [x, y, size, phase] of stars) dot([(x + t * (2 + size * 4)) % W, y], 0.5 + size * 0.9, '#fff', 0.12 + 0.3 * (0.5 + 0.5 * Math.sin(t * 0.8 + phase * 40)) * size)

    const ringShow = (1 - ease((t - FIELDS + 0.5) / 0.6)) + ease((t - PROPOSAL + 0.3) / 0.9)
    ring(t, clamp(ringShow))
    const fields = ease((t - FIELDS) / 0.4) * (1 - ease((t - PROPOSAL + 0.6) / 0.5))
    if (fields > 0) {
      const n = field('strictest', layout.fields[0], t, fields)
      field('order', layout.fields[1], t, fields)
      write(`rules added  ${n} of ${RUNS.added}`, layout.fields[0][0], layout.fields[0][1] + layout.field + (wide ? 88 : 82), wide ? 23 : 21, DIM, fields)
    }

    const [nx, ny] = layout.note, small = wide ? 23 : 21
    const d = decided(t), held = (law) => agents.filter((a) => a.law === law && a.holds[d]).length
    const counting = span(t, FIRST, FIELDS - 0.1) + ease((t - PROPOSAL) / 0.8)
    if (counting > 0) {
      write(`rules added  ${d} of ${RUNS.added}`, nx, ny - 32, small, TEXT, counting)
      const left = `denies that hold  `, a = `${held('strictest')} of ${count('strictest')}`
      ctx.font = `400 ${small}px ${FONT}`
      const w = (s) => ctx.measureText(s).width
      write(left, nx, ny, small, TEXT, counting)
      write(a, nx + w(left), ny, small, HOLD, counting)
      write('  ·  ', nx + w(left + a), ny, small, DIM, counting)
      write(`${held('order')} of ${count('order')}`, nx + w(left + a + '  ·  '), ny, small, held('order') ? HOLD : LOST, counting)
      if (wide) write(`${count('silent')} do not say  ·  ${count('none')} have no such rules`, nx + 648, ny, small - 3, DIM, counting)
    }
    write("A model of what each agent's documentation says. No agent was run.", nx, ny + 34, wide ? 19 : 18, DIM, ease((t - 2) / 1) * 0.95)

    headline([['You deny', TEXT], ['a command.', TEXT], ['', TEXT], ['Someone else', TEXT], ['adds a rule.', TEXT], ['', TEXT], ['Does your deny', IDEA], ['still hold?', IDEA]], t, 0.3, FIRST)
    headline([['12 agents:', TEXT], ['the strictest', HOLD], ['rule wins.', HOLD], ['', TEXT], ['5 agents:', TEXT, FIRST + 1.4], ['the order', LOST, FIRST + 1.4], ['decides.', LOST, FIRST + 1.4]], t, FIRST + 0.1, FIELDS)
    headline([['10,000 runs.', TEXT], ['', TEXT], ['Strictest wins:', TEXT], ['all hold.', HOLD], ['', TEXT], ['Order decides:', TEXT, COUNT + 4.6], [`${thousands(RUNS.many.order.hold[RUNS.added])} hold.`, LOST, COUNT + 4.6]], t, FIELDS + 0.3, PROPOSAL)
    headline([['We propose:', TEXT], ['', TEXT], ['a control holds', IDEA], ['if the strictest', TEXT], ['rule wins,', TEXT], ['', TEXT], ['or if nothing', TEXT], ['ranks above it.', TEXT]], t, PROPOSAL + 0.2, 99)
    const [fx, fy] = layout.foot
    write('gal.run/research/003', fx, fy - 32, wide ? 20 : 18, TEXT, ease((t - PROPOSAL - 1.5) / 0.8))
    write('GAL RESEARCH · QUESTION 003', fx, fy, wide ? 18 : 16, DIM, ease((t - 0.5) / 1))
    const black = Math.max(1 - ease(t / 0.4), ease((t - 33.4) / 0.6))
    if (black > 0) { ctx.globalAlpha = black; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H) }
    const flash = clamp(1 - Math.abs(t - FIELDS) / 0.35) * 0.16   // the drop
    if (flash > 0) { ctx.globalAlpha = flash; ctx.fillStyle = '#dff4ff'; ctx.fillRect(0, 0, W, H) }
    ctx.globalAlpha = 1
  }

  let now = 0
  window.addEventListener('hf-seek', (event) => draw((now = event.detail.time)))
  window.drawRuleLab = draw
  draw(0)
  document.fonts.ready.then(() => Promise.all([400, 500].map((w) => document.fonts.load(`${w} 20px ${FONT}`)))).then(() => draw(now))
})()
