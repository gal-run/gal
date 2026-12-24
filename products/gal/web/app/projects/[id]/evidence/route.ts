import { getEvidence } from '@/lib/api'

/** The evidence of one project as a file, for a system that reads OSCAL. */
export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const evidence = await getEvidence(decodeURIComponent((await params).id))
  if (evidence === 'missing') return new Response('Nothing is known about this project.\n', { status: 404 })
  if (!evidence) return new Response('The service behind this isn’t answering. Try again.\n', { status: 502 })
  return Response.json(evidence, { headers: { 'Content-Disposition': 'attachment; filename="gal-evidence.json"', 'Cache-Control': 'no-store' } })
}
