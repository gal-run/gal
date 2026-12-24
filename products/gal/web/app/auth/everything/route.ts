import { pass } from '@/lib/account'

/** Everything that a team has here, as one file. */
export const GET = (request: Request) => pass(request, ['cookie'], 65_000)
