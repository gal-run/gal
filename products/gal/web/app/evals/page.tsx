import Link from 'next/link'
import { EvaluationSetup } from '@/components/EvaluationSetup'
import './evals.css'

export const metadata = { title: 'Evals' }

export default function Evals() {
  return <div className="evals">
    <h1>GAL Evals</h1>
    <p>Choose a rule and when to check it. Copy the plan into your project and run it there.
      This page never asks for a key, reads your files or contacts a model.</p>
    <EvaluationSetup />
    <p><Link href="/docs/eval">Read the guide to providers, automation and GAL Review</Link></p>
  </div>
}
