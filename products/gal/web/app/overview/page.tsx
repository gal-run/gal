import type { Metadata } from 'next'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { NeedsList, Tiles } from '@/components/Needs'
import { getStatus } from '@/lib/account'
import { ago } from '@/lib/api'
import { needs, rank, unknown, type Source } from '@/lib/needs'
import { many, unique, world, type World } from '@/lib/world'

export const metadata: Metadata = { title: 'Overview' }
export const dynamic = 'force-dynamic'

const SILENT: Record<Source, string> = { configurations: 'whether your work arrives', enforcements: 'whether your rules hold', governance: 'who decided' }

/** What is fine and what nobody knows, under the list: so that a short list isn't read as "all is well". */
function Rest({ w }: { w: World }) {
  const count = (kind: string) => w.entries.filter((e) => e.kind === kind && rank(e) === null && !unknown(e)).length
  const fine = [
    count('decision') && `${many(count('decision'), 'decision')} in force`,
    count('rule') && `${many(count('rule'), 'rule')} seen to hold`,
    count('computer') && `${many(count('computer'), 'computer')} with the newest company rules`,
  ].filter(Boolean)
  const nobody = unique(w.entries.filter(unknown).map((e) => (e.why ? `${e.title}: ${e.why}` : e.title)))
  return <ul className="rest">
    {w.down.map((service) => <li key={service}><Said answer="not known" word={`Not known: ${SILENT[service]}. The ${service} service doesn’t answer, so nothing about it counts as fine. Reload to try again.`} /></li>)}
    {fine.length > 0 && <li><Said answer="yes" word={`Fine: ${fine.join(' · ')}`} /></li>}
    {nobody.slice(0, 4).map((line) => <li key={line}><Said answer="not known" word={`Not known: ${line}`} /></li>)}
    {nobody.length > 4 && <li><Said answer="not known" word={`and ${nobody.length - 4} more that nobody knows`} /></li>}
  </ul>
}

/** A team that has sent nothing yet. */
function Start({ web }: { web?: string }) {
  const steps = [
    { title: '1. Look', command: 'gal scan', says: 'What your agents get, and what to fix. Nothing is changed.' },
    { title: '2. Make it hold', command: 'gal apply && gal try', says: 'Writes each agent’s own settings from .agents/rules.gal, then breaks each rule on purpose in a copy.' },
    { title: '3. Show your team', command: web ? `gal send --to ${web}` : 'gal send', says: 'Sends names and answers, never the text of your files. It appears here.' },
  ]
  return <>
    <h1>Start here</h1>
    <p className="muted">Three steps, in the folder of one project. Nothing to set up on this page.</p>
    <ol className="steps">
      {steps.map((step) => <li key={step.title} className="card"><h2>{step.title}</h2><p className="muted">{step.says}</p><Command>{step.command}</Command></li>)}
    </ol>
    {web && <p>The last step needs <Link href="/team">a key of your team</Link> in <code>GAL_TOKEN</code>.</p>}
    <p className="muted">Or <Link href="/configurations">connect your repositories</Link>. <Link href="/docs">How to start</Link></p>
  </>
}

export default async function Overview() {
  const [w, status] = await Promise.all([world(), getStatus()])
  if (!w.down.length && !w.projects?.length && !w.computers?.length && !w.proofs.size && !w.decisions.size) return <Start web={status?.web} />
  const listed = needs(w.entries)
  const times = w.oldest && `reports from ${ago(w.oldest)}${ago(w.newest!) !== ago(w.oldest) ? ` to ${ago(w.newest!)}` : ''}`
  return <>
    <h1>Overview</h1>
    <p className="muted">{[status?.user?.team.name, w.projects && many(w.projects.length, 'project'), many(w.names.length, 'computer'), times].filter(Boolean).join(' · ')}</p>
    <Tiles world={w} href={(page) => `/${page}`} />
    <section>
      <h2>Needs you ({listed.length})</h2>
      {listed.length > 0 ? <NeedsList entries={listed} /> : <p>Nothing that is known calls for you.</p>}
    </section>
    <Rest w={w} />
  </>
}
