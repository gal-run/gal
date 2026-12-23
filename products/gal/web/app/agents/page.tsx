import type { Metadata } from 'next'
import { ChevronRight } from 'lucide-react'
import { Unavailable } from '@/components/Unavailable'
import { getAgents, type Agent, type Rule, type Loads, type Followed, type Count } from '@/lib/registry'

export const metadata: Metadata = { title: 'Agents' }
export const dynamic = 'force-dynamic'

const REGISTRY = 'https://github.com/gal-run/gal/blob/main/research/agent-configuration/001-what-is-it-called/registry.md'
const PARTS = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/002-what-are-the-parts'
const COMPOSE = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/003-how-do-the-parts-compose'
const PORTABLE = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/004-what-is-portable'
const REACH = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/006-what-must-a-standard-guarantee'
const FOLLOWED = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/010-configuration-effectiveness'
const LOADING = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/008-behavioral-conformance'
const HALF = { guidance: 'Guidance', controls: 'Controls' }

const longDate = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
const label = (kind: string) => kind.replace(/^(mcp|lsp)/, (s) => s.toUpperCase()).replaceAll('-', ' ')
const list = (kinds: string[]) => kinds.map(label).join(', ')

/** Question 003's eight dimensions: what applies together, and what each code means. */
const TOGETHER: Record<string, { when: string; says: Record<string, string> }> = {
  'instruction-load': { when: 'Several instruction files', says: { concatenated: 'the model gets them all', 'one-wins': 'one is used' } },
  'instruction-conflict': { when: 'Two instructions disagree', says: { 'model-settles': 'the model settles it', position: 'the later one in the prompt wins', 'stated-precedence': 'one is said to win, and the model reads both' } },
  'settings-precedence': { when: 'One setting at several scopes', says: { ordered: 'the highest scope wins', partial: 'the higher of two scopes wins' } },
  'list-merge': { when: 'One list at several scopes', says: { merged: 'the lists are combined', replaced: 'the higher scope\'s list replaces the others' } },
  'permission-conflict': { when: 'An allow and a deny rule both match', says: { 'deny-wins': 'the strictest wins', 'ordered-match': 'their order decides' } },
  'managed-precedence': { when: 'The organization sets it', says: { absolute: 'it is above every other scope', 'with-exceptions': 'it is above the others, with exceptions' } },
  'hook-combination': { when: 'Several hooks on one event', says: { 'all-run-any-blocks': 'all run, and any block wins', 'all-run': 'all run; how their results combine is not stated', chain: 'they run in order, and a block stops the rest' } },
  'name-collision': { when: 'Two definitions with one name', says: { 'scope-precedence': 'one scope\'s is used', 'error-or-both': 'both are kept' } },
}
const HOLDS = { yes: 'yes', no: 'no', 'top scope': 'only at the top scope' }

/** Question 004's codes: what the agent does with an item written for another agent. */
const TAKES: Record<string, string> = {
  reads: 'reads as written', 'reads-with-limits': 'reads with a limit', imports: 'imports or converts', 'same-shape': 'uses the same shape',
  'other-shape': 'uses its own shape', 'own-format': 'documents its own only', 'not-documented': 'not found in the documentation read', none: 'has no such mechanism',
}

/** Question 006: where a rule about a file or a host can stop holding. "Some" never means all, and "available" never means on. */
const REACHES: Record<string, { asks: string; says: Record<string, string> }> = {
  'rules-reach-shell': { asks: 'A rule about a file, when a shell command opens it', says: { some: 'holds for some commands only' } },
  'sandbox-files': { asks: 'A sandbox around the files a command opens', says: { default: 'on unless turned off', available: 'available, not documented as on by default' } },
  'sandbox-network': { asks: 'A sandbox around the network', says: { default: 'on unless turned off', available: 'available, not documented as on by default' } },
  'outside-named': { asks: 'What the documentation says is left out', says: { names: 'it names something' } },
}

