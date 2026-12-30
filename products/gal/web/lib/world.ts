// What the services say, as the things of needs.ts, each with the words that a reader sees and its next step.
import {
  ago, day, getComputers, getDecisionLines, getDecisions, getProject, getProjects, getProofLines, getProofs, originName,
  type Computer, type DecisionLine, type Decisions, type Project, type Proofs, type Report, type Summary,
} from './api'
import { needs, rank, source, tile, unknown, type Answer, type Source, type Thing } from './needs'

export interface Next { command?: string; text?: string; note: string }
export type Entry = Thing & { title: string; meta: string; next?: Next; why?: string; subject: string; href: string; project?: string; owner?: string; until?: string }

export interface World {
  /** The one project that this is about, if it isn't about all. */
  only?: string
  down: Source[]
  entries: Entry[]
  projects: Summary[] | null
  computers: Computer[] | null
  reports: Map<string, Project>
  proofs: Map<string, Proofs>
  decisions: Map<string, Decisions>
  /** Decisions of projects that aren't here any more: the record stays, and they call for nobody. */
  gone: DecisionLine[]
  /** The names of all computers that sent something. */
  names: string[]
  oldest?: string
  newest?: string
}

const path = (id: string) => `/projects/${encodeURIComponent(id)}`
const at = (id: string, view: Source, cell?: string) => `${path(id)}?view=${view}${cell ? `&cell=${encodeURIComponent(cell)}` : ''}`
export const unique = <T,>(all: T[]) => [...new Set(all)]
export const and = (names: string[]) => (names.length < 2 ? names.join('') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`)
export const many = (n: number, one: string, more = `${one}s`) => `${n} ${n === 1 ? one : more}`
/** What a try saw, as an answer. The worst comes first. */
export const SEEN = { "doesn't hold": 'no', partly: 'partly', 'not known': 'not known', holds: 'yes' } as const
/** A rule as `gal try` names it starts with its verdict; a decision names it without. */
export const about = (rule: string) => rule.replace(/^(deny|ask|allow|program) /, '')

/** Which cells of a report a thing to fix is about: the agents and the files that its sentence names. */
export function cellsOf(what: string, report: Report) {
  const agents = report.agents.filter((agent) => what.includes(agent.name))
  const named = (name: string) => what.includes(name.replace(/\/$/, '')) || (name.includes('skills') && what.includes('skills')) || (name === '.mcp.json' && what.includes('tool server'))
  return report.arrives.filter((row) => named(row.name)).flatMap((row) => (agents.length ? agents : report.agents).map((agent) => ({ row, agent, cell: row.agents[agent.id] })))
}

function arrivals(id: string, project: Project, guards: Entry[]): Entry[] {
  const { report } = project
  const sent = `reported ${ago(project.sent_at)}${report.computer || project.from === 'github' ? ` from ${originName(project)}` : ''}`
  // An agent that works without asking is named where its asking is.
  const fixes = report.fixes.filter((fix) => !(fix.what.includes('without asking gal') && guards.some((g) => g.project === id && g.kind === 'guard' && g.answer === 'no' && fix.what.includes(g.subject))))
  const things: Entry[] = fixes.map((fix) => {
    const cells = cellsOf(fix.what, report)
    const worst = cells.find((c) => c.cell?.answer === 'no') ?? cells.find((c) => c.cell?.answer === 'partly') ?? cells[0]
    return {
      kind: 'item', answer: cells.some((c) => c.cell?.answer === 'no') ? 'no' : 'partly', title: fix.what, subject: worst?.row.name ?? fix.what, project: id,
      meta: `${report.project} · ${sent}`, href: at(id, 'configurations', worst && `${worst.row.name}|${worst.agent.id}`),
      next: { ...(fix.is_command ? { command: fix.do } : { text: fix.do }), note: `in ${report.project}, then gal send` },
    }
  })
  const quiet = report.agents.filter((agent) => report.arrives.some((row) => row.agents[agent.id]?.answer === 'not known')).map((agent) => agent.name)
  if (quiet.length) things.push({ kind: 'item', answer: 'not known', title: `What arrives at ${and(quiet)} isn't known`, subject: report.project, project: id, meta: `${report.project} · ${sent}`, href: at(id, 'configurations') })
  // Something was sent, and it says that there is nothing to fix.
  if (!things.length) things.push({ kind: 'item', answer: 'yes', title: `Nothing to fix in ${report.project}`, subject: report.project, project: id, meta: sent, href: at(id, 'configurations') })
  return things
}

