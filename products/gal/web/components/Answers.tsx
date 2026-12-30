import { Check, CircleAlert, CircleHelp, Minus, X } from 'lucide-react'
import Link from 'next/link'
import type { Answer, Row } from '@/lib/api'
import { and } from '@/lib/world'

const ICON = { yes: Check, partly: Minus, no: X, 'not known': CircleHelp }

export function Said({ answer, why, word, soon }: { answer: Answer; why?: string; word?: string; soon?: boolean }) {
  const Icon = soon ? CircleAlert : ICON[answer]
  return <><span className="answer" data-answer={answer}><Icon size={14} strokeWidth={3} aria-hidden /> {word ?? answer}</span>{why && <small>{why}</small>}</>
}

/** A cell of a table that shows its reason and its next step when somebody chooses it. */
export function Cell({ href, chosen, children }: { href?: string; chosen?: boolean; children: React.ReactNode }) {
  return href ? <Link className="cell" href={href} scroll={false} aria-current={chosen ? 'true' : undefined}>{children}</Link> : children
}

/** One of the two questions: what somebody wrote on the left, one column for each agent. Each reason is said once, under the table. */
export function Answers({ title, rows, agents, href, chosen }: { title: string; rows: Row[]; agents: { id: string; name: string }[]; href: (row: string, agent: string) => string; chosen?: string }) {
  const reasons = new Map<string, { row: string; why: string; agents: string[] }>()
  for (const row of rows) for (const agent of agents) {
    const why = row.agents[agent.id]?.why
    if (!why) continue
    const key = `${row.name}\n${why}`
    reasons.set(key, { row: row.name, why, agents: [...reasons.get(key)?.agents ?? [], agent.name] })
  }
  return <section>
    <h2>{title}</h2>
    <div className="table" role="region" aria-label={title} tabIndex={0}>
      <table className="answers cards">
        <thead><tr><th scope="col"><span className="hidden">What you wrote</span></th>{agents.map((agent) => <th key={agent.id} scope="col">{agent.name}</th>)}</tr></thead>
        <tbody>
          {rows.map((row) => <tr key={row.name}>
            <th scope="row"><code>{row.name}</code>{row.files > 1 && <span className="count">{row.files}</span>}</th>
            {agents.map((agent) => <td key={agent.id} data-label={agent.name}><Cell href={href(row.name, agent.id)} chosen={chosen === `${row.name}|${agent.id}`}><Said answer={row.agents[agent.id]?.answer ?? 'not known'} /><span className="hidden"> {row.name} in {agent.name}</span></Cell></td>)}
          </tr>)}
        </tbody>
      </table>
    </div>
    {reasons.size > 0 && <ul className="reasons">{[...reasons.values()].map((one) => <li key={`${one.row} ${one.why}`}><code>{one.row}</code> in {and(one.agents)}: {one.why}</li>)}</ul>}
  </section>
}