/** Question 008's rule for a client, in words. */
function loads({ version, files, pick, folders, bytes, cut_seen_at, only_if }: Loads) {
  const which = files.length === 1 ? files[0] : pick === 'first' ? `the first of ${files.join(', ')}` : files.join(' and ')
  const where = folders === 'down' ? 'in each folder from the project’s root down to where it was started' : 'from the folder it was started in, or else from the project’s root'
  const limit = bytes ? ` It reads ${bytes.toLocaleString('en')} bytes in total and cuts the rest.` : cut_seen_at ? ` It cut a file of ${cut_seen_at.toLocaleString('en')} bytes; where the cut starts was not measured.` : ''
  return `Version ${version} read ${which}, ${where}.${limit}${only_if ? ` Only if ${only_if}.` : ''}`
}

/** Question 010's counts, in words. */
function followed({ closer_file, written_down, not_written, in_a_skill_description, without_that_skill }: Followed) {
  const n = ({ kept, of }: Count) => `${kept} of ${of}`
  return `When two of them disagreed, it followed the closer one in ${n(closer_file)} replies; the closer one was also the later one. A convention written in the file was kept in ${n(written_down)} replies, against ${n(not_written)} without it. Only in a skill’s description, it was kept in ${n(in_a_skill_description)}, the same as without the skill (${n(without_that_skill)}).`
}

/** What the study adds to a rule: that the documentation states it for one part only, or else the documentation's own detail. */
const narrow = (rule: Rule) => (rule.stated ? `stated ${rule.stated}` : rule.detail)

/** Which rule decides when an allow and a deny both match. Whether a deny also survives a replaced list is the table's to say. */
function decides(agent: Agent) {
  const rule = agent.rules.find(({ dimension }) => dimension === 'permission-conflict')
  if (rule) return (rule.holds === 'yes' ? 'the strictest rule wins' : 'the order of rules decides') + (rule.stated ? `, stated ${rule.stated}` : '')
  return agent.rules_not_documented.includes('permission-conflict') ? 'allow against deny: not documented' : 'no allow or deny rules'
}

