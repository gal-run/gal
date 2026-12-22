'use client'

import { Bot, FileCheck } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'

const PAGES = [
  { href: '/configurations', label: 'Configurations', Icon: FileCheck },
  { href: '/agents', label: 'Agents', Icon: Bot },
]

export function Navigation() {
  const path = usePathname()
  return <nav aria-label="Main">
    {PAGES.map(({ href, label, Icon }) => <Link key={href} href={href} aria-current={path === href ? 'page' : undefined}>
      <Icon size={18} aria-hidden /> {label}
    </Link>)}
  </nav>
}
