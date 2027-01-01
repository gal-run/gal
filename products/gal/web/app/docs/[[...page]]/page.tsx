import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { marked } from 'marked'
import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'

/** The user documentation in products/gal/docs, turned into pages when the app is built. */
const PAGES = [['start', 'Start here'], ['scan', 'gal scan'], ['format', 'Write once'], ['suggest', 'gal suggest'], ['apply', 'gal apply'], ['try', 'gal try'], ['check', 'gal check'], ['eval', 'GAL Evals and Review'], ['register', 'Your risk register'], ['ask', 'gal ask'], ['remember', 'gal remember'], ['send', 'gal send'], ['time', 'gal time'], ['numbers', 'gal numbers'], ['company', 'For a company'], ['service', 'For your team'], ['team', 'Sign in'], ['server', 'On a server'], ['limits', 'What it can’t do']]

export const dynamicParams = false
export const generateStaticParams = () => [{ page: [] as string[] }, ...PAGES.slice(1).map(([page]) => ({ page: [page] }))]

type Props = { params: Promise<{ page?: string[] }> }
const name = async ({ params }: Props) => {
  const [page = 'start', ...more] = (await params).page ?? []
  return more.length === 0 && PAGES.some(([id]) => id === page) ? page : notFound()
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const page = await name(props)
  return { title: PAGES.find(([id]) => id === page)?.[1] }
}

export default async function Docs(props: Props) {
  const page = await name(props)
  const text = await readFile(join(process.cwd(), '..', 'docs', `${page}.md`), 'utf8')
  // Links between the files work in the repository and here.
  // What scrolls sideways on a small screen can be reached and scrolled with the keyboard.
  const html = (await marked.parse(text)).replaceAll(/href="([a-z]+)(\.md)?"/g, 'href="/docs/$1"').replaceAll('<pre>', '<pre tabindex="0">').replaceAll('<table>', '<div class="table" tabindex="0"><table>').replaceAll('</table>', '</table></div>')
  return <div className="docs">
    <nav aria-label="Docs">
      {PAGES.map(([id, title]) => <Link key={id} href={id === 'start' ? '/docs' : `/docs/${id}`} aria-current={id === page ? 'page' : undefined}>{title}</Link>)}
      <Link href="/agents">27 agents compared</Link>
    </nav>
    {/* Our own files, not something that a person sends. */}
    <article dangerouslySetInnerHTML={{ __html: html }} />
  </div>
}
