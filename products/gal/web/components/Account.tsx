import { getStatus } from '@/lib/account'
import { signOut } from '@/app/team/actions'

/** Who is signed in, and for which team. Nothing in an app without a sign-in. */
export async function Account() {
  const user = (await getStatus())?.user
  if (!user) return null
  return <form className="account" action={signOut}>
    <span><strong>{user.team.name}</strong>{user.team.name !== user.login && <small>{user.login}</small>}</span>
    <button className="quiet" type="submit">Sign out</button>
  </form>
}
