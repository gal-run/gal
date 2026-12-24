import type { Metadata } from 'next'
import Link from 'next/link'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, getDecisionLines, getProjects, getProofLines } from '@/lib/api'

export const metadata: Metadata = { title: 'Projects' }
export const dynamic = 'force-dynamic'

function Count({ n, none = 'nothing' }: { n: number; none?: string }) {
  return <span className="answer" data-answer={n ? 'no' : none === 'nothing' ? 'yes' : 'not known'}>{n || none}</span>
}

export default async function Projects() {
  const [projects, proofs, decisions] = await Promise.all([getProjects(), getProofLines(), getDecisionLines()])
  // What holds and who decided stand beside each project, as far as those two services answer.
  const holds = new Map(proofs?.map((line) => [line.id, line]))
  const decided = new Map(decisions?.map((line) => [line.id, line]))
  return <>
    <h1>Projects</h1>
    <p className="muted">What you wrote for your coding agents. Does it arrive, does it hold, and who decided?</p>
    {!projects ? <Unavailable /> : projects.length === 0 ? <section className="card">
      <h2>Send your first project</h2>
      <p>In your project&apos;s folder, look at it first and then send it here.</p>
      <Command>gal scan</Command>
      <Command>gal send</Command>
      <p className="muted">Only the names of files and the answers are sent. <Link href="/docs">How to start</Link></p>
    </section> : <div className="table">
      <table className="projects">
        <thead><tr><th scope="col">Project</th><th scope="col">To fix</th>{proofs && <th scope="col">Don&apos;t hold</th>}{decisions && <th scope="col">To decide</th>}<th scope="col">Agents</th><th scope="col">Sent</th></tr></thead>
        <tbody>
          {projects.map((project) => <tr key={project.id}>
            <th scope="row"><Link href={`/projects/${encodeURIComponent(project.id)}`}>{project.name}</Link></th>
            <td><Count n={project.to_fix} /></td>
            {proofs && <td>{holds.has(project.id) ? <Count n={holds.get(project.id)!.open} none={holds.get(project.id)!.unknown ? 'some not known' : 'nothing'} /> : <span className="answer" data-answer="not known">not tried</span>}</td>}
            {decisions && <td>{decided.has(project.id) ? <Count n={decided.get(project.id)!.ended + decided.get(project.id)!.no_owner} none="nothing" /> : <span className="muted">—</span>}</td>}
            <td>{project.agents.join(', ')}</td>
            <td>{day(project.sent_at)}</td>
          </tr>)}
        </tbody>
      </table>
    </div>}
  </>
}
