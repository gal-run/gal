'use client'

import { BookOpen, Bot, Folder, Laptop, Users } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { ClipboardCheck, Clock3, GitPullRequest, Scale, ShieldCheck } from 'lucide-react'

const PAGES = [
  { href: '/overview', label: 'Overview', Icon: Laptop },
  { href: '/configurations', label: 'Configurations', Icon: Folder },
  { href: '/enforcements', label: 'Enforcements', Icon: ShieldCheck },
  { href: '/governance', label: 'Governance', Icon: Scale },
  { href: '/evals', label: 'Evals', Icon: ClipboardCheck },
  { href: '/hub', label: 'Hub', Icon: GitPullRequest },
  { href: '/time', label: 'Agent time', Icon: Clock3 },
  { href: '/agents', label: 'Agents', Icon: Bot },
  { href: '/docs', label: 'Docs', Icon: BookOpen },
]
const TEAM = { href: '/team', label: 'Team', Icon: Users }

export function Navigation({ team }: { team: boolean }) {
  const path = usePathname()
  return <nav aria-label="Main">
    {[...PAGES, ...(team ? [TEAM] : [])].map(({ href, label, Icon }) => <Link key={href} href={href} aria-current={path === href || path.startsWith(`${href}/`) ? 'page' : undefined}>
      <Icon size={18} aria-hidden /> {label}
    </Link>)}
  </nav>
}
