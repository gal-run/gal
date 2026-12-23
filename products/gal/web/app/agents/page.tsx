import type { Metadata } from 'next'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Unavailable } from '@/components/Unavailable'
import { day, getAgents, type Agent, type Answer } from '@/lib/api'

export const metadata: Metadata = { title: 'Agents' }
export const dynamic = 'force-dynamic'

/** What the studies' words for a file mean for a person who asks whether it arrives. */
const READS: Record<string, Answer> = { reads: 'yes', 'reads-with-limits': 'partly', 'not-documented': 'not known' }
const SANDBOX: Record<string, string> = { default: 'on by itself', available: 'you turn it on' }

function File({ agent, item }: { agent: Agent; item: string }) {
  const taken = agent.takes.find((t) => t.item === item)
  const own = agent.files.some((f) => f.path === taken?.name)
  return <Said answer={own && taken?.code === 'own-format' ? 'yes' : READS[taken?.code ?? 'not-documented'] ?? 'no'} />
}

export default async function Agents() {
  const registry = await getAgents()
  return <>
    <h1>Agents</h1>
    <p className="muted">What 27 coding agents read, and whether they can keep a command away from a file.</p>
    {!registry ? <Unavailable /> : <>
      <div className="table">
        <table className="answers">
          <thead><tr>{['Agent', 'Reads AGENTS.md', 'Reads CLAUDE.md', 'Sandbox for files'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {registry.agents.map((agent) => <tr key={agent.id}>
              <th scope="row"><Link href={`/agents/${agent.id}`}>{agent.name}</Link></th>
              <td><File agent={agent} item="agents-md" /></td>
              <td><File agent={agent} item="claude-md" /></td>
              <td>{SANDBOX[agent.reach['sandbox-files'].code] ?? <span className="muted">not found</span>}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <p className="note">From each agent&apos;s documentation of {day(registry.takes_read)}. Choose an agent for everything we found about it.</p>
    </>}
  </>
}
