import type { Metadata } from 'next'
import Link from 'next/link'
import { Command } from '@/components/Command'
import { Unavailable } from '@/components/Unavailable'
import { day, getComputers } from '@/lib/api'

export const metadata: Metadata = { title: 'Computers' }
export const dynamic = 'force-dynamic'

export default async function Computers() {
  const computers = await getComputers()
  return <>
    <h1>Computers</h1>
    <p className="muted">Your company&apos;s rules. Which computers follow the newest ones?</p>
    {!computers ? <Unavailable /> : computers.length === 0 ? <section className="card">
      <h2>One set of rules for all computers</h2>
      <p>Sign your rules once. Then each computer takes them, and says here which number it has.</p>
      <Command>gal sign company-rules.gal --as Acme --until 2027-03-01</Command>
      <Command>gal join ADDRESS --key KEY</Command>
      <Command>gal send</Command>
      <p className="muted"><Link href="/docs/company">How it works</Link></p>
    </section> : <div className="table" role="region" aria-label="Computers" tabIndex={0}>
      <table className="computers">
        <thead><tr><th scope="col">Computer</th><th scope="col">Up to date</th><th scope="col">Rules</th><th scope="col">Until</th><th scope="col">Agents</th><th scope="col">Sent</th></tr></thead>
        <tbody>
          {computers.map((one) => <tr key={one.id}>
            <th scope="row">{one.computer}</th>
            <td><span className="answer" data-answer={one.answer}>{one.answer}</span>{one.why && <small>{one.why}</small>}</td>
            <td>{one.name ? `${one.name}, number ${one.number}` : '—'}</td>
            <td>{one.until ? day(one.until) : '—'}</td>
            <td>{one.agents.join(', ') || '—'}</td>
            <td>{day(one.sent_at)}</td>
          </tr>)}
        </tbody>
      </table>
    </div>}
  </>
}
