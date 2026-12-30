import type { Metadata } from 'next'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { STATE, Changes, Sealed } from '@/components/Decided'
import { Unavailable } from '@/components/Unavailable'
import { day } from '@/lib/api'
import { world } from '@/lib/world'

export const metadata: Metadata = { title: 'Governance' }
export const dynamic = 'force-dynamic'

const ORDER = ['ended', 'no owner', 'ends soon', 'in force']
const FILTERS = [
  { show: '', label: 'All' },
  { show: 'soon', label: 'Ends within 30 days' },
  { show: 'owner', label: 'No owner' },
  { show: 'number', label: 'No register number' },
]

export default async function Governance({ searchParams }: { searchParams: Promise<{ show?: string }> }) {
  const [w, { show = '' }] = await Promise.all([world(), searchParams])
  const projects = [...w.decisions]
  const all = projects.flatMap(([id, p]) => p.decisions.map((d) => ({ ...d, id, project: p.name }))).sort((a, b) => ORDER.indexOf(a.state) - ORDER.indexOf(b.state))
  const fits = (which: string) => all.filter((d) => which === 'soon' ? d.state === 'ends soon' : which === 'owner' ? d.state === 'no owner' : which === 'number' ? !d.ref : true)
  const changes = projects.flatMap(([, p]) => p.record.map((c) => ({ ...c, project: p.name }))).sort((a, b) => b.at.localeCompare(a.at))
  return <>
    <h1>Governance</h1>
    <p className="muted">Who decided, until when, and what can you show a reviewer?</p>
    {w.down.includes('governance') ? <Unavailable /> : projects.length === 0 && w.gone.length === 0 ? <section className="card">
      <p>No decision was sent yet. A rule that refuses, asks or allows is one, and <code>owner</code> and <code>until</code> say who made it and until when. In a project&apos;s folder:</p>
      <Command>gal send</Command>
    </section> : <>
      {projects.filter(([, p]) => p.missed_at).map(([id, p]) => <p key={id} className="note" role="alert">A newer report of {p.name}, of {day(p.missed_at!)}, had no room here, so nobody knows whether its decisions still count. An owner can make room <Link href="/accounts">on the Accounts page</Link>.</p>)}
      {projects.filter(([, p]) => !p.sealed).map(([id, p]) => <Sealed key={id} name={p.name} />)}
      <p className="chips">{FILTERS.map((f) => <Link key={f.show} href={f.show ? `/governance?show=${f.show}` : '/governance'} aria-current={show === f.show ? 'page' : undefined}>{f.label} {fits(f.show).length}</Link>)}</p>
      {fits(show).length > 0 && <div className="table" role="region" aria-label="Who decided?" tabIndex={0}>
        <table className="decided cards">
          <thead><tr><th scope="col">Rule</th><th scope="col">Project</th><th scope="col">Today</th><th scope="col">Owner</th><th scope="col">Until</th><th scope="col">State</th><th scope="col">Register number</th></tr></thead>
          <tbody>{fits(show).map((d) => <tr key={`${d.id} ${d.rule}`}>
            <th scope="row"><Link href={`/projects/${encodeURIComponent(d.id)}?view=governance`}><code>{d.rule}</code></Link></th>
            <td data-label="Project">{d.project}</td>
            <td data-label="Today">{d.today}{d.today !== d.verdict && <small>it said {d.verdict}</small>}</td>
            <td data-label="Owner">{d.owner ?? '—'}</td>
            <td data-label="Until">{d.until ? day(d.until) : '—'}</td>
            <td data-label="State"><Said answer={STATE[d.state]} word={d.state} soon={d.state === 'ends soon'} /></td>
            <td data-label="Register number">{d.ref ?? '—'}</td>
          </tr>)}</tbody>
        </table>
      </div>}
      <p className="muted">When the date of a decision is over, the agent asks a person until somebody decides again.</p>
      {projects.length > 0 && <section>
        <h2>Evidence for a reviewer</h2>
        <ul className="evidence">{projects.map(([id, p]) => {
          const numbered = p.decisions.some((d) => d.ref)
          return <li key={id} className="card">
            <div>
              <h3>{p.name}</h3>
              {numbered ? <Said answer="yes" word="It has decisions with a register number: one file for your risk register (OSCAL)" />
                : <><Said answer="not known" word="No register number yet" /><small>Add <code>ref = &quot;&lt;risk number&gt;&quot;</code> to a rule in .agents/rules.gal, then gal send.</small></>}
            </div>
            {numbered && <a className="button" href={`/projects/${encodeURIComponent(id)}/evidence`} download>Download evidence<span className="hidden"> of {p.name}</span></a>}
          </li>
        })}</ul>
      </section>}
      {changes.length > 0 && <Changes changes={changes} />}
      <p>A decision is changed in the project&apos;s <code>.agents/rules.gal</code>, then sent:</p>
      <Command>gal send</Command>
      {w.gone.length > 0 && <p className="note">Not here any more, but with a record of who decided: {w.gone.map((line, n) => <span key={line.id}>{n > 0 && ', '}<Link href={`/projects/${encodeURIComponent(line.id)}?view=governance`}>{line.name}</Link></span>)}</p>}
    </>}
  </>
}
