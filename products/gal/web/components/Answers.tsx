import { Check, CircleHelp, Minus, X } from 'lucide-react'
import type { Answer, Row } from '@/lib/api'

const ICON = { yes: Check, partly: Minus, no: X, 'not known': CircleHelp }

export function Said({ answer, why }: { answer: Answer; why?: string }) {
  const Icon = ICON[answer]
  return <><span className="answer" data-answer={answer}><Icon size={14} strokeWidth={3} aria-hidden /> {answer}</span>{why && <small>{why}</small>}</>
}

/** One of the two questions: what somebody wrote on the left, one column for each agent. */
export function Answers({ title, rows, agents }: { title: string; rows: Row[]; agents: { id: string; name: string }[] }) {
  return <section>
    <h2>{title}</h2>
    <div className="table" role="region" aria-label={title} tabIndex={0}>
      <table className="answers">
        <thead><tr><th scope="col"><span className="hidden">What you wrote</span></th>{agents.map((agent) => <th key={agent.id} scope="col">{agent.name}</th>)}</tr></thead>
        <tbody>
          {rows.map((row) => <tr key={row.name}>
            <th scope="row"><code>{row.name}</code>{row.files > 1 && <span className="count">{row.files}</span>}</th>
            {agents.map((agent) => <td key={agent.id}><Said {...row.agents[agent.id] ?? { answer: 'not known' }} /></td>)}
          </tr>)}
        </tbody>
      </table>
    </div>
  </section>
}
