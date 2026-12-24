import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, type Proofs } from '@/lib/api'

type Rule = Proofs['rules'][number]

// What needs somebody comes first.
const ANSWER = { "doesn't hold": 'no', partly: 'partly', 'not known': 'not known', holds: 'yes' } as const
const ORDER = Object.keys(ANSWER)

const worst = (rule: Rule) => Math.min(...rule.states.map((held) => ORDER.indexOf(held.state)))

/** One line for each computer and day, so that the day on it is true for all of its answers. */
const line = (held: Rule['states'][number]) => `${held.computer} ${day(held.tried_at)}`
const lines = (rule: Rule) => [...new Set(rule.states.map(line))].map((one) => rule.states.filter((held) => line(held) === one))

/** Was each rule seen to hold? What somebody decided on the left, one column for each agent. */
export function Holds({ proofs }: { proofs: Proofs | 'missing' | null }) {
  if (proofs === null) return <section><h2>Does it hold?</h2><Unavailable /></section>
  const rules = proofs === 'missing' ? [] : [...proofs.rules].sort((a, b) => worst(a) - worst(b))
  const agents = [...new Set(rules.flatMap((rule) => rule.states.map((held) => held.agent)))].sort()
  return <section>
    <h2>Does it hold?</h2>
    {proofs === 'missing' || rules.length === 0 ? <div className="card">
      <p>Nobody has tried the rules of this project yet. Try them, and send what came out.</p>
      <Command>gal try</Command>
      <Command>gal send</Command>
    </div> : <>
      <div className="table" role="region" aria-label="Does it hold?" tabIndex={0}>
        <table className="holds">
          <thead><tr><th scope="col">Rule</th>{agents.map((agent) => <th key={agent} scope="col">{agent}</th>)}<th scope="col">Computer</th><th scope="col">Tried</th></tr></thead>
          {rules.map((rule) => <tbody key={rule.name}>
            {lines(rule).map((states, n, all) => <tr key={n}>
              {n === 0 && <th scope="rowgroup" rowSpan={all.length}><code>{rule.name}</code></th>}
              {agents.map((agent) => {
                // More than one, if two computers have the same name.
                const seen = states.filter((held) => held.agent === agent)
                return <td key={agent}>{seen.length ? seen.map((held, n) => <div key={n}><Said answer={ANSWER[held.state]} why={held.why} /></div>) : '—'}</td>
              })}
              <td>{states[0].computer}</td>
              <td>{day(states[0].tried_at)}</td>
            </tr>)}
          </tbody>)}
        </table>
      </div>
      <p className="note">A rule holds here only if a try saw it hold, with the rules as they are now, less than {proofs.days} days ago. That its file is in place says nothing.</p>
    </>}
  </section>
}
