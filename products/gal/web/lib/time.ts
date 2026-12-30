// Only the browser or an explicitly selected native file supplies a report.
export const agents = ['Claude Code', 'Codex', 'GAL Raptor', 'Codex format']
export const labels = ['Waiting for you', 'Running tools', 'Model work', 'Stopped']
export type TimeRow = { group: number; folder: string; agent: string; sessions: number; ms: number[] }
export type TimeReport = { schema: 'gal.time/1'; days: number | null; rows: TimeRow[] }

function requireValue(ok: unknown): asserts ok {
  if (!ok) throw new Error('Invalid time summary')
}
const keys = (value: object, names: string) => Object.keys(value).sort().join(' ') === names
const natural = (v: number) => Number.isSafeInteger(v) && v >= 0
export const sum = (ms: number[]) => ms.reduce((a, b) => a + b, 0)

export function parseReport(text: string): TimeReport {
  requireValue(text.length <= 4 * 1024 * 1024)
  const report: TimeReport = JSON.parse(text)
  requireValue(keys(report, 'days rows schema') && report.schema === 'gal.time/1' && Array.isArray(report.rows))
  requireValue(report.days === null ? report.rows.length <= 1 : natural(report.days) && report.days > 0 && report.days <= 365)
  const seen = new Set<string>()
  const names = new Map<number, string>()
  let time = 0, sessions = 0
  for (const row of report.rows) {
    requireValue(keys(row, 'agent folder group ms sessions') && agents.includes(row.agent))
    requireValue(natural(row.sessions) && row.sessions > 0 && natural(row.group) && row.group > 0)
    requireValue(typeof row.folder === 'string' && row.folder.trim() && [...row.folder].length <= 64 &&
      !/[\\/\p{Cc}\p{Cs}\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff\u{e0000}-\u{e007f}]/u.test(row.folder))
    requireValue(!names.has(row.group) || names.get(row.group) === row.folder)
    names.set(row.group, row.folder)
    const id = row.group + ':' + row.agent
    requireValue(!seen.has(id))
    seen.add(id)
    requireValue(Array.isArray(row.ms) && row.ms.length === 4 && row.ms.every(natural) && sum(row.ms) > 0)
    time += sum(row.ms)
    sessions += row.sessions
    requireValue(natural(time) && natural(sessions))
    if (report.days === null) requireValue(row.sessions === 1)
  }
  return report
}

export function totals(rows: TimeRow[]) {
  const ms = [0, 0, 0, 0]
  let sessions = 0
  for (const row of rows) {
    row.ms.forEach((n, i) => { ms[i] += n })
    sessions += row.sessions
  }
  return { ms, sessions, all: sum(ms) }
}

export function byFolder(rows: TimeRow[]) {
  const groups = new Map<number, TimeRow[]>()
  for (const row of rows) {
    if (!groups.has(row.group)) groups.set(row.group, [])
    groups.get(row.group)!.push(row)
  }
  return Array.from(groups, ([id, group]) => ({ id, name: group[0].folder, ...totals(group) }))
}

export function duration(ms: number) {
  if (ms === 0) return '0m'
  if (ms < 1000) return '<1s'
  if (ms < 60000) return Math.floor(ms / 1000) + 's'
  const minutes = Math.round(ms / 60000)
  return minutes < 60 ? minutes + 'm' : Math.floor(minutes / 60) + 'h ' + minutes % 60 + 'm'
}

// File reads can finish in either order. Clearing the page invalidates outstanding reads.
export function beginRead() {
  let generation = 0
  return () => {
    const mine = ++generation
    return () => mine === generation
  }
}
