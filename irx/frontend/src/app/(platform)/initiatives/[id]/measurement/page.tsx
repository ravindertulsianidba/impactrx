"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { measurementApi } from "@/lib/api"

export default function MeasurementPage() {
  const { id } = useParams<{ id: string }>()
  const [plan, setPlan] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    measurementApi.getCurrent(id)
      .then(r => setPlan(r.data))
      .catch(() => setError("Measurement plan not yet available."))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>
  if (error || !plan) return <div className="max-w-3xl mx-auto px-6 py-8"><div className="stop-banner">{error || "Not available."}</div></div>

  const levels = [
    { label:"Level 1 — Activity Indicators", items: plan.activity_indicators, note:"Participation and completion. Not evidence of impact.", color:"bg-surface-50 border-surface-200" },
    { label:"Level 2 — Capability Indicators", items: plan.capability_indicators, note:"Judgement quality, task proficiency, behaviour change. Primary evidence.", color:"bg-brand-50 border-brand-200" },
    { label:"Level 3 — Performance Indicators", items: plan.performance_indicators, note:"Business metrics this capability change should influence.", color:"bg-green-50 border-green-200" },
  ]

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <h1 className="text-2xl font-bold mb-6">Impact Measurement Plan</h1>
      <div className="card p-4 bg-amber-50 border-amber-200 mb-6">
        <p className="text-sm text-amber-800">
          <strong>Measurement philosophy:</strong> This platform treats Level 2 (capability change) as the primary evidence of impact.
          Level 3 (business metrics) are reported as credible contribution, never causal attribution.
          Level 1 (activity completion) is not evidence of impact — it is operational data.
        </p>
      </div>
      <div className="space-y-4 mb-6">
        {levels.map(({ label, items, note, color }) => (
          <div key={label} className={`card p-5 border ${color}`}>
            <div className="font-semibold text-sm mb-1">{label}</div>
            <p className="text-xs text-surface-500 mb-3">{note}</p>
            <ul className="space-y-1">{(items || []).map((item: string, i: number) => <li key={i} className="text-sm">· {item}</li>)}</ul>
          </div>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="card p-4">
          <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-2">Collection Frequency</div>
          <p className="text-sm">{plan.collection_frequency}</p>
        </div>
        <div className="card p-4">
          <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-2">Measurement Timeline</div>
          <p className="text-sm">{plan.measurement_timeline || "Defined per initiative"}</p>
        </div>
      </div>
      {plan.baseline_requirements?.length > 0 && (
        <div className="card p-4 mt-4 border-red-200 bg-red-50">
          <div className="text-xs font-semibold text-red-700 uppercase tracking-wide mb-2">Baseline Required Before Launch</div>
          <ul className="space-y-1">{plan.baseline_requirements.map((b: string, i: number) => <li key={i} className="text-sm text-red-800">⚑ {b}</li>)}</ul>
        </div>
      )}
      {plan.reporting_narrative && (
        <div className="card p-4 mt-4">
          <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-2">Reporting Narrative</div>
          <p className="text-sm">{plan.reporting_narrative}</p>
        </div>
      )}
    </div>
  )
}
