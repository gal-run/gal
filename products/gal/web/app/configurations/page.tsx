import type { Metadata } from 'next'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { Repositories } from '@/components/Repositories'
import { Unavailable } from '@/components/Unavailable'
import { getStatus } from '@/lib/account'
import { ago, day, getAgents, getRepositories } from '@/lib/api'
import { needs, rank, unknown } from '@/lib/needs'
import { many, unique, world, type World } from '@/lib/world'

export const metadata: Metadata = { title: 'Configurations' }
export const dynamic = 'force-dynamic'

/** Which project has something to fix first: the service's order. */
function Projects({ w, web }: { w: World; web?: string }) {
  if (!w.projects) return <Unavailable />
  if (!w.projects.length) return <div className="card">
    <h3>Send your first project</h3>
    <p>In your project&apos;s folder, look at it first and then send it here.</p>
    <Command>gal scan</Command>
    <Command>{web ? `gal send --to ${web}` : 'gal send'}</Command>
    {web && <p>It needs <Link href="/team">a key of your team</Link> in <code>GAL_TOKEN</code>.</p>}
    <p className="muted">Only the names of files and the answers are sent. <Link href="/docs">How to start</Link></p>
  </div>
  return <div className="table" role="region" aria-label="Projects" tabIndex={0}>
    <table className="projects cards">
      <thead><tr><th scope="col">Project</th><th scope="col">Arrives</th><th scope="col">Agents in the report</th><th scope="col">Reported from</th><th scope="col">Last report</th></tr></thead>
      <tbody>{w.projects.map((project) => {
        const mine = w.entries.filter((e) => e.kind === 'item' && e.project === project.id)
        const toFix = needs(mine)
        const report = w.reports.get(project.id)
        return <tr key={project.id}>
          <th scope="row"><Link href={`/projects/${encodeURIComponent(project.id)}`}>{project.name}</Link></th>
          <td data-label="Arrives">{toFix.length ? <><Said answer={rank(toFix[0]) ? 'partly' : 'no'} word={`${toFix.length} to fix`} /><small>{toFix[0].title}</small></>
            : mine.some(unknown) ? <Said answer="not known" word="some not known" /> : <Said answer="yes" word="nothing to fix" />}</td>
          <td data-label="Agents in the report">{project.agents.join(', ')}</td>
          <td data-label="Reported from">{report?.report.computer ?? (report?.from === 'github' ? 'GitHub' : '—')}</td>
          <td data-label="Last report">{ago(project.sent_at)}</td>
        </tr>
      })}</tbody>
    </table>
  </div>
}

/** The newest set of each company's rules, and which computers have it. */
function Computers({ w }: { w: World }) {
  if (!w.computers) return <Unavailable />
  if (!w.computers.length) return <section className="card">
    <h3>One set of rules for all computers</h3>
    <p>Sign your rules once. Then each computer takes them, and says here which number it has.</p>
    <Command>gal sign company-rules.gal --as Acme --until 2027-03-01</Command>
    <Command>gal join ADDRESS --key KEY</Command>
    <Command>gal send</Command>
    <p className="muted"><Link href="/docs/company">How it works</Link></p>
  </section>
  const behind = w.computers.filter((one) => one.answer === 'no' || one.answer === 'partly')
  return <>
    {unique(w.computers.map((one) => one.name).filter(Boolean)).map((name) => {
      const mine = w.computers!.filter((one) => one.name === name)
      const number = Math.max(...mine.map((one) => one.number))
      const have = mine.filter((one) => one.number === number && one.answer !== 'not known').length
      return <p key={name}><Said answer={have === mine.length ? 'yes' : 'no'} word={`Company rules “${name}” number ${number} · ${have} of ${many(mine.length, 'computer')} ${have === 1 ? 'has' : 'have'} it`} /></p>
    })}
    <div className="beside">
      <div className="table" role="region" aria-label="Computers" tabIndex={0}>
        <table className="computers cards">
          <thead><tr><th scope="col">Computer</th><th scope="col">Up to date</th><th scope="col">Rules</th><th scope="col">Until</th><th scope="col">Agents</th><th scope="col">Sent</th></tr></thead>
          <tbody>
            {w.computers.map((one) => <tr key={one.id}>
              <th scope="row">{one.computer}</th>
              <td data-label="Up to date"><Said answer={one.answer} why={one.why} /></td>
              <td data-label="Rules">{one.name ? `${one.name}, number ${one.number}` : '—'}</td>
              <td data-label="Until">{one.until ? day(one.until) : '—'}</td>
              <td data-label="Agents">{one.agents.join(', ') || '—'}</td>
              <td data-label="Sent">{ago(one.sent_at)}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <aside className="card">
        <h3>Add or repair a computer</h3>
        <p>1. Join it to the company&apos;s rules, once:</p>
        <Command>gal join ADDRESS --key KEY</Command>
        <p>2. Then it looks for newer rules by itself when a session starts, at most once an hour.</p>
        <p>3. It reports here:</p>
        <Command>gal send --keep</Command>
        {behind.map((one) => <p key={one.id}><Said answer={one.answer} word={`${one.computer}: start an agent there, or run gal join ADDRESS there.`} /></p>)}
      </aside>
    </div>
  </>
}

export default async function Configurations() {
  const [w, registry, repositories, status] = await Promise.all([world(), getAgents(), getRepositories(), getStatus()])
  return <>
    <h1>Configurations</h1>
    <p className="muted">Does what you wrote arrive, and do your computers have the company&apos;s rules?</p>
    <section>
      <h2>Projects</h2>
      {repositories && <Repositories found={repositories} team={status?.user?.team.name} sends={!!w.projects?.length} />}
      <Projects w={w} web={status?.web} />
    </section>
    <section id="computers">
      <h2>Computers</h2>
      <Computers w={w} />
    </section>
    {registry && <form className="add" action="/agents">
      <label htmlFor="agent">Thinking of another agent?</label>
      <select id="agent" name="agent" defaultValue="">
        <option value="" disabled>Choose one</option>
        {registry.agents.map((agent) => <option key={agent.id} value={agent.id}>{agent.name}</option>)}
      </select>
      <button type="submit">What it gets</button>
    </form>}
  </>
}
