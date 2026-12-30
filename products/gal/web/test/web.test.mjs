// The built web app against the real command and services: run `npm run build` first. `make test` in products/gal does both.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, writeFileSync } from 'node:fs'
import { createHash, generateKeyPairSync } from 'node:crypto'
import { createServer as createHttp, get } from 'node:http'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { after, before, test } from 'node:test'
import { api, freePort, GAL, running, start, web } from './serve.mjs'
import { fileURLToPath } from 'node:url'

const WEB = fileURLToPath(new URL('..', import.meta.url))
const servers = []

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

let service, enforcements, governance, compliance, app, allAgents
before(async () => {
  [service, enforcements, governance] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map(api))
  const behind = { GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance }
  compliance = await api('compliance-api', behind)
  app = await web(service, { ...behind, GAL_COMPLIANCE_URL: compliance })
  const { agents } = await (await fetch(`${service}/v1/agents`)).json()
  // The pages of all agents, one after the other.
  allAgents = (await Promise.all(agents.map(({ id }) => page(`${app}/agents/${id}`)))).join('\n')
})
after(() => { running.forEach((child) => child.kill()); servers.forEach((server) => server.close()) })

test('only a name of this computer is answered, or the name that was set', async () => {
  const named = await web(service, { GAL_WEB_HOST: 'gal.example.com' })
  const port = new URL(app).port
  for (const path of ['/overview', '/agents', '/logo.svg']) {
    for (const host of [`localhost:${port}`, `127.0.0.1:${port}`, `[::1]:${port}`]) assert.equal(await as(app + path, host), 200, host)
    for (const host of [`evil.example:${port}`, `localhost.evil.example:${port}`, 'gal.example.com']) assert.equal(await as(app + path, host), 403, host)
    assert.equal(await as(named + path, 'gal.example.com'), 200)
    assert.equal(await as(named + path, 'evil.example'), 403)
  }
})

test('without a project the first page says how to send one', async () => {
  const response = await fetch(app)
  assert.equal(new URL(response.url).pathname, '/overview')
  assert.match(response.headers.get('content-security-policy'), /default-src 'self'/)
  const html = (await response.text()).replaceAll('<!-- -->', '')
  assert.match(html, /<code>gal scan<\/code>/)
  assert.match(html, /<code>gal send<\/code>/)
  assert.match(html, /<h1>Start here<\/h1>/)
  const { version } = JSON.parse(readFileSync(join(WEB, 'package.json'), 'utf8'))
  assert.ok(html.includes(`<a class="version" href="https://github.com/gal-run/gal/releases/tag/v${version}">GAL ${version}</a>`), 'the page says which version it is')
})

test('a project shows the words of the command: what arrives and what to do', async () => {
  await put('shop', REPORT)
  await put('tidy', { ...REPORT, project: 'tidy', fixes: [] })
  const listed = await page(`${app}/configurations`)
  assert.ok(listed.indexOf('/projects/shop') < listed.indexOf('/projects/tidy'), 'what needs somebody comes first')
  assert.match(listed, /shop &lt;b&gt;/)
  const html = await page(`${app}/projects/shop`)
  assert.match(html, /<h2>2 to fix<\/h2>/)
  assert.match(html, /<code>mv CLAUDE\.md AGENTS\.md<\/code>/)
  const rows = [...html.matchAll(/<tr><th scope="row"><code>([^<]+)<\/code>.*?<\/tr>/g)].map(([row, name]) => [name, ...[...row.matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1])])
  assert.deepEqual(rows, [['CLAUDE.md', 'yes', 'no'], ['AGENTS.md', 'partly', 'yes'], ['.claude/skills', 'yes', 'no']])
  assert.match(html, /CLAUDE\.md names it/)
  // A chosen answer says why, and what to do about it.
  assert.match(await page(`${app}/projects/shop?view=configurations&cell=CLAUDE.md%7Copenai-codex`), /<aside class="card panel"><h3>Codex · CLAUDE\.md<\/h3>.*doesn’t arrive.*it has an import that copies this over once.*<code>mv CLAUDE\.md AGENTS\.md<\/code>/)
  assert.match(await page(`${app}/projects/tidy`), /<h2>Nothing to fix<\/h2>/)
  assert.equal((await fetch(`${app}/projects/gone`)).status, 404)
})

test('a cell of a table stays a cell', () => {
  // Another display on it, and the browser puts all answers of a line under each other.
  // On a phone each row is a card, with the header of each cell written beside it, so there the rules are others.
  const style = readFileSync(join(WEB, 'app/globals.css'), 'utf8').split('@media (max-width: 700px)')[0]
  for (const [, names, rules] of style.matchAll(/([^{}]+)\{([^{}]*)\}/g)) if (/(^|[;\s])display:/.test(rules)) for (const name of names.split(',')) assert.doesNotMatch(name.trim(), /(^|[\s>])(t[hdr]|tbody|thead|table)(\[[^\]]*\])?$/)
})

