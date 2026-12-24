import type { Metadata } from 'next'
import { notFound, redirect } from 'next/navigation'
import { Unavailable } from '@/components/Unavailable'
import { Waiting } from '@/components/Waiting'
import { accounts, ask, getStatus, type Key } from '@/lib/account'
import { day } from '@/lib/api'
import { forgetKey, lookAt } from './actions'
import { Leave } from './Leave'
import { NewKey } from './NewKey'

export const metadata: Metadata = { title: 'Team' }
export const dynamic = 'force-dynamic'

export default async function TeamPage({ searchParams }: { searchParams: Promise<{ error?: string; left?: string }> }) {
  if (!accounts()) notFound()
  const [status, { error, left }] = await Promise.all([getStatus(), searchParams])
  if (!status) return <><h1>Team</h1><Unavailable /></>
  if (!status.user) redirect('/login?redirect=%2Fteam')
  const { team, teams, waiting } = status.user
  const answer = await ask('/auth/keys')
  const keys = answer?.ok ? await answer.json() as Key[] : null
  const owner = team.role === 'admin'
  return <>
    <h1>{team.name}</h1>
    {error === 'sign-out' && <p className="note" role="alert">You are still signed in: the service didn&apos;t answer. Try to sign out again.</p>}
    {left && <p className="note" role="status">Everything that {team.name} had here is deleted.</p>}
    <p className="muted">{team.id.startsWith('o')
      ? 'This team is your organization at GitHub. Whoever joins it there is in here too, and whoever leaves it is out within eight hours.'
      : 'This is only yours. A team is an organization at GitHub that you are in.'}</p>
    {teams.length > 1 && <form className="add" action={lookAt}>
      <label htmlFor="team">Look at</label>
      <select id="team" name="team" defaultValue={team.id}>{teams.map((one) => <option key={one.id} value={one.id}>{one.name}</option>)}</select>
      <button type="submit">Go</button>
    </form>}
    {waiting && <Waiting team={team} />}
    {!waiting && <section>
      <h2>Keys</h2>
      <p className="muted">A computer or a pipeline sends for this team with a key. It can only send. It can&apos;t read anything here.</p>
      {!keys ? <Unavailable /> : keys.length > 0 && <div className="table" role="region" aria-label="Keys" tabIndex={0}><table>
        <thead><tr><th scope="col">For</th><th scope="col">Made by</th><th scope="col">On</th>{owner && <th scope="col" aria-label="Take away" />}</tr></thead>
        <tbody>{keys.map((key) => <tr key={key.id}>
          <th scope="row">{key.name}</th><td>{key.by}</td><td>{day(key.at)}</td>
          {owner && <td><form action={forgetKey}><input type="hidden" name="id" value={key.id} /><button className="quiet" type="submit" aria-label={`Take away the key for ${key.name}`}>Take away</button></form></td>}
        </tr>)}</tbody>
      </table></div>}
      {owner ? <NewKey web={status.web} /> : <p className="muted">Only an owner of {team.name} can make a key or take one away.</p>}
    </section>}
    <section>
      <h2>Take everything along</h2>
      {owner ? <>
        <p>One file with all that {team.name} has here: projects, rules, who decided what, and the names of the keys. <a href="/auth/everything" download>Download it</a></p>
        <p>Deleting takes the same away, for everybody in {team.name}. The keys stop at once, and the app at GitHub no longer sees your repositories. Nothing on your own computers changes.</p>
        <Leave name={team.name} />
      </> : <p className="muted">Only an owner of {team.name} can take everything along or delete it.</p>}
    </section>
  </>
}
