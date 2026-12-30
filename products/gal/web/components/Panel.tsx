'use client'

import { useEffect, useRef } from 'react'

/** Keep the explanation in view when a selection arrives below a long report header. */
export function Panel({ of, children }: { of: string; children: React.ReactNode }) {
  const panel = useRef<HTMLElement>(null)
  useEffect(() => {
    const frame = requestAnimationFrame(() => {
      const el = panel.current
      if (!el) return
      const { top } = (el.querySelector('h3') ?? el).getBoundingClientRect()
      if (top < 0 || top >= innerHeight / 2 || matchMedia('(max-width: 1100px)').matches) {
        el.scrollIntoView({ block: 'start' })
      }
    })
    return () => cancelAnimationFrame(frame)
  }, [of])
  return <aside ref={panel} className="card panel">{children}</aside>
}
