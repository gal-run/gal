import type { Metadata } from 'next'
import { Fragment } from 'react'
import { Unavailable } from '@/components/Unavailable'
import { getAgents } from '@/lib/registry'

export const metadata: Metadata = { title: 'Agent configuration, by agent' }
export const dynamic = 'force-dynamic'

const REGISTRY = 'https://github.com/gal-run/gal/blob/main/research/agent-configuration/001-what-is-it-called/registry.md'
const HALF = { guidance: 'Guidance', controls: 'Controls' }

const longDate = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })

export default async function Agents() {
  const registry = await getAgents()
  if (!registry) return <><h1>Agent configuration, by agent</h1><Unavailable /></>
  const read = longDate(registry.documentation_read)
  return <>
    <h1>Agent configuration, by agent</h1>
    <p>
      <a href="https://gal.run/research/001">Research question 001</a> proposes to call what people write for a coding agent{' '}
      <strong>agent configuration</strong> (a proposal, not an agreed name) and splits it in two: <strong>guidance</strong>, text the model
      reads and may or may not follow, and <strong>controls</strong>, values the harness enforces. Its <a href={REGISTRY}>registry</a> lists
      the instruction and settings file each agent&apos;s documentation names, read on {read}.
    </p>
    <p className="muted">
      <strong>{registry.agents.length} agents</strong> · {registry.files} files · {registry.guidance} guidance · {registry.controls} controls
    </p>
    <div className="table" role="region" aria-label="Files by agent" tabIndex={0}>
      <table>
        <thead><tr>{['Agent', 'File', 'Half', 'Where', 'Mentions'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
        <tbody>
          {registry.agents.map((agent) => {
            const name = <th scope="row" rowSpan={agent.files.length + agent.no_file_of_kind.length}>{agent.name}</th>
            return <Fragment key={agent.id}>
              {agent.files.map((file, i) => <tr key={`${file.base}:${file.path}`}>
                {i === 0 && name}
                <td><code>{file.path}</code>{file.generic && <small> · a name many tools use</small>}</td>
                <td data-half={file.half}>{HALF[file.half]}</td>
                <td>{file.base === 'home' ? 'Home directory' : 'Project'}</td>
                <td>{file.mentions ?? '—'}</td>
              </tr>)}
              {agent.no_file_of_kind.map((kind, i) => <tr key={kind}>
                {agent.files.length === 0 && i === 0 && name}
                <td colSpan={4}>No {kind} file named in the documentation read</td>
              </tr>)}
            </Fragment>
          })}
        </tbody>
      </table>
    </div>
    <p className="note">
      A file listed here is a file the documentation names for that agent. It does not show that the agent loaded it or followed it. A missing
      file means the documentation read on {read} named none, not that the agent has none.
    </p>
  </>
}