function computer(one: Computer): Entry {
  const answer = one.answer
  const behind = one.why?.startsWith('number ')
  const title = answer === 'yes' ? `${one.computer} has the newest company rules` : answer === 'not known' ? `${one.computer} was ${one.why}`
    : answer === 'partly' ? `${one.computer}: not every agent asks for the company rules`
    : behind ? `${one.computer} still follows company rules number ${one.number}` : `${one.computer}: the company rules don't count there`
  const next = answer === 'yes' ? undefined : answer === 'not known' ? { command: 'gal send --keep', note: `start an agent on ${one.computer}, or run this there` }
    : { command: 'gal join ADDRESS', note: `on ${one.computer}; ADDRESS is where your rules are` }
  return { kind: 'computer', answer, title, subject: one.computer, why: one.why, next, href: '/configurations#computers', meta: [one.name, one.why, `last report ${ago(one.sent_at)}`].filter(Boolean).join(' · ') }
}

function rules(id: string, proofs: Proofs, decisions: Decisions | undefined, name: string): Entry[] {
  return proofs.rules.flatMap((rule) => (Object.keys(SEEN) as (keyof typeof SEEN)[]).flatMap((state): Entry[] => {
    const seen = rule.states.filter((held) => held.state === state)
    if (!seen.length) return []
    const [agents, computers] = [unique(seen.map((held) => held.agent)), unique(seen.map((held) => held.computer))]
    const answer: Answer = SEEN[state]
    const why = seen.find((held) => held.why)?.why
    const owner = decisions?.decisions.find((d) => d.rule === about(rule.name))?.owner
    const said = answer === 'no' ? "doesn't hold in" : answer === 'partly' ? 'holds only in part in' : answer === 'yes' ? 'holds in' : "isn't known for"
    // What the try names as the way to close it, when it names one.
    const [, setting, file] = why?.match(/closes it: (.+) in (\S+)$/) ?? []
    const next = answer === 'yes' || answer === 'not known' ? undefined : setting ? { command: setting, note: `add to ${file}, then gal try` }
      : answer === 'no' ? { command: 'gal apply && gal try', note: `in ${name}, on ${and(computers)}` } : { command: 'gal try', note: `in ${name}, after the change that the reason names` }
    const tried = seen.reduce((latest, held) => (held.tried_at > latest ? held.tried_at : latest), seen[0].tried_at)
    return [{
      kind: 'rule', answer, title: `“${rule.name}” ${said} ${and(agents)}`, subject: rule.name, why, next, project: id,
      meta: [name, owner, `tried ${ago(tried)} on ${and(computers)}`].filter(Boolean).join(' · '), href: at(id, 'enforcements', `${rule.name}|${agents[0]}`),
    }]
  }))
}

function guards(id: string, proofs: Proofs, name: string): Entry[] {
  return (proofs.guards ?? []).map((one) => ({
    kind: 'guard', answer: one.asks, subject: one.agent, project: id, why: one.why,
    title: one.asks === 'no' ? `${one.agent} doesn't ask gal on ${one.computer}` : one.asks === 'yes' ? `${one.agent} asks gal on ${one.computer}` : `Not known whether ${one.agent} asks gal on ${one.computer}`,
    meta: [name, one.why, `reported ${ago(one.sent_at)}`].filter(Boolean).join(' · '),
    next: one.asks === 'no' ? { command: 'gal apply', note: `on ${one.computer}, in ${name}` } : undefined,
    href: at(id, 'enforcements'),
  }))
}

/** A rule that nobody has tried: it was decided, and nobody knows whether it holds. */
function untried(id: string, name: string): Entry {
  return { kind: 'rule', answer: 'not known', title: `Nobody has tried the rules of ${name} yet`, subject: name, project: id, meta: name, next: { command: 'gal try && gal send', note: `in ${name}` }, href: at(id, 'enforcements') }
}

