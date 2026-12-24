// The built web app against the real command and services: run `npm run build` first. `make test` in products/gal does both.
import assert from 'node:assert/strict'
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, writeFileSync } from 'node:fs'
import { get } from 'node:http'
import { createServer } from 'node:net'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { after, before, test } from 'node:test'
import { fileURLToPath } from 'node:url'

const WEB = fileURLToPath(new URL('..', import.meta.url))
const running = []

const freePort = () => new Promise((resolve) => {
  const server = createServer().listen(0, '127.0.0.1', () => { const { port } = server.address(); server.close(() => resolve(port)) })
})
async function start(command, args, options, url) {
  const child = spawn(command, args, { stdio: 'inherit', ...options, env: { ...process.env, ...options.env } })
  running.push(child)
  for (let i = 0; i < 150; i++) {
    if (await fetch(url).then((r) => r.ok, () => false)) return
    await new Promise((resolve) => setTimeout(resolve, 200))
  }
  throw new Error(`${command} did not answer on ${url}`)
}
async function web(service, env = {}) {
  const url = `http://127.0.0.1:${await freePort()}`
  await start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', new URL(url).port],
    { cwd: WEB, env: { GAL_API_URL: service, NEXT_TELEMETRY_DISABLED: '1', ...env } }, `${url}/logo.svg`)
  return url
}
// fetch doesn't let a caller choose the name that it asks for.
const as = (url, host) => new Promise((resolve, reject) => get(url, { headers: { host } }, (answer) => { answer.resume(); resolve(answer.statusCode) }).on('error', reject))
const page = async (url) => (await (await fetch(url)).text()).replaceAll('<!-- -->', '')

// What `gal scan --json` prints for a small project, with an answer for every agent that the test asks for.
const cells = (words) => Object.fromEntries(['claude-code', 'openai-codex', 'kiro'].map((id, i) => [id, words[i]]))
const REPORT = {
  schema: 2, project: 'shop <b>', agents: [{ id: 'claude-code', name: 'Claude Code' }, { id: 'openai-codex', name: 'Codex' }], agents_found: true,
  arrives: [{ name: 'CLAUDE.md', files: 1, agents: cells([{ answer: 'yes' }, { answer: 'no', why: 'it has an import that copies this over once' }, { answer: 'not known' }]) },
    { name: 'AGENTS.md', files: 1, agents: cells([{ answer: 'partly', why: 'CLAUDE.md names it' }, { answer: 'yes' }, { answer: 'yes' }]) },
    { name: '.claude/skills', files: 3, agents: cells([{ answer: 'yes' }, { answer: 'no' }, { answer: 'no' }]) }],
  fixes: [{ what: 'Codex doesn’t read CLAUDE.md.', do: 'mv CLAUDE.md AGENTS.md', is_command: true }, { what: 'Codex doesn’t read .mcp.json.', do: 'It can copy that over once, with its own import.', is_command: false }],
  documentation_read: '2026-12-14',
}
const put = (id, report) => fetch(`${service}/v1/projects/${id}`, { method: 'PUT', body: JSON.stringify(report) }).then((r) => assert.equal(r.status, 204))

