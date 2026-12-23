import type { NextConfig } from 'next'

// The page needs nothing from another origin; Next's own inline scripts and React's inline styles are why 'unsafe-inline' is there.
const policy = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"

const config: NextConfig = {
  poweredByHeader: false,
  outputFileTracingRoot: __dirname,
  headers: async () => process.env.NODE_ENV === 'production'
    ? [{ source: '/:path*', headers: [{ key: 'Content-Security-Policy', value: policy }, { key: 'X-Content-Type-Options', value: 'nosniff' }, { key: 'Referrer-Policy', value: 'no-referrer' }] }]
    : [],
}

export default config
