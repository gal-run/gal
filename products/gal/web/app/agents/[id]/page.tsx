import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { Unavailable } from '@/components/Unavailable'
import { day, getAgents, type Loads } from '@/lib/api'

export const metadata: Metadata = { title: 'Agent' }
export const dynamic = 'force-dynamic'

const STUDIES = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration'
const HALF = { guidance: 'Text for the model', controls: 'Settings' }

/** Question 004's codes: what the agent does with an item written for another agent. */
const TAKES: Record<string, string> = {
  reads: 'reads as written', 'reads-with-limits': 'reads with a limit', imports: 'imports or converts', 'same-shape': 'uses the same shape',
  'other-shape': 'uses its own shape', 'own-format': 'documents its own only', 'not-documented': 'not found in the documentation', none: 'has nothing like it',
}

/** Question 008's rule for a client, in words. */
function loads({ version, files, pick, folders, bytes, cut_seen_at, only_if }: Loads) {
  const which = files.length === 1 ? files[0] : pick === 'first' ? `the first of ${files.join(', ')}` : files.join(' and ')
  const where = folders === 'down' ? 'in each folder from the project’s root down to where it was started' : 'from the folder it was started in, or else from the project’s root'
  const limit = bytes ? ` It reads ${bytes.toLocaleString('en')} bytes in total and cuts the rest.` : cut_seen_at ? ` It cut a file of ${cut_seen_at.toLocaleString('en')} bytes; where the cut starts was not measured.` : ''
  return `Version ${version} read ${which}, ${where}.${limit}${only_if ? ` Only if ${only_if}.` : ''}`
}

export default async function OneAgent({ params }: { params: Promise<{ id: string }> }) {
  const [{ id }, registry] = await Promise.all([params, getAgents()])
  if (!registry) return <><h1>Agent</h1><Unavailable /></>
  const agent = registry.agents.find((a) => a.id === id)
  if (!agent) notFound()
  return <>
    <p className="muted"><Link href="/agents">Agents</Link></p>
    <h1>{agent.name}</h1>
    <p className="muted">What it reads.</p>
    {agent.loads && <p data-loads={agent.id}>{loads(agent.loads)}</p>}

    <section>
      <h2>Its own files</h2>
      <div className="table" role="region" aria-label={`${agent.name}: files`} tabIndex={0}>
        <table>
          <thead><tr>{['File', 'What it is', 'Where'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.files.map((file) => <tr key={`${file.base}:${file.path}`}>
              <td><code>{file.path}</code></td>
              <td data-half={file.half}>{HALF[file.half]}</td>
              <td>{file.base === 'home' ? 'Your home folder' : 'The project'}</td>
            </tr>)}
            {agent.no_file_of_kind.map((kind) => <tr key={kind}><td colSpan={3}>Its documentation names no {kind} file</td></tr>)}
          </tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>What was written for another agent</h2>
      <div className="table" role="region" aria-label={`${agent.name}: from other agents`} tabIndex={0}>
        <table>
          <thead><tr>{['What', 'What this agent does with it', 'Which, and under which limit'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.takes.map((taken) => <tr key={taken.item} data-takes={taken.code}>
              <th scope="row">{taken.name}</th><td>{TAKES[taken.code]}</td><td>{taken.detail ?? '—'}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
    </section>
    <p className="note">
      From its documentation of {day(registry.documentation_read)} and {day(registry.takes_read)}. {agent.loads && 'The first line says what we saw when we started it. '}
      <a href={STUDIES}>Everything our studies found</a>
    </p>
  </>
}
