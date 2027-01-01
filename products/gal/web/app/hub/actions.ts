'use server'

import { revalidatePath } from 'next/cache'
import { accounts, ask } from '@/lib/account'

interface Change {
  generation: string
  revision: string
  source?: string
  team: string
  person: string
  action: 'submit' | 'accepted' | 'returned'
  draft?: { task: string; instruction: string; example: string; expected: string; parent?: string }
  id?: string
  reason?: string
  conduct?: boolean
  relevant?: boolean
}

export async function change(input: Change): Promise<{ error?: string; id?: string; state?: string }> {
  if (!accounts()) return { error: 'This installation has no sign-in.' }
  const answer = await ask('/auth/hub', { method: 'POST', body: JSON.stringify(input) })
  const said = await answer?.json().catch(() => null)
  if (!answer?.ok || !said?.id) return { error: answer?.status === 401 ? 'Sign in again before submitting.'
    : said?.error ?? 'Could not confirm this change. Check your inbox before trying again.' }
  revalidatePath('/hub')
  return { id: said.id, state: said.state }
}
