import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, type Proofs } from '@/lib/api'

const ANSWER = { holds: 'yes', partly: 'partly', "doesn't hold": 'no', 'not known': 'not known' } as const

/** Was each rule seen to hold? One line for each rule, computer and agent. */
export function Holds({ proofs }: { proofs: Proofs | 'missing' | null }) {
  if (proofs === null) return <section><h2>Does it hold?</h2><Unavailable /></section>
  return <section>
    <h2>Does it hold?</h2>
    {proofs === 'missing' || proofs.rules.length === 0 ? <div className="card">
      <p>Nobody has tried the rules of this project yet. Try them, and send what came out.</p>
      <Command>gal try</Command>
      <Command>gal send</Command>
    </div> : <>
      <div className="table" role="region" aria-label="Does it hold?" tabIndex={0}>
        <table className="holds">
          <thead><tr><th scope="col">Rule</th><th scope="col">Holds</th><th scope="col">Agent</th><th scope="col">Computer</th><th scope="col">Tried</th></tr></thead>
          {proofs.rules.map((rule) => <tbody key={rule.name}>
            {rule.states.map((held, n) => <tr key={`${held.computer}|${held.agent}`}>
              {n === 0 && <th scope="rowgroup" rowSpan={rule.states.length}><code>{rule.name}</code></th>}
              <td><Said answer={ANSWER[held.state]} why={held.why} /></td>
              <td>{held.agent}</td>
              <td>{held.computer}</td>
              <td>{day(held.tried_at)}</td>
            </tr>)}
          </tbody>)}
        </table>
      </div>
      <p className="note">A rule holds here only if a try saw it hold, with the rules as they are now, less than {proofs.days} days ago. That its file is in place says nothing.</p>
    </>}
  </section>
}
