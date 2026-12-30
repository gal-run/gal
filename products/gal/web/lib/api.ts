import { redirect } from 'next/navigation'
import { accounts, ask, signIn } from './account'

// The services (../services), read on the server: the browser never calls them and never sees the token.

export interface AgentFile { path: string; half: 'guidance' | 'controls'; base: 'project' | 'home' }
/** What the documentation says the agent does with an item written for another agent (question 004). detail: which files, and under which limit. */
export interface Taken { item: string; name: string; code: string; detail: string | null }
/** The service says more about an agent than this app shows. */
export interface Agent { id: string; name: string; files: AgentFile[]; no_file_of_kind: string[]; takes: Taken[]; loads: Loads | null }
export interface Agents { documentation_read: string; takes_read: string; agents: Agent[] }

/** Question 008: which instruction files reached a client the study started. null for the agents it did not start. */
export interface Loads { version: string; files: string[]; pick: string; folders: string; bytes: number | null; cut_seen_at: number | null; only_if: string | null }
/** What `gal scan` prints and `gal send` brings: names and answers. The command and this app show the same words. */
export type Answer = 'yes' | 'partly' | 'no' | 'not known'
export interface Row { name: string; files: number; agents: Record<string, { answer: Answer; why?: string }> }
export interface Fix { what: string; do: string; is_command: boolean }
export interface Report { project: string; agents: { id: string; name: string }[]; agents_found: boolean; arrives: Row[]; fixes: Fix[]; documentation_read: string; computer?: string }
export interface Snapshot { sent_at: string; from?: string; source?: string; report: Report }
export interface Project extends Snapshot { id: string; others?: Snapshot[] }
export const originName = (p: Snapshot) => p.from === 'github' ? 'GitHub repository' : p.report.computer || 'Unnamed computer'
export interface Summary { id: string; name: string; sent_at: string; agents: string[]; to_fix: number }

/** Does the newest set of a company's rules count on this computer? */
export interface Computer { id: string; sent_at: string; computer: string; name: string; number: number; until: string; agents: string[]; answer: Answer; why?: string }

/** What the enforcements API says: whether each rule was seen to hold. */
export type State = 'holds' | 'partly' | "doesn't hold" | 'not known'
export interface Held { computer: string; agent: string; state: State; why?: string; tried_at: string }
/** Does an agent on one computer ask gal before it does something? A service that is older than this app doesn't say. */
export interface Guard { computer: string; agent: string; asks: 'yes' | 'no' | 'not known'; why?: string; asked_at?: string; refused_at?: string; refusals: number; sent_at: string }
export interface Refused { at: string; computer: string; agent: string; rules: string[] }
export interface Proofs { name: string; days: number; rules: { name: string; states: Held[] }[]; guards?: Guard[]; refused?: Refused[] }
export interface ProofLine { id: string; holds: number; open: number; unknown: number; quiet?: number }

/** What the governance API says: who decided, until when, and what changed. */
export interface Decision { rule: string; verdict: 'deny' | 'ask' | 'allow' | 'program'; owner?: string; until?: string; ref?: string }
export interface Standing extends Decision { state: 'in force' | 'ends soon' | 'ended' | 'no owner'; today: Decision['verdict'] }
export interface Change { at: string; from: string; rule: string; before: Decision | null; after: Decision | null; looser: boolean }
export interface Decisions { name: string; decisions: Standing[]; record: Change[]; sealed: boolean; missed_at?: string }
/** What a team has connected at GitHub. `connect` is the page there where somebody does it, or chooses the repositories again. */
export interface Repositories { connect: string; connected: boolean; account: string; found: number; with_files: number; waiting: number; read_at: string; problems: { name: string; why: string }[] }

export interface DecisionLine { id: string; name: string; no_owner: number; ended: number; ends_soon: number; missed_at?: string }

const SERVICES = { configurations: ['GAL_API_URL', 8411], enforcements: ['GAL_ENFORCEMENTS_URL', 8412], governance: ['GAL_GOVERNANCE_URL', 8413], compliance: ['GAL_COMPLIANCE_URL', 8416] } as const
type Service = keyof typeof SERVICES

/** What the service answers, 'missing' when it has no such thing, or null when it doesn't answer. */
async function read<T>(path: string, of: Service = 'configurations'): Promise<T | 'missing' | null> {
  if (accounts()) return signedIn(path)
  const [variable, port] = SERVICES[of]
  // One address in GAL_API_URL serves all of them, when something there leads each path to its service.
  const base = process.env[variable] ?? process.env.GAL_API_URL ?? `http://127.0.0.1:${port}`
  const token = process.env.GAL_TOKEN
  try {
    const response = await fetch(base + path, { cache: 'no-store', signal: AbortSignal.timeout(5000), headers: token ? { Authorization: `Bearer ${token}` } : {} })
    if (response.status === 404) return 'missing'
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return await response.json() as T
  } catch (error) {
    console.error(`${of} API: ${path}: ${error}`)
    return null
  }
}

/** With a sign-in, all goes through the accounts API. It gives only what belongs to the team of the person, and GAL_TOKEN has no use here. */
async function signedIn<T>(path: string): Promise<T | 'missing' | null> {
  const answer = await ask(path)
  if (answer?.status === 401) await signIn()
  // Nobody has let this team in yet. The Team page says so.
  if (answer?.status === 403) redirect('/team')
  if (answer?.status === 404) return 'missing'
  if (!answer?.ok) return null
  return await answer.json() as T
}

const list = <T,>(answer: T | 'missing' | null) => (answer === 'missing' ? null : answer)
export const getAgents = async () => list(await read<Agents>('/v1/agents'))
export const getProjects = async () => list(await read<Summary[]>('/v1/projects'))
export const getProject = (id: string) => read<Project>(`/v1/projects/${encodeURIComponent(id)}`)
export const getComputers = async () => list(await read<Computer[]>('/v1/computers'))
export const getProofs = (id: string) => read<Proofs>(`/v1/proofs/${encodeURIComponent(id)}`, 'enforcements')
export const getProofLines = async () => list(await read<ProofLine[]>('/v1/proofs', 'enforcements'))
export const getDecisions = (id: string) => read<Decisions>(`/v1/decisions/${encodeURIComponent(id)}`, 'governance')
/** What holds of the decisions that carry the number of a register, as assessment results of OSCAL. */
export const getEvidence = (id: string) => read<object>(`/v1/evidence/${encodeURIComponent(id)}`, 'compliance')
export const getDecisionLines = async () => list(await read<DecisionLine[]>('/v1/decisions', 'governance'))

/** What was found at GitHub. Only a team can have connected something, so without a sign-in there is nothing to ask for. */
export const getRepositories = async () => (accounts() ? list(await signedIn<Repositories>('/v1/repositories')) : null)

/** How long ago, in the words that a reader says: a report is as old as this. */
export function ago(iso: string) {
  const minutes = Math.max(0, Math.round((Date.now() - Date.parse(iso)) / 60_000))
  if (minutes < 1) return 'just now'
  if (minutes < 60) return `${minutes} ${minutes === 1 ? 'minute' : 'minutes'} ago`
  const hours = Math.round(minutes / 60)
  if (hours < 24) return `${hours} ${hours === 1 ? 'hour' : 'hours'} ago`
  const days = Math.round(hours / 24)
  return days === 1 ? 'yesterday' : `${days} days ago`
}
export const time = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', timeZone: 'UTC' })
export const day = (iso: string) => new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
