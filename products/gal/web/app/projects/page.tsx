import type { Metadata } from 'next'
import Link from 'next/link'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, getProjects } from '@/lib/api'

export const metadata: Metadata = { title: 'Projects' }
export const dynamic = 'force-dynamic'

export default async function Projects() {
  const projects = await getProjects()
  return <>
    <h1>Projects</h1>
    <p className="muted">What you wrote for your coding agents. Does it arrive? Does it hold?</p>
    {!projects ? <Unavailable /> : projects.length === 0 ? <section className="card">
      <h2>Send your first project</h2>
      <p>In your project&apos;s folder, look at it first and then send it here.</p>
      <Command>gal scan</Command>
      <Command>gal send</Command>
      <p className="muted">Only the names of files and the answers are sent. <Link href="/docs">How to start</Link></p>
    </section> : <div className="table">
      <table className="projects">
        <thead><tr><th scope="col">Project</th><th scope="col">To fix</th><th scope="col">Agents</th><th scope="col">Sent</th></tr></thead>
        <tbody>
          {projects.map((project) => <tr key={project.id}>
            <th scope="row"><Link href={`/projects/${encodeURIComponent(project.id)}`}>{project.name}</Link></th>
            <td>{project.to_fix ? <span className="answer" data-answer="no">{project.to_fix}</span> : <span className="answer" data-answer="yes">nothing</span>}</td>
            <td>{project.agents.join(', ')}</td>
            <td>{day(project.sent_at)}</td>
          </tr>)}
        </tbody>
      </table>
    </div>}
  </>
}
