import assert from 'node:assert/strict'
import { test } from 'node:test'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import AxeBuilder from '@axe-core/playwright'
import { chromium } from 'playwright-core'
import { beginRead, byFolder, duration, parseReport, totals } from '../lib/time.ts'
import { GAL, running, web } from './serve.mjs'

const reference = readFileSync(new URL('./formal/time.txt', import.meta.url), 'utf8').trim().split('\n')
const groups = reference.filter(x => x.startsWith('group ')).map(x => x.split(' ').slice(1).map(Number))
const fixture = { schema: 'gal.time/1', days: 7, rows: [
  { group: 1, folder: 'api', agent: 'Codex', sessions: 1, ms: [5,20,16,60] },
  { group: 2, folder: 'shop', agent: 'Claude Code', sessions: 2, ms: [30,60,52,610] },
  { group: 2, folder: 'shop', agent: 'GAL Raptor', sessions: 1, ms: [0,0,30,0] },
].map(x => ({ ...x, ms: x.ms.map(n => n * 60000) })) }

test('Lean reference for folder totals, filtering and concurrent reads', () => {
  assert.equal(reference.length, 39)
  const rows = parseReport(JSON.stringify(fixture)).rows
  for (const ordered of [rows, rows.toReversed()]) {
    const result = byFolder(ordered).sort((a,b) => a.id - b.id)
    assert.deepEqual([...result, totals(ordered)].map(x => [...x.ms, x.all]), groups)
    assert.deepEqual(totals(ordered.filter(r => r.agent === 'Codex')).ms, groups[0].slice(0, 4))
    assert.equal(totals(ordered.filter(r => r.group === 3)).all, 0)
  }
  assert.deepEqual([0, 1, 999, 1000, 59000, 60000, 3600000, 52980000].map(duration),
    ['0m','<1s','<1s','1s','59s','1m','1h 0m','14h 43m'])
  for (const line of reference) {
    const [op,a,b,c,d] = line.split(' ')
    if (op === 'apply') {
      const begin = beginRead()
      const issued = Array.from({ length: +b }, () => begin())
      assert.equal(+issued[+a-1](), +c, line)
    }
    if (op === 'bound') {
      const text = JSON.stringify({ ...fixture, schema: c === 'true' ? 'gal.time/1' : 'invalid', days: +a }).padEnd(+b)
      if (d === 'true') assert.equal(parseReport(text).days, +a)
      else assert.throws(() => parseReport(text), line)
    }
  }
})

test('refuse invalid or mixed summaries and retain distinct folders with equal names', () => {
  const row = fixture.rows[0]
  for (const bad of [
    null, {}, { ...fixture, days: null }, { ...fixture, extra: 1 },
    { ...fixture, rows: [row,row] }, { ...fixture, rows: [row,{ ...row, agent:'GAL Raptor',folder:'other' }] },
    ...[{folder: '/name'}, {folder: 'C:\\name'}, {folder: 'x\u202ey'}, {agent:'invented'}, {sessions: 0},
      {sessions: 0.1}, {group: -1}, {ms: [0,0,0,0]}, {ms: [1,2,3,-4]}, {ms: [Number.MAX_SAFE_INTEGER,1,0,0]},
      {ms: [1,2,3]}, {ms:[1,2,3,4,5]}, {message:'unexpected'}].map(fields => ({...fixture,rows:[{...row,...fields}]})),
  ]) assert.throws(() => parseReport(JSON.stringify(bad)))
  const report = parseReport(JSON.stringify({...fixture,rows:[row,{...row,group:2}]}))
  assert.equal(byFolder(report.rows).length,2)
  assert.equal(parseReport('{"schema":"gal.time/1","days":1,"rows":[]}').rows.length,0)
})

