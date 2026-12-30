// Starts the built web app and the services of products/gal for the tests. `npm run build` and `make build` in products/gal first.
import { spawn } from 'node:child_process'
import { mkdtempSync } from 'node:fs'
import { createServer } from 'node:net'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const WEB = fileURLToPath(new URL('..', import.meta.url))
export const GAL = process.env.GAL_BIN ?? `${WEB}../cli/target/release/gal`
export const running = []

export const freePort = () => new Promise((resolve) => {
  const server = createServer().listen(0, '127.0.0.1', () => { const { port } = server.address(); server.close(() => resolve(port)) })
})
export async function start(command, args, options, url) {
  const child = spawn(command, args, { stdio: 'inherit', ...options, env: { ...process.env, ...options.env } })
  running.push(child)
  for (let i = 0; i < 150; i++) {
    if (await fetch(url).then((r) => r.ok, () => false)) return
    await new Promise((resolve) => setTimeout(resolve, 200))
  }
  throw new Error(`${command} did not answer on ${url}`)
}
export async function web(service, env = {}) {
  const url = `http://127.0.0.1:${await freePort()}`
  await start(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', new URL(url).port],
    { cwd: WEB, env: { GAL_API_URL: service, NEXT_TELEMETRY_DISABLED: '1', ...env } }, `${url}/logo.svg`)
  return url
}

/** One of the services, with a new folder for what it keeps. */
export async function api(name, env = {}) {
  const address = `127.0.0.1:${await freePort()}`
  await start(`${WEB}../services/bin/${name}`, [], { env: { GAL_ADDR: address, GAL_DATA: mkdtempSync(join(tmpdir(), 'gal-web-')), ...env } }, `http://${address}/healthz`)
  return `http://${address}`
}
