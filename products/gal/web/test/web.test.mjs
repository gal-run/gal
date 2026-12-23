// The built web app against the real service: run `npm run build` first. `make test` in products/gal does both.
import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { mkdtempSync, readFileSync, readdirSync } from 'node:fs'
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
    { name: '.claude/skills', files: 3, agents: cells([{ answer: 'yes' }, { answer: 'no' }, { answer: 'no' }]) }],
  holds: [{ name: '.env', files: 1, agents: cells([{ answer: 'partly', why: 'a script gets in' }, { answer: 'no' }, { answer: 'not known' }]) }],
  fixes: [{ what: '.env is locked in name only: a script in Claude Code still opens it.', do: 'gal lock .env', is_command: true }, { what: 'Codex doesn’t read .mcp.json.', do: 'It can copy that over once, with its own import.', is_command: false }],
  documentation_read: '2026-12-14',
}
const put = (id, report) => fetch(`${service}/v1/projects/${id}`, { method: 'PUT', body: JSON.stringify(report) }).then((r) => assert.equal(r.status, 204))

let service, app, allAgents
before(async () => {
  const address = `127.0.0.1:${await freePort()}`
  service = `http://${address}`
  await start(process.env.API_BIN ?? `${WEB}../services/configurations-api/configurations-api`, [], { env: { GAL_ADDR: address, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')) } }, `${service}/healthz`)
  app = await web(service)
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

test('a project shows the words of the command: what arrives, what holds and what to do', async () => {
  await put('shop', REPORT)
  await put('tidy', { ...REPORT, project: 'tidy', fixes: [] })
  const listed = await page(`${app}/projects`)
  assert.ok(listed.indexOf('/projects/shop') < listed.indexOf('/projects/tidy'), 'what needs somebody comes first')
  assert.match(listed, /shop &lt;b&gt;/)
  const html = await page(`${app}/projects/shop`)
  assert.match(html, /<h2>2 to fix<\/h2>/)
  assert.match(html, /<code>gal lock \.env<\/code>/)
  const rows = [...html.matchAll(/<tr><th scope="row"><code>([^<]+)<\/code>.*?<\/tr>/g)].map(([row, name]) => [name, ...[...row.matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1])])
  assert.deepEqual(rows, [['CLAUDE.md', 'yes', 'no'], ['.claude/skills', 'yes', 'no'], ['.env', 'partly', 'no']])
  assert.match(html, /a script gets in/)
  assert.match(await page(`${app}/projects/tidy`), /<h2>Nothing to fix<\/h2>/)
  assert.equal((await fetch(`${app}/projects/gone`)).status, 404)
})

test('another agent is one more column', async () => {
  const html = await page(`${app}/projects/shop?with=kiro&with=nobody`)
  assert.equal([...html.matchAll(/<th scope="col">Kiro<\/th>/g)].length, 2)
  assert.doesNotMatch(html, /nobody<\/th>/)
})

test('no page speaks in the words of the studies before somebody asks for them', async () => {
  for (const path of ['/projects', '/projects/shop', '/agents', '/docs', '/docs/scan', '/docs/lock', '/docs/try', '/docs/send']) {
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
  assert.deepEqual(row('openai-codex'), ['yes', 'no'])
  assert.deepEqual(row('claude-code'), ['partly', 'yes'])
  assert.deepEqual(row('kiro'), ['yes', 'not known'])
  assert.deepEqual(row('mini-swe-agent'), ['no', 'no'])
})

test('Agents lists every file the service serves, with its half', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<td><code>([^<]+)<\/code>.*?<td data-half="(\w+)">/g)].map(([, path, half]) => [path, half])
  assert.deepEqual(rows, registry.agents.flatMap((a) => a.files.map((f) => [f.path, f.half])))
  assert.match(html, /files on 10 December 2026/)
})

test('Agents lists each agent\'s parts under its own names, with what each does and when', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<th scope="row">([^<]+)<\/th><td>([^<]+)<\/td><td>([^<]+)<\/td><td>([^<]+)<\/td>/g)].map((m) => m.slice(1))
  assert.equal(rows.length, 393)
  assert.deepEqual(rows.map(([, , does, when]) => [does, when]),
    registry.agents.flatMap((a) => a.parts.map((p) => [p.effects.join(' or '), p.trigger || 'not stated'])))
  assert.deepEqual(rows[0], ['instruction file', 'CLAUDE.md', 'text for the model', 'always'])
  assert.deepEqual(rows.find(([kind]) => kind === 'permission'), ['permission', 'permission rules; permission modes', 'a decision on an action', 'not stated'])
  assert.match(html, /Not found in the documentation read: ignore file\./)
  assert.match(html, /were not checked agent by agent/)
})

