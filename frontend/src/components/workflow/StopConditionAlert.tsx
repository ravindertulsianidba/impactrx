export function StopConditionAlert({ reason }: { reason: string }) {
  return (
    <div className="stop-banner mb-6">
      <div className="font-bold text-base mb-1">🛑 Workflow Stopped — Governance Enforcement</div>
      <p className="text-sm mb-2">This workflow has been halted by the platform. This is not an error — it is a mandatory stop condition.</p>
      <div className="bg-red-100 rounded p-3 text-sm font-medium">{reason}</div>
      <p className="text-xs mt-3 opacity-75">To continue, the root issue identified above must be resolved. The initiative must be revised and re-evaluated from the appropriate step.</p>
    </div>
  )
}
