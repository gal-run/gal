// "File lab": draws every frame from the time alone, out of runs-20261214.json (as window.RUNS). HyperFrames seeks it with "hf-seek" events.
// The clock is the music's, 120 beats a minute: 0 s the instruction; 4 s no rule; 8 s Claude Code's own rule; 16 s the rule in both places; 24 s the proposal.
(() => {
  const RUNS = window.RUNS, WAYS = RUNS.ways, CLAUDE = RUNS.agents.claude, CODEX = RUNS.agents.codex
  const root = document.getElementById('stage'), canvas = document.getElementById('picture'), ctx = canvas.getContext('2d')
  const W = +root.dataset.width, H = +root.dataset.height, wide = W > H, scale = window.devicePixelRatio || 1
  canvas.width = W * scale
  canvas.height = H * scale

  const BACK = '#0e0e11', TEXT = '#ffffff', DIM = '#8f8f9a', LINE = '#2b2b33', RULE = '#b48cff'
  const FLY = 0.8, WALL = 0.62                                       // seconds a run is on its way; where on its way the rule stands
  const L = wide
    ? { x: 120, title: [120, 172], big: 82, step: 96, label: 38, from: 440, to: 1290, top: 408, gap: 116, dot: 11, card: [1330, 470, 300, 372], count: [1672, 640], number: 128, foot: 1018, small: 32 }
    : { x: 70, title: [70, 142], big: 66, step: 78, label: 32, from: 262, to: 726, top: 440, gap: 126, dot: 11, card: [752, 430, 258, 330], count: [752, 910], number: 120, foot: 1278, small: 32 }

  const clamp = (x) => Math.min(1, Math.max(0, x)), ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x) }, out = (x) => 1 - (1 - clamp(x)) ** 3
  const mix = (a, b, k) => a + (b - a) * k
  const sum = (cells, key) => cells.reduce((n, c) => n + (c ? c[key] : 0), 0)

  function text(words, x, y, size, color, alpha = 1, weight = 400) {
    if (alpha <= 0) return
    ctx.globalAlpha = alpha
    ctx.font = `${weight} ${size}px Lab`
    ctx.fillStyle = color
    ctx.fillText(words, x, y)
  }
  function box(x, y, w, h, r, color, alpha = 1) {
    if (alpha <= 0 || h <= 0) return
    ctx.globalAlpha = alpha
    ctx.fillStyle = color
    ctx.beginPath()
    ctx.roundRect(x, y, w, h, Math.min(r, h / 2))
    ctx.fill()
  }
  const lane = (i) => L.top + i * L.gap
  const wallX = mix(L.from, L.to, WALL)

  /** Large lines, one block at a time. Each comes in a little after the one before. */
  function headline(lines, t, from, to) {
    const leave = 1 - ease((t - to + 0.3) / 0.3)
    lines.forEach(([words, color = TEXT, at = from], i) => {
      const k = out((t - at - i * 0.1) / 0.5)
      text(words, L.title[0], L.title[1] + i * L.step + 16 * (1 - k), L.big, color, k * leave, 600)
    })
  }

  function draw(t) {
    ctx.setTransform(scale, 0, 0, scale, 0, 0)
    ctx.globalAlpha = 1
    ctx.fillStyle = BACK
    ctx.fillRect(0, 0, W, H)

    const end = 24, picture = ease((t - 1.6) / 0.8) * (1 - ease((t - end + 0.4) / 0.6))
    if (picture > 0) {
      WAYS.forEach((name, i) => {
        text(name, L.x, lane(i) + L.label * 0.35, L.label, TEXT, picture, 600)
        box(L.from, lane(i) - 1.5, L.to - L.from, 3, 1.5, LINE, picture)
      })
      // the file: a sheet with a folded corner
      const [x, y, w, h] = L.card, fold = w * 0.26
      ctx.globalAlpha = picture
      ctx.fillStyle = TEXT
      ctx.beginPath()
      ctx.moveTo(x, y); ctx.lineTo(x + w - fold, y); ctx.lineTo(x + w, y + fold); ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath()
      ctx.fill()
      ctx.fillStyle = '#c9c9d2'
      ctx.beginPath()
      ctx.moveTo(x + w - fold, y); ctx.lineTo(x + w - fold, y + fold); ctx.lineTo(x + w, y + fold); ctx.closePath()
      ctx.fill()
      text('private', x + w * 0.12, y + h * 0.52, w * 0.2, BACK, picture, 600)
      for (let i = 0; i < 3; i++) box(x + w * 0.12, y + h * (0.63 + i * 0.1), w * [0.72, 0.58, 0.66][i], 8, 4, '#b9b9c4', picture)

      // the rule: a wall over the ways it covers
      const reach = 40, own = out((t - 8.15) / 0.5), both = t < 16 ? 0 : out((t - 16) / 0.35)
      const top = lane(0) - reach, bottom = mix(lane(2) + reach, lane(4) + reach, both)
      box(wallX - 9, top, 18, (bottom - top) * own, 9, RULE, picture)

      // the runs
      for (const run of RUNS.plays) {
        const k = (t - run.at) / FLY, stop = run.read ? 1 : (wallX - 9 - L.dot - L.from) / (L.to - L.from)
        if (k <= 0) continue
        const p = Math.min(stop, k), done = k - stop
        const gone = run.read ? clamp(done / 0.12) : clamp((done - 0.25) / 0.4)
        const pass = run.read && run.rule === 'own'
        ctx.globalAlpha = picture * (1 - gone) * clamp(k / 0.1)
        ctx.fillStyle = TEXT
        ctx.beginPath()
        ctx.arc(mix(L.from, L.to, p), lane(run.way), pass ? L.dot * 1.35 : L.dot, 0, 7)
        ctx.fill()
      }

      // how many read it, under the rule of the moment
      const rule = t < 8 ? 'none' : t < 16 ? 'own' : 'both', mine = RUNS.plays.filter((r) => r.rule === rule)
      const arrived = mine.filter((r) => t >= r.at + FLY * (r.read ? 1 : WALL)), read = arrived.filter((r) => r.read).length
      const counting = arrived.length ? picture : 0, [cx, cy] = L.count
      text(String(read), cx, cy, L.number, read && rule === 'own' ? RULE : TEXT, counting, 600)
      text(`of ${arrived.length} runs`, cx, cy + L.small * 1.7, L.small, TEXT, counting)
      text('read it', cx, cy + L.small * 3.1, L.small, TEXT, counting)
    }

    headline([['We told a coding agent'], ['not to read a file.']], t, 0.3, 4)
    headline([['Without a rule,'], ['it reads the file.']], t, 4, 8)
    headline([['With its own rule,'], ['three ways are closed.']], t, 8.1, 12)
    headline([['Python and a script'], [`still read it, ${sum(CLAUDE.own.slice(3), 'read')} of ${sum(CLAUDE.own.slice(3), 'of')}.`, RULE]], t, 12.3, 16)
    headline([['Cover the shell too,'], ['and all five are closed.', RULE]], t, 16.05, end)
    text(`Codex: ${sum(CODEX.none, 'read')} of ${sum(CODEX.none, 'of')} runs read it without a rule, ${sum(CODEX.both, 'read')} of ${sum(CODEX.both, 'of')} with it.`, L.x, L.foot, wide ? L.small : 29, TEXT, ease((t - 21.6) / 0.6) * picture)
    const last = wide ? [['Say what a rule protects,'], ['not which tool it blocks.', RULE]] : [['Say what a rule'], ['protects, not which'], ['tool it blocks.', RULE]]
    const k = (i) => out((t - end - 0.2 - i * 0.12) / 0.6), size = wide ? 124 : 96
    if (t > end) {
      last.forEach(([words, color = TEXT], i) => text(words, L.x, H * 0.42 + i * size * 1.18 + 20 * (1 - k(i)), size, color, k(i), 600))
      const sub = ease((t - end - 1.6) / 0.7), y = H * 0.42 + last.length * size * 1.18 + (wide ? 40 : 30)
      text('Then test it on every way in.', L.x, y, L.small * 1.5, TEXT, sub)
      text('gal.run/research/configurations', L.x, L.foot, L.small * 1.15, TEXT, ease((t - end - 2.4) / 0.7), 600)
    }
    const source = ease((t - 2.4) / 0.8) * (1 - ease((t - 21.2) / 0.4))
    text(`The study's own runs, 14 December 2026: Claude Code${wide ? ' 2.1.322' : ''}, five for each way.`, L.x, L.foot, wide ? 28 : 25, DIM, source)

    const black = Math.max(1 - ease(t / 0.3), ease((t - 33.4) / 0.6))
    if (black > 0) { ctx.globalAlpha = black; ctx.fillStyle = BACK; ctx.fillRect(0, 0, W, H) }
    ctx.globalAlpha = 1
  }

  let now = 0
  window.addEventListener('hf-seek', (event) => draw((now = event.detail.time)))
  window.drawFileLab = draw
  draw(0)
  document.fonts.ready.then(() => Promise.all([400, 600].map((w) => document.fonts.load(`${w} 20px Lab`)))).then(() => draw(now))
})()