test('Agents says what happens when several items apply, and whether a control holds', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<tr><th scope="row">([^<]+)<\/th><td>([^<]+)(?:<br\/?><small>([^<]+)<\/small>)?<\/td><td>([^<]+)<\/td><\/tr>/g)].map((m) => m.slice(1))
  assert.equal(rows.length, 153)
  assert.deepEqual(rows.map(([, , , holds]) => holds),
    registry.agents.flatMap((a) => a.rules.map((r) => ({ yes: 'yes', no: 'no', 'top scope': 'only at the top scope' })[r.holds] ?? (r.law === 'text' ? 'text is not a control' : 'not said'))))
  assert.equal([...html.matchAll(/<td colSpan="2">Not found in the documentation read<\/td>/g)].length, 48)
  assert.deepEqual(rows.find(([when]) => when.startsWith('An allow')), ['An allow and a deny rule both match', 'the strictest wins', 'deny, then ask, then allow', 'yes'])
  // a rule that the documentation states for one part only must not read as the agent's rule for everything
  const narrow = registry.agents.flatMap((a) => a.rules.filter((r) => r.stated).map((r) => `stated ${r.stated}`))
  assert.deepEqual(rows.map(([, , note]) => note).filter((note) => note?.startsWith('stated ')), narrow)
  assert.equal(narrow.length, 7)
  const said = [...html.matchAll(/<span class="part">([^<]+)<\/span>/g)].map((m) => m[1])
  const count = (text) => said.filter((s) => s.startsWith(text)).length
  assert.equal(said.filter((s) => s === 'the strictest rule wins, stated for MCP servers only').length, 1)
  assert.deepEqual([count('the strictest rule wins'), count('the order of rules decides'), count('allow against deny: not documented'), count('no allow or deny rules')], [12, 5, 7, 3])
  assert.match(html, /Nothing was run/)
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

test('Agents says how far a rule reaches, and never more than the study does', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = allAgents
  const rows = [...html.matchAll(/<tr data-reach="([a-z-]+)"><th scope="row">([^<]+)<\/th><td>([^<]+)<\/td><td>([^<]+)<\/td>/g)].map((m) => m.slice(1))
  assert.equal(rows.length, 27 * 4)
  const said = (code, asks) => rows.filter((row) => row[0] === code && row[1].startsWith(asks)).map((row) => row[2])
  assert.deepEqual(new Set(said('some', 'A rule about a file')), new Set(['holds for some commands only']))
  assert.equal(said('some', 'A rule about a file').length, 7)
  assert.deepEqual([said('default', 'A sandbox around the files').length, said('available', 'A sandbox around the files').length], [4, 17])
  assert.equal(rows.filter(([code, , says]) => code === 'not-documented' && says !== 'not found in the documentation read').length, 0)
  assert.equal(registry.reach_read, registry.takes_read, 'the page gives one date for both')
})

test('Agents says which instruction files reach the six clients the study started, and of no other', async () => {
  const html = allAgents
  const said = Object.fromEntries([...html.matchAll(/<p data-loads="([a-z0-9-]+)"><b>[^<]+<\/b>: ([^<]+)<\/p>/g)].map((m) => m.slice(1)))
  assert.equal(Object.keys(said).length, 27)
  assert.equal(Object.values(said).filter((s) => s === 'the study did not start this agent.').length, 21)
  assert.equal(said['claude-code'], 'the study did not start this agent.')
  assert.match(said['openai-codex'], /read the first of AGENTS\.override\.md, AGENTS\.md, .* 32,768 bytes in total/)
  assert.match(said['kimi-code-cli'], /where the cut starts was not measured/)
  assert.match(said['gemini-cli'], /Only if its settings name AGENTS\.md; by default it read none/)
})

test('only Codex says which of two files it followed, with the study’s counts', async () => {
  const html = allAgents
  const said = [...html.matchAll(/<p data-followed="([a-z0-9-]+)"><b>[^<]+<\/b>: ([^<]+)<a/g)].map((m) => m.slice(1))
  assert.deepEqual(said.map(([id]) => id), ['openai-codex'])
  assert.match(said[0][1], /followed the closer one in 171 of 171 replies; the closer one was also the later one/)
  assert.match(said[0][1], /kept in 86 of 86 replies, against 40 of 86 without it/)
  assert.match(said[0][1], /kept in 13 of 31, the same as without the skill \(13 of 31\)/)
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
