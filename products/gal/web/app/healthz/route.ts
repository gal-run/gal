export const dynamic = 'force-dynamic'

const SERVICES = { accounts: 'GAL_ACCOUNTS_URL', configurations: 'GAL_API_URL', enforcements: 'GAL_ENFORCEMENTS_URL', governance: 'GAL_GOVERNANCE_URL', compliance: 'GAL_COMPLIANCE_URL', repositories: 'GAL_REPOSITORIES_URL' }

/** For a monitor: 200 as long as every service answers whose address this app was given. Otherwise 503, with the names of those that don't. */
export async function GET() {
  const silent = (await Promise.all(Object.entries(SERVICES).map(async ([name, setting]) => {
    const at = process.env[setting]
    return !at || await fetch(`${at}/healthz`, { cache: 'no-store', signal: AbortSignal.timeout(5000) }).then((answer) => answer.ok, () => false) ? [] : [name]
  }))).flat()
  return Response.json(silent.length ? { status: 'down', silent } : { status: 'ok' }, { status: silent.length ? 503 : 200 })
}
