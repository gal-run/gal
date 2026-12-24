import { NextResponse, type NextRequest } from 'next/server'

// A page on the internet can point a name of its own at this computer, and a browser would then read the projects here for it.
// The service refuses such names itself, but it sees only this app, so the app has to refuse them too.
const HERE = ['localhost', '127.0.0.1', '[::1]']

export function middleware(request: NextRequest) {
  const name = (request.headers.get('host') ?? '').replace(/:\d+$/, '').toLowerCase()
  if (!HERE.includes(name) && (!name || name !== process.env.GAL_WEB_HOST?.toLowerCase())) return new NextResponse('This app answers only as localhost, or as the name in GAL_WEB_HOST.\n', { status: 403 })
  if (!process.env.GAL_ACCOUNTS_URL) return NextResponse.next()
  // A page can't see its own address, and needs it to bring somebody back after the sign-in.
  const headers = new Headers(request.headers)
  headers.set('x-gal-path', request.nextUrl.pathname + request.nextUrl.search)
  return NextResponse.next({ request: { headers } })
}

export const config = { runtime: 'nodejs' }