/** One of the three services, with a new folder for what it keeps. */
async function api(name) {
  const address = `127.0.0.1:${await freePort()}`
  await start(`${WEB}../services/bin/${name}`, [], { env: { GAL_ADDR: address, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')) } }, `http://${address}/healthz`)
  return `http://${address}`
}

let service, enforcements, governance, app, allAgents
before(async () => {
  [service, enforcements, governance] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map(api))
  app = await web(service, { GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance })
  const { agents } = await (await fetch(`${service}/v1/agents`)).json()
  // The pages of all agents, one after the other.
  allAgents = (await Promise.all(agents.map(({ id }) => page(`${app}/agents/${id}`)))).join('\n')
})
after(() => running.forEach((child) => child.kill()))

test('only a name of this computer is answered, or the name that was set', async () => {
  const named = await web(service, { GAL_WEB_HOST: 'gal.example.com' })
  const port = new URL(app).port
  for (const path of ['/projects', '/agents', '/logo.svg']) {
    for (const host of [`localhost:${port}`, `127.0.0.1:${port}`, `[::1]:${port}`]) assert.equal(await as(app + path, host), 200, host)
    for (const host of [`evil.example:${port}`, `localhost.evil.example:${port}`, 'gal.example.com']) assert.equal(await as(app + path, host), 403, host)
    assert.equal(await as(named + path, 'gal.example.com'), 200)
    assert.equal(await as(named + path, 'evil.example'), 403)
  }
})

test('without a project the first page says how to send one', async () => {
  const response = await fetch(app)
  assert.equal(new URL(response.url).pathname, '/projects')
  assert.match(response.headers.get('content-security-policy'), /default-src 'self'/)
  const html = (await response.text()).replaceAll('<!-- -->', '')
  assert.match(html, /<code>gal scan<\/code>/)
  assert.match(html, /<code>gal send<\/code>/)
})

test('a project shows the words of the command: what arrives and what to do', async () => {
  await put('shop', REPORT)
  await put('tidy', { ...REPORT, project: 'tidy', fixes: [] })
  const listed = await page(`${app}/projects`)
  assert.ok(listed.indexOf('/projects/shop') < listed.indexOf('/projects/tidy'), 'what needs somebody comes first')
  assert.match(listed, /shop &lt;b&gt;/)
  const html = await page(`${app}/projects/shop`)
  assert.match(html, /<h2>2 to fix<\/h2>/)
  assert.match(html, /<code>mv CLAUDE\.md AGENTS\.md<\/code>/)
  const rows = [...html.matchAll(/<tr><th scope="row"><code>([^<]+)<\/code>.*?<\/tr>/g)].map(([row, name]) => [name, ...[...row.matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1])])
  assert.deepEqual(rows, [['CLAUDE.md', 'yes', 'no'], ['AGENTS.md', 'partly', 'yes'], ['.claude/skills', 'yes', 'no']])
  assert.match(html, /CLAUDE\.md names it/)
  assert.match(await page(`${app}/projects/tidy`), /<h2>Nothing to fix<\/h2>/)
  assert.equal((await fetch(`${app}/projects/gone`)).status, 404)
})

test('a project says whether each rule holds, who decided, and what changed', async () => {
  assert.match(await page(`${app}/projects/shop`), /Nobody has tried the rules of this project yet/)
  const send = (url, body) => fetch(url, { method: 'PUT', body: JSON.stringify(body) }).then((r) => assert.equal(r.status, 204))
  const row = (name, answer, why) => ({ name, files: 1, agents: { 'claude-code': { answer, why } } })
  await send(`${enforcements}/v1/proofs/shop/a1`, { schema: 1, project: 'shop', computer: 'laptop', rules: 'r1', tried: 'r1',
    agents: [{ id: 'claude-code', name: 'Claude Code', at: Math.floor(Date.now() / 1000) }], rows: [row('deny run git push*', 'yes'), row('deny read .env', 'partly', 'a script still gets through')] })
  const decisions = (list) => send(`${governance}/v1/decisions/shop`, { schema: 1, project: 'shop', computer: 'laptop', decisions: list })
  await decisions([{ rule: 'deny read .env', verdict: 'deny' }])
  await decisions([{ rule: 'deny read .env', verdict: 'deny', owner: 'Dana', until: '2020-01-31' }, { rule: 'deny run git push*', verdict: 'deny', owner: 'Noa', until: '2999-01-31' }])
  const html = await page(`${app}/projects/shop`)
  assert.match(html, /data-answer="yes">.*?holds/)
  assert.match(html, /a script still gets through/)
  assert.match(html, /<td>ask<small>it said deny<\/small><\/td><td>Dana<\/td><td>31 January 2020<\/td>/)
  assert.match(html, /<td>deny<\/td><td>Noa<\/td><td>31 January 2999<\/td>/)
  assert.match(html, /deny → deny, by Dana, until 31 January 2020<strong> Looser than before\.<\/strong>/)
  assert.match(html, /added: deny, by Noa, until 31 January 2999<\/li>/)
  assert.doesNotMatch(html, /were changed or taken out/)
  const listed = await page(`${app}/projects`)
  assert.match(listed, /Don&#x27;t hold<\/th><th scope="col">To decide/)
  // One rule holds only partly, and one decision has ended.
  assert.match(listed.match(/<a href="\/projects\/shop">.*?<\/tr>/)[0], /data-answer="no">1<\/span><\/td><td><span class="answer" data-answer="no">1</)
  assert.match(listed.match(/<a href="\/projects\/tidy">.*?<\/tr>/)[0], /not tried/)
})

test('what gal send brings is what the pages show', async () => {
  const [home, folder] = [mkdtempSync(join(tmpdir(), 'gal-home-')), join(mkdtempSync(join(tmpdir(), 'gal-shop-')), 'sent')]
  mkdirSync(join(folder, '.agents'), { recursive: true })
  const rules = '[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\nowner = "Dana"\nuntil = "2999-01-31"\n\n[end]\n'
  writeFileSync(join(folder, '.agents/rules.gal'), rules)
  const gal = () => execFileSync(process.env.GAL_BIN ?? `${WEB}../cli/target/release/gal`, ['send'], { cwd: folder, encoding: 'utf8',
    env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: 'tower', GAL_URL: service, GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance } })
  assert.match(gal(), /Nobody has tried these rules here yet/)
  let html = await page(`${app}/projects/sent`)
  assert.match(html, /<code>read secrets\/\*<\/code><\/th><td>deny<\/td><td>Dana<\/td><td>31 January 2999<\/td>/)
  assert.match(html, /<span class="muted">tower<\/span>/)
  assert.match(html, /Nobody has tried the rules of this project yet/)
  // A try leaves this behind. No such agent is on this computer now, so nobody knows any more.
  const sum = (text) => [...Buffer.from(text)].reduce((all, byte) => BigInt.asUintN(64, (all ^ BigInt(byte)) * 0x100000001b3n), 0xcbf29ce484222325n).toString(16).padStart(16, '0')
  mkdirSync(join(home, '.local/state/gal/tried'), { recursive: true })
  const found = { when: Math.floor(Date.now() / 1000), program: 'gone', held: 1, failed: 0, unknown: 0, rules: { 'deny read secrets/*': { answer: 'yes' } } }
  writeFileSync(join(home, `.local/state/gal/tried/${sum(realpathSync(folder))}.json`), JSON.stringify({ of: sum(rules), agents: { 'claude-code': found } }))
  assert.match(gal(), /Sent what the last try saw on tower/)
  html = await page(`${app}/projects/sent`)
  assert.match(html, /<span class="answer" data-answer="not known">.*?there is another Claude Code since it was tried<\/small><\/td><td>Claude Code<\/td><td>tower<\/td>/)
})

test('a computer says which number of the company\'s rules it has', async () => {
  assert.match(await page(`${app}/computers`), /<code>gal join ADDRESS --key KEY<\/code>/)
  const [home, desk] = [mkdtempSync(join(tmpdir(), 'gal-home-')), mkdtempSync(join(tmpdir(), 'gal-desk-'))]
  mkdirSync(join(home, '.claude'))
  const gal = (computer, ...args) => execFileSync(process.env.GAL_BIN ?? `${WEB}../cli/target/release/gal`, args, { cwd: desk, encoding: 'utf8',
    env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: computer, GAL_URL: service, GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance } })
  const rules = (word) => writeFileSync(join(desk, 'rules.gal'), `[[control]]\non = { effect = "read", target = "${word}/*" }\ndecide = "deny"\n\n[end]\n`)
  rules('secrets')
  const key = gal('tower', 'sign', 'rules.gal', '--as', 'Acme', '--until', '2999-01-31').split('--key ')[1].trim()
  gal('tower', 'join', 'company.gal', '--key', key)
  assert.match(gal('tower', 'send'), /Sent whose rules tower follows: Acme, number 1\./)
  assert.match(await page(`${app}/computers`), /<th scope="row">tower<\/th><td><span class="answer" data-answer="yes">yes<\/span><\/td><td>Acme, number 1<\/td><td>31 January 2999<\/td><td>Claude Code<\/td>/)
  // Another computer has the next one, so this one is behind.
  const other = { schema: 1, computer: 'attic', name: 'Acme', number: 2, until: '2999-01-31', agents: ['Codex'], without: [] }
  assert.equal((await fetch(`${service}/v1/computers/x1`, { method: 'PUT', body: JSON.stringify(other) })).status, 204)
  assert.match(await page(`${app}/computers`), /tower<\/th><td><span class="answer" data-answer="no">no<\/span><small>number 2 is out<\/small>/)
  // Somebody changes the file, and nothing goes through by it any more.
  const file = join(home, '.agents/company.gal')
  writeFileSync(file, readFileSync(file, 'utf8').replace('deny', 'ask'))
  gal('tower', 'send')
  const html = await page(`${app}/computers`)
  assert.match(html, /every action waits for a person: the signature isn&#x27;t good/)
  assert.doesNotMatch(html, /secrets/)
})

test('another agent is one more column', async () => {
  const html = await page(`${app}/projects/shop?with=kiro&with=nobody`)
  assert.equal([...html.matchAll(/<th scope="col">Kiro<\/th>/g)].length, 1)
  assert.doesNotMatch(html, /nobody<\/th>/)
})

test('no page speaks in the words of the studies before somebody asks for them', async () => {
  for (const path of ['/projects', '/projects/shop', '/agents', '/agents/openai-codex', '/docs', '/docs/scan', '/docs/send', '/docs/service', '/docs/limits', '/docs/ask']) {
    const text = (await page(app + path)).replaceAll('DeepSeek Harness', '').replaceAll(/<(script|style)[\s\S]*?<\/\1>/g, '').replaceAll(/<[^>]+>/g, ' ')
    assert.doesNotMatch(text, /\b(harness|trigger|precedence|question 0\d\d|0\d\d)\b/i, path)
  }
})

test('every file of the documentation is a page, and its links lead somewhere', async () => {
  for (const file of readdirSync(join(WEB, '..', 'docs'))) {
    const name = file.replace('.md', '')
    const html = await page(`${app}/docs/${name === 'start' ? '' : name}`)
    const title = readFileSync(join(WEB, '..', 'docs', file), 'utf8').split('\n')[0].slice(2).replaceAll("'", '&#39;')
    assert.ok(html.includes(`<h1>${title}</h1>`), file)
    for (const [, link] of html.matchAll(/href="(\/docs[^"]*)"/g)) assert.equal((await fetch(app + link)).status, 200, `${file}: ${link}`)
  }
})

test('Agents compares all 27 in one table', async () => {
  const html = await page(`${app}/agents`)
  const row = (id) => [...html.match(new RegExp(`<a href="/agents/${id}">.*?</tr>`))[0].matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1])
  assert.equal([...html.matchAll(/<a href="\/agents\/[a-z0-9-]+">/g)].length, 27)
  assert.deepEqual(row('openai-codex'), ['yes', 'no', 'yes'])
  assert.deepEqual(row('claude-code'), ['partly', 'yes', 'yes'])
  assert.deepEqual(row('kiro'), ['yes', 'not known', 'yes'])
  assert.deepEqual(row('mini-swe-agent'), ['no', 'no', 'no'])
})

