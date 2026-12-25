import type { Metadata } from 'next'
import Link from 'next/link'
import { Command } from '@/components/Command'
import { Repositories } from '@/components/Repositories'
import { Unavailable } from '@/components/Unavailable'
import { getStatus } from '@/lib/account'
import { day, getDecisionLines, getProjects, getProofLines, getRepositories } from '@/lib/api'

export const metadata: Metadata = { title: 'Projects' }
export const dynamic = 'force-dynamic'

function Count({ n, none = 'nothing' }: { n: number; none?: string }) {
  return <span className="answer" data-answer={n ? 'no' : none === 'nothing' ? 'yes' : 'not known'}>{n || none}</span>
}

export default async function Projects() {
  const [projects, proofs, decisions, repositories, status] = await Promise.all([getProjects(), getProofLines(), getDecisionLines(), getRepositories(), getStatus()])
  // What holds and who decided stand beside each project, as far as those two services answer.
  const holds = new Map(proofs?.map((line) => [line.id, line]))
  const decided = new Map(decisions?.map((line) => [line.id, line]))
  // An agent that doesn't ask gal is one that nobody can vouch for.
  const loose = (id: string) => (holds.get(id)?.open ?? 0) + (holds.get(id)?.quiet ?? 0)
  const open = (id: string) => loose(id) + (decided.get(id)?.ended ?? 0) + (decided.get(id)?.no_owner ?? 0) + (decided.get(id)?.missed_at ? 1 : 0)
  // The one with most to do comes first.
  projects?.sort((a, b) => b.to_fix + open(b.id) - a.to_fix - open(a.id))
  const gone = projects ? (decisions ?? []).filter((line) => !projects.some((project) => project.id === line.id)) : []
  return <>
    <h1>Projects</h1>
    <p className="muted">What you wrote for your coding agents. Does it arrive, does it hold, and who decided?</p>
    {repositories && <Repositories found={repositories} team={status?.user?.team.name} sends={!!projects?.length} />}
    {!projects ? <Unavailable /> : projects.length === 0 ? <section className="card">
      <h2>Send your first project</h2>
      <p>In your project&apos;s folder, look at it first and then send it here.</p>
      <Command>gal scan</Command>
      <Command>{status ? `gal send --to ${status.web}` : 'gal send'}</Command>
      {status && <p>It needs <Link href="/team">a key of your team</Link> in <code>GAL_TOKEN</code>.</p>}
      <p className="muted">Only the names of files and the answers are sent. <Link href="/docs">How to start</Link></p>
    </section> : <div className="table">
      <table className="projects">
        <thead><tr><th scope="col">Project</th><th scope="col">To fix</th>{proofs && <th scope="col">Don&apos;t hold</th>}{decisions && <th scope="col">To decide</th>}<th scope="col">Agents</th><th scope="col">Sent</th></tr></thead>
        <tbody>
          {projects.map((project) => <tr key={project.id}>
            <th scope="row"><Link href={`/projects/${encodeURIComponent(project.id)}`}>{project.name}</Link></th>
            <td><Count n={project.to_fix} /></td>
            {proofs && <td>{holds.has(project.id) ? <Count n={loose(project.id)} none={holds.get(project.id)!.unknown ? 'some not known' : 'nothing'} /> : <span className="answer" data-answer="not known">not tried</span>}</td>}
            {decisions && <td>{decided.has(project.id) ? <Count n={decided.get(project.id)!.ended + decided.get(project.id)!.no_owner} none={decided.get(project.id)!.missed_at ? 'not known' : 'nothing'} /> : <span className="muted">—</span>}</td>}
            <td>{project.agents.join(', ')}</td>
            <td>{day(project.sent_at)}</td>
          </tr>)}
        </tbody>
      </table>
    </div>}
    {gone.length > 0 && <p className="note">Not here any more, but with a record of who decided: {gone.map((line, n) => <span key={line.id}>{n > 0 && ', '}<Link href={`/projects/${encodeURIComponent(line.id)}`}>{line.name}</Link></span>)}</p>}
  </>
}
