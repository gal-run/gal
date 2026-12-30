import { Said } from '@/components/Answers'
import { Unavailable } from '@/components/Unavailable'
import { day, type Change, type Decision, type Decisions } from '@/lib/api'

export const STATE = { 'in force': 'yes', 'ends soon': 'partly', ended: 'no', 'no owner': 'not known' } as const

const words = (d: Decision) => [d.verdict, d.owner && `by ${d.owner}`, d.until && `until ${day(d.until)}`].filter(Boolean).join(', ')

function changed({ before, after }: Change) {
  if (!before) return `added: ${words(after!)}`
  if (!after) return `removed (it was: ${words(before)})`
  return `${words(before)} → ${words(after)}`
}

export function Sealed({ name }: { name?: string }) {
  return <p className="note" role="alert">Lines of the record{name && <> of {name}</>} were changed or taken out after they were written.</p>
}

/** What changed, the newest first. */
export function Changes({ changes }: { changes: (Change & { project?: string })[] }) {
  return <section>
    <h2>What changed</h2>
    <ol className="record">
      {changes.slice(0, 50).map((c, n) => <li key={n}><time dateTime={c.at}>{day(c.at)}</time> {c.project && <strong className="of">{c.project}</strong>} <span className="muted">{c.from}</span> <code>{c.rule}</code> {changed(c)}{c.looser && <strong> Looser than before.</strong>}</li>)}
    </ol>
  </section>
}

/** Who decided each rule, until when, and what changed since. */
export function Decided({ decisions, id }: { decisions: Decisions | 'missing' | null; id: string }) {
  if (decisions === null) return <section><h2>Who decided?</h2><Unavailable /></section>
  if (decisions === 'missing' || (decisions.decisions.length === 0 && decisions.record.length === 0 && !decisions.missed_at)) return <section>
    <h2>Who decided?</h2>
    <p className="muted">No decision was sent for this project. A rule that refuses, asks or allows is one, and <code>owner</code> and <code>until</code> say who made it and until when.</p>
  </section>
  const numbered = decisions.decisions.some((d) => d.ref)
  return <>
    {decisions.missed_at && <p className="note" role="alert">A newer report of {day(decisions.missed_at)} had no room here, so nobody knows whether these decisions still count. An owner can make room <a href="/accounts">on the Accounts page</a>.</p>}
    {decisions.decisions.length > 0 && <section>
      <h2>Who decided?</h2>
      <div className="table" role="region" aria-label="Who decided?" tabIndex={0}>
        <table className="decided cards">
          <thead><tr><th scope="col">Rule</th>{numbered && <th scope="col">Register number</th>}<th scope="col">Today</th><th scope="col">Owner</th><th scope="col">Until</th><th scope="col">State</th></tr></thead>
          <tbody>
            {decisions.decisions.map((d) => <tr key={d.rule}>
              <th scope="row"><code>{d.rule}</code></th>
              {numbered && <td data-label="Register number">{d.ref ?? '—'}</td>}
              <td data-label="Today">{d.today}{d.today !== d.verdict && <small>it said {d.verdict}</small>}</td>
              <td data-label="Owner">{d.owner ?? '—'}</td>
              <td data-label="Until">{d.until ? day(d.until) : '—'}</td>
              <td data-label="State"><Said answer={STATE[d.state]} word={d.state} soon={d.state === 'ends soon'} /></td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <p className="note">When the date of a decision is over, the agent asks a person until somebody decides again.</p>
      {numbered && <p><a href={`/projects/${encodeURIComponent(id)}/evidence`} download>Evidence for your risk register</a></p>}
    </section>}
    {!decisions.sealed && <Sealed />}
    <Changes changes={decisions.record} />
  </>
}
