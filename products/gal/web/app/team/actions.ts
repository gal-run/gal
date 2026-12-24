'use server'

import { cookies } from 'next/headers'
import { revalidatePath } from 'next/cache'
import { redirect } from 'next/navigation'
import { ask, session } from '@/lib/account'

const send = (path: string, body: object) => ask(path, { method: 'POST', body: JSON.stringify(body) })

export async function signOut() {
  const answer = await ask('/auth/logout', { method: 'POST' })
  // Only when the sign-in really ended: otherwise the person must see that it didn't.
  if (!answer?.ok) redirect('/team?error=sign-out')
  const kept = await session()
  // A browser takes a cookie away only if it is told with the marks that its name asks for.
  if (kept) (await cookies()).set(kept.name, '', { path: '/', maxAge: 0, httpOnly: true, sameSite: 'lax', secure: kept.name.startsWith('__Host-') })
  redirect('/login')
}

export async function lookAt(form: FormData) {
  await send('/auth/team', { team: String(form.get('team')) })
  redirect('/projects')
}

export interface Made { key?: string; error?: string }

export async function makeKey(_: Made, form: FormData): Promise<Made> {
  const answer = await send('/auth/keys', { name: String(form.get('name')) })
  const said = await answer?.json().catch(() => null) as Made | null
  revalidatePath('/team')
  return answer?.ok && said?.key ? { key: said.key } : { error: said?.error ?? 'The service isn’t answering. Try again.' }
}

/** Deletes everything that the team has here. The service checks the name again. */
export async function leave(_: { error?: string }, form: FormData): Promise<{ error?: string }> {
  const answer = await ask('/auth/everything', { method: 'DELETE', body: JSON.stringify({ name: String(form.get('name')) }), signal: AbortSignal.timeout(65_000) })
  if (answer?.ok) redirect('/team?left=yes')
  const said = await answer?.json().catch(() => null) as { error?: string } | null
  return { error: said?.error ?? 'The service isn’t answering, so something may be left. Try again.' }
}

export async function forgetKey(form: FormData) {
  await ask(`/auth/keys/${encodeURIComponent(String(form.get('id')))}`, { method: 'DELETE' })
  revalidatePath('/team')
}
