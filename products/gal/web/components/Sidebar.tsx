'use client'

import { Menu, X } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { useEffect, useRef, useState, type ReactNode } from 'react'

export function Sidebar({ children }: { children: ReactNode }) {
  const path = usePathname()
  const [open, setOpen] = useState(false)
  const toggle = useRef<HTMLButtonElement>(null)
  useEffect(() => { setOpen(false) }, [path])
  return <aside data-open={open} onKeyDown={(e) => {
    if (open && e.key === 'Escape') {
      setOpen(false)
      toggle.current?.focus()
    }
  }}>
    <div className="bar">
      <Link href="/overview" onClick={() => setOpen(false)}>Overview</Link>
      <button type="button" ref={toggle} aria-expanded={open} aria-controls="sections" onClick={() => setOpen(!open)}>
        {open ? <X size={18} aria-hidden /> : <Menu size={18} aria-hidden />} Menu
      </button>
    </div>
    <div className="sections" id="sections" onClick={(e) => {
      if (e.target instanceof Element && e.target.closest('a')) setOpen(false)
    }}>{children}</div>
  </aside>
}