function exportSummary() {
  const home = mkdtempSync(join(tmpdir(),'gal-agent-time-'))
  const now = Date.now()
  const at = minute => new Date(now - (900 - minute) * 60000).toISOString()
  const make = (dir, rows) => {
    const folder = join(home, dir)
    mkdirSync(folder, {recursive:true})
    writeFileSync(join(folder, 'report.jsonl'),rows.map(x => JSON.stringify(x)).join('\n'))
  }
  const call = (n, type, payload={}) => ({type: type.startsWith('task_') ? 'event_msg' : 'response_item',
    timestamp:at(n),payload:{type,...payload}})
  const meta = name => ({type:'session_meta',payload:{cwd:join(home,'private', name),thread_source:'user'}})
  make('.codex/sessions/2026/12/29', [meta('api'),call(0,'task_started'),
    call(10,'function_call',{call_id:'q',name:'request_user_input'}),call(15,'function_call_output',{call_id:'q'}),
    call(16,'custom_tool_call',{call_id:'p',name:'exec'}),call(36,'custom_tool_call_output',{call_id:'p'}),
    call(40,'task_complete'),call(100,'task_started'),call(101,'task_complete')])
  make('.local/share/gal-raptor/engine-home/sessions/2026/12/29',[meta('shop'),call(0,'task_started'),call(30,'task_complete')])
  const cc = (n, type, content='DO_NOT_EXPORT') => ({type,timestamp:at(n),cwd:join(home,'private','shop'),message:{role:type,content}})
  make('.claude/projects/one',[cc(0,'user'),cc(20,'assistant',[{type:'tool_use',id:'p',name:'Bash'}]),
    cc(80,'user',[{type:'tool_result',tool_use_id:'p'}]),cc(90,'assistant',[{type:'tool_use',id:'q',name:'AskUserQuestion'}]),
    cc(120,'user',[{type:'tool_result',tool_use_id:'q'}]),cc(130,'assistant'),cc(740,'user'),cc(750,'assistant')])
  make('.claude/projects/two',[cc(780,'user'),cc(782,'assistant')])
  const output = execFileSync(GAL,['time','--json'],{cwd:home,env:{HOME:home},encoding:'utf8'})
  assert.doesNotMatch(output,/private|DO_NOT_EXPORT|gal-agent-time-/)
  assert.deepEqual(parseReport(output),fixture)
  return output
}

test('three-agent CLI export opens locally, can be filtered and never leaves the page', { skip: !process.env.CHROME }, async () => {
  let browser
  const output = exportSummary()
  try {
    const app = await web('http://127.0.0.1:1')
    browser = await chromium.launch({ executablePath: process.env.CHROME })
    for (const width of [1280,320]) {
      const context = await browser.newContext({ viewport:{width,height:900}, colorScheme:width === 320 ? 'dark' : 'light' })
      const page = await context.newPage()
      await page.goto(app+'/time',{waitUntil:'networkidle'})
      const sent = [] // without the menu's links, which the page loads ahead once it has time
      page.on('request',r => { if (!r.headers()['next-router-prefetch']) sent.push(`${r.method()} ${r.url()}`) })
      const open = (text,name='time.json') => page.locator('input[type=file]').setInputFiles({name,mimeType:'application/json',buffer:Buffer.from(text)})
      await page.getByRole('button',{name:'Explore an example'}).click()
      await page.waitForSelector('.timeCard')
      assert.match(await page.locator('.sourceBadge').innerText(),/Example/)
      if (process.env.TIME_CAPTURE) await page.screenshot({path:process.env.TIME_CAPTURE + '/example-' + width + '.png',fullPage:true})
      await open(output)
      await page.getByText('14h 43m',{exact:true}).waitFor()
      assert.deepEqual(await page.locator('.timeCard dd:first-of-type').allTextContents(),['35m','1h 20m','1h 38m','11h 10m'])
      await page.locator('.timeList summary').first().click()
      assert.match(await page.locator('.timeList details[open]').innerText(),/10h 10m/)
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth),width)
      if (process.env.TIME_CAPTURE) await page.screenshot({path:process.env.TIME_CAPTURE + '/time-' + width + '.png',fullPage:true})
      const issues = (await new AxeBuilder({ page }).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()).violations
      assert.deepEqual(issues.map(x=>x.id),[])
      await page.getByLabel('Filter by agent').selectOption('Codex')
      assert.equal(await page.locator('.timeRing strong').innerText(),'1h 41m')
      assert.equal(await page.locator('.timeName').count(),1)
      await open('{"message":"DO_NOT_EXPORT"}','wrong.jsonl')
      await page.locator('.timeError[role=alert]').waitFor()
      assert.equal(await page.locator('.timeRing strong').innerText(),'1h 41m')
      await page.getByRole('button',{name:'Clear'}).click()
      assert.equal(await page.locator('.timeCard').count(),0)
      assert.deepEqual(sent,[])
      await context.close()
    }
  } finally {
    await browser?.close()
    running.forEach(child => child.kill())
  }
})
