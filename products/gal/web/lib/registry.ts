// The registry service (../services/registry), read on the server: the browser never calls it.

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

/** A specification that defines a kind or a part of it (question 005). agents: how many of 27 support it, 0 for what only a draft defines. */
export interface Standard { name: string; agents: number; defines: string }
/** Question 008: which instruction files reached a client the study started. null for the agents it did not start. */
export interface Loads { version: string; files: string[]; pick: string; folders: string; bytes: number | null; cut_seen_at: number | null; only_if: string | null }
/** Question 010: how often one agent kept a convention, by where it was written. null for the agents it did not measure. */
export interface Followed { client: string; closer_file: Count; written_down: Count; not_written: Count; in_a_skill_description: Count; without_that_skill: Count }
export interface Count { kept: number; of: number }
export interface Section { kind: string; label: string; effects: string[]; trigger: string; items: { name: string; content: string }[]; standards: Standard[] }
export interface Group { half: Half | 'neither'; title: string; meaning: string; sections: Section[] }
export interface Configuration { name: string; organization: string; groups: Group[] }

/** What the service answers, or null when it does not answer. */
async function read<T>(path: string): Promise<T | null> {
  const base = process.env.GAL_REGISTRY_URL ?? 'http://127.0.0.1:8411'
  try {
    const response = await fetch(base + path, { cache: 'no-store', signal: AbortSignal.timeout(5000) })
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return await response.json() as T
  } catch (error) {
    console.error(`registry service: ${path}: ${error}`)
    return null
  }
}

export const getAgents = () => read<Agents>('/v1/agents')
export const getSample = () => read<Configuration>('/v1/configurations/sample')