test('Agents lists every file the service serves, with its half', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<td><code>([^<]+)<\/code>.*?<td data-half="(\w+)">/g)].map(([, path, half]) => [path, half])
  assert.deepEqual(rows, registry.agents.flatMap((a) => a.files.map((f) => [f.path, f.half])))
  assert.match(html, /documentation of 10 December 2026/)
  assert.match(html, /Its documentation names no instruction file/)
})

test('Agents says what each does with files written for another agent, always with the limit', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<tr data-takes="([a-z-]+)"><th scope="row">([^<]+)<\/th><td>([^<]+)<\/td><td>([^<]+)<\/td>/g)].map((m) => m.slice(1))
  assert.equal(rows.length, 270)
  assert.deepEqual(rows.map(([code, name]) => [code, name]), registry.agents.flatMap((a) => a.takes.map((t) => [t.code, t.name])))
  assert.equal(rows.filter(([, , says]) => says === 'undefined').length, 0)
  assert.equal(rows.filter(([code, , , which]) => code === 'reads-with-limits' && which === '—').length, 0)
  // a bare "reads" would mislead: OpenHands runs hooks from a Claude Code plugin, not from Claude Code's settings
  const hooks = registry.agents.findIndex((a) => a.id === 'openhands') * 10 + registry.agents[0].takes.findIndex((t) => t.item === 'hook-format')
  assert.deepEqual(rows[hooks], ['reads', 'Hooks', 'reads as written', 'hooks/hooks.json in a Claude Code plugin; its own tool names'])
})

test('Agents says which instruction files reach the six clients the study started, and of no other', async () => {
  const html = allAgents
  const said = Object.fromEntries([...html.matchAll(/<p data-loads="([a-z0-9-]+)">([^<]+)<\/p>/g)].map((m) => m.slice(1)))
  assert.equal(Object.keys(said).length, 6)
  assert.match(said['openai-codex'], /read the first of AGENTS\.override\.md, AGENTS\.md, .* 32,768 bytes in total/)
  assert.match(said['kimi-code-cli'], /where the cut starts was not measured/)
  assert.match(said['gemini-cli'], /Only if its settings name AGENTS\.md; by default it read none/)
})

test('a name is shown as it is written', () => {
  assert.doesNotMatch(readFileSync(join(WEB, 'app/globals.css'), 'utf8'), /text-transform/)
})

test('without the service every page says so instead of showing an empty result', async () => {
  const alone = await web(`http://127.0.0.1:${await freePort()}`)
  for (const path of ['/projects', '/projects/shop', '/agents', '/agents/kiro']) {
    const html = await page(alone + path)
    assert.match(html, /The service isn&#x27;t answering/, path)
    assert.doesNotMatch(html, /Send your first project|data-answer/, path)
  }
})
