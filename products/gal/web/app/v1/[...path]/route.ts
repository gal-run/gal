import { pass } from '@/lib/account'

/** What `gal send` brings, with a key of a team. So a team needs only the address of this app. */
export const PUT = (request: Request) => pass(request, ['authorization', 'content-type'])
