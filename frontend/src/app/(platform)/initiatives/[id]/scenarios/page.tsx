"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { scenariosApi } from "@/lib/api"

export default function ScenariosPage() {
  const { id } = useParams<{ id: string }>()
  const [scenarios, setScenarios] = useState<any[]>([])
  const [selected, setSelected] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    scenariosApi.list(id)
      .then(r => { setScenarios(r.data); if (r.data.length > 0) setSelected(r.data[0]) })
      .catch(() => setError("Scenarios not yet available."))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>
  if (error) return <div className="max-w-4xl mx-auto px-6 py-8"><div className="stop-banner">{error}</div></div>

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <h1 className="text-2xl font-bold mb-6">Practice Scenarios</h1>
      <div className="flex gap-6">
        <div className="w-48 flex-shrink-0 space-y-2">
          {scenarios.map((s, i) => (
            <button key={s.scenario_id || i} onClick={() => setSelected(s)}
              className={`w-full text-left p-3 rounded-lg text-sm transition-colors ${selected?.scenario_id === s.scenario_id ? "bg-brand-600 text-white" : "card hover:border-brand-300"}`}>
              <div className="font-medium truncate">{s.title}</div>
              <div className={`text-xs mt-0.5 ${selected?.scenario_id === s.scenario_id ? "text-brand-200" : "text-surface-400"}`}>{s.difficulty}</div>
            </button>
          ))}
        </div>
        {selected && (
          <div className="flex-1 space-y-4">
            <div className="card p-5">
              <div className="flex items-center gap-2 mb-3">
                <h2 className="text-lg font-bold">{selected.title}</h2>
                <span className="text-xs px-2 py-0.5 rounded-full bg-surface-100 text-surface-600">{selected.difficulty}</span>
              </div>
              <div className="text-xs text-surface-500 uppercase tracking-wide mb-1">Scenario Context</div>
              <p className="text-sm mb-3">{selected.context}</p>
              <div className="text-xs text-surface-500 uppercase tracking-wide mb-1">Learner Role</div>
              <p className="text-sm">{selected.role_perspective}</p>
            </div>
            {selected.decision_points?.map((dp: any, i: number) => (
              <div key={dp.point_id || i} className="card p-5">
                <div className="text-xs font-semibold text-surface-400 uppercase tracking-wide mb-2">Decision Point {i+1}</div>
                <p className="font-medium text-sm mb-3">{dp.situation}</p>
                <div className="text-xs text-surface-500 mb-2">Decision required: {dp.decision_required}</div>
                <div className="space-y-2 mb-3">
                  {dp.options?.map((opt: string, j: number) => (
                    <div key={j} className={`p-2 rounded text-sm border ${opt === dp.correct_approach ? "border-green-300 bg-green-50" : "border-surface-200"}`}>
                      {opt === dp.correct_approach && <span className="text-green-600 font-medium text-xs mr-1">✓</span>}{opt}
                    </div>
                  ))}
                </div>
                <div className="bg-blue-50 border border-blue-200 rounded p-3 text-xs text-blue-800">
                  <span className="font-semibold">Feedback rationale: </span>{dp.feedback_rationale}
                </div>
                <div className="bg-red-50 border border-red-200 rounded p-3 text-xs text-red-800 mt-2">
                  <span className="font-semibold">Consequence of error: </span>{dp.consequence_of_error}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
