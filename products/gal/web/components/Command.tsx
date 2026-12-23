'use client'

import { Check, Copy } from 'lucide-react'
import { useState } from 'react'

/** A command to type, with a button that copies it. */
export function Command({ children }: { children: string }) {
  const [copied, setCopied] = useState(false)
  const copy = async () => {
    await navigator.clipboard.writeText(children)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }
  return <span className="command">
    <code>{children}</code>
    <button type="button" onClick={copy} aria-label={copied ? 'Copied' : `Copy: ${children}`}>{copied ? <Check size={16} aria-hidden /> : <Copy size={16} aria-hidden />}</button>
  </span>
}
