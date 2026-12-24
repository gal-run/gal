import { Github } from 'lucide-react'
import type { Repositories as Found } from '@/lib/api'

const many = (n: number, one: string, more: string) => `${n} ${n === 1 ? one : more}`

function ago(iso: string) {
  const minutes = Math.max(0, Math.round((Date.now() - Date.parse(iso)) / 60_000))
  return minutes < 1 ? 'just now' : minutes < 120 ? `${many(minutes, 'minute', 'minutes')} ago` : `${Math.round(minutes / 60)} hours ago`
}

/** The way to connect the team's repositories, or what was found in them. A team that already sends its projects gets only a line about it. */
export function Repositories({ found, team, sends }: { found: Found; team?: string; sends: boolean }) {
  if (!found.connected && !found.connect) return null
  if (!found.connected && sends) return <p className="muted"><a href={found.connect}>Connect GitHub</a>, and each repository with files for your agents becomes a project.</p>
  if (!found.connected) return <section className="card connect">
    <h2>Connect GitHub</h2>
    <p>Choose the repositories{team && <> of <strong>{team}</strong></>}. Each one with files for your agents becomes a project here, and is read again after every push.</p>
    <a className="button" href={found.connect}><Github size={20} aria-hidden /> Install GitHub App</a>
    <p className="muted">It opens only the files for your agents, and can&apos;t change anything.</p>
  </section>
  const read = !found.read_at.startsWith('0001')
  return <div className="found">
    <p className="muted">
      <strong>{many(found.found, 'repository', 'repositories')}</strong> of {found.account} at GitHub, {found.with_files} with files for agents.
      {found.waiting > 0 && ` ${found.waiting} still to read.`}{read && ` Read ${ago(found.read_at)}.`}
      {found.connect && <> <a href={found.connect}>Choose repositories</a></>}
    </p>
    {found.problems.length > 0 && <details>
      <summary>{many(found.problems.length, 'repository', 'repositories')} can&apos;t be read</summary>
      <ul>{found.problems.map((problem) => <li key={problem.name}><strong>{problem.name}</strong>: {problem.why}</li>)}</ul>
    </details>}
  </div>
}