function decided(id: string, decisions: Decisions): Entry[] {
  // A newer report had no room in the service, so it may have changed any of them.
  if (decisions.missed_at) return decisions.decisions.map((d) => ({
    kind: 'decision', state: 'not known', title: `Whether the decisions of ${decisions.name} still count isn't known`, subject: d.rule, project: id, href: at(id, 'governance'),
    why: `a newer report of ${day(decisions.missed_at!)} had no room`, meta: decisions.name,
  }))
  return decisions.decisions.map((d) => {
    const rule = `“${d.verdict === 'program' ? '' : `${d.verdict} `}${d.rule}”`
    const days = d.until ? Math.round((Date.parse(d.until) - Date.parse(new Date().toISOString().slice(0, 10))) / 86_400_000) : 0
    const title = d.state === 'ended' ? `${rule} has ended` : d.state === 'ends soon' ? `${rule} ends ${days === 0 ? 'today' : `in ${many(days, 'day')}`}` : d.state === 'no owner' ? `${rule} has no owner` : `${rule} is in force`
    const next = d.state === 'in force' ? undefined : d.state === 'no owner' ? { command: 'owner = "<who answers>"', note: `add in .agents/rules.gal, then gal send` }
      : { command: 'until = "<new last day>"', note: `change in .agents/rules.gal, then gal send` }
    return {
      kind: 'decision', state: d.state, title, subject: d.rule, next, project: id, href: at(id, 'governance'), owner: d.owner, until: d.until,
      meta: [decisions.name, d.owner, d.until && `${d.state === 'ended' ? 'ended' : 'until'} ${day(d.until)}`, d.state === 'ended' && 'the agent asks a person'].filter(Boolean).join(' · '),
    }
  })
}

/** Everything that the services say, or what they say of one project. */
export async function world(only?: string, selected?: string): Promise<World> {
  const [projects, computers, proofLines, decisionLines] = await Promise.all([getProjects(), only ? [] : getComputers(), getProofLines(), getDecisionLines()])
  const listed = (id: string) => (only ? id === only : !projects || projects.some((p) => p.id === id))
  const ids = only ? [only] : unique([...(projects ?? []).map((p) => p.id), ...(proofLines ?? []).map((l) => l.id).filter(listed), ...(decisionLines ?? []).map((l) => l.id).filter(listed)])
  const sent = <T,>(lines: { id: string }[] | null, id: string, get: (id: string) => Promise<T>) => (lines?.some((l) => l.id === id) ? get(id) : Promise.resolve('missing' as const))
  const all = await Promise.all(ids.map(async (id) => ({
    id,
    report: projects?.some((p) => p.id === id) || only ? await getProject(id) : 'missing' as const,
    proofs: await sent(proofLines, id, getProofs),
    decisions: await sent(decisionLines, id, getDecisions),
  })))
  const down = new Set<Source>()
  if (!projects || !computers || all.some((one) => one.report === null)) down.add('configurations')
  if (!proofLines || all.some((one) => one.proofs === null)) down.add('enforcements')
  if (!decisionLines || all.some((one) => one.decisions === null)) down.add('governance')
  const reports = new Map(all.flatMap((one) => (one.report && one.report !== 'missing' ? [[one.id, one.report] as const] : [])))
  const proofs = new Map(all.flatMap((one) => (one.proofs && one.proofs !== 'missing' ? [[one.id, one.proofs] as const] : [])))
  const decisions = new Map(all.flatMap((one) => (one.decisions && one.decisions !== 'missing' ? [[one.id, one.decisions] as const] : [])))
  const name = (id: string) => reports.get(id)?.report.project ?? proofs.get(id)?.name ?? decisions.get(id)?.name ?? id
  const asked = ids.flatMap((id) => (proofs.has(id) ? guards(id, proofs.get(id)!, name(id)) : []))
  const entries: Entry[] = [
    ...ids.flatMap((id) => (proofs.has(id) ? rules(id, proofs.get(id)!, decisions.get(id), name(id)) : [])),
    ...ids.flatMap((id) => (!down.has('enforcements') && decisions.get(id)?.decisions.length && !proofs.get(id)?.rules.length ? [untried(id, name(id))] : [])),
    ...asked,
    ...ids.flatMap((id) => (decisions.has(id) ? decided(id, decisions.get(id)!) : [])),
    ...ids.flatMap((id) => {
      const project = reports.get(id)
      if (!project) return []
      if (!project.others?.length) return arrivals(id, project, asked)
      const all = [project, ...project.others]
      const shown = only ? all.filter((p) => p.source === (selected || project.source)) : all
      return shown.flatMap((p) => arrivals(id, { ...p, id }, []).map((entry) => ({
        ...entry, href: `${entry.href}&source=${p.source}`,
      })))
    }),
    ...(computers ?? []).map(computer),
  ]
  const times = [...reports.values()].map((r) => r.sent_at).concat((computers ?? []).map((c) => c.sent_at), [...decisions.values()].flatMap((d) => d.record[0]?.at ?? []), [...proofs.values()].flatMap((p) => p.guards?.map((g) => g.sent_at) ?? []))
  times.sort()
  return {
    only, down: [...down], entries, projects, computers, reports, proofs, decisions, gone: only || !projects ? [] : (decisionLines ?? []).filter((line) => !listed(line.id)),
    names: unique([...(computers ?? []).map((c) => c.computer), ...[...proofs.values()].flatMap((p) => [...(p.guards ?? []).map((g) => g.computer), ...p.rules.flatMap((r) => r.states.map((s) => s.computer))])]),
    oldest: times[0], newest: times[times.length - 1],
  }
}

