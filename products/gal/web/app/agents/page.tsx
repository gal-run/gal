import type { Metadata } from 'next'
import { ChevronRight } from 'lucide-react'
import { Unavailable } from '@/components/Unavailable'
import { getAgents } from '@/lib/registry'

export const metadata: Metadata = { title: 'Agents' }
export const dynamic = 'force-dynamic'

const REGISTRY = 'https://github.com/gal-run/gal/blob/main/research/agent-configuration/001-what-is-it-called/registry.md'
const PARTS = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/002-what-are-the-parts'
const HALF = { guidance: 'Guidance', controls: 'Controls' }

const longDate = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
const label = (kind: string) => kind.replace(/^(mcp|lsp)/, (s) => s.toUpperCase()).replaceAll('-', ' ')
const list = (kinds: string[]) => kinds.map(label).join(', ')

export default async function Agents() {
  const registry = await getAgents()
  if (!registry) return <><h1>Agents</h1><Unavailable /></>
  return <>
    <h1>Agents</h1>
    <p>
      What you can configure in each coding agent, under the agent&apos;s own names. <a href={PARTS}>Research question 002</a> sorts it into{' '}
      {registry.kinds} kinds of part, and proposes that each has an effect (what it does to the agent) and a trigger (when it reaches the agent).
    </p>
    <p className="muted">
      <strong>{registry.agents.length} agents</strong> · {registry.kinds} kinds of part · {registry.files} files: {registry.guidance} guidance, {registry.controls} controls
    </p>
    {registry.agents.map((agent) => <details key={agent.id}>
      <summary>
        <ChevronRight size={16} aria-hidden /> {agent.name} <span className="count">{agent.parts.length}</span>{' '}
        <span className="part">{agent.files.map((file) => file.path).join(' · ')}</span>
      </summary>
      <div className="table" role="region" aria-label={`${agent.name}: parts`} tabIndex={0}>
        <table>
          <thead><tr>{['Part', 'Name in this agent', 'What it does', 'When'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.parts.map((part) => <tr key={part.kind}>
              <th scope="row">{label(part.kind)}</th>
              <td>{part.name}</td>
              <td>{part.effects.join(' or ')}</td>
              <td>{part.trigger || 'not stated'}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      {agent.built_in.length > 0 && <p className="muted">Built in, nothing to write: {list(agent.built_in)}.</p>}
      {agent.not_found.length > 0 && <p className="muted">Not found in the documentation read: {list(agent.not_found)}.</p>}
      <div className="table" role="region" aria-label={`${agent.name}: files`} tabIndex={0}>
        <table>
          <thead><tr>{['File', 'Half', 'Where', 'Mentions'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.files.map((file) => <tr key={`${file.base}:${file.path}`}>
              <td><code>{file.path}</code>{file.generic && <small> · a name many tools use</small>}</td>
              <td data-half={file.half}>{HALF[file.half]}</td>
              <td>{file.base === 'home' ? 'Home directory' : 'Project'}</td>
              <td>{file.mentions ?? '—'}</td>
            </tr>)}
            {agent.no_file_of_kind.map((kind) => <tr key={kind}><td colSpan={4}>No {kind} file named in the documentation read</td></tr>)}
          </tbody>
        </table>
      </div>
    </details>)}
    <p className="note">
      Parts were read in each agent&apos;s documentation on {longDate(registry.parts_read)}, and files on {longDate(registry.documentation_read)} for the{' '}
      <a href={REGISTRY}>registry of question 001</a>. What a part does and when it arrives belong to the kind: they were not checked agent by agent, and
      some agents start the same file in more than one way. Nothing here shows that an agent loaded a file or followed it.
    </p>
  </>
}
