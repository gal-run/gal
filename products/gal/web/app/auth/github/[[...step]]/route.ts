import { pass } from '@/lib/account'

/** To GitHub and back. */
export const GET = (request: Request) => pass(request, ['cookie'])
