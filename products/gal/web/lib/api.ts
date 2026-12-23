// The configurations API (../services/configurations-api), read on the server: the browser never calls it and never sees the token.

export type Half = 'guidance' | 'controls'

export interface AgentFile { path: string; half: Half; base: 'project' | 'home'; generic: boolean; mentions: number | null }
/** effects and trigger are question 002's proposal for the kind; an empty trigger is one the study does not state. */
export interface Part { kind: string; name: string; effects: string[]; trigger: string }
/** How the documentation says items that apply together combine (question 003). holds: whether a control survives what someone else adds; null is not said. */
export interface Rule { dimension: string; code: string; law: string | null; holds: 'yes' | 'no' | 'top scope' | null; detail: string | null; stated: string | null }
/** What the documentation says the agent does with an item written for another agent (question 004). detail: which files, and under which limit. */
export interface Taken { item: string; name: string; code: string; detail: string | null }
export interface Agent {
  id: string; name: string; files: AgentFile[]; no_file_of_kind: string[]; parts: Part[]; built_in: string[]; not_found: string[]
  rules: Rule[]; rules_not_documented: string[]; takes: Taken[]; reach: Record<string, { code: string; detail: string | null }>; loads: Loads | null; followed: Followed | null
}
export interface Agents { documentation_read: string; parts_read: string; rules_read: string; takes_read: string; reach_read: string; loads_observed: string; files: number; guidance: number; controls: number; kinds: number; agents: Agent[] }

/** Question 008: which instruction files reached a client the study started. null for the agents it did not start. */
export interface Loads { version: string; files: string[]; pick: string; folders: string; bytes: number | null; cut_seen_at: number | null; only_if: string | null }
/** Question 010: how often one agent kept a convention, by where it was written. null for the agents it did not measure. */
export interface Followed { client: string; closer_file: Count; written_down: Count; not_written: Count; in_a_skill_description: Count; without_that_skill: Count }
export interface Count { kept: number; of: number }

/** What `gal scan` prints and `gal send` brings: names and answers. The command and this app show the same words. */
export type Answer = 'yes' | 'partly' | 'no' | 'not known'
export interface Row { name: string; files: number; agents: Record<string, { answer: Answer; why?: string }> }
export interface Fix { what: string; do: string; is_command: boolean }
export interface Report { project: string; agents: { id: string; name: string }[]; agents_found: boolean; arrives: Row[]; holds: Row[]; fixes: Fix[]; documentation_read: string }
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
