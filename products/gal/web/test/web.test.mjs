// The built web app against the real registry service: run `npm run build` first. `make test` in products/gal does both.
import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { createServer } from 'node:net'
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
async function web(service) {
  const url = `http://127.0.0.1:${await freePort()}`
  await start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', new URL(url).port],
    { cwd: WEB, env: { GAL_REGISTRY_URL: service, NEXT_TELEMETRY_DISABLED: '1' } }, `${url}/logo.svg`)
  return url
}
const page = async (url) => (await (await fetch(url)).text()).replaceAll('<!-- -->', '')

let service, app
before(async () => {
  const address = `127.0.0.1:${await freePort()}`
  service = `http://${address}`
  await start(process.env.REGISTRY_BIN ?? `${WEB}../services/registry/registry`, [], { env: { GAL_REGISTRY_ADDR: address } }, `${service}/healthz`)
  app = await web(service)
})
after(() => running.forEach((child) => child.kill()))

test('Configurations puts each section under the half the study gives it', async () => {
  const html = await page(`${app}/configurations`)
  const found = {}
  let half
  for (const [, title, label] of html.matchAll(/<h3><b>([^<]+)<\/b>|<\/svg> ([^<]+) <span class="count">/g)) {
    if (title) half = title
    else found[label] = half
  }
  assert.deepEqual(found, { 'AGENTS.md': 'Guidance', Commands: 'Guidance', Hooks: 'Controls', Settings: 'Controls', Subagents: 'Neither half' })
  assert.match(html, /Sample data/)
})

test('Configurations says what each part does and when it reaches the agent', async () => {
  const html = await page(`${app}/configurations`)
  const found = Object.fromEntries([...html.matchAll(/<\/svg> ([^<]+) <span class="count">\d+<\/span> <span class="part">([^<]+)<\/span>/g)].map(([, label, part]) => [label, part]))
  assert.deepEqual(found, {
    'AGENTS.md': 'text for the model · always',
    Commands: 'text for the model · by the user',
    Hooks: 'text for the model or a decision on an action · at an event',
    Settings: 'a value with precedence · always',
    Subagents: 'a further loop · by the model',
  })
})

test('Configurations says which standard defines each part, and that hooks and settings have proposals only', async () => {
  const html = await page(`${app}/configurations`)
  const said = [...html.matchAll(/005-who-standardizes-what">Standard<\/a>: ([^<]+)<\/p>/g)].map((m) => m[1])
  assert.equal(said.length, 5)
  assert.deepEqual(said.map((s) => s.split('. ')[0]), [
    'AGENTS.md, supported by 26 of 27 agents', 'Model Context Protocol, supported by 26 of 27 agents',
    'none that an agent supports', 'none that an agent supports', 'Agent Client Protocol, supported by 19 of 27 agents'])
  assert.equal(said.filter((s) => s.endsWith('Proposals: 6.')).length, 1)
})

test('Agents lists every file the service serves, with its half', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = await page(`${app}/agents`)
  const rows = [...html.matchAll(/<td><code>([^<]+)<\/code>.*?<td data-half="(\w+)">/g)].map(([, path, half]) => [path, half])
  assert.deepEqual(rows, registry.agents.flatMap((a) => a.files.map((f) => [f.path, f.half])))
  assert.match(html, /<strong>27 agents<\/strong> · 19 kinds of part · 54 files: 28 guidance, 26 controls/)
  assert.match(html, /files on 10 December 2026/)
})

test('Agents lists each agent\'s parts under its own names, with what each does and when', async () => {
  const registry = await (await fetch(`${service}/v1/agents`)).json()
  const html = await page(`${app}/agents`)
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
  const html = await page(`${app}/agents`)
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
  const html = await page(`${app}/agents`)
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
  const html = await page(`${app}/agents`)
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
  const html = await page(`${app}/agents`)
  const said = Object.fromEntries([...html.matchAll(/<p data-loads="([a-z0-9-]+)"><b>[^<]+<\/b>: ([^<]+)<\/p>/g)].map((m) => m.slice(1)))
  assert.equal(Object.keys(said).length, 27)
  assert.equal(Object.values(said).filter((s) => s === 'the study did not start this agent.').length, 21)
  assert.equal(said['claude-code'], 'the study did not start this agent.')
  assert.match(said['openai-codex'], /read the first of AGENTS\.override\.md, AGENTS\.md, .* 32,768 bytes in total/)
  assert.match(said['kimi-code-cli'], /where the cut starts was not measured/)
  assert.match(said['gemini-cli'], /Only if its settings name AGENTS\.md; by default it read none/)
})

test('only Codex says which of two files it followed, with the study’s counts', async () => {
  const html = await page(`${app}/agents`)
  const said = [...html.matchAll(/<p data-followed="([a-z0-9-]+)"><b>[^<]+<\/b>: ([^<]+)<a/g)].map((m) => m.slice(1))
  assert.deepEqual(said.map(([id]) => id), ['openai-codex'])
  assert.match(said[0][1], /followed the closer one in 171 of 171 replies; the closer one was also the later one/)
  assert.match(said[0][1], /kept in 86 of 86 replies, against 40 of 86 without it/)
  assert.match(said[0][1], /kept in 13 of 31, the same as without the skill \(13 of 31\)/)
})

test('the first page is Configurations, and pages carry a content policy', async () => {
  const response = await fetch(app)
  assert.equal(new URL(response.url).pathname, '/configurations')
  assert.match(response.headers.get('content-security-policy'), /default-src 'self'/)
})

test('without the service both pages say so instead of showing an empty result', async () => {
  const alone = await web(`http://127.0.0.1:${await freePort()}`)
  for (const path of ['/configurations', '/agents']) {
    const html = await page(alone + path)
    assert.match(html, /The registry service is not answering/)
    assert.doesNotMatch(html, /27 agents|Guidance<\/b>/)
  }
})
