import { cookies, headers } from 'next/headers'
import { redirect } from 'next/navigation'
import { cache } from 'react'

// The accounts API (../services/accounts-api), if this app has a sign-in. The browser never calls it itself: this app passes on the few requests that it may.

export interface Team { id: string; name: string; role: 'admin' | 'member' }
/** waiting: nobody has let this team in yet. A service that is older than this app doesn't say. */
export interface User { login: string; team: Team; teams: Team[]; waiting?: boolean }
export interface Key { id: string; name: string; by: string; at: string }
interface Status { signInMode: 'open' | 'allowlist' | 'closed'; web: string; user: User | null }

export const SESSION = 'gal_session'
export const accounts = () => process.env.GAL_ACCOUNTS_URL

/** The cookie of the sign-in. With HTTPS the accounts API puts `__Host-` before its name. A cookie of the plain name can then come from another app of the company, and the service doesn't take it. */
export async function session() {
  const all = await cookies()
  // Next gives the value decoded, and it goes into a header again. So with a `;` in it, it could bring a cookie of its own.
  const real = (name: string) => { const kept = all.get(name); return kept && /^[\w-]+$/.test(kept.value) ? kept : undefined }
  return real(`__Host-${SESSION}`) ?? real(SESSION)
}

/** Asks the accounts API as the person whose browser asked. null when it doesn't answer. */
export async function ask(path: string, init: RequestInit = {}) {
  const kept = await session()
  try {
    return await fetch(accounts() + path, { ...init, cache: 'no-store', signal: init.signal ?? AbortSignal.timeout(5000), headers: kept ? { Cookie: `${kept.name}=${kept.value}` } : {} })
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

/** Sends somebody to the sign-in, and then back to this page. Whose sign-in is over comes back from GitHub without a click. The way has no host in it: Next takes its own for `localhost`. */
export async function signIn(): Promise<never> {
  const to = await session() ? '/auth/github' : '/login'
  redirect(`${to}?redirect=${encodeURIComponent((await headers()).get('x-gal-path') ?? '/')}`)
}

/** Passes a request of a browser or of `gal send` on, with only the headers that are named. */
export async function pass(request: Request, names: string[], most = 15_000) {
  const to = accounts()
  if (!to) return new Response('This app has no sign-in.\n', { status: 404 })
  const { pathname, search } = new URL(request.url)
  const named = new Headers()
  for (const name of names) if (request.headers.has(name)) named.set(name, request.headers.get(name)!)
  try {
    const init = { method: request.method, headers: named, body: request.body, redirect: 'manual', cache: 'no-store', duplex: 'half', signal: AbortSignal.timeout(most) }
    const answer = await fetch(to + pathname + search, init as RequestInit)
    const back = new Headers({ 'Cache-Control': 'no-store' })
    for (const name of ['content-type', 'content-disposition', 'location']) if (answer.headers.has(name)) back.set(name, answer.headers.get(name)!)
    for (const cookie of answer.headers.getSetCookie()) back.append('Set-Cookie', cookie)
    return new Response(answer.body, { status: answer.status, headers: back })
  } catch (error) {
    console.error(`accounts API: ${pathname}: ${error}`)
    return new Response('The sign-in isn’t answering. Try again.\n', { status: 502 })
  }
}
