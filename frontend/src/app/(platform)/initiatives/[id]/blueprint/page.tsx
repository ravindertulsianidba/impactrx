"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { blueprintsApi } from "@/lib/api"
import { PerformanceBlueprint } from "@/lib/types"

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card p-5 mb-4">
      <div className="text-xs font-semibold text-surface-400 uppercase tracking-widest mb-3">{title}</div>
      {children}
    </div>
  )
}

function Pill({ text, color = "bg-brand-100 text-brand-800" }: { text: string; color?: string }) {
  return <span className={`inline-block text-xs px-2 py-0.5 rounded-full font-medium mr-1 mb-1 ${color}`}>{text}</span>
}

export default function BlueprintPage() {
  const { id } = useParams<{ id: string }>()
  const [bp, setBp] = useState<PerformanceBlueprint | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    blueprintsApi.getCurrent(id)
      .then(r => setBp(r.data))
      .catch(() => setError("Blueprint not yet available. Advance through the blueprint step first."))
      .finally(() => setLoading(false))
  }, [id])

  const statusColor: Record<string, string> = {
    approved: "bg-green-100 text-green-800",
    draft: "bg-surface-100 text-surface-700",
    pending_review: "bg-yellow-100 text-yellow-800",
    rejected: "bg-red-100 text-red-800",
    revision_requested: "bg-orange-100 text-orange-800",
  }

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading blueprint...</div>
  if (error || !bp) return <div className="max-w-3xl mx-auto px-6 py-8"><div className="stop-banner">{error || "Blueprint not found."}</div></div>

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Performance Blueprint</h1>
          <div className="text-xs text-surface-400 mt-1 font-mono">{bp.blueprint_id} · v{bp.version_label}</div>
        </div>
        <span className={`text-xs px-3 py-1 rounded-full font-medium ${statusColor[bp.decision_status] || statusColor.draft}`}>
          {bp.decision_status.replace(/_/g, " ")}
        </span>
      </div>

      <Section title="Business Problem">
        <p className="text-sm">{bp.business_problem}</p>
      </Section>
      <Section title="Performance Gap & Business Metric">
        <p className="text-sm font-medium mb-1">{bp.performance_gap}</p>
        <p className="text-xs text-surface-500">Business metric: {bp.business_metric}</p>
      </Section>
      <Section title="Target Outcome">
        <p className="text-sm">{bp.target_outcome}</p>
      </Section>
      <Section title="Root Cause Analysis">
        <p className="text-sm">{bp.root_cause_analysis}</p>
      </Section>
      <Section title="Audience Summary">
        <p className="text-sm">{bp.audience_summary}</p>
      </Section>

      {bp.non_learning_factors?.length > 0 && (
        <Section title="Non-Learning Factors Identified">
          <div className="bg-amber-50 border border-amber-200 rounded p-3 mb-0">
            <p className="text-xs text-amber-700 mb-2 font-medium">These factors exist outside the scope of learning intervention and must be addressed separately:</p>
            <ul className="space-y-1">{bp.non_learning_factors.map((f, i) => <li key={i} className="text-sm text-amber-800">· {f}</li>)}</ul>
          </div>
        </Section>
      )}

      <Section title="Capability Requirements">
        <div className="space-y-3">
          {bp.capability_requirements?.map((cr, i) => (
            <div key={i} className="border border-surface-200 rounded-lg p-3">
              <div className="font-medium text-sm mb-1">{cr.capability}
                <span className={`ml-2 text-xs px-1.5 py-0.5 rounded ${cr.priority === "high" ? "bg-red-100 text-red-700" : "bg-surface-100 text-surface-600"}`}>{cr.priority}</span>
              </div>
              <div className="flex flex-wrap mt-1 mb-2">{cr.role_groups?.map((r, j) => <Pill key={j} text={r} />)}</div>
              <ul className="space-y-0.5">{cr.behaviours?.map((b, j) => <li key={j} className="text-xs text-surface-600">· {b}</li>)}</ul>
            </div>
          ))}
        </div>
      </Section>

      <Section title="Intervention Strategy">
        <div className="flex items-center gap-2 mb-2">
          <span className="bg-brand-600 text-white text-xs px-3 py-1 rounded-full font-medium">
            {bp.intervention_strategy?.primary_type?.replace(/_/g, " ")}
          </span>
        </div>
        <p className="text-sm mb-3">{bp.intervention_strategy?.rationale}</p>
        {bp.intervention_strategy?.alternatives_considered?.length > 0 && (
          <div>
            <div className="text-xs font-medium text-surface-500 mb-1">Alternatives considered & rejected:</div>
            <ul className="space-y-0.5">{bp.intervention_strategy.alternatives_considered.map((a, i) => <li key={i} className="text-xs text-surface-500">· {a}</li>)}</ul>
          </div>
        )}
      </Section>

      <Section title="Measurement Signals">
        <div className="grid grid-cols-3 gap-3">
          {[["Activity", bp.measurement_signals?.activity_indicators, "bg-surface-100"],
            ["Capability", bp.measurement_signals?.capability_indicators, "bg-brand-50"],
            ["Performance", bp.measurement_signals?.performance_indicators, "bg-green-50"]].map(([label, items, bg]) => (
            <div key={label as string} className={`rounded-lg p-3 ${bg}`}>
              <div className="text-xs font-semibold text-surface-600 mb-2">{label as string}</div>
              <ul className="space-y-1">{(items as string[] || []).map((item, i) => <li key={i} className="text-xs">· {item}</li>)}</ul>
            </div>
          ))}
        </div>
      </Section>

      <Section title="Governance">
        <div className="flex items-center gap-3 mb-2">
          <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${bp.governance?.risk_level === "high" ? "bg-red-100 text-red-700" : bp.governance?.risk_level === "low" ? "bg-green-100 text-green-700" : "bg-yellow-100 text-yellow-700"}`}>
            Risk: {bp.governance?.risk_level}
          </span>
          {bp.governance?.human_oversight_required && <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">Human oversight required</span>}
        </div>
        {bp.governance?.escalation_conditions?.length > 0 && (
          <ul className="space-y-1 mt-2">{bp.governance.escalation_conditions.map((e, i) => <li key={i} className="text-xs text-surface-600">⚑ {e}</li>)}</ul>
        )}
      </Section>
    </div>
  )
}
