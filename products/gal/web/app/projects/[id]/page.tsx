import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { Answers, Said } from '@/components/Answers'
import { Asks } from '@/components/Asks'
import { Command } from '@/components/Command'
import { Decided } from '@/components/Decided'
import { Holds } from '@/components/Holds'
import { Tiles } from '@/components/Needs'
import { Panel } from '@/components/Panel'
import { Refusals } from '@/components/Refusals'
import { Unavailable } from '@/components/Unavailable'
import { ago, day, getAgents, originName, type Decisions, type Project, type Proofs, type Report } from '@/lib/api'
import type { Source } from '@/lib/needs'
import { about, and, cellsOf, PAGES, SEEN, unique, world, type Entry, type World } from '@/lib/world'

export const metadata: Metadata = { title: 'Project' }
export const dynamic = 'force-dynamic'

type Search = { view?: string; cell?: string; with?: string | string[]; source?: string }

const ARRIVES = { yes: 'arrives', partly: 'partly arrives', no: 'doesn’t arrive', 'not known': 'not known' } as const

/** Why the chosen cell says what it says, and what to do. */
function Arrival({ report, sent, row, agent }: { report: Report; sent: string; row: string; agent: { id: string; name: string } }) {
  const cell = report.arrives.find((r) => r.name === row)?.agents[agent.id]
  if (!cell) return null
  const fixes = cell.answer === 'yes' ? [] : report.fixes.filter((fix) => cellsOf(fix.what, report).some((c) => c.row.name === row && c.agent.id === agent.id))
  return <Panel of={`${row}|${agent.id}`}>
    <h3>{agent.name} · {row}</h3>
    <Said answer={cell.answer} word={ARRIVES[cell.answer]} />
    {cell.why && <p>{cell.why}</p>}
    <p className="muted">Reported {ago(sent)}.</p>
    {fixes.length > 0 && <>
      <h4>Next</h4>
      {fixes.map((fix) => <div key={fix.what}><p>{fix.what}</p>{fix.is_command ? <Command>{fix.do}</Command> : <p className="muted">{fix.do}</p>}</div>)}
      <p className="muted">Then gal send.</p>
    </>}
  </Panel>
}

function Rule({ proofs, decisions, entries, rule, agent }: { proofs: Proofs; decisions?: Decisions; entries: Entry[]; rule: string; agent: string }) {
  const states = proofs.rules.find((r) => r.name === rule)?.states.filter((s) => s.agent === agent) ?? []
  if (!states.length) return null
  const decision = decisions?.decisions.find((d) => d.rule === about(rule))
  const record = decisions?.record.filter((c) => c.rule === about(rule)).slice(0, 5) ?? []
  return <Panel of={`${rule}|${agent}`}>
    <h3>{agent} · {rule}</h3>
    {states.map((held) => {
      const answer = SEEN[held.state]
      const next = entries.find((e) => e.kind === 'rule' && e.subject === rule && e.answer === answer)?.next
      return <div key={held.computer}>
        <Said answer={answer} word={held.state === 'partly' ? 'partly holds' : held.state} />
        {held.why && <p>{held.why}</p>}
        <p className="muted">Tried {ago(held.tried_at)} on {held.computer}.</p>
        {next && <><h4>Next</h4>{next.command && <Command>{next.command}</Command>}<p className="muted">{next.note}</p></>}
      </div>
    })}
    {decision && <><h4>Decided</h4><p>{[decision.owner ?? 'No owner', decision.until && `until ${day(decision.until)}`].filter(Boolean).join(', ')}</p></>}
    {record.length > 0 && <><h4>Record</h4>{record.map((c, n) => <p key={n} className="muted">{day(c.at)} · {c.before ? (c.after ? 'changed' : 'removed') : 'added'}{c.after?.owner && ` by ${c.after.owner}`}</p>)}</>}
  </Panel>
}

