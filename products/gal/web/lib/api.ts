// The configurations API (../services/configurations-api), read on the server: the browser never calls it and never sees the token.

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
export interface Report { project: string; agents: { id: string; name: string }[]; agents_found: boolean; arrives: Row[]; fixes: Fix[]; documentation_read: string }
export interface Project { id: string; sent_at: string; report: Report }
export interface Summary { id: string; name: string; sent_at: string; agents: string[]; to_fix: number }

/** What the service answers, 'missing' when it has no such thing, or null when it doesn't answer. */
async function read<T>(path: string): Promise<T | 'missing' | null> {
  const base = process.env.GAL_API_URL ?? 'http://127.0.0.1:8411'
  const token = process.env.GAL_TOKEN
  try {
    const response = await fetch(base + path, { cache: 'no-store', signal: AbortSignal.timeout(5000), headers: token ? { Authorization: `Bearer ${token}` } : {} })
    if (response.status === 404) return 'missing'
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return await response.json() as T
  } catch (error) {
    console.error(`configurations API: ${path}: ${error}`)
    return null
  }
}

const list = <T,>(answer: T | 'missing' | null) => (answer === 'missing' ? null : answer)
export const getAgents = async () => list(await read<Agents>('/v1/agents'))
export const getProjects = async () => list(await read<Summary[]>('/v1/projects'))
export const getProject = (id: string) => read<Project>(`/v1/projects/${encodeURIComponent(id)}`)

export const day = (iso: string) => new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
