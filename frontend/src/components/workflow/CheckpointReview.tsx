"use client"
import { useState } from "react"
import { reviewsApi } from "@/lib/api"

interface ReviewCheckpoint {
  id: string; checkpoint_type: string; action: string; review_notes?: string; reviewed_at?: string; created_at: string
}

const ACTIONS = [
  { value:"approved", label:"Approve", color:"btn-primary", desc:"Outputs meet standard. Workflow advances." },
  { value:"revision_requested", label:"Request Revision", color:"btn-secondary", desc:"Outputs need changes before proceeding." },
  { value:"rejected", label:"Reject", color:"btn-danger", desc:"Fundamental issues. Initiative is stopped." },
  { value:"paused", label:"Pause", color:"btn-secondary", desc:"Place initiative on hold." },
]

export function CheckpointReview({ checkpoint, onComplete }: { checkpoint: ReviewCheckpoint; onComplete: () => void }) {
  const [action, setAction] = useState("")
  const [notes, setNotes] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState("")
  const isPending = checkpoint.action === "pending"

  const handleSubmit = async () => {
    if (!action) { setError("Select an action."); return }
    setSubmitting(true); setError("")
    try {
      await reviewsApi.submit({ checkpoint_id: checkpoint.id, action, review_notes: notes })
      onComplete()
    } catch (err: any) { setError(err.response?.data?.detail || "Submission failed.") }
    finally { setSubmitting(false) }
  }

  if (!isPending) return (
    <div className={`p-4 rounded-lg border text-sm ${checkpoint.action === "approved" ? "bg-green-50 border-green-200 text-green-800" : checkpoint.action === "rejected" ? "bg-red-50 border-red-200 text-red-800" : "bg-yellow-50 border-yellow-200 text-yellow-800"}`}>
      <div className="font-semibold mb-1">{checkpoint.action.replace("_"," ").toUpperCase()}</div>
      {checkpoint.review_notes && <p>{checkpoint.review_notes}</p>}
      {checkpoint.reviewed_at && <p className="text-xs opacity-60 mt-1">{new Date(checkpoint.reviewed_at).toLocaleString()}</p>}
    </div>
  )

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2">
        {ACTIONS.map(a => (
          <button key={a.value} onClick={() => setAction(a.value)}
            className={`p-3 text-left rounded-lg border-2 transition-colors text-sm ${action === a.value ? "border-brand-500 bg-brand-50" : "border-surface-200 hover:border-surface-300"}`}>
            <div className="font-semibold">{a.label}</div>
            <div className="text-xs text-surface-500 mt-0.5">{a.desc}</div>
          </button>
        ))}
      </div>
      <textarea value={notes} onChange={e => setNotes(e.target.value)} rows={3}
        placeholder="Review notes (required for rejection or revision requests)..."
        className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" />
      {error && <div className="stop-banner text-sm">{error}</div>}
      <button onClick={handleSubmit} disabled={submitting || !action} className="btn-primary w-full">
        {submitting ? "Submitting..." : "Submit Review"}
      </button>
    </div>
  )
}
