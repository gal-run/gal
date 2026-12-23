import type { Metadata } from 'next'
import { ChevronRight } from 'lucide-react'
import { Unavailable } from '@/components/Unavailable'
import { getSample, type Standard } from '@/lib/registry'

export const metadata: Metadata = { title: 'Configurations' }
export const dynamic = 'force-dynamic'

const STANDARDS = 'https://github.com/gal-run/gal/tree/main/research/agent-configuration/005-who-standardizes-what'

/** Question 005: the specification most agents support for this kind and the part it defines, or that there are only proposals. */
function Defined({ standards }: { standards: Standard[] }) {
  const [first] = standards
  return <p className="muted">
    <a href={STANDARDS}>Standard</a>: {first?.agents ? `${first.name}, supported by ${first.agents} of 27 agents. It defines: ${first.defines}.` : `none that an agent supports. Proposals: ${standards.length}.`}
  </p>
}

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
            <Defined standards={section.standards} />
            {section.items.map((item) => <div className="item" key={item.name}><p>{item.name}</p><pre>{item.content}</pre></div>)}
          </details>)}
        </div>)}
      </section>
    </>}
  </>
}
