"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { governanceApi } from "@/lib/api"

export default function GovernancePage() {
  const { id } = useParams<{ id: string }>()
  const [gov, setGov] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    governanceApi.getCurrent(id)
      .then(r => setGov(r.data))
      .catch(() => setError("Governance plan not yet available."))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>
  if (error || !gov) return <div className="max-w-3xl mx-auto px-6 py-8"><div className="stop-banner">{error || "Not available."}</div></div>

  const riskColor = { high:"bg-red-100 border-red-300 text-red-800", medium:"bg-yellow-100 border-yellow-300 text-yellow-800", low:"bg-green-100 border-green-300 text-green-800" }
  const rc = gov.risk_level as keyof typeof riskColor

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <div className="flex items-center gap-3 mb-6">
        <h1 className="text-2xl font-bold">Governance Plan</h1>
        <span className={`text-sm px-3 py-1 rounded-full font-medium border ${riskColor[rc] || riskColor.medium}`}>
          {gov.risk_level?.toUpperCase()} RISK
        </span>
      </div>
      {gov.responsibility_map && (
        <div className="card p-5 mb-4">
          <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-3">Human-AI Responsibility Map</div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-xs font-medium text-green-700 mb-2">AI Permitted Tasks</div>
              <ul className="space-y-1">{gov.responsibility_map.ai_permitted_tasks?.map((t: string, i: number) => <li key={i} className="text-xs text-surface-700">· {t}</li>)}</ul>
            </div>
            <div>
              <div className="text-xs font-medium text-red-700 mb-2">Human Required Tasks</div>
              <ul className="space-y-1">{gov.responsibility_map.human_required_tasks?.map((t: string, i: number) => <li key={i} className="text-xs text-surface-700">· {t}</li>)}</ul>
            </div>
          </div>
          {gov.responsibility_map.prohibited_delegations?.length > 0 && (
            <div className="mt-3 p-3 bg-red-50 rounded">
              <div className="text-xs font-medium text-red-700 mb-1">Prohibited Delegations</div>
              <ul className="space-y-1">{gov.responsibility_map.prohibited_delegations.map((t: string, i: number) => <li key={i} className="text-xs text-red-800">✕ {t}</li>)}</ul>
            </div>
          )}
        </div>
      )}
      {[
        { title:"Approved Use Cases", items: gov.approved_use_cases, color:"bg-green-50 border-green-200" },
        { title:"Restricted Use Cases", items: gov.restricted_use_cases, color:"bg-red-50 border-red-200" },
        { title:"Escalation Triggers", items: gov.escalation_triggers, color:"bg-amber-50 border-amber-200" },
        { title:"Verification Requirements", items: gov.verification_requirements, color:"bg-blue-50 border-blue-200" },
        { title:"Compliance Notes", items: gov.compliance_notes, color:"bg-surface-50 border-surface-200" },
      ].filter(s => s.items?.length > 0).map(({ title, items, color }) => (
        <div key={title} className={`card p-4 mb-4 border ${color}`}>
          <div className="text-xs font-semibold text-surface-600 uppercase tracking-wide mb-2">{title}</div>
          <ul className="space-y-1">{items.map((item: string, i: number) => <li key={i} className="text-sm">· {item}</li>)}</ul>
        </div>
      ))}
    </div>
  )
}
