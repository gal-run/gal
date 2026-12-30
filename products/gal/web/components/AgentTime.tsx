'use client'

import { useRef, useState } from 'react'
import { ArrowDownWideNarrow, ChartNoAxesColumn, FileUp, Folder, LockKeyhole, X } from 'lucide-react'
import { agents, beginRead, byFolder, duration, labels, parseReport, sum, totals, type TimeReport } from '@/lib/time'

const sample: TimeReport = {
  schema: 'gal.time/1', days: 7,
  rows: [
    { group: 1, folder: 'Observatory', agent: 'Claude Code', sessions: 3, ms: [44,50,80,20] },
    { group: 1, folder: 'Observatory', agent: 'Codex', sessions: 2, ms: [16,7,23,6] },
    { group: 2, folder: 'Atlas', agent: 'GAL Raptor', sessions: 4, ms: [9,48,56,16] },
    { group: 3, folder: 'Website', agent: 'Codex', sessions: 2, ms: [6,34,24,12] },
    { group: 4, folder: 'Notes', agent: 'Claude Code', sessions: 1, ms: [0,6,18,5] },
  ].map(row => ({ ...row, ms: row.ms.map(minutes => minutes * 60000) })),
}

function share(n: number, total: number) {
  const percent = Math.round(100 * (n / total))
  return percent === 0 && n ? '<1%' : percent === 100 && n < total ? '>99%' : percent + '%'
}

function Ring({ ms }: { ms: number[] }) {
  const all = sum(ms)
  return <div className="timeRing">
    <svg viewBox="0 0 120 120" aria-hidden="true">
      {ms.map((n, i) => n > 0 && <circle key={i} pathLength={100} r={51} cx={60} cy={60} fill="none"
        stroke={'var(--band-' + i + ')'} strokeWidth={12}
        strokeDasharray={100 * n / all + ' 100'} strokeDashoffset={-100 * sum(ms.slice(0, i)) / all} />)}
    </svg>
    <div><span>Session time</span><strong>{duration(all)}</strong></div>
  </div>
}

function Breakdown({ report }: { report: TimeReport }) {
  const [agent, choose] = useState('')
  const [sort, order] = useState('total')
  const options = agents.filter(name => report.rows.some(row => row.agent === name))
  const rows = report.rows.filter(row => !agent || row.agent === agent)
  const folders = byFolder(rows).sort((a, b) => (sort === 'wait' ? b.ms[0] - a.ms[0] : 0) || b.all - a.all || a.id - b.id)
  const names = new Map<string, Set<number>>()
  for (const row of report.rows) {
    if (!names.has(row.folder)) names.set(row.folder, new Set())
    names.get(row.folder)!.add(row.group)
  }
  const { ms, sessions, all } = totals(rows)
  const window = report.days === null ? 'Selected session' : report.days === 1 ? '1 day at export' : report.days + ' days at export'
  const longest = Math.max(...folders.map(f => f.all))
  if (!rows.length) return <p className="timeEmpty" role="status">No timed sessions in this summary. Try a longer period or another file.</p>
  return <>
    <div className="timeFilters">
      <span role="status">{window} · {sessions} {sessions === 1 ? 'session' : 'sessions'} · {folders.length} {folders.length === 1 ? 'folder' : 'folders'}</span>
      {options.length > 1 ? <select aria-label="Filter by agent" value={agent} onChange={event => choose(event.target.value)}>
        <option value="">All agents</option>
        {options.map(name => <option key={name}>{name}</option>)}
      </select> : <strong>{options[0]}</strong>}
    </div>
    <div className="timeCard">
      <Ring ms={ms} />
      <dl>{labels.map((label, i) => <div key={label}>
        <dt><i style={{ background: 'var(--band-' + i + ')' }} />{label}</dt>
        <dd>{duration(ms[i])}</dd><dd>{share(ms[i], all)}</dd>
      </div>)}</dl>
    </div>
    <section aria-labelledby="timeFolders">
      <div className="timeFilters">
        <h2 id="timeFolders">Time by folder</h2>
        {folders.length > 1 && <label><ArrowDownWideNarrow size={16} aria-hidden /><select aria-label="Sort folders" value={sort} onChange={event => order(event.target.value)}>
          <option value="total">Most time</option><option value="wait">Longest wait</option>
        </select></label>}
      </div>
      <div className="timeList">
        {folders.map(f => <details key={f.id}>
          <summary>
            <span className="timeName"><Folder size={16} aria-hidden />{f.name}{names.get(f.name)!.size > 1 ? ' · #' + f.id : ''}</span>
            <span className="timeBar" aria-hidden="true">{f.ms.map((n, i) => <span key={i} style={{ background: 'var(--band-' + i + ')', width: (100 * n / longest) + '%' }} />)}</span>
            <strong>{duration(f.all)}</strong>
          </summary>
          <dl>{labels.map((label, i) => <div key={label}><dt>{label}</dt><dd>{duration(f.ms[i])}</dd></div>)}</dl>
        </details>)}
      </div>
    </section>
    <p className="timeNote">Overlapping sessions count separately. Stopped time includes gaps between turns. Approval prompts count as tool time. Durations are rounded for display.</p>
  </>
}

export function AgentTime() {
  const [report, show] = useState<TimeReport>()
  const [error, fail] = useState(false)
  const [busy, loading] = useState(false)
  const [version, setVersion] = useState(0)
  const picker = useRef<HTMLInputElement>(null)
  const next = useRef(beginRead())
  function replace(value?: TimeReport) {
    next.current()
    setVersion(v => v + 1)
    fail(false)
    loading(false)
    show(value)
  }
  async function read(file: File) {
    const current = next.current()
    fail(false)
    loading(true)
    try {
      if (!/\.json$/i.test(file.name) || file.size > 4 * 1024 * 1024) throw new Error()
      const data = await file.text()
      if (current()) replace(parseReport(data))
    } catch {
      if (current()) fail(true)
    } finally {
      if (current()) loading(false)
    }
  }
  const open = () => picker.current?.click()
  return <div className="timePage">
    <div className="timeHeader">
      <h1>Agent time</h1>
      <span className="sourceBadge"><LockKeyhole size={14} aria-hidden />{report === sample ? 'Example data' : 'On this device'}</span>
    </div>
    <p>See where work paused and which folders took the most time.</p>
    <div className="timeActions">
      <button onClick={open}><FileUp size={17} aria-hidden />Open summary</button>
      <input ref={picker} type="file" hidden accept=".json" aria-label="Time summary" onChange={event => {
        const file = event.target.files?.[0]
        event.target.value = ''
        if (file) void read(file)
      }} />
      {report || busy ? <button onClick={() => replace()}><X size={16} aria-hidden />Clear</button>
        : <button onClick={() => replace(sample)}><ChartNoAxesColumn size={17} aria-hidden />Explore an example</button>}
    </div>
    {error && <p className="timeError" role="alert">Couldn’t open this file. Choose a GAL time summary up to 4 MB.{report && ' The previous report is still shown.'}</p>}
    {busy && <p role="status">Reading locally…</p>}
    {report ? <Breakdown key={version} report={report} /> : <div className="timeHelp">
      <h2>Create a time summary</h2>
      <p>For several sessions, run this command with GAL’s time export in a private folder and open the resulting file here.</p>
      <pre><code>gal time --days 7 --json &gt; agent-time.json</code></pre>
      <p>The summary includes folder names, agent types, session counts and durations. It stays in memory until you clear it or leave this page. The original file stays on your device.</p>
    </div>}
  </div>
}
