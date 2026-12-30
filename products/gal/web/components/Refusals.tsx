import { time, type Refused } from '@/lib/api'

/** What gal refused on the team's computers, the newest first. Only the rules are named, never what an agent tried to do. */
export function Refusals({ all, days }: { all: Refused[]; days: number }) {
  if (!all.length) return null
  return <section>
    <h2>Refused in the last {days} days</h2>
    <div className="table" role="region" aria-label="What was refused" tabIndex={0}>
      <table className="refused cards">
        <thead><tr><th scope="col">Rule</th><th scope="col">When</th><th scope="col">Agent</th><th scope="col">Computer</th></tr></thead>
        <tbody>
          {all.map((one, n) => <tr key={n}>
            <th scope="row">{one.rules.map((rule) => <code key={rule}>{rule}</code>)}</th>
            <td data-label="When">{time(one.at)}</td>
            <td data-label="Agent">{one.agent}</td>
            <td data-label="Computer">{one.computer}</td>
          </tr>)}
        </tbody>
      </table>
    </div>
    <p className="note">What gal refused: what an agent&apos;s own settings refuse without it isn&apos;t here. The rule is named, never what the agent tried to do. Times are in UTC.</p>
  </section>
}
