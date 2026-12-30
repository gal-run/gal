import { ArrowUpRight, CircleAlert, Files, Minus, Scale, ShieldCheck, X } from 'lucide-react'
import Link from 'next/link'
import { Said } from '@/components/Answers'
import { Command } from '@/components/Command'
import { rank, source, type Source } from '@/lib/needs'
import { PAGES, summed, type Entry, type World } from '@/lib/world'

/** The three short answers, one for each page. Each leads to where it is said in full. */
export function Tiles({ world, href }: { world: World; href: (page: Source) => string }) {
  return <ul className="tiles">
    {PAGES.map(({ source: page, name, asks }) => {
      const said = summed(world, page)
      const Icon = { configurations: Files, enforcements: ShieldCheck, governance: Scale }[page]
      return <li key={page}>
        <Link href={href(page)}>
          <span className="label"><Icon size={17} aria-hidden />{name}<ArrowUpRight size={16} aria-hidden /></span>
          <span className="tileQuestion">{asks}</span>
          <Said answer={said.answer} word={said.says} soon={said.soon} />
          <span className="under">{said.under}</span>
        </Link>
      </li>
    })}
  </ul>
}

const RANKS = [
  { Icon: X, answer: 'no', words: 'Doesn’t work' },
  { Icon: Minus, answer: 'partly', words: 'Works in part' },
  { Icon: CircleAlert, answer: 'partly', words: 'Will need somebody' },
] as const

/** Each thing that calls for somebody, with its next step. The order is the one of `needs`. */
export function NeedsList({ entries }: { entries: Entry[] }) {
  return <ol className="needs">
    {entries.map((entry, n) => {
      const { Icon, answer, words } = RANKS[rank(entry)!]
      const page = PAGES.find((one) => one.source === source(entry))!.name
      return <li key={n}>
        <span className="sign" data-answer={answer}><Icon size={18} strokeWidth={3} aria-hidden /><span className="hidden">{words}:</span></span>
        <div className="what">
          <p className="title">{entry.title}</p>
          <p className="meta">{entry.meta}</p>
        </div>
        <div className="next">
          {entry.next?.command && <Command>{entry.next.command}</Command>}
          {entry.next?.text && <p>{entry.next.text}</p>}
          {entry.next && <small>{entry.next.note}</small>}
        </div>
        <Link className="page" href={entry.href} aria-label={`${page}: ${entry.title}`}>{page} →</Link>
      </li>
    })}
  </ol>
}
