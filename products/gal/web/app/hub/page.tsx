import Link from 'next/link'
import { accounts, ask, getStatus } from '@/lib/account'
import { Workspace, type Inbox } from './Workspace'
import './hub.css'

export const metadata = { title: 'Software 3.0 Hub' }

export default async function Hub() {
  const status = await getStatus()
  const response = status?.user ? await ask('/auth/hub') : null
  const inbox: Inbox | null = response?.ok ? await response.json() : null
  return <div className="hub">
    <div className="hub-path">gal-run/gal <span>/</span> Contributions</div>
    <h1>Software 3.0 Hub</h1>
    <p>Teach GAL what to look for. Write an instruction, give an example and describe the answer you expect.
      A GAL maintainer reviews the proposal before it becomes an <Link href="/evals">evaluation plan</Link>.</p>
    {inbox ? <Workspace key={[inbox.person, inbox.team, inbox.generation, inbox.revision].join('/')} inbox={inbox} /> : <>
      <section className="card">
        <h2>Example contribution</h2>
        <dl>
          <dt>Instruction</dt><dd>Check that the guide explains when a preview sends data to a model.</dd>
          <dt>Example</dt><dd>I ran a preview without choosing a provider. Who saw my files?</dd>
          <dt>Expected answer</dt><dd>The preview stayed on your computer. Sending requires a provider and explicit permission.</dd>
        </dl>
        {!accounts() ? <p>Submissions require a GAL installation with accounts enabled.</p>
          : !status ? <p role="alert">Sign-in is unavailable. Try again later.</p>
          : !status.user ? <Link className="primary" href="/login?redirect=%2Fhub">Sign in to contribute</Link>
          : status.user.waiting || response?.status === 403 ? <p>Check access for this workspace on the <Link href="/team">Team page</Link>.</p>
          : <p role="alert">The proposal inbox is unavailable. Reload to try again.</p>}
      </section>
    </>}
    <p className="muted">Submitting and reviewing cost no credits. The Hub never starts a model or a cloud job.
      Learn how <Link href="/docs/eval">GAL Evals</Link> works.</p>
  </div>
}
