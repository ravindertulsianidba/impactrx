"use client"
import { useEffect, useState } from "react"
import { blueprintsApi, assetsApi, decisionsApi } from "@/lib/api"

export function TraceabilityView({ initiativeId }: { initiativeId: string }) {
  const [blueprint, setBlueprint] = useState<any>(null)
  const [assets, setAssets] = useState<any[]>([])
  const [decisions, setDecisions] = useState<any[]>([])

  useEffect(() => {
    blueprintsApi.getCurrent(initiativeId).then(r => setBlueprint(r.data)).catch(() => {})
    assetsApi.list(initiativeId).then(r => setAssets(r.data)).catch(() => {})
    decisionsApi.chain(initiativeId).then(r => setDecisions(r.data)).catch(() => {})
  }, [initiativeId])

  if (!blueprint) return <div className="text-surface-400 text-sm text-center py-8">Traceability available after blueprint is created.</div>

  const chain = [
    { step:"Business Problem", color:"bg-surface-800 text-white", content:<p className="text-sm">{blueprint.business_problem}</p> },
    { step:"Performance Gap", color:"bg-brand-700 text-white", content:<p className="text-sm">{blueprint.performance_gap}</p> },
    { step:"Business Metric", color:"bg-brand-600 text-white", content:<p className="text-sm">{blueprint.business_metric}</p> },
    { step:"Capability Requirements", color:"bg-blue-600 text-white", content:<ul className="space-y-1">{blueprint.capability_requirements?.map((cr: any, i: number) => <li key={i} className="text-sm">· {cr.capability}</li>)}</ul> },
    { step:"Intervention Strategy", color:"bg-purple-600 text-white", content:<div><div className="font-medium text-sm">{blueprint.intervention_strategy?.primary_type?.replace(/_/g," ")}</div><div className="text-xs opacity-80 mt-1">{blueprint.intervention_strategy?.rationale}</div></div> },
    { step:"Generated Assets", color:"bg-green-600 text-white", content: assets.length === 0 ? <p className="text-sm opacity-60">No assets yet</p> : <ul className="space-y-1">{assets.map((a: any, i: number) => <li key={i} className="text-sm">· {a.title}</li>)}</ul> },
    { step:"Measurement Indicators", color:"bg-teal-600 text-white", content:<ul className="space-y-1">{blueprint.measurement_signals?.performance_indicators?.slice(0,3).map((ind: string, i: number) => <li key={i} className="text-sm">· {ind}</li>)}</ul> },
  ]

  return (
    <div className="space-y-0">
      {chain.map((node, idx) => (
        <div key={idx} className="flex items-stretch">
          <div className="flex flex-col items-center mr-4">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 ${node.color}`}>{idx+1}</div>
            {idx < chain.length-1 && <div className="w-0.5 flex-1 bg-surface-200 my-1" style={{minHeight:"16px"}} />}
          </div>
          <div className="card p-4 mb-3 flex-1">
            <div className="text-xs font-semibold text-surface-500 uppercase tracking-wide mb-2">{node.step}</div>
            {node.content}
          </div>
        </div>
      ))}
    </div>
  )
}
