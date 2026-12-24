'use client'

import { useActionState } from 'react'
import { leave } from './actions'

/** Deletes everything. Whoever does it writes the name of the team, so nobody does it by mistake. */
export function Leave({ name }: { name: string }) {
  const [said, go, waiting] = useActionState(leave, {})
  return <form className="add" action={go}>
    <label htmlFor="leave">To delete everything, write {name}</label>
    <input id="leave" name="name" required autoComplete="off" />
    <button type="submit" disabled={waiting}>{waiting ? 'Deleting …' : 'Delete everything'}</button>
    {said.error && <p className="note" role="alert">{said.error}</p>}
  </form>
}
