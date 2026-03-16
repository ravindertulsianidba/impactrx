"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { reviewsApi, auditApi } from "@/lib/api"
import { CheckpointReview } from "@/components/workflow/CheckpointReview"
import { AuditEvent } from "@/lib/types"

export default function ReviewPage() {
  const { id } = useParams<{ id: string }>()
  const [checkpoints, setCheckpoints] = useState<any[]>([])
  const [trail, setTrail] = useState<AuditEvent[]>([])
  const [tab, setTab] = useState<"checkpoints"|"audit">("checkpoints")
  const [loading, setLoading] = useState(true)

  const load = async () => {
    const [cpRes, auditRes] = await Promise.all([
      reviewsApi.list(id).catch(() => ({ data: [] })),
      auditApi.trail(id).catch(() => ({ data: [] })),
    ])
    setCheckpoints(cpRes.data)
    setTrail(auditRes.data)
    setLoading(false)
  }
  useEffect(() => { load() }, [id])

  const ACTION_COLOR: Record<string, string> = {
    approved:"bg-green-100 text-green-800", pending:"bg-yellow-100 text-yellow-800",
    rejected:"bg-red-100 text-red-800", paused:"bg-surface-100 text-surface-600",
    revision_requested:"bg-orange-100 text-orange-800",
  }

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <h1 className="text-2xl font-bold mb-6">Reviews & Audit Trail</h1>
      <div className="flex gap-2 mb-6">
        {(["checkpoints","audit"] as const).map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${tab === t ? "bg-brand-600 text-white" : "bg-surface-100 text-surface-600 hover:bg-surface-200"}`}>
            {t === "checkpoints" ? `Review Checkpoints (${checkpoints.length})` : `Audit Trail (${trail.length})`}
          </button>
        ))}
      </div>
      {tab === "checkpoints" && (
        checkpoints.length === 0 ? (
          <div className="card p-8 text-center text-surface-400">No review checkpoints reached yet.</div>
        ) : (
          <div className="space-y-4">
            {checkpoints.map(cp => (
              <div key={cp.id} className="card p-5">
                <div className="flex items-center justify-between mb-3">
                  <div className="font-medium text-sm">{cp.checkpoint_type.replace(/_/g," ")}</div>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${ACTION_COLOR[cp.action] || "bg-surface-100"}`}>{cp.action.replace(/_/g," ")}</span>
                </div>
                <div className="text-xs text-surface-400 mb-3">{new Date(cp.created_at).toLocaleString()}</div>
                {cp.action === "pending" ? (
                  <CheckpointReview checkpoint={cp} onComplete={load} />
                ) : cp.review_notes ? (
                  <p className="text-sm text-surface-600">{cp.review_notes}</p>
                ) : null}
              </div>
            ))}
          </div>
        )
      )}
      {tab === "audit" && (
        trail.length === 0 ? (
          <div className="card p-8 text-center text-surface-400">No audit events yet.</div>
        ) : (
          <div className="space-y-0">
            {trail.map((event, idx) => (
              <div key={event.id} className="flex items-start gap-3 pb-4">
                <div className="flex flex-col items-center">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 ${
                    event.event_type.includes("STOP") ? "bg-red-500 text-white" :
                    event.event_type.includes("COMPLETE") ? "bg-green-500 text-white" :
                    event.event_type.includes("REVIEW") ? "bg-amber-500 text-white" :
                    "bg-brand-100 text-brand-700"
                  }`}>{idx+1}</div>
                  {idx < trail.length-1 && <div className="w-0.5 h-4 bg-surface-200 mt-1" />}
                </div>
                <div className="card p-3 flex-1 text-sm">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-medium">{event.event_type.replace(/_/g," ")}</span>
                    <span className="text-xs text-surface-400">{new Date(event.created_at).toLocaleString()}</span>
                  </div>
                  {event.agent_name && <div className="text-xs text-brand-600">Agent: {event.agent_name}</div>}
                  {event.step && <div className="text-xs text-surface-400">Step: {event.step}</div>}
                </div>
              </div>
            ))}
          </div>
        )
      )}
    </div>
  )
}
