'use client'

import { useState } from 'react'
import { Command } from './Command'

const rules = [
  { area: 'Configurations', rule: 'setup', question: 'Does the setup guide explain how to undo each installation step?', paths: ['docs/setup.md', 'docs/removal.md'] },
  { area: 'Enforcements', rule: 'approval', question: 'Does every release path check for approval before publishing?', paths: ['scripts/release.sh', 'scripts/approve.sh'] },
  { area: 'Governance', rule: 'ownership', question: 'Does each exception name an accountable owner and a review date?', paths: ['docs/policy.md', 'docs/exceptions.md'] },
]
const stages = [
  ['manual', 'On demand', 'Run in the project root to compare saved files with HEAD.'],
  ['agent-finish', 'When an agent finishes', 'Run in a trusted completion hook after files are saved. In Cursor, gal apply --for cursor sets one up.'],
  ['pre-commit', 'Before a commit', 'Run in a pre-commit hook to check the staged files.'],
  ['pre-push', 'Before a push', 'Use the remote and local commit IDs for each branch being updated.'],
  ['ci', 'In CI', 'Use a trusted base and the exact commit built by CI.'],
  ['pull-request', 'On a pull request', 'Use the current base and head commits from the pull request.'],
  ['scheduled', 'On a schedule', 'Choose a historical pair. Use a new trial name only for a fresh assessment.'],
]

export function EvaluationSetup() {
  const [area, setArea] = useState(0)
  const [stage, setStage] = useState('manual')
  const [provider, setProvider] = useState('own')
  const { rule, question, paths } = rules[area]
  const committed = !['manual', 'agent-finish', 'pre-commit'].includes(stage)
  const pair = committed ? ' --base "$base" --head "$head"' : ''
  const plan = `.agents/evals/${rule}.toml`
  const settings = provider === 'own' ? 'GAL_EVAL_OWN' : 'GAL_EVAL_HOSTED'
  const preview = `gal eval --plan ${plan} --stage ${stage}${pair}`
  const submit = `${preview} --provider ${provider} --send`
  return <>
    <div className="choices">
      <label>Example rule
        <select value={area} onChange={e => setArea(Number(e.target.value))}>
          {rules.map((r,i) => <option key={r.rule} value={i}>{r.area}</option>)}
        </select>
      </label>
      <label>When to evaluate
        <select value={stage} onChange={e => setStage(e.target.value)}>
          {stages.map(([id, title]) => <option key={id} value={id}>{title}</option>)}
        </select>
      </label>
      <label>AI provider
        <select value={provider} onChange={e => setProvider(e.target.value)}>
          <option value="own">My provider or local model</option>
          <option value="hosted">GAL hosted services</option>
        </select>
      </label>
    </div>
    <section className="card">
      <h2>1. Commit a plan</h2>
      <p>Save as <code>{plan}</code> on the trusted base. Edit the owner, question and paths first.
        Include unchanged files needed to judge the change. You can list several stages.</p>
      <Command>{`version = 1
rule = "${rule}"
owner = "maintainers"
decide = { judge = "${question} Report insufficient evidence when context is missing." }
paths = ${JSON.stringify(paths)}
stages = ["${stage}"]`}</Command>
    </section>
    <section className="card">
      <h2>2. Preview the change</h2>
      <p>{stages.find(([id]) => id === stage)?.[2]} {committed && <>Set <code>base</code> and <code>head</code> to full commit IDs available locally. </>}
        A preview keeps the files local.</p>
      <Command>{preview}</Command>
    </section>
    <section className="card">
      <h2>3. Ask {provider === 'own' ? 'your provider' : 'GAL hosted services'}</h2>
      <p>{provider === 'own' ? 'You can use your own account or a local model without a GAL account.' : 'Use the address, model and key from your GAL hosted account.'}
        {' '}Set <code>{settings}_URL</code>, <code>{settings}_MODEL</code> and <code>{settings}_KEY</code> in your trusted environment.
        {provider === 'own' && ' A local loopback model can omit the key.'}</p>
      <p>Run only if you approve sending the question, paths and full before and after text of every listed file to this provider. Charges may apply.</p>
      <Command>{committed ? `result=$(mktemp) && ${submit} > "$result"` : submit}</Command>
    </section>
    {committed && <section className="card">
      <h2>4. Read the result in GAL Review</h2>
      <p>Refresh both commit IDs first. Review checks the saved answer against them without calling a model. Keep the result file private.</p>
      <Command>{`gal review${pair} < "$result"`}</Command>
    </section>}
    <p>Results are advisory. Your existing checks still decide whether a change can proceed.</p>
  </>
}
