import type { Metadata } from 'next'
import Link from 'next/link'
import { redirect } from 'next/navigation'
import { Said } from '@/components/Answers'
import { Unavailable } from '@/components/Unavailable'
import { day, getAgents, type Agent, type Answer } from '@/lib/api'

export const metadata: Metadata = { title: 'Agents' }
export const dynamic = 'force-dynamic'

/** What the studies' words for a file mean for a person who asks whether it arrives. */
const READS: Record<string, Answer> = { reads: 'yes', 'reads-with-limits': 'partly', 'not-documented': 'not known' }

/** Two agents have a new name, and their documentation moved with it. Many people know them by the old one. */
const ONCE: Record<string, string> = { 'grok-build': 'Cursor', 'devin-desktop': 'Windsurf' }

function File({ agent, item }: { agent: Agent; item: string }) {
  const taken = agent.takes.find((t) => t.item === item)
  const own = agent.files.some((f) => f.path === taken?.name)
  return <Said answer={own && taken?.code === 'own-format' ? 'yes' : READS[taken?.code ?? 'not-documented'] ?? 'no'} />
}

export default async function Agents({ searchParams }: { searchParams: Promise<{ agent?: string }> }) {
  // The choice on the Configurations page leads here.
  const { agent } = await searchParams
  if (agent && /^[a-z0-9-]+$/.test(agent)) redirect(`/agents/${agent}`)
  const registry = await getAgents()
  return <>
    <h1>Agents</h1>
    <p className="muted">What 27 coding agents read.</p>
    {!registry ? <Unavailable /> : <>
      <div className="table">
        <table className="answers">
          <thead><tr>{['Agent', 'AGENTS.md', 'CLAUDE.md', 'Skills'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {registry.agents.map((agent) => <tr key={agent.id}>
              <th scope="row"><Link href={`/agents/${agent.id}`}>{agent.name}</Link>{ONCE[agent.id] && <span className="muted"> once {ONCE[agent.id]}</span>}</th>
              <td><File agent={agent} item="agents-md" /></td>
              <td><File agent={agent} item="claude-md" /></td>
              <td><File agent={agent} item="skill-format" /></td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <p className="note">From each agent&apos;s documentation of {day(registry.takes_read)}. Choose an agent to see its files.</p>
    </>}
  </>
}
