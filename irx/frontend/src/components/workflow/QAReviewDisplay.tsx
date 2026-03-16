const DIMS = [
  { key:"decision_alignment", label:"Decision Quality", desc:"Problem correctly defined, intervention justified" },
  { key:"instructional_alignment", label:"Instructional Quality", desc:"Capability alignment, practice quality, transfer support" },
  { key:"design_quality", label:"Visual Design Quality", desc:"Text density, hierarchy, approved patterns" },
  { key:"measurement_alignment", label:"Measurement Quality", desc:"Linked to business performance, not just activity" },
  { key:"governance_alignment", label:"Governance Quality", desc:"Safe-use logic, escalation defined, ownership visible" },
]
const STATUS: Record<string, { badge: string; icon: string }> = {
  pass:{ badge:"badge-pass", icon:"✓" },
  needs_revision:{ badge:"badge-warn", icon:"△" },
  fail:{ badge:"badge-fail", icon:"✕" },
}

export function QAReviewDisplay({ review }: { review: Record<string, any> }) {
  const hasFail = DIMS.some(d => review[d.key] === "fail")
  const hasRevision = DIMS.some(d => review[d.key] === "needs_revision")
  return (
    <div className="space-y-4">
      <div className={`rounded-lg p-4 border text-sm font-medium ${hasFail ? "bg-red-50 border-red-200 text-red-800" : hasRevision ? "bg-yellow-50 border-yellow-200 text-yellow-800" : "bg-green-50 border-green-200 text-green-800"}`}>
        {hasFail ? "🛑 Quality Assurance Failed — outputs must not be published" : hasRevision ? "△ Revision Required before final approval" : "✓ Quality Assurance Passed — ready for human review"}
      </div>
      <div className="card divide-y divide-surface-100">
        {DIMS.map(({ key, label, desc }) => {
          const s = STATUS[review[key]] || STATUS.needs_revision
          return (
            <div key={key} className="p-4 flex items-start gap-4">
              <span className={`${s.badge} flex-shrink-0 mt-0.5`}>{s.icon} {review[key]?.replace("_"," ") || "—"}</span>
              <div><div className="font-medium text-sm">{label}</div><div className="text-xs text-surface-500 mt-0.5">{desc}</div></div>
            </div>
          )
        })}
      </div>
      {review.issues?.length > 0 && (
        <div className="card p-4 border-red-200 bg-red-50">
          <div className="font-semibold text-red-800 mb-2 text-sm">Issues Found</div>
          <ul className="space-y-1">{review.issues.map((i: string, idx: number) => <li key={idx} className="text-sm text-red-700">· {i}</li>)}</ul>
        </div>
      )}
      {review.recommended_actions?.length > 0 && (
        <div className="card p-4 border-amber-200 bg-amber-50">
          <div className="font-semibold text-amber-800 mb-2 text-sm">Recommended Actions</div>
          <ul className="space-y-1">{review.recommended_actions.map((a: string, idx: number) => <li key={idx} className="text-sm text-amber-700">→ {a}</li>)}</ul>
        </div>
      )}
    </div>
  )
}
