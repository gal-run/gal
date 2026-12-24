'use client'

import { BookOpen, Bot, Folder, Laptop, Users } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'

const PAGES = [
  { href: '/projects', label: 'Projects', Icon: Folder },
  { href: '/computers', label: 'Computers', Icon: Laptop },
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