/** What arrives, with the fixes first. */
function Configurations({ w, project, id, search, registry }: { w: World; project: Project; id: string; search: Search; registry: Awaited<ReturnType<typeof getAgents>> }) {
  const { report } = project
  const mine = new Set(report.agents.map((agent) => agent.id))
  const others = (registry?.agents ?? []).filter((agent) => !mine.has(agent.id))
  const asked = [search.with ?? []].flat()
  const added = others.filter((agent) => asked.includes(agent.id))
  const agents = [...report.agents, ...added]
  const with_ = added.map((agent) => `&with=${agent.id}`).join('') + (search.source ? `&source=${search.source}` : '')
  const [row, agent] = search.cell?.split('|') ?? []
  const chosen = agents.find((a) => a.id === agent)
  return <div className={chosen ? 'beside' : undefined}>
    <div>
      <section className="fixes">
        <h2>{report.fixes.length ? `${report.fixes.length} to fix` : 'Nothing to fix'}</h2>
        {report.fixes.length > 0 && <ol>
          {report.fixes.map((fix) => <li key={fix.what}>
            <p>{fix.what}</p>
            {fix.is_command ? <Command>{fix.do}</Command> : <p className="muted">{fix.do}</p>}
          </li>)}
        </ol>}
      </section>
      {report.arrives.length > 0 && <Answers title="Does it arrive?" rows={report.arrives} agents={agents} chosen={search.cell}
        href={(r, a) => `${id}?view=configurations&cell=${encodeURIComponent(`${r}|${a}`)}${with_}`} />}
      {others.length > added.length && <form className="add" action={id}>
        <input type="hidden" name="view" value="configurations" />
        {search.source && <input type="hidden" name="source" value={search.source} />}
        {added.map((a) => <input key={a.id} type="hidden" name="with" value={a.id} />)}
        <label htmlFor="with">Thinking of another agent?</label>
        <select id="with" name="with" defaultValue="">
          <option value="" disabled>Choose one</option>
          {others.filter((a) => !added.includes(a)).map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        <button type="submit">Show it here</button>
      </form>}
      <p className="note">
        Read from the settings and from the agents’ documentation of {day(report.documentation_read)}, not tried. Choose a cell to see what it says.{' '}
        <Link href="/docs/scan">What the answers mean</Link>
      </p>
    </div>
    {chosen && <Arrival report={report} sent={project.sent_at} row={row} agent={chosen} />}
  </div>
}

function Enforcements({ w, id, proofs, decisions, search }: { w: World; id: string; proofs: Proofs | undefined; decisions?: Decisions; search: Search }) {
  if (w.down.includes('enforcements')) return <Holds proofs={null} href={() => ''} />
  const [rule, agent] = search.cell?.split('|') ?? []
  const panel = proofs && rule && agent && <Rule proofs={proofs} decisions={decisions} entries={w.entries} rule={rule} agent={agent} />
  const asks = proofs && <Asks guards={proofs.guards ?? []} days={proofs.days} />
  // An agent that doesn't ask is the worst that can be, so then it comes first.
  const silent = proofs?.guards?.some((guard) => guard.asks === 'no')
  return <div className={panel ? 'beside' : undefined}>
    <div>
      {silent && asks}
      <Holds proofs={proofs ?? 'missing'} chosen={search.cell} href={(r, a) => `${id}?view=enforcements&cell=${encodeURIComponent(`${r}|${a}`)}`} />
      {!silent && asks}
      {proofs && <Refusals all={proofs.refused ?? []} days={proofs.days} />}
    </div>
    {panel}
  </div>
}

/** One project: the same three views as the whole app. `with` adds agents that somebody may move to: the report has an answer for each of the 27. */
export default async function OneProject({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<Search> }) {
  const { id } = await params
  const name = decodeURIComponent(id)
  const search = await searchParams
  const [w, registry] = await Promise.all([world(name, search.source), getAgents()])
  const current = w.reports.get(name)
  const reports = current ? [current, ...(current.others ?? [])] : []
  const chosen = search.source ? reports.find((p) => p.source === search.source) : current
  if (search.source && current && !chosen) notFound()
  const project = chosen && { ...chosen, id: name }
  const proofs = w.proofs.get(name)
  const decisions = w.decisions.get(name)
  const path = `/projects/${encodeURIComponent(name)}`
  if (!project) {
    if (w.down.includes('configurations')) return <><h1>Project</h1><Unavailable /></>
    if (!decisions) notFound()
    return <>
      <p className="muted"><Link href="/governance">Governance</Link></p>
      <h1>{decisions.name}</h1>
      <p className="muted">This project isn&apos;t here any more. The record of its decisions stays.</p>
      <Decided decisions={decisions} id={name} />
    </>
  }
  const view: Source = search.view === 'enforcements' || search.view === 'governance' ? search.view : 'configurations'
  const page = PAGES.find((p) => p.source === view)!
  const tried = proofs && unique(proofs.rules.flatMap((r) => r.states.map((s) => s.computer)))
  const kind = reports.length > 1 ? 'Selected configuration report' : 'Latest report'
  const origin = reports.length > 1 ? `&source=${project.source}` : ''
  const received = new Date(project.sent_at)
  const utc = Number.isFinite(received.valueOf()) ? received.toISOString() : undefined
  return <>
    <p className="muted"><Link href={`/${view}`}>{page.name}</Link> / {project.report.project}</p>
    <h1>{project.report.project}</h1>
    {reports.length > 1 && <section className="otherReports" aria-label="Configuration sources">
      <h2>Reports from {reports.length} sources</h2>
      <p className="muted">Compare the latest configuration from each source. Tests and decisions below cover the whole project.</p>
      <ul>{reports.map((p) => <li key={p.source}>
        <Link href={`${path}?view=configurations&source=${p.source}`} aria-current={project.source === p.source ? 'true' : undefined}>{originName(p)}</Link>
        <span>{p.report.fixes.length ? `${p.report.fixes.length} to fix` : 'No fixes reported'}</span>
        <time dateTime={p.sent_at}>{p.sent_at.slice(0, 19).replace('T', ' ')} UTC</time>
      </li>)}</ul>
    </section>}
    <section className="reportSource" aria-label="Report source">
      <p><strong>{kind}</strong>
        {utc && <time dateTime={utc}>Received {utc.slice(0, 19).replace('T', ' ')} UTC</time>}
      </p>
      <p>{[
        `Configurations: reported ${ago(project.sent_at)}${project.report.computer ? ` from ${project.report.computer}` : project.from === 'github' ? ' from GitHub' : ''}`,
        tried?.length ? `Enforcements: tried on ${and(tried)}` : 'Enforcements: not tried',
        decisions && `Governance: ${decisions.record[0] ? `changed ${ago(decisions.record[0].at)}` : 'sent'}`,
      ].filter(Boolean).join(' · ')}</p>
      <p>This configuration describes one copy of the project. Other computers can load different instructions.</p>
    </section>
    <Tiles world={w} href={(source) => `${path}?view=${source}${origin}`} />
    <nav className="chips" aria-label="Views">
      {PAGES.map((p) => <Link key={p.source} href={`${path}?view=${p.source}${origin}`} aria-current={p.source === view ? 'page' : undefined}>{p.name}</Link>)}
    </nav>
    {view === 'configurations' && <Configurations w={w} project={project} id={path} search={origin ? { ...search, source: project.source } : search} registry={registry} />}
    {view === 'enforcements' && <Enforcements w={w} id={path} proofs={proofs} decisions={decisions} search={search} />}
    {view === 'governance' && <Decided decisions={w.down.includes('governance') ? null : decisions ?? 'missing'} id={name} />}
  </>
}
