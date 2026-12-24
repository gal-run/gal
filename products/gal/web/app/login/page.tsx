import { Github } from 'lucide-react'
import type { Metadata } from 'next'
import { notFound, redirect } from 'next/navigation'
import { accounts, getStatus } from '@/lib/account'

export const metadata: Metadata = { title: 'Sign in' }
export const dynamic = 'force-dynamic'

export default async function Login({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  if (!accounts()) notFound()
  const [{ redirect: to, force_select: choose }, status] = await Promise.all([searchParams, getStatus()])
  if (status?.user && choose !== 'true') redirect('/projects')
  // The accounts API looks at `redirect` again, and lets it lead only to a page of this app. The button has the address that GitHub
  // sends people back to: under another name of this computer, the browser would keep its cookie from that one.
  const asked = new URLSearchParams({ ...(typeof to === 'string' && { redirect: to }), ...(choose === 'true' && { force_select: 'true' }) })
  const { GAL_TERMS_URL: terms, GAL_PRIVACY_URL: privacy } = process.env
  return <div className="sign-in">
    <picture><source media="(prefers-color-scheme: dark)" srcSet="/logo-dark.svg" /><img src="/logo.svg" alt="" width="56" height="56" /></picture>
    <h1>GAL</h1>
    <p className="muted">Sign in to manage your AI agent configurations</p>
    <section className="card">
      {!status ? <p role="alert">The sign-in isn&apos;t answering. Reload this page in a moment.</p>
        : status.signInMode === 'closed' ? <p role="status">Sign-in is closed. Ask whoever runs this for access.</p>
          : <>
            {status.signInMode === 'allowlist' && <p className="muted">Access is by invitation. Use the GitHub account that was invited.</p>}
            <a className="button" href={`${status.web}/auth/github?${asked}`}><Github size={20} aria-hidden /> Sign in with GitHub</a>
            <p className="muted">GitHub tells us your name and your organizations. We don&apos;t ask for your code.</p>
            {terms && privacy && <p className="muted">By signing in, you agree to our <a href={terms}>Terms of Service</a> and <a href={privacy}>Privacy Policy</a>.</p>}
          </>}
    </section>
  </div>
}