export const PAGES: { source: Source; name: string; asks: string }[] = [
  { source: 'configurations', name: 'Configurations', asks: 'does it arrive?' },
  { source: 'enforcements', name: 'Enforcements', asks: 'does it hold?' },
  { source: 'governance', name: 'Governance', asks: 'who decided?' },
]

export interface Summed { says: string; answer: 'yes' | 'partly' | 'no' | 'not known'; soon?: boolean; under: string }

/** The short answer of one page, for its tile. */
export function summed(w: World, page: Source): Summed {
  const mine = w.entries.filter((e) => source(e) === page)
  const state = tile(w.down, w.entries, page)
  if (state === 'no answer') return { says: 'no answer', answer: 'not known', under: `The ${page} service is silent` }
  if (state === 'nothing sent') return { says: 'nothing sent', answer: 'not known', under: 'gal send brings it here' }
  const inForce = mine.filter((e) => e.kind === 'decision' && e.state === 'in force').length
  const numbered = [...w.decisions.values()].filter((d) => d.decisions.some((one) => one.ref)).length
  const dates = mine.flatMap((e) => (e.kind === 'decision' ? e.until ?? [] : [])).sort()
  const owners = unique(mine.flatMap((e) => (e.kind === 'decision' ? e.owner ?? [] : [])))
  // For one project, who decided and until when is short enough to say.
  const reviewable = w.only ? [and(owners), dates[0] && `until ${day(dates[0])}`].filter(Boolean).join(', ') : `${numbered} of ${many(w.decisions.size, 'project')} can show a reviewer`
  if (state === 'some not known') return { says: 'some not known', answer: 'not known', under: mine.find(unknown)!.title }
  if (state === 'fine') {
    if (page === 'configurations') return { says: 'nothing to fix', answer: 'yes', under: w.computers?.length ? `${many(w.computers.length, 'computer')} with the newest company rules` : 'as far as the reports say' }
    if (page === 'enforcements') return { says: 'all hold', answer: 'yes', under: 'where tried, and the agents ask' }
    return { says: `${inForce} in force`, answer: 'yes', under: reviewable }
  }
  const listed = needs(mine)
  const worst = rank(listed[0])!
  const top = listed.filter((e) => rank(e) === worst)
  const answer = worst === 0 ? 'no' : 'partly'
  if (page === 'configurations') return { says: `${listed.length} to fix`, answer, under: unique(listed.map((e) => (e.kind === 'computer' ? `${e.subject} is behind` : e.subject))).slice(0, 2).join(' · ') }
  if (page === 'enforcements') {
    const [ruled, guarded] = [top.filter((e) => e.kind === 'rule'), top.filter((e) => e.kind === 'guard')]
    const says = worst === 1 ? `${many(ruled.length, 'rule')} partly` : ruled.length ? `${many(ruled.length, 'rule')} ${ruled.length === 1 ? "doesn't" : "don't"}` : `${many(guarded.length, 'agent')} ${guarded.length === 1 ? "doesn't" : "don't"} ask`
    const rest = listed.length - top.length
    const holding = unique(mine.filter((e) => e.kind === 'rule' && e.answer === 'yes').map((e) => `${e.project} ${e.subject}`)).length
    return { says, answer, under: rest ? `and ${rest} more` : `${holding} hold where tried` }
  }
  const soon = top.filter((e) => e.kind === 'decision' && e.state === 'ends soon')
  const says = worst === 0 ? `${many(top.length, 'decision')} ended` : soon.length ? `${many(soon.length, 'decision')} ${soon.length === 1 ? 'ends' : 'end'} soon` : `${many(top.length, 'decision')} without owner`
  return { says, answer, soon: worst === 2, under: `${inForce} in force · ${reviewable}` }
}
