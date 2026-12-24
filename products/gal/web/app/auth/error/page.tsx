import type { Metadata } from 'next'

export const metadata: Metadata = { title: 'Sign-in' }

const WHY: Record<string, [string, string]> = {
  access_denied: ['Access denied', 'You said no at GitHub. Try again if you want to sign in.'],
  missing_state: ['Invalid request', 'Please sign in again.'],
  invalid_state: ['Session expired', 'This sign-in took too long, or began in another browser. Please sign in again.'],
  missing_code: ['Sign-in failed', 'GitHub didn’t say who you are. Please try again.'],
  closed: ['Sign-in is closed', 'Ask whoever runs this for access.'],
  invite_only: ['Access is by invitation', 'This GitHub account is not on the invitation list.'],
}
// A login of GitHub, and nothing else that somebody puts into the address.
const LOGIN = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/

export default async function SignInError({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const { error, login } = await searchParams
  const why = typeof error === 'string' && Object.hasOwn(WHY, error) ? error : ''
  const [title, text] = WHY[why] ?? ['Sign-in failed', 'We couldn’t confirm your sign-in. Please try again.']
  return <div className="sign-in">
    <picture><source media="(prefers-color-scheme: dark)" srcSet="/logo-dark.svg" /><img src="/logo.svg" alt="" width="56" height="56" /></picture>
    <h1>{title}</h1>
    <p className="muted">{why === 'invite_only' && typeof login === 'string' && LOGIN.test(login) ? <><strong>@{login}</strong> is not on the invitation list.</> : text}</p>
    {why === 'invite_only' ? <section className="card">
      <p>Signed in with the wrong GitHub account? <a href="/login?force_select=true">Sign in again</a></p>
      <p className="muted">GitHub will ask which account to use. If it doesn’t, sign out of github.com first.</p>
    </section> : why !== 'closed' && <p><a className="button" href="/login">Try again</a></p>}
  </div>
}
