import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { connection } from 'next/server'
import { Account } from '@/components/Account'
import { Navigation } from '@/components/Navigation'
import { accounts } from '@/lib/account'
import manifest from '@/package.json'
import './globals.css'
import './review.css'
import { Sidebar } from '@/components/Sidebar'

export const metadata: Metadata = { title: { default: 'GAL', template: '%s | GAL' }, icons: '/logo.svg' }

export default async function Layout({ children }: { children: ReactNode }) {
  // Whether there is a sign-in is a setting of the running app, not of its build.
  await connection()
  return <html lang="en">
    <body data-gravity>
      <Sidebar>
        <div className="brand">
          <picture>
            <source media="(prefers-color-scheme: dark)" srcSet="/logo-dark.svg" />
            <img src="/logo.svg" alt="" width="32" height="32" />
          </picture>
          gal.run
        </div>
        <Navigation team={!!accounts()} />
        <Account />
        <a className="version" href={`https://github.com/gal-run/gal/releases/tag/v${manifest.version}`}>GAL {manifest.version}</a>
      </Sidebar>
      <main>{children}</main>
    </body>
  </html>
}
