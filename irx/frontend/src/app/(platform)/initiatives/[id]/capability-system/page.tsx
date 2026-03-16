"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { capabilitySystemsApi } from "@/lib/api"

const TYPE_COLORS: Record<string, string> = {
  foundation:"bg-blue-100 text-blue-800", practice:"bg-purple-100 text-purple-800",
  reference:"bg-surface-100 text-surface-700", reflection:"bg-teal-100 text-teal-800",
  assessment:"bg-orange-100 text-orange-800", coaching:"bg-pink-100 text-pink-800",
}
const CTX_COLORS: Record<string, string> = {
  pre_work:"bg-surface-100", in_session:"bg-brand-50",
  post_session:"bg-green-50", on_the_job:"bg-amber-50", just_in_time:"bg-purple-50",
}

export default function CapabilitySystemPage() {
  const { id } = useParams<{ id: string }>()
  const [sys, setSys] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    capabilitySystemsApi.getCurrent(id)
      .then(r => setSys(r.data))
      .catch(() => setError("Capability system not yet available."))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>
  if (error || !sys) return <div className="max-w-3xl mx-auto px-6 py-8"><div className="stop-banner">{error || "Not available."}</div></div>

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <h1 className="text-2xl font-bold mb-1">{sys.system_title}</h1>
      <p className="text-sm text-surface-500 mb-2">{sys.system_rationale}</p>
      <div className="flex gap-3 text-sm text-surface-500 mb-6">
        <span>Total duration: <strong>{sys.total_duration}</strong></span>
        <span>·</span>
        <span>{sys.components?.length} components</span>
      </div>
      {sys.why_not_a_course && (
        <div className="card p-4 bg-amber-50 border-amber-200 mb-6">
          <div className="text-xs font-semibold text-amber-700 uppercase tracking-wide mb-1">Why this is not a course</div>
          <p className="text-sm text-amber-800">{sys.why_not_a_course}</p>
        </div>
      )}
      <div className="space-y-3 mb-6">
        {sys.components?.sort((a: any, b: any) => a.sequence_number - b.sequence_number).map((c: any) => (
          <div key={c.component_id} className={`card p-4 ${CTX_COLORS[c.delivery_context] || ""}`}>
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold text-surface-400 w-5">{c.sequence_number}</span>
                <span className="font-medium text-sm">{c.title}</span>
              </div>
              <div className="flex gap-2 flex-shrink-0">
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${TYPE_COLORS[c.component_type] || "bg-surface-100"}`}>{c.component_type}</span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-surface-100 text-surface-600">{c.delivery_context?.replace(/_/g," ")}</span>
              </div>
            </div>
            <p className="text-xs text-surface-600 mb-2 ml-7">{c.design_rationale}</p>
            <div className="ml-7 flex items-center gap-4 text-xs text-surface-400">
              <span>⏱ {c.estimated_duration}</span>
              <span>✓ {c.success_criteria}</span>
            </div>
          </div>
        ))}
      </div>
      {sys.what_was_not_built?.length > 0 && (
        <div className="card p-4 border-surface-200">
          <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-2">What was intentionally not built</div>
          <ul className="space-y-1">{sys.what_was_not_built.map((w: string, i: number) => <li key={i} className="text-sm text-surface-600">· {w}</li>)}</ul>
        </div>
      )}
    </div>
  )
}
