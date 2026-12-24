'use client'

import { useActionState } from 'react'
import { Command } from '@/components/Command'
import { makeKey } from './actions'

/** Makes a key and shows it this one time. */
export function NewKey({ web }: { web: string }) {
  const [made, make, waiting] = useActionState(makeKey, {})
  return <>
    <form className="add" action={make}>
      <label htmlFor="name">A new key for</label>
      <input id="name" name="name" required maxLength={100} placeholder="your pipeline" autoComplete="off" />
      <button type="submit" disabled={waiting}>Make it</button>
    </form>
    {made.error && <p className="note" role="alert">{made.error}</p>}
    {made.key && <div className="note" role="status">
      <p>Here is the key. You see it only now, so keep it like a password.</p>
      <Command>{made.key}</Command>
      <p>On that computer it goes into <code>GAL_TOKEN</code>. Then, in a project:</p>
      <Command>{`gal send --to ${web}`}</Command>
    </div>}
  </>
}
