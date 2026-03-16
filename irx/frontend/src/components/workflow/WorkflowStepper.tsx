"use client"
import { STEP_LABELS, CHECKPOINT_STEPS } from "@/lib/types"

const STEPS = [
  "step_01_intake","step_02_diagnosis","step_03_capability_mapping","step_04_blueprint",
  "step_05_system_design","step_06_scenario_design","step_07_asset_generation","step_08_visual_design",
  "step_09_measurement","step_10_governance","step_11_quality_assurance","step_12_human_review",
]

export function WorkflowStepper({ currentStep, isStopped }: { currentStep: string; isStopped?: boolean }) {
  const currentIdx = STEPS.indexOf(currentStep)
  return (
    <div className="card p-4 mb-6 overflow-x-auto">
      <div className="flex items-center gap-0 min-w-max">
        {STEPS.map((step, idx) => {
          const done = idx < currentIdx
          const active = idx === currentIdx
          const isCP = CHECKPOINT_STEPS.has(step)
          return (
            <div key={step} className="flex items-center">
              <div className="flex flex-col items-center">
                <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${
                  isStopped && active ? "bg-red-500 text-white" :
                  done ? "bg-brand-500 text-white" :
                  active ? "bg-brand-600 text-white ring-2 ring-brand-300" :
                  "bg-surface-200 text-surface-500"
                }`}>
                  {isStopped && active ? "✕" : done ? "✓" : idx+1}
                </div>
                {isCP && <div className="text-xs text-amber-500 mt-0.5">●</div>}
              </div>
              {idx < STEPS.length-1 && (
                <div className={`h-0.5 w-6 mx-0.5 ${done ? "bg-brand-400" : "bg-surface-200"}`} />
              )}
            </div>
          )
        })}
      </div>
      <div className="mt-2 text-xs text-surface-400">● = human review checkpoint required</div>
    </div>
  )
}
