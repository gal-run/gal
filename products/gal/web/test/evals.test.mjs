import assert from 'node:assert/strict'
import { test } from 'node:test'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import AxeBuilder from '@axe-core/playwright'
import { chromium } from 'playwright-core'
import { GAL, running, web } from './serve.mjs'

const stages = ['manual', 'agent-finish', 'pre-commit', 'pre-push', 'ci', 'pull-request', 'scheduled']

// Run every generated plan through the shipped parser on a real repository.
// Only the preview executes. No provider settings are present.
function preview(plan, command, stage) {
  const cwd = mkdtempSync(join(tmpdir(), 'gal-evals-'))
  const exec = (bin, args) => execFileSync(bin, args, { cwd, encoding: 'utf8', env: { PATH: process.env.PATH, HOME: cwd } }).trim()
  const git = (...args) => exec('git', ['-c','user.name=Test','-c','user.email=test@example.invalid',...args])
  git('init', '-q', '-b', 'main')
  const path = command.split(' ')[3]
  mkdirSync(join(cwd,'.agents/evals'), { recursive: true })
  writeFileSync(join(cwd,path),plan)
  const [first,second] = JSON.parse(plan.match(/^paths = (.*)$/m)[1])
  mkdirSync(join(cwd, first.split('/')[0]))
  for (const file of [first,second]) writeFileSync(join(cwd,file), 'before')
  git('add','.')
  git('commit','-qm','base')
  const base = git('rev-parse','HEAD')
  writeFileSync(join(cwd,first), 'after')
  git('add','.')
  git('commit','-qm','change')
  const head = git('rev-parse','HEAD')
  git('reset','-q','--soft',base)
  const args = command.replace('"$base"', base).replace('"$head"', head).split(' ')
  assert.equal(args.shift(), 'gal')
  const result = JSON.parse(exec(GAL, args))
  assert.equal(result.stage, stage)
  assert.equal(result.answer.status, 'preview')
  assert.deepEqual(result.paths, [first,second])
}

test('Evals keeps the service independent of the stage and offers Review for committed changes', { skip: !process.env.CHROME }, async () => {
  let browser
  try {
    const app = await web('http://127.0.0.1:1')
    browser = await chromium.launch({ executablePath: process.env.CHROME })
    for (const width of [1280,320]) {
      const context = await browser.newContext({ viewport: {width,height:860}, colorScheme: width === 320 ? 'dark' : 'light' })
      const page = await context.newPage()
      await page.goto(app + '/evals', { waitUntil: 'networkidle' })
      const menu = page.getByRole('button', { name: 'Menu', exact: true })
      if (width === 320) await menu.click()
      const current = page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Evals', exact: true })
      assert.equal(await current.getAttribute('href'), '/evals')
      assert.equal(await current.getAttribute('aria-current'), 'page')
      if (width === 320) await menu.click()
      assert.equal(await page.locator('input, textarea, form').count(), 0)
      const requests = []
      page.on('request', r => { if (r.method() !== 'GET' || new URL(r.url()).origin !== app) requests.push(r.url()) })
      for (const [i,stage] of stages.entries()) {
        await page.getByLabel('Example rule').selectOption(String(i % 3))
        await page.getByLabel('When to evaluate').selectOption(stage)
        let previous
        for (const provider of ['own','hosted']) {
          await page.getByLabel('AI provider').selectOption(provider)
          const [plan,local,send,review] = await page.locator('.evals .command code').allTextContents()
          assert.ok(plan.includes(`stages = ["${stage}"]`))
          assert.ok(!plan.includes('provider') && !local.includes('--send'))
          assert.ok(send.includes(`${local} --provider ${provider} --send`))
          assert.equal((await page.locator('.evals').innerText()).includes('omit the key'), provider === 'own')
          assert.equal(local.includes('--base "$base" --head "$head"'), i >= 3)
          assert.equal(review, i >= 3 ? 'gal review --base "$base" --head "$head" < "$result"' : undefined)
          if (previous) assert.deepEqual([plan,local], previous)
          else if (width === 1280) preview(plan, local, stage)
          previous = [plan,local]
          assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true)
        }
      }
      assert.deepEqual(requests, [])
      const issues = (await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()).violations
      assert.deepEqual(issues.map(v => v.id), [])
      if (process.env.EVAL_CAPTURE) await page.screenshot({path:join(process.env.EVAL_CAPTURE, `evals-${width}.png`),fullPage:true})
      await context.close()
    }
  } finally {
    await browser?.close()
    for (const child of running) child.kill()
  }
})