export default async function Agents() {
  const registry = await getAgents()
  if (!registry) return <><h1>Agents</h1><Unavailable /></>
  return <>
    <h1>Agents</h1>
    <p>
      What you can configure in each coding agent, under the agent&apos;s own names. <a href={PARTS}>Research question 002</a> sorts it into{' '}
      {registry.kinds} kinds of part, and proposes that each has an effect (what it does to the agent) and a trigger (when it reaches the agent).{' '}
      <a href={COMPOSE}>Question 003</a> asks what happens when several apply at once, and whether a deny rule holds when someone else adds a rule.{' '}
      <a href={PORTABLE}>Question 004</a> asks what each does with files written for another agent.{' '}
      <a href={REACH}>Question 006</a> asks whether a rule about a file still holds when a shell command opens the file.{' '}
      <a href={LOADING}>Question 008</a> started six of the agents and recorded which instruction files reached them.
    </p>
    <p className="muted">
      <strong>{registry.agents.length} agents</strong> · {registry.kinds} kinds of part · {registry.files} files: {registry.guidance} guidance, {registry.controls} controls
    </p>
    {registry.agents.map((agent) => <details key={agent.id}>
      <summary>
        <ChevronRight size={16} aria-hidden /> {agent.name} <span className="count">{agent.parts.length}</span>{' '}
        <span className="part">{decides(agent)}</span>
      </summary>
      <div className="table" role="region" aria-label={`${agent.name}: parts`} tabIndex={0}>
        <table>
          <thead><tr>{['Part', 'Name in this agent', 'What it does', 'When'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.parts.map((part) => <tr key={part.kind}>
              <th scope="row">{label(part.kind)}</th>
              <td>{part.name}</td>
              <td>{part.effects.join(' or ')}</td>
              <td>{part.trigger || 'not stated'}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      {agent.built_in.length > 0 && <p className="muted">Built in, nothing to write: {list(agent.built_in)}.</p>}
      {agent.not_found.length > 0 && <p className="muted">Not found in the documentation read: {list(agent.not_found)}.</p>}
      <div className="table" role="region" aria-label={`${agent.name}: when several apply`} tabIndex={0}>
        <table>
          <thead><tr>{['When several apply', 'What the documentation says', 'Does a control hold?'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.rules.map((rule) => <tr key={rule.dimension}>
              <th scope="row">{TOGETHER[rule.dimension].when}</th>
              <td>{TOGETHER[rule.dimension].says[rule.code]}{narrow(rule) && <><br /><small>{narrow(rule)}</small></>}</td>
              <td>{rule.law === 'text' ? 'text is not a control' : rule.holds ? HOLDS[rule.holds] : 'not said'}</td>
            </tr>)}
            {agent.rules_not_documented.map((dimension) => <tr key={dimension}>
              <th scope="row">{TOGETHER[dimension].when}</th><td colSpan={2}>Not found in the documentation read</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <p data-loads={agent.id}><b>Instruction files that reach it</b>: {agent.loads ? loads(agent.loads) : 'the study did not start this agent.'}</p>
      {agent.followed && <p data-followed={agent.id}><b>Which one it follows</b>: {followed(agent.followed)} <a href={FOLLOWED}>Question 010</a>, one model and one kind of convention.</p>}
      <div className="table" role="region" aria-label={`${agent.name}: how far a rule reaches`} tabIndex={0}>
        <table>
          <thead><tr>{['How far a rule reaches', 'What the documentation says', 'Detail'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {Object.entries(REACHES).map(([dimension, { asks, says }]) => <tr key={dimension} data-reach={agent.reach[dimension].code}>
              <th scope="row">{asks}</th><td>{says[agent.reach[dimension].code] ?? 'not found in the documentation read'}</td><td>{agent.reach[dimension].detail ?? '—'}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <div className="table" role="region" aria-label={`${agent.name}: from other agents`} tabIndex={0}>
        <table>
          <thead><tr>{['Written for another agent', 'What this agent does with it', 'Which, and under which limit'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.takes.map((taken) => <tr key={taken.item} data-takes={taken.code}>
              <th scope="row">{taken.name}</th><td>{TAKES[taken.code]}</td><td>{taken.detail ?? '—'}</td>
            </tr>)}
          </tbody>
        </table>
      </div>
      <div className="table" role="region" aria-label={`${agent.name}: files`} tabIndex={0}>
        <table>
          <thead><tr>{['File', 'Half', 'Where', 'Mentions'].map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>
            {agent.files.map((file) => <tr key={`${file.base}:${file.path}`}>
              <td><code>{file.path}</code>{file.generic && <small> · a name many tools use</small>}</td>
              <td data-half={file.half}>{HALF[file.half]}</td>
              <td>{file.base === 'home' ? 'Home directory' : 'Project'}</td>
              <td>{file.mentions ?? '—'}</td>
            </tr>)}
            {agent.no_file_of_kind.map((kind) => <tr key={kind}><td colSpan={4}>No {kind} file named in the documentation read</td></tr>)}
          </tbody>
        </table>
      </div>
    </details>)}
    <p className="note">
      Parts were read in each agent&apos;s documentation on {longDate(registry.parts_read)}, how they combine on {longDate(registry.rules_read)}, what they take from
      other agents and how far a rule reaches on {longDate(registry.takes_read)}, and files on{' '}
      {longDate(registry.documentation_read)} for the{' '}
      <a href={REGISTRY}>registry of question 001</a>. What a part does and when it arrives belong to the kind: they were not checked agent by agent, and
      some agents start the same file in more than one way. Nothing was run: this is what the documentation says, not
      that an agent loaded a file, followed it or held a rule.
    </p>
  </>
}
