"use client"
import { useParams } from "next/navigation"
import { TraceabilityView } from "@/components/blueprint/TraceabilityView"

export default function TraceabilityPage() {
  const { id } = useParams<{ id: string }>()
  return (
    <div className="max-w-2xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <h1 className="text-2xl font-bold mb-2">Decision Traceability</h1>
      <p className="text-sm text-surface-500 mb-6">
        Every asset traces back to the blueprint. Every blueprint decision traces to a diagnosed problem.
        This chain is the governance record of how and why this initiative was designed.
      </p>
      <TraceabilityView initiativeId={id} />
    </div>
  )
}
