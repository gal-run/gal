import { pass } from '@/lib/account'

/** For another service of yours, which asks here whose sign-in it was given. So nothing but this app has to be reached from outside. */
export const GET = (request: Request) => pass(request, ['cookie'])
