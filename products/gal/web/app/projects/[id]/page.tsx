import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { Answers } from '@/components/Answers'
import { Asks } from '@/components/Asks'
import { Command } from '@/components/Command'
import { Decided } from '@/components/Decided'
import { Holds } from '@/components/Holds'
import { Refusals } from '@/components/Refusals'
import { Unavailable } from '@/components/Unavailable'
import { day, getAgents, getDecisions, getProject, getProofs } from '@/lib/api'

export const metadata: Metadata = { title: 'Project' }
export const dynamic = 'force-dynamic'

/** The report of one project. `with` adds agents that somebody may move to: the report has an answer for each of the 27. */
export default async function OneProject({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<{ with?: string | string[] }> }) {
  const { id } = await params
  const name = decodeURIComponent(id)
  const [project, registry, search, proofs, decisions] = await Promise.all([getProject(name), getAgents(), searchParams, getProofs(name), getDecisions(name)])
  if (project === 'missing') {
    if (!decisions || decisions === 'missing') notFound()
    return <>
      <p className="muted"><Link href="/projects">Projects</Link></p>
      <h1>{decisions.name}</h1>
      <p className="muted">This project isn&apos;t here any more. The record of its decisions stays.</p>
      <Decided decisions={decisions} id={name} />
    </>
  }
  if (!project) return <><h1>Project</h1><Unavailable /></>
  const { report } = project
  const mine = new Set(report.agents.map((agent) => agent.id))
  const others = (registry?.agents ?? []).filter((agent) => !mine.has(agent.id))
  const asked = [search.with ?? []].flat()
  const added = others.filter((agent) => asked.includes(agent.id))
  const agents = [...report.agents, ...added]
  return <>
    <p className="muted"><Link href="/projects">Projects</Link></p>
    <h1>{report.project}</h1>
    <p className="muted">Sent on {day(project.sent_at)}</p>

    <section className="fixes">
      <h2>{report.fixes.length ? `${report.fixes.length} to fix` : 'Nothing to fix'}</h2>
      {report.fixes.length > 0 && <ol>
        {report.fixes.map((fix) => <li key={fix.what}>
          <p>{fix.what}</p>
          {fix.is_command ? <Command>{fix.do}</Command> : <p className="muted">{fix.do}</p>}
        </li>)}
      </ol>}
    </section>

    {report.arrives.length > 0 && <Answers title="Does it arrive?" rows={report.arrives} agents={agents} />}

    {others.length > added.length && <form className="add" action={`/projects/${encodeURIComponent(project.id)}`}>
      {added.map((agent) => <input key={agent.id} type="hidden" name="with" value={agent.id} />)}
      <label htmlFor="with">Thinking of another agent?</label>
      <select id="with" name="with" defaultValue="">
        <option value="" disabled>Choose one</option>
        {others.filter((agent) => !added.includes(agent)).map((agent) => <option key={agent.id} value={agent.id}>{agent.name}</option>)}
      </select>
      <button type="submit">Show it here</button>
    </form>}
    <p className="note">
      Read from the settings and from the agents&apos; documentation of {day(report.documentation_read)}, not tried.{' '}
      <Link href="/docs/scan">What the answers mean</Link>
    </p>

    {proofs && proofs !== 'missing' && <Asks guards={proofs.guards ?? []} days={proofs.days} />}
    {proofs && proofs !== 'missing' && <Refusals all={proofs.refused ?? []} days={proofs.days} />}
    <Holds proofs={proofs} />
    <Decided decisions={decisions} id={name} />
  </>
}
