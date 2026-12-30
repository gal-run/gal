import { Cell, Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, type Proofs } from '@/lib/api'
import { and, SEEN, unique } from '@/lib/world'

type Rule = Proofs['rules'][number]

// What needs somebody comes first.
const ORDER = Object.keys(SEEN)

const worst = (rule: Rule) => Math.min(...rule.states.map((held) => ORDER.indexOf(held.state)))

/** One line for each computer and day, so that the day on it is true for all of its answers. */
const line = (held: Rule['states'][number]) => `${held.computer} ${day(held.tried_at)}`
const lines = (rule: Rule) => [...new Set(rule.states.map(line))].map((one) => rule.states.filter((held) => line(held) === one))

/** Was each rule seen to hold? What somebody decided on the left, one column for each agent. Each reason is said once, under the table. */
export function Holds({ proofs, href, chosen }: { proofs: Proofs | 'missing' | null; href: (rule: string, agent: string) => string; chosen?: string }) {
  if (proofs === null) return <section><h2>Does it hold?</h2><Unavailable /></section>
  const rules = proofs === 'missing' ? [] : [...proofs.rules].sort((a, b) => worst(a) - worst(b))
  // An agent about which nothing is known comes last.
  const silent = (agent: string) => rules.every((rule) => rule.states.every((held) => held.agent !== agent || held.state === 'not known'))
  const agents = unique(rules.flatMap((rule) => rule.states.map((held) => held.agent))).sort((a, b) => Number(silent(a)) - Number(silent(b)) || a.localeCompare(b))
  // Where one computer tried them all on one day, the table needs no column for either.
  const tries = unique(rules.flatMap((rule) => rule.states.map(line)))
  const one = tries.length === 1 ? rules[0].states[0] : undefined
  const reasons = unique(rules.flatMap((rule) => unique(rule.states.flatMap((held) => held.why ?? [])).map((why) => `${rule.name}\n${why}`))).map((one) => {
    const [rule, why] = one.split('\n')
    return { rule, why, agents: unique(rules.find((r) => r.name === rule)!.states.filter((held) => held.why === why).map((held) => held.agent)) }
  })
  return <section>
    <h2>Does it hold?</h2>
    {proofs === 'missing' || rules.length === 0 ? <div className="card">
      <p>Nobody has tried the rules of this project yet. Try them, and send what came out.</p>
      <Command>gal try</Command>
      <Command>gal send</Command>
    </div> : <>
      <div className="table" role="region" aria-label="Does it hold?" tabIndex={0}>
        <table className="holds cards">
          <thead><tr><th scope="col">Rule</th>{agents.map((agent) => <th key={agent} scope="col">{agent}</th>)}{!one && <><th scope="col">Computer</th><th scope="col">Tried</th></>}</tr></thead>
          {rules.map((rule) => <tbody key={rule.name}>
            {lines(rule).map((states, n, all) => <tr key={n}>
              {n === 0 && <th scope="rowgroup" rowSpan={all.length}><code>{rule.name}</code></th>}
              {agents.map((agent) => {
                // More than one, if two computers have the same name.
                const seen = states.filter((held) => held.agent === agent)
                return <td key={agent} data-label={agent}>{seen.length ? <Cell href={href(rule.name, agent)} chosen={chosen === `${rule.name}|${agent}`}>{seen.map((held, n) => <div key={n}><Said answer={SEEN[held.state]} /></div>)}<span className="hidden"> {rule.name} in {agent}</span></Cell> : '—'}</td>
              })}
              {!one && <><td data-label="Computer">{states[0].computer}</td>
              <td data-label="Tried">{day(states[0].tried_at)}</td></>}
            </tr>)}
          </tbody>)}
        </table>
      </div>
      {reasons.length > 0 && <ul className="reasons">{reasons.map((one) => <li key={`${one.rule} ${one.why}`}><code>{one.rule}</code> in {and(one.agents)}: {one.why}</li>)}</ul>}
      <p className="note">{one && `All tried on ${one.computer}, ${day(one.tried_at)}. `}A rule holds here only if a try saw it hold, with the rules as they are now, less than {proofs.days} days ago. That its file is in place says nothing. Choose an answer to see why, and what to do.</p>
    </>}
  </section>
}
