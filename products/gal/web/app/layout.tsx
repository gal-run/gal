import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { Navigation } from '@/components/Navigation'
import './globals.css'

export const metadata: Metadata = { title: { default: 'GAL', template: '%s | GAL' }, icons: '/logo.svg' }

export default function Layout({ children }: { children: ReactNode }) {
  return <html lang="en">
    <body>
      <aside>
        <div className="brand">
          <picture>
            <source media="(prefers-color-scheme: dark)" srcSet="/logo-dark.svg" />
            <img src="/logo.svg" alt="" width="32" height="32" />
          </picture>
          gal.run
        </div>
        <Navigation />
      </aside>
      <main>{children}</main>
    </body>
  </html>
}
