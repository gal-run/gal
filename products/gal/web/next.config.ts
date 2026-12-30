import type { NextConfig } from 'next'

// The page needs nothing from another origin; Next's own inline scripts and React's inline styles are why 'unsafe-inline' is there.
const policy = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"

// Where the older app had something else. Our programs and people's bookmarks still lead there.
const moved = {
  '/dashboard': '/', '/devices': '/computers', '/get-started': '/', '/github/setup': '/projects', '/onboarding': '/',
  '/settings': '/team', '/signup': '/login', '/start': '/', '/welcome': '/',
  '/computers': '/configurations', '/accounts': '/team',
}

const config: NextConfig = {
  poweredByHeader: false,
  // No page needs Next's service that fetches and resizes pictures, so it is off.
  images: { unoptimized: true },
  // For the image: one folder with only what the app needs (../Dockerfile).
  output: process.env.GAL_IMAGE ? 'standalone' : undefined,
  outputFileTracingRoot: __dirname,
  redirects: async () => [
    { source: '/projects', has: [{ type: 'query', key: 'installation_id' }], destination: '/configurations', permanent: false },
    ...Object.entries(moved).map(([source, destination]) => ({ source, destination, permanent: false })),
  ],
  headers: async () => process.env.NODE_ENV === 'production'
    ? [{ source: '/:path*', headers: [{ key: 'Content-Security-Policy', value: policy }, { key: 'X-Content-Type-Options', value: 'nosniff' }, { key: 'Referrer-Policy', value: 'no-referrer' }] }]
    : [],
}

export default config
