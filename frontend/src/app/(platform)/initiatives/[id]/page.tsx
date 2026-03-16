"use client"
import { useEffect, useState, useCallback } from "react"
import { useParams, useRouter } from "next/navigation"
import Link from "next/link"
import { initiativesApi, workflowApi, reviewsApi } from "@/lib/api"
import { Initiative, STEP_LABELS, CHECKPOINT_STEPS } from "@/lib/types"
import { WorkflowStepper } from "@/components/workflow/WorkflowStepper"
import { StopConditionAlert } from "@/components/workflow/StopConditionAlert"
import { CheckpointReview } from "@/components/workflow/CheckpointReview"

export default function InitiativeHubPage() {
  const { id } = useParams<{ id: string }>()
  const [initiative, setInitiative] = useState<Initiative | null>(null)
  const [checkpoints, setCheckpoints] = useState<any[]>([])
  const [advancing, setAdvancing] = useState(false)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    try {
      const [iRes, cpRes] = await Promise.all([
        initiativesApi.get(id),
        reviewsApi.list(id).catch(() => ({ data: [] })),
      ])
      setInitiative(iRes.data)
      setCheckpoints(cpRes.data)
    } catch { setError("Failed to load initiative.") }
    finally { setLoading(false) }
  }, [id])

  useEffect(() => { load() }, [load])

  const handleAdvance = async () => {
    if (!initiative) return
    setAdvancing(true); setError("")
    try {
      await workflowApi.advance(id, initiative.title)
      await load()
    } catch (err: any) {
      const d = err.response?.data
      if (d?.stop_condition) setError(`Stop condition: ${d.reason}`)
      else setError(typeof d?.detail === "string" ? d.detail : JSON.stringify(d?.detail || "Workflow error."))
    } finally { setAdvancing(false) }
  }

  const pendingCP = checkpoints.find(c => c.action === "pending")
  const isAtCheckpoint = initiative && CHECKPOINT_STEPS.has(initiative.current_step)
  const isComplete = initiative?.status === "approved"

  const QUICK_LINKS = [
    { href:`/initiatives/${id}/blueprint`, label:"Blueprint", icon:"◈", available: ["blueprint_creation","system_design","scenario_generation","asset_generation","design_orchestration","measurement_design","governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/capability-system`, label:"Capability System", icon:"⬡", available: ["system_design","scenario_generation","asset_generation","design_orchestration","measurement_design","governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/scenarios`, label:"Scenarios", icon:"◎", available: ["scenario_generation","asset_generation","design_orchestration","measurement_design","governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/assets`, label:"Assets", icon:"▣", available: ["asset_generation","design_orchestration","measurement_design","governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/measurement`, label:"Measurement", icon:"◉", available: ["measurement_design","governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/governance`, label:"Governance", icon:"◫", available: ["governance_validation","quality_assurance","human_review","approved"] },
    { href:`/initiatives/${id}/review`, label:"Review & Audit", icon:"◷", available: [] },
    { href:`/initiatives/${id}/traceability`, label:"Traceability", icon:"⟳", available: ["blueprint_creation","system_design","scenario_generation","asset_generation","design_orchestration","measurement_design","governance_validation","quality_assurance","human_review","approved"] },
  ]

  if (loading) return <div className="flex items-center justify-center h-64"><div className="text-surface-400">Loading...</div></div>
  if (!initiative) return <div className="p-6"><div className="stop-banner">Initiative not found.</div></div>

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      <div className="mb-2">
        <a href="/dashboard" className="text-sm text-surface-400 hover:text-brand-500">← Dashboard</a>
      </div>
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">{initiative.title}</h1>
          <div className="text-sm text-surface-500 mt-1">
            Step {initiative.current_step_number} of 12 · {STEP_LABELS[initiative.current_step] || initiative.current_step}
          </div>
        </div>
        <span className={`text-xs px-3 py-1 rounded-full font-medium ${initiative.is_stopped ? "bg-red-100 text-red-800" : initiative.status === "approved" ? "bg-green-100 text-green-800" : "bg-brand-100 text-brand-700"}`}>
          {initiative.status.replace(/_/g, " ")}
        </span>
      </div>

      <WorkflowStepper currentStep={initiative.current_step} isStopped={initiative.is_stopped} />

      {initiative.is_stopped && initiative.stop_reason && (
        <StopConditionAlert reason={initiative.stop_reason} />
      )}
      {error && !initiative.is_stopped && (
        <div className="stop-banner mb-4 text-sm">{error}</div>
      )}

      {pendingCP && (
        <div className="card p-6 mb-6 border-amber-300 bg-amber-50">
          <div className="font-semibold text-amber-900 mb-1">⚑ Human Review Required</div>
          <p className="text-sm text-amber-800 mb-4">
            This step requires a qualified reviewer to approve before the workflow can continue.
            Checkpoint: <strong>{pendingCP.checkpoint_type.replace(/_/g," ")}</strong>
          </p>
          <CheckpointReview checkpoint={pendingCP} onComplete={load} />
        </div>
      )}

      {!initiative.is_stopped && !isComplete && !pendingCP && (
        <div className="card p-6 mb-6">
          <div className="font-semibold mb-1">Next Step: {STEP_LABELS[initiative.current_step]}</div>
          <p className="text-sm text-surface-500 mb-4">
            Click Advance to run the AI agent for this step. The agent will analyse all prior outputs and produce structured results.
          </p>
          <button onClick={handleAdvance} disabled={advancing} className="btn-primary">
            {advancing ? (
              <span className="flex items-center gap-2"><span className="animate-spin">⟳</span> Running {STEP_LABELS[initiative.current_step]}...</span>
            ) : `Advance → ${STEP_LABELS[initiative.current_step]}`}
          </button>
        </div>
      )}

      {isComplete && (
        <div className="card p-6 mb-6 bg-green-50 border-green-200">
          <div className="font-bold text-green-800 text-lg mb-1">✓ Initiative Approved</div>
          <p className="text-sm text-green-700">All 12 steps completed and approved. This initiative has passed quality assurance and final human review.</p>
        </div>
      )}

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {QUICK_LINKS.map(({ href, label, icon, available }) => {
          const enabled = available.length === 0 || available.includes(initiative.status)
          return enabled ? (
            <Link key={href} href={href} className="card p-4 hover:border-brand-400 transition-colors text-center">
              <div className="text-2xl mb-2">{icon}</div>
              <div className="text-sm font-medium">{label}</div>
            </Link>
          ) : (
            <div key={href} className="card p-4 opacity-40 text-center cursor-not-allowed">
              <div className="text-2xl mb-2">{icon}</div>
              <div className="text-sm font-medium text-surface-400">{label}</div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
