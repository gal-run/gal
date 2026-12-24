import type { Team } from '@/lib/account'

/** What a team sees as long as nobody has let it in. */
export function Waiting({ team }: { team: Team }) {
  return <section>
    <h2>{team.name} can&apos;t use this yet</h2>
    <p>You are signed in. Whoever runs this app decides which teams can use it, so ask them to let {team.name} in.</p>
  </section>
}
