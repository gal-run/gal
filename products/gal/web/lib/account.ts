import { cookies } from 'next/headers'
import { cache } from 'react'

// The accounts API (../services/accounts-api), if this app has a sign-in. The browser never calls it itself: this app passes on the few requests that it may.

export interface Team { id: string; name: string; role: 'admin' | 'member' }
export interface User { login: string; team: Team; teams: Team[] }
export interface Key { id: string; name: string; by: string; at: string }
interface Status { signInMode: 'open' | 'allowlist' | 'closed'; web: string; user: User | null }

export const SESSION = 'gal_session'
export const accounts = () => process.env.GAL_ACCOUNTS_URL

/** Asks the accounts API as the person whose browser asked. null when it doesn't answer. */
export async function ask(path: string, init: RequestInit = {}) {
  const session = (await cookies()).get(SESSION)?.value
  try {
    return await fetch(accounts() + path, { ...init, cache: 'no-store', signal: AbortSignal.timeout(5000), headers: session ? { Cookie: `${SESSION}=${session}` } : {} })
  } catch (error) {
    console.error(`accounts API: ${path}: ${error}`)
    return null
  }
}

/** Who is signed in. null without a sign-in in this app, or when the service doesn't answer. */
export const getStatus = cache(async () => {
  if (!accounts()) return null
  const answer = await ask('/auth/status')
  return answer?.ok ? await answer.json() as Status : null
})

/** Passes a request of a browser or of `gal send` on, with only the headers that are named. */
export async function pass(request: Request, names: string[]) {
  const to = accounts()
  if (!to) return new Response('This app has no sign-in.\n', { status: 404 })
  const { pathname, search } = new URL(request.url)
  const headers = new Headers()
  for (const name of names) if (request.headers.has(name)) headers.set(name, request.headers.get(name)!)
  try {
    const init = { method: request.method, headers, body: request.body, redirect: 'manual', cache: 'no-store', duplex: 'half', signal: AbortSignal.timeout(15000) }
    const answer = await fetch(to + pathname + search, init as RequestInit)
    const back = new Headers({ 'Cache-Control': 'no-store' })
    for (const name of ['content-type', 'location']) if (answer.headers.has(name)) back.set(name, answer.headers.get(name)!)
    for (const cookie of answer.headers.getSetCookie()) back.append('Set-Cookie', cookie)
    return new Response(answer.body, { status: answer.status, headers: back })
  } catch (error) {
    console.error(`accounts API: ${pathname}: ${error}`)
    return new Response('The sign-in isn’t answering. Try again.\n', { status: 502 })
  }
}