test('a project says whether each rule holds, who decided, and what changed', async () => {
  const enforced = () => page(`${app}/projects/shop?view=enforcements`)
  const governed = () => page(`${app}/projects/shop?view=governance`)
  assert.match(await enforced(), /Nobody has tried the rules of this project yet/)
  const send = (url, body) => fetch(url, { method: 'PUT', body: JSON.stringify(body) }).then((r) => assert.equal(r.status, 204))
  const row = (name, answer, why) => ({ name, files: 1, agents: { 'claude-code': { answer, why } } })
  await send(`${enforcements}/v1/proofs/shop/a1`, { schema: 1, project: 'shop', computer: 'laptop', rules: 'r1', tried: 'r1',
    agents: [{ id: 'claude-code', name: 'Claude Code', at: Math.floor(Date.now() / 1000) }], rows: [row('deny run git push*', 'yes'), row('deny read .env', 'partly', 'a script still gets through')] })
  // Another computer has another agent, and tried only one of the rules.
  await send(`${enforcements}/v1/proofs/shop/a2`, { schema: 1, project: 'shop', computer: 'build', rules: 'r1', tried: 'r1',
    agents: [{ id: 'openai-codex', name: 'Codex', at: Math.floor(Date.now() / 1000) }], rows: [{ name: 'deny run git push*', files: 1, agents: { 'openai-codex': { answer: 'yes' } } }] })
  const decisions = (list) => send(`${governance}/v1/decisions/shop`, { schema: 1, project: 'shop', computer: 'laptop', decisions: list })
  await decisions([{ rule: 'read .env', verdict: 'deny' }])
  // A rule that was decided and never tried: nobody knows whether it holds, so no page calls that fine.
  await send(`${governance}/v1/decisions/tidy`, { schema: 1, project: 'tidy', computer: 'laptop', decisions: [{ rule: 'run rm*', verdict: 'deny', owner: 'Dana', until: '2999-01-31' }] })
  assert.match(await page(`${app}/enforcements`), /Nobody has tried the rules of tidy yet/)
  await decisions([{ rule: 'read .env', verdict: 'deny', owner: 'Dana', until: '2020-01-31' }, { rule: 'run git push*', verdict: 'deny', owner: 'Noa', until: '2999-01-31' }])
  const html = await enforced()
  const holds = html.match(/<table class="holds cards">.*?<\/table>/)[0]
  assert.match(holds, /<tr><th scope="col">Rule<\/th><th scope="col">Claude Code<\/th><th scope="col">Codex<\/th><th scope="col">Computer</)
  const said = (rule) => [...holds.match(new RegExp(`<tbody><tr><th[^>]*><code>${rule}.*?</tbody>`))[0].matchAll(/<tr>.*?<\/tr>/g)].map(([line]) => line.replace(/<th.*?<\/th>|<span class="hidden">.*?<\/span>/g, '').replace(/<[^>]+>/g, '|').split('|').map((x) => x.trim()).filter(Boolean).slice(0, 3).join(' '))
  assert.deepEqual(said('deny run git push').sort(), ['yes — laptop', '— yes build'])
  assert.deepEqual(said('deny read .env').sort(), ['partly — laptop', '— not known build'])
  // What needs somebody comes first.
  assert.ok(holds.indexOf('deny read .env') < holds.indexOf('deny run git push'))
  assert.match(html, /<code>deny read \.env<\/code> in Claude Code: a script still gets through/)
  assert.match(html, /<code>deny read \.env<\/code> in Codex: not tried/)
  const panel = await page(`${app}/projects/shop?view=enforcements&cell=${encodeURIComponent('deny read .env|Claude Code')}`)
  assert.match(panel, /<aside class="card panel"><h3>Claude Code · deny read \.env<\/h3>.*partly holds.*a script still gets through.*<h4>Next<\/h4>.*<h4>Decided<\/h4><p>Dana, until 31 January 2020<\/p>/)
  const who = await governed()
  assert.match(who, /<td[^>]*>ask<small>it said deny<\/small><\/td><td[^>]*>Dana<\/td><td[^>]*>31 January 2020<\/td>/)
  assert.match(who, /<td[^>]*>deny<\/td><td[^>]*>Noa<\/td><td[^>]*>31 January 2999<\/td>/)
  assert.match(who, /deny → deny, by Dana, until 31 January 2020<strong> Looser than before\.<\/strong>/)
  assert.match(who, /added: deny, by Noa, until 31 January 2999<\/li>/)
  assert.doesNotMatch(who, /were changed or taken out/)
  // The Overview lists what calls for somebody, what doesn't work first: one decision has ended, and one rule holds only partly.
  const overview = await page(`${app}/overview`)
  assert.match(overview, / 1 rule partly<\/span>/)
  assert.match(overview, / 1 decision ended<\/span>/)
  const list = overview.match(/<ol class="needs">.*?<\/ol>/)[0]
  assert.ok(list.indexOf('“deny read .env” has ended') >= 0 && list.indexOf('“deny read .env” has ended') < list.indexOf('“deny read .env” holds only in part in Claude Code'))
  assert.match(await page(`${app}/projects/tidy`), /Enforcements: not tried/)
  assert.doesNotMatch(await page(`${app}/governance`), /Not here any more/)

  // An agent that worked without asking: what it was seen to follow isn't known any more.
  const now = Math.floor(Date.now() / 1000)
  assert.doesNotMatch(html, /Do your agents ask gal/)
  const watched = (alone, which) => send(`${enforcements}/v1/proofs/shop/a1`, { schema: 1, project: 'shop', computer: 'laptop', rules: 'r1', tried: 'r1',
    agents: [{ id: 'claude-code', name: 'Claude Code', at: now }], rows: [row('deny run git push*', 'yes')], watch: [{ id: 'claude-code', name: 'Claude Code', asked: now - 60, refused: now - 90, refusals: 4, alone, which }] })
  await watched(null)
  const asks = async () => (await enforced()).match(/<table class="asks cards">.*?<\/table>/)[0]
  assert.match(await asks(), /<th scope="row">Claude Code<\/th><td[^>]*><span class="answer" data-answer="yes">.*<td[^>]*>4<small>last on /)
  assert.doesNotMatch(await enforced(), /Refused in the last/)
  // What was refused is listed by its rules, the newest first.
  await watched(now, [{ at: now - 90, rules: ['deny run git push*'] }, { at: now - 120, rules: ['deny read .env', 'deny finish'] }])
  assert.match((await enforced()).match(/<h2>Refused in the last 7 days<\/h2>.*?<\/table>/)[0],
    /<th scope="row"><code>deny run git push\*<\/code><\/th><td[^>]*>[^<]+<\/td><td[^>]*>Claude Code<\/td><td[^>]*>laptop<\/td>.*?<code>deny read \.env<\/code><code>deny finish<\/code>/)
  assert.match(await asks(), /data-answer="no">.*?it worked without asking on /)
  assert.match(await enforced(), /On that computer, give it the rules again.*?<code>gal apply<\/code>.*?it worked without asking gal/)
  const silent = await page(`${app}/overview`)
  assert.match(silent, / 1 agent doesn&#x27;t ask<\/span>/)
  assert.match(silent, /Claude Code doesn&#x27;t ask gal on laptop/)
  assert.match((await page(`${app}/enforcements`)).match(/<table class="asks cards">.*?<\/table>/)[0], /<th scope="row">laptop<\/th><td[^>]*><span class="answer" data-answer="no">/)

  // Decisions with a number of the risk register: whoever keeps it gets what holds as a file.
  assert.doesNotMatch(who, /risk register/)
  await decisions([{ rule: 'run git push*', verdict: 'deny', owner: 'Noa', until: '2999-01-31', ref: 'R-12' }, { rule: 'read .env', verdict: 'deny' }])
  const numbered = await governed()
  assert.match(numbered, /<code>run git push\*<\/code><\/th><td[^>]*>R-12<\/td>/)
  assert.match(await page(`${app}/governance`), /<a class="button" href="\/projects\/shop\/evidence" download="">Download evidence/)
  const file = await fetch(app + numbered.match(/<a href="([^"]*)" download="">Evidence for your risk register/)[1])
  assert.match(file.headers.get('content-disposition'), /^attachment; filename="gal-evidence\.json"$/)
  const { findings } = (await file.json())['assessment-results'].results[0]
  assert.deepEqual(findings.map((f) => [f.title, f.target.status.state, f.target.status.reason]), [['R-12', 'not-satisfied', 'other']])
  assert.match(findings[0].target.status.remarks, /it worked without asking gal/)
  assert.equal((await fetch(`${app}/projects/nowhere/evidence`)).status, 404)

  // Two computers with one name: the answer of neither may hide the other's.
  for (const [id, answer] of [['b1', 'yes'], ['b2', 'no']]) await send(`${enforcements}/v1/proofs/tidy/${id}`, { schema: 1, project: 'tidy', computer: 'laptop', rules: 'r1', tried: 'r1',
    agents: [{ id: 'claude-code', name: 'Claude Code', at: Math.floor(Date.now() / 1000) }], rows: [row('deny read .env', answer)] })
  assert.deepEqual([...(await page(`${app}/projects/tidy?view=enforcements`)).match(/<table class="holds cards">.*?<\/table>/)[0].matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1]).sort(), ['no', 'yes'])

  // A project that is gone keeps its record, and there is still a way to it.
  for (const list of [[{ rule: 'deny read keys/*', verdict: 'deny', owner: 'Noa' }], []]) await send(`${governance}/v1/decisions/closed`, { schema: 1, project: 'Closed', computer: 'GitHub', decisions: list })
  assert.match(await page(`${app}/governance`), /Not here any more, but with a record of who decided: <span><a href="\/projects\/closed\?view=governance">Closed<\/a><\/span>/)
  const closed = await page(`${app}/projects/closed`)
  assert.match(closed, /<h1>Closed<\/h1>.*isn&#x27;t here any more.*<code>deny read keys\/\*<\/code> removed \(it was: deny, by Noa\)<strong> Looser/)
  assert.doesNotMatch(closed, /<h2>Who decided/)
})

test('what gal send brings is what the pages show', async () => {
  const [home, folder] = [mkdtempSync(join(tmpdir(), 'gal-home-')), join(mkdtempSync(join(tmpdir(), 'gal-shop-')), 'sent')]
  mkdirSync(join(folder, '.agents'), { recursive: true })
  const rules = '[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\nowner = "Dana"\nuntil = "2999-01-31"\n\n[end]\n'
  writeFileSync(join(folder, '.agents/rules.gal'), rules)
  const gal = () => execFileSync(GAL, ['send'], { cwd: folder, encoding: 'utf8',
    env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: 'tower', GAL_URL: service, GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance } })
  assert.match(gal(), /Nobody has tried these rules here yet/)
  const who = await page(`${app}/projects/sent?view=governance`)
  assert.match(who, /<code>read secrets\/\*<\/code><\/th><td[^>]*>deny<\/td><td[^>]*>Dana<\/td><td[^>]*>31 January 2999<\/td>/)
  assert.match(who, /<span class="muted">tower<\/span>/)
  assert.match(who, /Configurations: reported [^<]+ from tower/)
  let html = await page(`${app}/projects/sent?view=enforcements`)
  assert.match(html, /Nobody has tried the rules of this project yet/)
  // A try leaves this behind. No such agent is on this computer now, so nobody knows any more.
  const sum = (text) => [...Buffer.from(text)].reduce((all, byte) => BigInt.asUintN(64, (all ^ BigInt(byte)) * 0x100000001b3n), 0xcbf29ce484222325n).toString(16).padStart(16, '0')
  mkdirSync(join(home, '.local/state/gal/tried'), { recursive: true })
  const found = { when: Math.floor(Date.now() / 1000), program: 'gone', held: 1, failed: 0, unknown: 0, rules: { 'deny read secrets/*': { answer: 'yes' } } }
  writeFileSync(join(home, `.local/state/gal/tried/${sum(realpathSync(folder))}.json`), JSON.stringify({ of: sum(rules), agents: { 'claude-code': found } }))
  assert.match(gal(), /Sent what the last try saw on tower/)
  html = await page(`${app}/projects/sent?view=enforcements`)
  assert.match(html, /<span class="answer" data-answer="not known">.*?All tried on tower, /)
  assert.match(html, /in Claude Code: there is another Claude Code since it was tried/)
  // gal refuses the agent: the page names the rule, and never what the agent tried to do.
  const agent = (args, input) => execFileSync(GAL, args, { cwd: folder, input, encoding: 'utf8', env: { HOME: home, PATH: '/usr/bin:/bin' } })
  writeFileSync(join(folder, '.agents/rules.gal'), rules.replace('[end]', '[[control]]\nafter = { effect = "read", target = "notes/*" }\non = { effect = "run", target = "npm publish*" }\ndecide = "deny"\n\n[end]'))
  agent(['apply', '--for', 'claude'])
  mkdirSync(join(folder, 'notes'))
  writeFileSync(join(folder, 'notes/a'), 'one\n')
  const does = (moment, command) => agent(['follow', 'claude'], JSON.stringify({ hook_event_name: moment, session_id: 's1', cwd: realpathSync(folder), tool_name: 'Bash', tool_input: { command }, tool_response: '' }))
  does('PreToolUse', 'cat notes/a')
  does('PostToolUse', 'cat notes/a')
  assert.match(does('PreToolUse', 'npm publish key-4711'), /"deny"/)
  gal()
  html = await page(`${app}/projects/sent?view=enforcements`)
  assert.match(html, /<table class="refused cards">.*?<th scope="row"><code>deny run npm publish\*, after read notes\/\*<\/code><\/th><td[^>]*>[^<]+<\/td><td[^>]*>Claude Code<\/td><td[^>]*>tower<\/td>/)
  assert.doesNotMatch(html, /key-4711/)
})

test('a computer says which number of the company\'s rules it has', async () => {
  const computers = async () => (await page(`${app}/configurations`)).split('id="computers"')[1]
  assert.match(await computers(), /<code>gal join ADDRESS --key KEY<\/code>/)
  const [home, desk] = [mkdtempSync(join(tmpdir(), 'gal-home-')), mkdtempSync(join(tmpdir(), 'gal-desk-'))]
  mkdirSync(join(home, '.claude'))
  const gal = (computer, ...args) => execFileSync(GAL, args, { cwd: desk, encoding: 'utf8',
    env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: computer, GAL_URL: service, GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance } })
  const rules = (word) => writeFileSync(join(desk, 'rules.gal'), `[[control]]\non = { effect = "read", target = "${word}/*" }\ndecide = "deny"\n\n[end]\n`)
  rules('secrets')
  const key = gal('tower', 'sign', 'rules.gal', '--as', 'Acme', '--until', '2999-01-31').split('--key ')[1].trim()
  gal('tower', 'join', 'company.gal', '--key', key)
  assert.match(gal('tower', 'send'), /Sent whose rules tower follows: Acme, number 1\./)
  assert.match(await computers(), /<th scope="row">tower<\/th><td[^>]*><span class="answer" data-answer="yes">.*?yes<\/span><\/td><td[^>]*>Acme, number 1<\/td><td[^>]*>31 January 2999<\/td><td[^>]*>Claude Code<\/td>/)
  // Another computer has the next one, so this one is behind.
  const other = { schema: 1, computer: 'attic', name: 'Acme', number: 2, until: '2999-01-31', agents: ['Codex'], without: [] }
  assert.equal((await fetch(`${service}/v1/computers/x1`, { method: 'PUT', body: JSON.stringify(other) })).status, 204)
  const behind = await computers()
  assert.match(behind, /tower<\/th><td[^>]*><span class="answer" data-answer="no">.*?no<\/span><small>number 2 is out<\/small>/)
  assert.match(behind, /Company rules “Acme” number 2 · 1 of 2 computers has it/)
  assert.match(await page(`${app}/overview`), /tower still follows company rules number 1/)
  // Somebody changes the file, and nothing goes through by it any more.
  const file = join(home, '.agents/company.gal')
  writeFileSync(file, readFileSync(file, 'utf8').replace('deny', 'ask'))
  gal('tower', 'send')
  const html = await computers()
  assert.match(html, /every action waits for a person: the signature isn&#x27;t good/)
  assert.doesNotMatch(html, /secrets/)
})

test('another agent is one more column', async () => {
  const html = await page(`${app}/projects/shop?with=kiro&with=nobody`)
  assert.equal([...html.matchAll(/<th scope="col">Kiro<\/th>/g)].length, 1)
  assert.doesNotMatch(html, /nobody<\/th>/)
})

test('no page speaks in the words of the studies before somebody asks for them', async () => {
  for (const path of ['/overview', '/configurations', '/enforcements', '/governance', '/projects/shop', '/projects/shop?view=enforcements', '/projects/shop?view=governance', '/agents', '/agents/openai-codex', '/docs', '/docs/scan', '/docs/send', '/docs/service', '/docs/limits', '/docs/ask']) {
    const text = (await page(app + path)).replaceAll('DeepSeek Harness', '').replaceAll(/<(script|style)[\s\S]*?<\/\1>/g, '').replaceAll(/<[^>]+>/g, ' ')
    assert.doesNotMatch(text, /\b(harness|trigger|precedence|question 0\d\d)\b|(?<![\d,.])\b0\d\d\b/i, path)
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

test('an address under the documentation that is no page of it is not found', async () => {
  for (const name of ['nothing', 'scan/more', 'scan.md', '..%2FREADME', '%2e%2e%2fREADME', '..%2F..%2F..%2FREADME', 'scan%2F..%2Fsend', 'scan%00']) assert.equal((await fetch(`${app}/docs/${name}`)).status, 404, name)
})

test('Agents compares all 27 in one table', async () => {
  const html = await page(`${app}/agents`)
  const row = (id) => [...html.match(new RegExp(`<a href="/agents/${id}">.*?</tr>`))[0].matchAll(/data-answer="([^"]+)"/g)].map((m) => m[1])
  assert.equal([...html.matchAll(/<a href="\/agents\/[a-z0-9-]+">/g)].length, 27)
  assert.match(html, />Grok Build<\/a><span class="muted"> once (<!-- -->)?Cursor</)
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

test('decisions that are older than what was sent say so', async () => {
  // What the governance API answers when a newer report had no room. Without teams there is always room, so the real one can't be brought there from here.
  const line = { id: 'full', name: 'full', rules: 1, no_owner: 0, ended: 0, ends_soon: 0, missed_at: '2027-02-28T08:00:00Z' }
  const server = createHttp((request, response) => {
    response.writeHead(200, { 'Content-Type': 'application/json' })
    response.end(JSON.stringify(request.url === '/v1/decisions' ? [line] : { ...line, record: [], sealed: true, decisions: [{ rule: 'deny read .env', verdict: 'deny', owner: 'Dana', state: 'in force', today: 'deny' }] }))
  })
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  servers.push(server)
  await put('full', { ...REPORT, project: 'full', fixes: [] })
  const full = await web(service, { GAL_GOVERNANCE_URL: `http://127.0.0.1:${server.address().port}` })
  assert.match(await page(`${full}/projects/full?view=governance`), /role="alert">A newer report of 28 February 2027 had no room here, so nobody knows whether these decisions still count\./)
  assert.match(await page(`${full}/governance`), /role="alert">A newer report of full, of 28 February 2027, had no room here/)
  // And no page calls them fine.
  const overview = await page(`${full}/overview`)
  assert.match(overview, /some not known/)
  assert.match(overview, /Whether the decisions of full still count isn&#x27;t known: a newer report of 28 February 2027 had no room/)
  assert.doesNotMatch(overview, /in force/)
})
test('a name is shown as it is written', () => {
  assert.doesNotMatch(readFileSync(join(WEB, 'app/globals.css'), 'utf8'), /text-transform/)
})

/** What stands in for GitHub: who says yes next, in which organizations they are, and what each path of the app answers. */
async function gitHub(people, connected = {}) {
  let next, sums = {}
  const says = (response, body, code = 200) => { response.writeHead(code, { 'Content-Type': 'application/json' }); response.end(JSON.stringify(body)) }
  const server = createHttp((request, response) => {
    const at = new URL(request.url, 'http://github')
    if (at.pathname === '/login/oauth/authorize') {
      sums[next] = at.searchParams.get('code_challenge')
      response.writeHead(302, { Location: `${at.searchParams.get('redirect_uri')}?code=${next}&state=${at.searchParams.get('state')}` })
      return response.end()
    }
    if (at.pathname === '/login/oauth/access_token') {
      let body = ''
      request.on('data', (part) => { body += part }).on('end', () => {
        const form = new URLSearchParams(body)
        const good = createHash('sha256').update(form.get('code_verifier')).digest('base64url') === sums[form.get('code')]
        says(response, good ? { access_token: form.get('code') } : { error: 'bad_verification_code' })
      })
      return
    }
    const who = people[(request.headers.authorization ?? '').replace('Bearer ', '')]
    if (request.method === 'DELETE') { response.writeHead(204); return response.end() }
    if (at.pathname === '/api/v3/user') return says(response, who.user)
    if (at.pathname === '/api/v3/user/memberships/orgs') return says(response, who.teams)
    const path = at.pathname.replace('/api/v3', '')
    if (path.includes('/git/blobs/')) return response.end(connected[path])
    says(response, connected[path] ?? {}, path in connected ? 200 : 404)
  })
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  servers.push(server)
  return { url: `http://127.0.0.1:${server.address().port}`, is: (name) => { next = name } }
}

/** One browser: it keeps the cookies of each host apart and follows every way, also to GitHub and back. `https` is an address that `at` answers here. */
function browser(https, at) {
  const jars = { '127.0.0.1': {} }
  const go = async (url, init = {}) => {
    for (let i = 0; i < 12; i++) {
      if (https && url.startsWith(https)) url = at + url.slice(https.length)
      if (!['127.0.0.1', 'localhost'].includes(new URL(url).hostname)) return { url, outside: true }
      const jar = jars[new URL(url).hostname] ??= {}
      const answer = await fetch(url, { ...init, redirect: 'manual', headers: { ...init.headers, cookie: Object.entries(jar).map(([k, v]) => `${k}=${v}`).join('; ') } })
      for (const line of answer.headers.getSetCookie()) {
        const [, name, value] = line.match(/^([^=]+)=([^;]*)/)
        // As browsers do: such a name counts only with these marks, also when the cookie is taken away.
        if (name.startsWith('__Host-') && !(/; Secure/i.test(line) && /; Path=\/(;|$)/i.test(line) && !/; Domain=/i.test(line))) continue
        if (!value || /Max-Age=0|Expires=Thu, 01 Jan 1970/i.test(line)) delete jar[name]; else jar[name] = value
      }
      const to = answer.headers.get('location')
      if (!to || answer.status < 300 || answer.status > 399) return { url, status: answer.status, html: (await answer.text()).replaceAll('<!-- -->', '') }
      url = new URL(to, url).href
      init = {}
    }
    throw new Error('it goes round in circles')
  }
  /** Sends the form with this button, as a browser without scripts does. */
  const press = async (url, button, fields = {}, between = () => {}) => {
    const { html } = await go(url)
    between()
    const form = [...html.matchAll(/<form[^>]*>.*?<\/form>/gs)].map(([text]) => text).find((text) => text.includes(button))
    assert.ok(form, `no form with ${button}`)
    const body = new FormData()
    for (const [input] of form.matchAll(/<input type="hidden"[^>]*>/g)) body.append(input.match(/name="([^"]*)"/)[1], (input.match(/value="([^"]*)"/)?.[1] ?? '').replaceAll('&quot;', '"').replaceAll('&amp;', '&'))
    for (const [name, value] of Object.entries(fields)) body.set(name, value)
    return go(url, { method: 'POST', body, headers: { origin: new URL(url).origin } })
  }
  return { jar: jars['127.0.0.1'], go, press }
}

test('with a sign-in, each team sees only what its own computers sent', async () => {
  const org = (id, login, role) => ({ state: 'active', role, organization: { id, login } })
  const github = await gitHub({
    dana: { user: { id: 7, login: 'dana' }, teams: [org(42, 'Nordwind', 'admin'), org(43, 'Shop', 'member')] },
    noa: { user: { id: 8, login: 'noa' }, teams: [org(43, 'Shop', 'admin')] },
    eve: { user: { id: 9, login: 'eve' }, teams: [] },
  }, {
    '/app': { html_url: 'https://github.example/apps/gal' },
    '/app/installations': [{ id: 5, account: { id: 42, login: 'Nordwind', type: 'Organization' } }],
    '/app/installations/5/access_tokens': { token: 'an hour' },
    '/installation/repositories': { repositories: ['from-github', 'empty', 'huge'].map((name, i) => ({ id: i + 1, name, full_name: `Nordwind/${name}`, default_branch: 'main', pushed_at: '2026-12-24T12:00:00Z', archived: false })) },
    '/repos/Nordwind/from-github/git/trees/main': { sha: 'a', tree: [{ path: 'AGENTS.md', mode: '100644', type: 'blob', sha: 'b', size: 14 }, { path: 'src/plans.md', mode: '100644', type: 'blob', sha: 'c', size: 9 }], truncated: false },
    '/repos/Nordwind/from-github/git/blobs/b': 'Use the tests\n',
    '/repos/Nordwind/huge/git/trees/main': { sha: 'd', tree: [], truncated: true }, '/repos/Nordwind/huge/git/trees/d': { sha: 'd', tree: [], truncated: true },
  })
  const [word, port, webPort, found] = ['between-us', await freePort(), await freePort(), await freePort()]
  const [accounts, web_] = [`http://127.0.0.1:${port}`, `http://127.0.0.1:${webPort}`]
  const [c, e, g] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map((name) => api(name, { GAL_TOKEN: word })))
  // Somebody signed in yesterday, and nobody after them.
  const data = mkdtempSync(join(tmpdir(), 'gal-web-')), sessions = join(data, 'accounts', 'sessions')
  mkdirSync(sessions, { recursive: true })
  writeFileSync(join(sessions, `${'0'.repeat(64)}.json`), JSON.stringify({ id: 'github:6', login: 'gone', until: '2026-12-24T12:00:00Z' }))
  await start(`${WEB}../services/bin/accounts-api`, [], { env: { GAL_ADDR: `127.0.0.1:${port}`, GAL_DATA: data, GAL_TOKEN: word, GAL_WEB: web_, GITHUB_URL: github.url, GITHUB_CLIENT_ID: 'app',
    GITHUB_CLIENT_SECRET: 's', GAL_SIGNIN_ALLOWLIST: 'nordwind, shop', GAL_CONFIGURATIONS_URL: c, GAL_ENFORCEMENTS_URL: e, GAL_GOVERNANCE_URL: g, GAL_REPOSITORIES_URL: `http://127.0.0.1:${found}` } }, `${accounts}/healthz`)
  // The word between the services must not help a visitor, even if the web app has it.
  await start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', String(webPort)],
    { cwd: WEB, env: { GAL_ACCOUNTS_URL: accounts, GAL_API_URL: c, GAL_TOKEN: word, NEXT_TELEMETRY_DISABLED: '1', GAL_TERMS_URL: 'https://gal.run/terms', GAL_PRIVACY_URL: 'https://gal.run/privacy' } }, `${web_}/logo.svg`)

  assert.deepEqual(readdirSync(sessions), [])
  // Without a sign-in: the page as people know it, and no data anywhere.
  const visitor = browser()
  for (const [path, back = path] of [['/', '/overview'], ['/overview'], ['/configurations'], ['/enforcements'], ['/governance'], ['/projects'], ['/projects/shop'], ['/computers', '/configurations'], ['/team'], ['/accounts', '/team']]) {
    const { url, html } = await visitor.go(web_ + path)
    assert.equal(url, `${web_}/login?redirect=${encodeURIComponent(back)}`, path)
    assert.match(html, /Sign in to manage your AI agent configurations/)
    assert.match(html, /Sign in with GitHub/)
    assert.match(html, /By signing in, you agree to our <a href="https:\/\/gal\.run\/terms">Terms of Service<\/a>/)
  }
  // The older app's addresses lead to what does the same here, and what came with them stays.
  for (const [old, now] of [['/github/setup?installation_id=5', '/projects?installation_id=5'], ['/devices', '/computers'], ['/computers', '/configurations'], ['/accounts', '/team'], ['/settings', '/team'], ['/welcome', '/'], ['/signup', '/login']]) {
    const answer = await fetch(web_ + old, { redirect: 'manual' })
    assert.deepEqual([answer.status, answer.headers.get('location')], [307, now])
  }
  const installed = await fetch(web_ + '/projects?installation_id=5', { redirect: 'manual' })
  assert.deepEqual([installed.status, installed.headers.get('location')], [307, '/configurations?installation_id=5'])
  assert.equal((await visitor.go(`${web_}/docs`)).status, 200)
  assert.match((await visitor.go(`${web_}/agents`)).html, /Claude Code/)

  // Dana comes back to the page that was asked for, and makes a key for a pipeline.
  github.is('dana')
  const dana = browser()
  const first = await dana.go(`${web_}/auth/github?redirect=/computers`)
  assert.equal(new URL(first.url).pathname, '/configurations')
  assert.match(first.html, /<strong>Nordwind<\/strong>/)
  // Under another name of this computer the button still leads to the address that GitHub knows.
  for (const path of ['/projects', '/overview']) {
    const other = await browser().go(web_.replace('127.0.0.1', 'localhost') + path)
    const button = other.html.match(/<a class="button" href="([^"]*)"/)[1].replaceAll('&amp;', '&')
    assert.ok(button.startsWith(`${web_}/auth/github?`), button)
    assert.equal((await browser().go(button)).url, web_ + path)
  }
  const made = await dana.press(`${web_}/team`, 'Make it', { name: 'nightly <1>' })
  const key = made.html.match(/gal_o42_[A-Za-z0-9_-]{43}/)[0]
  assert.match(made.html, /nightly &lt;1&gt;/)
  assert.ok(!(await dana.go(`${web_}/team`)).html.includes(key), 'the key is shown once')

  // Without the repositories API nothing is said about GitHub. With it, what the team has connected is there, and nobody sent anything.
  assert.doesNotMatch((await dana.go(`${web_}/configurations`)).html, /at GitHub|Connect GitHub/)
  const app_ = join(mkdtempSync(join(tmpdir(), 'gal-key-')), 'app.pem')
  writeFileSync(app_, generateKeyPairSync('rsa', { modulusLength: 2048 }).privateKey.export({ type: 'pkcs1', format: 'pem' }))
  await start(`${WEB}../services/bin/repositories-api`, [], { env: { GAL_ADDR: `127.0.0.1:${found}`, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')), GAL_TOKEN: word, GITHUB_URL: github.url, GITHUB_CLIENT_ID: 'app', GITHUB_PRIVATE_KEY_FILE: app_,
    GAL_SIGNIN_ALLOWLIST: 'nordwind, shop', GAL_CONFIGURATIONS_URL: c, GAL_GOVERNANCE_URL: g, GAL_BIN: GAL } }, `http://127.0.0.1:${found}/healthz`)
  let projects = ''
  for (let i = 0; i < 100 && !/Read (just now|\d)/.test(projects); i++) {
    await new Promise((resolve) => setTimeout(resolve, 100))
    projects = (await dana.go(`${web_}/configurations`)).html
  }
  assert.match(projects, /<strong>3 repositories<\/strong> of Nordwind at GitHub, 1 with files for agents\. Read/)
  assert.match(projects, /<a href="https:\/\/github\.example\/apps\/gal\/installations\/new">Choose repositories<\/a>/)
  assert.match(projects, /<strong>huge<\/strong>: it has too many files, folders or links/)
  const read = (await dana.go(`${web_}/projects/from-github`)).html
  assert.match(read, /AGENTS\.md/)
  assert.match(read, /Configurations: reported [^<]+ from GitHub/)

  // `gal send` needs only the address of the web app and the key.
  const [home, folder] = [mkdtempSync(join(tmpdir(), 'gal-home-')), join(mkdtempSync(join(tmpdir(), 'gal-shop-')), 'secret-shop')]
  mkdirSync(join(folder, '.agents'), { recursive: true })
  writeFileSync(join(folder, '.agents/rules.gal'), '[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\nowner = "Dana"\nuntil = "2999-01-31"\n\n[end]\n')
  const gal = (token) => execFileSync(GAL, ['send', '--to', web_], { cwd: folder, encoding: 'utf8', stdio: 'pipe', env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: 'tower', GAL_TOKEN: token } })
  gal(key)
  for (const token of ['', word, `${key}x`, key.replace('o42', 'o43')]) assert.throws(() => gal(token), undefined, token)
  assert.match((await dana.go(`${web_}/configurations`)).html, /secret-shop/)
  assert.match((await dana.go(`${web_}/projects/secret-shop?view=governance`)).html, /<td[^>]*>Dana<\/td><td[^>]*>31 January 2999<\/td>/)

  // Noa is in Shop. Nothing of Nordwind is there: no line, no page, no key.
  github.is('noa')
  const noa = browser()
  assert.match((await noa.go(`${web_}/auth/github`)).html, /<strong>Shop<\/strong>/)
  for (const path of ['/overview', '/configurations', '/enforcements', '/governance', '/team', '/accounts']) assert.doesNotMatch((await noa.go(web_ + path)).html, /secret-shop|nightly|Nordwind|from-github/, path)
  assert.ok((await noa.go(`${web_}/configurations`)).html.includes(`gal send --to ${web_}<`))
  assert.match((await noa.go(`${web_}/configurations`)).html, /Connect GitHub<\/h2><p>Choose the repositories of <strong>Shop<\/strong>.*href="https:\/\/github\.example\/apps\/gal\/installations\/new".*Install GitHub App/)
  assert.equal((await noa.go(`${web_}/projects/secret-shop`)).status, 404)
  // Dana is in Shop too, but owns nothing there.
  const shop = await dana.press(`${web_}/team`, 'Go</button>', { team: 'o43' })
  assert.doesNotMatch(shop.html, /secret-shop/)
  const team = (await dana.go(`${web_}/team`)).html
  assert.match(team, /Only an owner of Shop can make a key/)
  assert.doesNotMatch(team, /Make it/)

  // A team that sends its projects gets only a line about GitHub.
  const second = await noa.press(`${web_}/team`, 'Make it', { name: 'one' })
  gal(second.html.match(/gal_o43_[A-Za-z0-9_-]{43}/)[0])
  assert.match((await noa.go(`${web_}/configurations`)).html, /installations\/new">Connect GitHub<\/a>, and each repository.*secret-shop/s)

  // Eve isn't invited, and the page says so.
  github.is('eve')
  const eve = await browser().go(`${web_}/auth/github`)
  assert.match(eve.html, /Access is by invitation/)
  assert.match(eve.html, /<strong>@eve<\/strong> is not on the invitation list/)

  // Signed out is signed out, also for somebody who kept the cookie.
  const kept = noa.jar.gal_session
  assert.equal(new URL((await noa.press(`${web_}/overview`, 'Sign out')).url).pathname, '/login')
  assert.equal((await fetch(`${accounts}/v1/projects`, { headers: { cookie: `gal_session=${kept}` } })).status, 401)
  // A sign-in that is over goes to GitHub and back, without a click.
  github.is('noa')
  noa.jar.gal_session = kept
  assert.equal(new URL((await noa.go(`${web_}/overview?a=1`)).url).pathname, '/overview')
  // With the wrong way back it leads home and nowhere else.
  assert.equal(new URL((await noa.go(`${web_}/auth/github?redirect=//evil.example/x`)).url).origin, web_)
})

test('a team that nobody has let in sees why, takes its own along, and can delete it', async () => {
  const org = (id, login, role) => ({ state: 'active', role, organization: { id, login } })
  const github = await gitHub({
    dana: { user: { id: 7, login: 'dana' }, teams: [org(42, 'Nordwind', 'admin')] },
    noa: { user: { id: 8, login: 'noa' }, teams: [org(42, 'Nordwind', 'member')] },
  })
  const [word, port, webPort] = ['between-us', await freePort(), await freePort()]
  const [accounts, web_, list] = [`http://127.0.0.1:${port}`, `http://127.0.0.1:${webPort}`, join(mkdtempSync(join(tmpdir(), 'gal-list-')), 'teams')]
  const [c, e, g] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map((name) => api(name, { GAL_TOKEN: word })))
  writeFileSync(list, '')
  await Promise.all([
    start(`${WEB}../services/bin/accounts-api`, [], { env: { GAL_ADDR: `127.0.0.1:${port}`, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')), GAL_TOKEN: word, GAL_WEB: web_, GITHUB_URL: github.url, GITHUB_CLIENT_ID: 'app',
      GITHUB_CLIENT_SECRET: 's', GAL_TEAMS_FILE: list, GAL_CONFIGURATIONS_URL: c, GAL_ENFORCEMENTS_URL: e, GAL_GOVERNANCE_URL: g } }, `${accounts}/healthz`),
    start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', String(webPort)], { cwd: WEB, env: { GAL_ACCOUNTS_URL: accounts, NEXT_TELEMETRY_DISABLED: '1' } }, `${web_}/login`),
  ])
  github.is('dana')
  const dana = browser()
  // Every page with something of a team leads to the one that says why.
  const first = await dana.go(`${web_}/auth/github?redirect=/projects`)
  assert.equal(new URL(first.url).pathname, '/team')
  assert.match(first.html, /<h2>Nordwind can&#x27;t use this yet<\/h2>/)
  assert.doesNotMatch(first.html, /Make it/)
  for (const path of ['/overview', '/configurations', '/enforcements', '/governance', '/computers']) assert.equal(new URL((await dana.go(web_ + path)).url).pathname, '/team', path)

  writeFileSync(list, 'o42\n')
  assert.equal(new URL((await dana.go(`${web_}/projects`)).url).pathname, '/projects')
  assert.equal(new URL((await dana.go(`${web_}/overview`)).url).pathname, '/overview')
  const key = (await dana.press(`${web_}/team`, 'Make it', { name: 'nightly' })).html.match(/gal_o42_[A-Za-z0-9_-]{43}/)[0]
  const [home, folder] = [mkdtempSync(join(tmpdir(), 'gal-home-')), join(mkdtempSync(join(tmpdir(), 'gal-shop-')), 'corner-shop')]
  mkdirSync(join(folder, '.agents'), { recursive: true })
  writeFileSync(join(folder, '.agents/rules.gal'), '[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\nowner = "Dana"\n\n[end]\n')
  const send = () => execFileSync(GAL, ['send', '--to', web_], { cwd: folder, encoding: 'utf8', stdio: 'pipe', env: { HOME: home, PATH: '/usr/bin:/bin', GAL_COMPUTER: 'tower', GAL_TOKEN: key } })
  send()

  // It is theirs, also when they can't use this any more.
  writeFileSync(list, 'o43\n')
  assert.throws(send)
  const cookie = Object.entries(dana.jar).map(([name, value]) => `${name}=${value}`).join('; ')
  const file = await fetch(`${web_}/auth/everything`, { headers: { cookie } })
  assert.match(file.headers.get('content-disposition'), /attachment; filename="gal-everything.json"/)
  const all = await file.json()
  assert.deepEqual([all.team, all.keys.map((one) => one.name)], [{ id: 'o42', name: 'Nordwind' }, ['nightly']])
  assert.equal(all.configurations['projects/corner-shop.json'].report.project, 'corner-shop')
  assert.equal(all.governance['decisions/corner-shop.json'].report.decisions[0].owner, 'Dana')
  assert.ok(!JSON.stringify(all).includes(key))
  assert.equal((await fetch(`${web_}/auth/everything`)).status, 401)

  // Who only works there can do neither. An owner deletes it with the name of the team.
  github.is('noa')
  const noa = browser()
  assert.match((await noa.go(`${web_}/auth/github?redirect=/team`)).html, /Only an owner of Nordwind can take everything along or delete it/)
  assert.equal((await fetch(`${web_}/auth/everything`, { headers: { cookie: Object.entries(noa.jar).map(([name, value]) => `${name}=${value}`).join('; ') } })).status, 403)
  assert.match((await dana.press(`${web_}/team`, 'Delete everything', { name: 'nordwind' })).html, /write the name of the team, Nordwind, to delete/)
  assert.match((await dana.press(`${web_}/team`, 'Delete everything', { name: 'Nordwind' })).html, /Everything that Nordwind had here is deleted\./)
  writeFileSync(list, 'o42\n')
  for (const path of ['/overview', '/configurations', '/governance']) assert.doesNotMatch((await dana.go(web_ + path)).html, /corner-shop/, path)
  assert.doesNotMatch((await dana.go(`${web_}/team`)).html, /nightly/)
  assert.throws(send, undefined, 'the key is gone')
})

test('behind HTTPS, the cookie of another app of the company changes nothing', async () => {
  const github = await gitHub({ dana: { user: { id: 7, login: 'dana' }, teams: [] } })
  const [port, webPort, name] = [await freePort(), await freePort(), 'https://gal.example']
  const [accounts, web_] = [`http://127.0.0.1:${port}`, `http://127.0.0.1:${webPort}`]
  await start(`${WEB}../services/bin/accounts-api`, [], { env: { GAL_ADDR: `127.0.0.1:${port}`, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')), GAL_TOKEN: 'x', GAL_WEB: name, GITHUB_URL: github.url, GITHUB_CLIENT_ID: 'app', GITHUB_CLIENT_SECRET: 's', GAL_SIGNIN_OPEN: 'true' } }, `${accounts}/healthz`)
  await start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', String(webPort)], { cwd: WEB, env: { GAL_ACCOUNTS_URL: accounts, NEXT_TELEMETRY_DISABLED: '1' } }, `${web_}/logo.svg`)
  github.is('dana')
  const dana = browser(name, web_)
  // The other app set it for all addresses of the company, so it comes first, and nobody here can take it away.
  dana.jar.gal_session = 'old'
  const first = await dana.go(`${web_}/overview`)
  assert.equal(new URL(first.url).pathname, '/overview')
  assert.match(first.html, /Sign out/)
  // Another service gets the new one, under the plain name, and is told at the same address who that is.
  const word = dana.jar['__Host-gal_session']
  const { user } = await (await fetch(`${web_}/auth/me`, { headers: { cookie: `gal_session=${word}` } })).json()
  assert.equal((await fetch(`${web_}/auth/me`, { headers: { cookie: 'gal_session=old' } })).status, 401)
  assert.deepEqual(user, { id: 'github:7', login: 'dana' })
  // Somebody else's sign-in under the plain name opens nothing.
  for (const [cookie, to] of [[`gal_session=${word}`, '/auth/github'], [`gal_session=${encodeURIComponent(`${word}; __Host-gal_session=${word}`)}`, '/login']]) {
    const no = await fetch(`${web_}/overview`, { headers: { cookie }, redirect: 'manual' })
    assert.ok(no.headers.get('location')?.startsWith(`${to}?redirect=`), `${cookie}: ${no.status} ${no.headers.get('location')}`)
  }
  const lost = await dana.press(`${web_}/team`, 'Make it', { name: 'one' }, () => { delete dana.jar['__Host-gal_session'] })
  assert.equal(new URL(lost.url).pathname, '/login')
  await dana.go(`${web_}/overview`)
  // Signed out is signed out, and the browser forgets it.
  assert.equal(new URL((await dana.press(`${web_}/team`, 'Sign out')).url).pathname, '/login')
  assert.deepEqual(Object.keys(dana.jar), ['gal_session'])
})

test('without a sign-in there is no trace of one', async () => {
  for (const path of ['/overview', '/configurations', '/enforcements', '/governance']) assert.doesNotMatch(await page(app + path), /Sign out|href="\/(?:team|accounts)"/, path)
  for (const path of ['/login', '/accounts', '/team', '/auth/github', '/v1/projects/shop']) assert.equal((await fetch(app + path, { method: path.startsWith('/v1') ? 'PUT' : 'GET' })).status, 404, path)
})

test('without the service every page says so instead of showing an empty result', async () => {
  const alone = await web(`http://127.0.0.1:${await freePort()}`)
  for (const path of ['/configurations', '/enforcements', '/governance', '/projects/shop', '/agents', '/agents/kiro']) {
    const html = await page(alone + path)
    assert.match(html, /The service isn&#x27;t answering/, path)
    assert.doesNotMatch(html, /Send your first project|data-answer="(yes|partly|no)"/, path)
  }
  // The Overview says for each service that nothing about it counts as fine.
  const overview = (await page(`${alone}/overview`)).replaceAll(/<script[\s\S]*?<\/script>/g, '')
  assert.equal(overview.match(/doesn’t answer, so nothing about it counts as fine/g).length, 3)
  assert.doesNotMatch(overview, /data-answer="(yes|partly|no)"|Start here/)
  // A page that says so is still a page. A monitor has an address of its own.
  for (const [at, code, says] of [[alone, 503, { status: 'down', silent: ['configurations'] }], [app, 200, { status: 'ok' }]]) {
    const answer = await fetch(`${at}/healthz`)
    assert.deepEqual([answer.status, await answer.json()], [code, says])
  }
})
