import assert from 'node:assert/strict'
import { test } from 'node:test'
import AxeBuilder from '@axe-core/playwright'
import { chromium } from 'playwright-core'
import { api, running, web } from './serve.mjs'

test('a finding opens the right source and switching sources changes its evidence', { skip: !process.env.CHROME }, async () => {
  let browser
  try {
    const [c, e, g] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map((name) => api(name)))
    const app = await web(c, { GAL_ENFORCEMENTS_URL: e, GAL_GOVERNANCE_URL: g })
    const agent = { id: 'claude-code', name: 'Claude Code' }
    for (const computer of ['lab', 'office']) {
      const wrong = computer === 'lab'
      const response = await fetch(c + '/v1/projects/atlas', {
        method: 'PUT', body: JSON.stringify({
          schema: 2, project: 'atlas', computer, agents: [agent], agents_found: true, documentation_read: '2026-12-14',
          arrives: [{ name: 'AGENTS.md', files: 1, agents: { [agent.id]: { answer: wrong ? 'no' : 'yes', why: wrong ? 'Missing on lab' : '' } } }],
          fixes: wrong ? [{ what: 'Claude Code cannot find AGENTS.md in the lab', do: 'Check the instruction file', is_command: false }] : [],
        }),
      })
      assert.equal(response.status, 204)
    }
    browser = await chromium.launch({ executablePath: process.env.CHROME })
    for (const width of [1280, 320]) {
      const context = await browser.newContext({ viewport: { width, height: 870 } })
      const page = await context.newPage()
      await page.goto(app + '/overview', { waitUntil: 'networkidle' })
      await page.locator('.needs li').filter({ hasText: 'in the lab' }).locator('a').first().click()
      await page.waitForSelector('.otherReports')
      await page.waitForFunction(() => document.title === 'Project | GAL', undefined, { timeout: 5000 })
      assert.equal(await page.locator('.otherReports [aria-current]').textContent(), 'lab')
      assert.match(await page.locator('.fixes').innerText(), /1 to fix/)
      await page.locator('.otherReports a').filter({ hasText: 'office' }).click()
      await page.waitForFunction(() => document.querySelector('.otherReports [aria-current]')?.textContent === 'office')
      assert.match(await page.locator('.fixes').innerText(), /Nothing to fix/)
      // The report can switch before Next finishes updating the document head.
      await page.waitForFunction(() => document.title === 'Project | GAL', undefined, { timeout: 5000 })
      assert.equal(await page.title(), 'Project | GAL')
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width)
      const violations = (await new AxeBuilder({ page }).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()).violations
      assert.deepEqual(violations.map(v => v.id), [])
      if (process.env.GAL_CAPTURE) await page.screenshot({ path: process.env.GAL_CAPTURE + '/origins-' + width + '.png', fullPage: true })
      await context.close()
    }
  } finally {
    await browser?.close()
    running.forEach(child => child.kill())
  }
})
