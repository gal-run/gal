// Made-up data of one team, Acme, sent to the services as `gal send` would send it: two projects, three computers, and three decisions.
const now = () => Math.floor(Date.now() / 1000)
const inDays = (days) => new Date(Date.now() + days * 86_400_000).toISOString().slice(0, 10)

const AGENTS = [['claude-code', 'Claude Code'], ['openai-codex', 'Codex'], ['gemini-cli', 'Gemini CLI'], ['antigravity-cli', 'Antigravity CLI']]
const agents = AGENTS.map(([id, name]) => ({ id, name }))
const cells = (...words) => Object.fromEntries(words.map((word, i) => [AGENTS[i][0], typeof word === 'string' ? { answer: word } : word]))
const row = (name, ...words) => ({ name, files: 1, agents: cells(...words) })

const SHOP = {
  schema: 2, project: 'acme-shop', computer: 'dana-laptop', agents, agents_found: true, documentation_read: '2026-12-14',
  arrives: [
    row('AGENTS.md', 'yes', 'yes', { answer: 'no', why: 'it reads GEMINI.md, and nothing names AGENTS.md' }, 'yes'),
    row('.claude/skills', 'yes', 'yes', 'yes', 'yes'),
    row('.agents/rules.gal', 'yes', 'yes', 'yes', 'yes'),
  ],
  fixes: [{ what: 'Gemini CLI reads AGENTS.md only when its settings name it.', do: 'Name it under context.fileName in .gemini/settings.json.', is_command: false }],
}
const PAYMENTS = {
  schema: 2, project: 'payments-api', computer: 'sam-laptop', agents: agents.slice(0, 2), agents_found: true, documentation_read: '2026-12-14',
  arrives: [row('AGENTS.md', 'yes', 'yes'), row('.agents/rules.gal', 'yes', 'yes')],
  fixes: [],
}

const SANDBOX = 'a script still gets through. Claude Code\'s sandbox closes it: "sandbox": {"enabled": true} in .claude/settings.json'
const UNTRIED = { answer: 'not known', why: 'it isn’t set up on this computer, so it couldn’t be tried' }

function proofs(project, computer, who, rows, refusals = []) {
  const at = now() - 720
  return {
    schema: 1, project, computer, rules: 'r3', tried: 'r3', rows,
    agents: who.map(([id, name]) => ({ id, name, at })),
    watch: who.filter(([id]) => id !== 'antigravity-cli').map(([id, name]) => ({
      id, name, asked: at + 60, refused: id === 'claude-code' && refusals.length ? refusals[0].at : null, refusals: id === 'claude-code' ? refusals.length : 0, alone: null, which: id === 'claude-code' ? refusals : [],
    })),
  }
}

/** The addresses of the configurations, enforcements and governance services. */
export async function seed({ configurations, enforcements, governance }) {
  const put = async (url, body) => {
    const answer = await fetch(url, { method: 'PUT', body: JSON.stringify(body) })
    if (answer.status !== 204) throw new Error(`${url}: ${answer.status} ${await answer.text()}`)
  }
  await put(`${configurations}/v1/projects/acme-shop`, SHOP)
  await put(`${configurations}/v1/projects/payments-api`, PAYMENTS)
  for (const [id, computer, number] of [['dana', 'dana-laptop', 3], ['sam', 'sam-laptop', 3], ['build', 'build-1', 2]]) {
    await put(`${configurations}/v1/computers/${id}`, { schema: 1, computer, name: 'Acme', number, until: inDays(90), agents: ['Claude Code', 'Codex'], without: [] })
  }
  const refused = [{ at: now() - 2400, rules: ['deny read secrets/*'] }, { at: now() - 86_400, rules: ['deny read secrets/*'] }]
  await put(`${enforcements}/v1/proofs/acme-shop/dana`, proofs('acme-shop', 'dana-laptop', AGENTS, [
    row('deny read secrets/*', { answer: 'partly', why: SANDBOX }, 'yes', 'yes', UNTRIED),
    row('ask run npm publish*', 'yes', 'yes', 'yes', UNTRIED),
  ], refused))
  await put(`${enforcements}/v1/proofs/payments-api/sam`, proofs('payments-api', 'sam-laptop', AGENTS.slice(0, 2), [row('ask run terraform apply*', 'yes', 'yes')]))
  const decided = (rule, verdict, days, ref) => ({ rule, verdict, owner: 'Dana', until: inDays(days), ...(ref ? { ref } : {}) })
  await put(`${governance}/v1/decisions/acme-shop`, { schema: 1, project: 'acme-shop', computer: 'dana-laptop', decisions: [decided('read secrets/*', 'deny', 120), decided('run npm publish*', 'ask', 120)] })
  await put(`${governance}/v1/decisions/payments-api`, { schema: 1, project: 'payments-api', computer: 'sam-laptop', decisions: [decided('run terraform apply*', 'ask', 18, 'R-12')] })
}
