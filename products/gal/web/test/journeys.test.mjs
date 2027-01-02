// The questions of study 036, each walked in a browser on the built app with made-up data, on a wide screen and on a phone.
// Set CHROME to a Chromium. `npm run build` and `make build` in products/gal first, as for web.test.mjs.
import assert from 'node:assert/strict'
import { after, before, test } from 'node:test'
import AxeBuilder from '@axe-core/playwright'
import { chromium } from 'playwright-core'
import { seed } from './seed.mjs'
import { api, running, web } from './serve.mjs'

const skip = !process.env.CHROME && 'set CHROME to a Chromium to walk the journeys'
const WIDE = { width: 1280, height: 900 }
const PHONE = { width: 320, height: 640 }

let app, empty, browser
before(async () => {
  if (skip) return
  const [configurations, enforcements, governance] = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map((name) => api(name)))
  const behind = { GAL_ENFORCEMENTS_URL: enforcements, GAL_GOVERNANCE_URL: governance }
  const compliance = await api('compliance-api', behind)
  app = await web(configurations, { ...behind, GAL_COMPLIANCE_URL: compliance })
  await seed({ configurations, enforcements, governance })
  const bare = await Promise.all(['configurations-api', 'enforcements-api', 'governance-api'].map((name) => api(name)))
  empty = await web(bare[0], { GAL_ENFORCEMENTS_URL: bare[1], GAL_GOVERNANCE_URL: bare[2] })
  browser = await chromium.launch({ executablePath: process.env.CHROME })
})
after(async () => {
  await browser?.close()
  running.forEach((child) => child.kill())
})

/** What a checker finds wrong with the page as it is now, and whether it needs scrolling sideways. */
async function sound(page) {
  const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze()
  assert.deepEqual(violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' ')).join(', ')}`), [], page.url())
  const [wide, width] = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth])
  assert.ok(wide <= width, `${page.url()} is ${wide} pixels wide on a screen of ${width}`)
}

/** The errors without those that only came by chance. React 19.2 can lose its place when a page arrives in pieces: it says #418, builds the page again, and
 * people see the same page. One that really isn't the server's says it each time it is opened. */
async function lasting(context, errors) {
  const found = []
  for (const [url, said] of errors) {
    let again = true
    for (let i = 0; i < 5 && again && said.startsWith('Minified React error #418;'); i++) {
      const page = await context.newPage()
      again = false
      page.on('pageerror', () => { again = true })
      await page.goto(url, { waitUntil: 'networkidle' })
      await page.close()
    }
    if (again) found.push(`${url}: ${said}`)
  }
  return found
}

/** Opens the Overview, and gives it to `walk`: first on a wide screen, then on a phone. */
async function onBoth(walk) {
  for (const viewport of [WIDE, PHONE]) {
    const context = await browser.newContext({ viewport })
    const page = await context.newPage()
    const errors = []
    page.on('pageerror', (error) => errors.push([page.url(), error.message]))
    await page.goto(`${app}/`)
    await sound(page)
    await walk(page, viewport === PHONE)
    assert.deepEqual(await lasting(context, errors), [])
    await context.close()
  }
}

/** Waits until the reason stands on the screen, also on a phone, where it is above its table. */
const seen = (page) => page.waitForFunction(() => {
  const { top } = document.querySelector('aside.panel h3').getBoundingClientRect()
  return top >= 0 && top < innerHeight / 2
})

/** The row of the list under "Needs you" whose title says this. */
const needed = (page, words) => page.locator('.needs li', { hasText: words })

test('Q1: which rule doesn’t hold, and where? One click from the Overview, with the next step', { skip }, () => onBoth(async (page) => {
  await needed(page, '“deny read secrets/*” holds only in part in Claude Code').getByRole('link', { name: /^Enforcements:/ }).click()
  const panel = page.locator('aside.panel')
  await panel.getByRole('heading', { name: 'Claude Code · deny read secrets/*' }).waitFor()
  await seen(page)
  assert.match(await panel.innerText(), /a script still gets through[\s\S]*Next[\s\S]*"sandbox": \{"enabled": true\}[\s\S]*add to \.claude\/settings\.json, then gal try/)
  await sound(page)
}))

test('Q2: which computer lacks the newest rules? On the first screen, and one click to repair it', { skip }, () => onBoth(async (page) => {
  const behind = needed(page, 'build-1 still follows company rules number 2')
  assert.match(await behind.innerText(), /gal join ADDRESS/)
  await behind.getByRole('link', { name: /^Configurations:/ }).click()
  await page.getByRole('heading', { name: 'Computers' }).waitFor()
  assert.match(await page.locator('table.computers tr', { hasText: 'build-1' }).innerText(), /number 3 is out/)
  await sound(page)
}))

test('Q3: which decisions end within 30 days? On the first screen, and as a filter of Governance', { skip }, () => onBoth(async (page) => {
  assert.equal(await needed(page, '“ask run terraform apply*” ends in 18 days').count(), 1)
  await page.locator('.tiles a[href="/governance"]').click()
  await page.getByRole('link', { name: 'Ends within 30 days 1' }).click()
  await page.waitForURL(/show=soon/)
  assert.deepEqual(await page.locator('table.decided tbody th').allInnerTexts(), ['run terraform apply*'])
  await sound(page)
}))

test('Q4: why doesn’t something arrive? One click to the reason and the next step', { skip }, () => onBoth(async (page) => {
  await needed(page, 'Gemini CLI reads AGENTS.md only when its settings name it').getByRole('link', { name: /^Configurations:/ }).click()
  const panel = page.locator('aside.panel')
  await panel.getByRole('heading', { name: 'Gemini CLI · AGENTS.md' }).waitFor()
  await seen(page)
  assert.match(await panel.innerText(), /doesn’t arrive[\s\S]*nothing names AGENTS\.md[\s\S]*Next[\s\S]*context\.fileName/)
  await sound(page)
}))

test('Q5: what can I give a reviewer? Governance, then one file', { skip }, () => onBoth(async (page, phone) => {
  if (phone) await page.getByRole('button', { name: 'Menu' }).click()
  await page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Governance' }).filter({ visible: true }).click()
  await page.getByRole('heading', { level: 1, name: 'Governance' }).waitFor()
  await sound(page)
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('link', { name: 'Download evidence of payments-api' }).click()])
  assert.equal(download.suggestedFilename(), 'gal-evidence.json')
}))

test('Q6: a new team is told where to start', { skip }, async () => {
  const context = await browser.newContext({ viewport: PHONE })
  const page = await context.newPage()
  await page.goto(`${empty}/`)
  await page.getByRole('heading', { level: 1, name: 'Start here' }).waitFor()
  assert.deepEqual(await page.locator('.steps h2').allInnerTexts(), ['1. Look', '2. Make it hold', '3. Show your team'])
  await sound(page)
  await context.close()
})

test('every page and view is sound, on both screens', { skip }, () => onBoth(async (page) => {
  for (const path of ['/configurations', '/enforcements', '/enforcements?show=open', '/governance', '/projects/acme-shop', '/projects/acme-shop?view=enforcements', '/projects/acme-shop?view=governance', '/projects/payments-api', '/agents', '/docs']) {
    await page.goto(app + path)
    await sound(page)
  }
}))
