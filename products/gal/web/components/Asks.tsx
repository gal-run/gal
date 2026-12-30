import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { ago, day, type Guard } from '@/lib/api'

const ORDER = ['no', 'not known', 'yes']

/** Is gal asked at all? A guard that is switched off can't say so, so this has a place of its own, above what holds. */
export function Asks({ guards, days }: { guards: Guard[]; days: number }) {
  if (!guards.length) return null
  const rows = [...guards].sort((a, b) => ORDER.indexOf(a.asks) - ORDER.indexOf(b.asks) || a.agent.localeCompare(b.agent))
  return <section>
    <h2>Do your agents ask gal?</h2>
    <div className="table" role="region" aria-label="Do your agents ask gal?" tabIndex={0}>
      <table className="asks cards">
        <thead><tr><th scope="col">Agent</th><th scope="col">Asks</th><th scope="col">Last asked</th><th scope="col">Refused in {days} days</th><th scope="col">Computer</th></tr></thead>
        <tbody>
          {rows.map((one, n) => <tr key={n}>
            <th scope="row">{one.agent}</th>
            <td data-label="Asks"><Said answer={one.asks} why={one.why} /></td>
            <td data-label="Last asked">{one.asked_at ? ago(one.asked_at) : '—'}</td>
            <td data-label={`Refused in ${days} days`}>{one.refusals}{one.refused_at && <small>last on {day(one.refused_at)}</small>}</td>
            <td data-label="Computer">{one.computer}<small>sent {ago(one.sent_at)}</small></td>
          </tr>)}
        </tbody>
      </table>
    </div>
    {rows.some((one) => one.asks === 'no') && <>
      <p>An agent that doesn&apos;t ask follows only what its own settings hold. On that computer, give it the rules again:</p>
      <Command>gal apply</Command>
    </>}
    <p className="note">To keep this up to date while your agents work: <code>gal send --keep</code></p>
  </section>
}
