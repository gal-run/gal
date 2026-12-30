import type { Metadata } from 'next'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { ago, type Guard } from '@/lib/api'
import { and, many, SEEN, unique, world, type World } from '@/lib/world'

export const metadata: Metadata = { title: 'Enforcements' }
export const dynamic = 'force-dynamic'

// What needs somebody comes first.
const WORST = Object.keys(SEEN) as (keyof typeof SEEN)[]

/** One line for each rule of each project: the worst answer of each agent, over all computers. */
function lines(w: World) {
  return [...w.proofs].flatMap(([id, proofs]) => proofs.rules.map((rule) => {
    const agents = new Map(unique(rule.states.map((s) => s.agent)).map((agent) => [agent, WORST[Math.min(...rule.states.filter((s) => s.agent === agent).map((s) => WORST.indexOf(s.state)))]]))
    const tried = rule.states.reduce((latest, s) => (s.tried_at > latest ? s.tried_at : latest), '')
    return { id, project: proofs.name, rule: rule.name, agents, tried, computers: unique(rule.states.map((s) => s.computer)), worst: Math.min(...[...agents.values()].map((s) => WORST.indexOf(s))) }
  })).sort((a, b) => a.worst - b.worst)
}

/** Is gal asked at all? A guard that is switched off can't say so, so it is listed by computer. */
function Asking({ all, days }: { all: Guard[]; days: number }) {
  const computers = unique(all.map((g) => g.computer)).map((computer) => {
    const mine = all.filter((g) => g.computer === computer)
    const agents = unique(mine.map((g) => g.agent))
    const silent = agents.filter((agent) => mine.some((g) => g.agent === agent && g.asks !== 'yes'))
    const answer = mine.some((g) => g.asks === 'no') ? 'no' as const : silent.length ? 'partly' as const : 'yes' as const
    const why = silent.map((agent) => `${agent}: ${mine.find((g) => g.agent === agent && g.asks !== 'yes')!.why}`)
    const asked = mine.flatMap((g) => g.asked_at ?? []).sort().pop()
    return { computer, answer, why, asked, refused: mine.reduce((n, g) => n + g.refusals, 0), says: `${agents.length - silent.length} of ${agents.length}` }
  }).sort((a, b) => ['no', 'partly', 'yes'].indexOf(a.answer) - ['no', 'partly', 'yes'].indexOf(b.answer))
  return <section>
    <h2>Do your agents ask gal?</h2>
    <div className="table" role="region" aria-label="Do your agents ask gal?" tabIndex={0}>
      <table className="asks cards">
        <thead><tr><th scope="col">Computer</th><th scope="col">Agents that ask</th><th scope="col">Last asked</th><th scope="col">Refused in {days} days</th></tr></thead>
        <tbody>{computers.map((one) => <tr key={one.computer}>
          <th scope="row">{one.computer}</th>
          <td data-label="Agents that ask"><Said answer={one.answer} word={one.says} />{one.why.map((line) => <small key={line}>{line}</small>)}</td>
          <td data-label="Last asked">{one.asked ? ago(one.asked) : '—'}</td>
          <td data-label={`Refused in ${days} days`}>{one.refused}</td>
        </tr>)}</tbody>
      </table>
    </div>
    {computers.some((one) => one.answer === 'no') && <p>An agent that doesn’t ask follows only what its own settings hold. On that computer, run <code>gal apply</code> in the project.</p>}
    <p>To keep this up to date while your agents work:</p>
    <Command>gal send --keep</Command>
  </section>
}

export default async function Enforcements({ searchParams }: { searchParams: Promise<{ show?: string }> }) {
  const [w, { show }] = await Promise.all([world(), searchParams])
  const all = lines(w)
  const open = all.filter((line) => line.worst < 3)
  const shown = show === 'open' ? open : all
  const agents = unique(shown.flatMap((line) => [...line.agents.keys()])).sort()
  const guards = [...w.proofs.values()].flatMap((p) => p.guards ?? [])
  const days = [...w.proofs.values()][0]?.days ?? 7
  const refusals = [...w.proofs.values()].reduce((n, p) => n + (p.refused?.length ?? 0), 0)
  const untried = w.entries.filter((e) => e.kind === 'rule' && e.answer === 'not known' && !w.proofs.get(e.project!)?.rules.length)
  return <>
    <h1>Enforcements</h1>
    <p className="muted">Does each rule hold, and do your agents ask gal before they act?</p>
    {w.down.includes('enforcements') ? <Unavailable /> : all.length === 0 && guards.length === 0 && untried.length === 0 ? <section className="card">
      <p>Nobody has tried a rule yet. In a project&apos;s folder, try the rules, and send what came out.</p>
      <Command>gal try</Command>
      <Command>gal send</Command>
    </section> : <>
      <p className="chips">
        <Link href="/enforcements" aria-current={show !== 'open' ? 'page' : undefined}>All {all.length}</Link>
        <Link href="/enforcements?show=open" aria-current={show === 'open' ? 'page' : undefined}>Not seen to hold everywhere {open.length}</Link>
      </p>
      {shown.length > 0 && <div className="table" role="region" aria-label="Does each rule hold?" tabIndex={0}>
        <table className="holds cards">
          <thead><tr><th scope="col">Rule</th><th scope="col">Project</th>{agents.map((agent) => <th key={agent} scope="col">{agent}</th>)}<th scope="col">Tried</th></tr></thead>
          <tbody>{shown.map((line) => <tr key={`${line.id} ${line.rule}`}>
            <th scope="row"><code>{line.rule}</code></th>
            <td data-label="Project">{line.project}</td>
            {agents.map((agent) => {
              const state = line.agents.get(agent)
              return <td key={agent} data-label={agent}>{state ? <Link className="cell" href={`/projects/${encodeURIComponent(line.id)}?view=enforcements&cell=${encodeURIComponent(`${line.rule}|${agent}`)}`}><Said answer={SEEN[state]} /><span className="hidden"> {line.rule} in {agent}, {line.project}</span></Link> : '—'}</td>
            })}
            <td data-label="Tried">{ago(line.tried)} on {and(line.computers)}</td>
          </tr>)}</tbody>
        </table>
      </div>}
      {all.length > 0 && <p className="muted">A rule holds only if a try saw it hold, with the rules as they are now, in the last {days} days.</p>}
      {untried.length > 0 && <>
        <ul className="reasons">{untried.map((e) => <li key={e.project}><Link href={e.href}>{e.title}</Link></li>)}</ul>
        <Command>gal try && gal send</Command>
      </>}
      {guards.length > 0 && <Asking all={guards} days={days} />}
      {refusals > 0 && <p className="muted">{many(refusals, 'refusal')} in the last {days} days, listed in each project.</p>}
    </>}
  </>
}
