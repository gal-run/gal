import type { Metadata } from 'next'
import { ChevronRight } from 'lucide-react'
import { Unavailable } from '@/components/Unavailable'
import { getSample } from '@/lib/registry'

export const metadata: Metadata = { title: 'Configurations' }
export const dynamic = 'force-dynamic'

export default async function Configurations() {
  const configuration = await getSample()
  return <>
    <h1>Configurations</h1>
    {!configuration ? <Unavailable /> : <>
      <p className="muted">Sample data. {configuration.organization} is an invented organization.</p>
      <section className="card" aria-label={configuration.name}>
        <h2>{configuration.name}</h2>
        {configuration.groups.map((group) => <div key={group.half} data-half={group.half}>
          <h3><b>{group.title}</b> · {group.meaning}</h3>
          {group.sections.map((section) => <details key={section.kind}>
            <summary><ChevronRight size={16} aria-hidden /> {section.label} <span className="count">{section.items.length}</span> <span className="part">{section.effects.join(' or ')} · {section.trigger || 'trigger not stated'}</span></summary>
            {section.items.map((item) => <div className="item" key={item.name}><p>{item.name}</p><pre>{item.content}</pre></div>)}
          </details>)}
        </div>)}
      </section>
    </>}
  </>
}
