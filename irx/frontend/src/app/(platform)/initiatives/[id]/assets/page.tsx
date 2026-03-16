"use client"
import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import { assetsApi } from "@/lib/api"

const TYPE_ICONS: Record<string, string> = {
  scenario_case:"◎", decision_guide:"◈", job_aid:"▣",
  assessment:"◷", facilitator_guide:"◫", reference_card:"◉",
  reflection_prompt:"⬡", coaching_guide:"⟳",
}
const QA_BADGE: Record<string, string> = {
  pass:"badge-pass", pending:"badge-warn", fail:"badge-fail",
}

export default function AssetsPage() {
  const { id } = useParams<{ id: string }>()
  const [assets, setAssets] = useState<any[]>([])
  const [selected, setSelected] = useState<any>(null)
  const [filter, setFilter] = useState("all")
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    assetsApi.list(id)
      .then(r => { setAssets(r.data); if (r.data.length > 0) setSelected(r.data[0]) })
      .catch(() => setError("Assets not yet available."))
      .finally(() => setLoading(false))
  }, [id])

  const types = ["all", ...Array.from(new Set(assets.map((a: any) => a.asset_type)))]
  const filtered = filter === "all" ? assets : assets.filter((a: any) => a.asset_type === filter)

  if (loading) return <div className="flex items-center justify-center h-64 text-surface-400">Loading...</div>
  if (error) return <div className="max-w-4xl mx-auto px-6 py-8"><div className="stop-banner">{error}</div></div>

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">
      <div className="mb-2"><a href={`/initiatives/${id}`} className="text-sm text-surface-400 hover:text-brand-500">← Initiative Hub</a></div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Generated Assets</h1>
        <div className="flex gap-2 flex-wrap">
          {types.map(t => (
            <button key={t} onClick={() => setFilter(t)}
              className={`text-xs px-3 py-1 rounded-full font-medium transition-colors ${filter === t ? "bg-brand-600 text-white" : "bg-surface-100 text-surface-600 hover:bg-surface-200"}`}>
              {t.replace(/_/g, " ")}
            </button>
          ))}
        </div>
      </div>
      <div className="flex gap-6">
        <div className="w-56 flex-shrink-0 space-y-2 overflow-y-auto max-h-[70vh]">
          {filtered.map((a: any, i: number) => (
            <button key={a.asset_id || i} onClick={() => setSelected(a)}
              className={`w-full text-left p-3 rounded-lg text-sm transition-colors ${selected?.asset_id === a.asset_id ? "bg-brand-600 text-white" : "card hover:border-brand-300"}`}>
              <div className="flex items-center gap-2 mb-1">
                <span>{TYPE_ICONS[a.asset_type] || "▣"}</span>
                <span className="font-medium truncate text-xs">{a.asset_type?.replace(/_/g," ")}</span>
              </div>
              <div className="font-medium text-xs truncate">{a.title}</div>
            </button>
          ))}
        </div>
        {selected && (
          <div className="flex-1">
            <div className="card p-6">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h2 className="text-xl font-bold">{selected.title}</h2>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-xs text-surface-400">{selected.asset_type?.replace(/_/g," ")}</span>
                    {selected.qa_status && <span className={`${QA_BADGE[selected.qa_status] || "badge-warn"} text-xs`}>QA: {selected.qa_status}</span>}
                    {selected.design_applied && <span className="badge-pass text-xs">Design Applied</span>}
                  </div>
                </div>
                <div className="text-right text-xs text-surface-400">
                  {selected.word_count > 0 && <div>{selected.word_count} words</div>}
                  {selected.reading_level && <div>{selected.reading_level}</div>}
                </div>
              </div>
              {selected.capabilities_addressed?.length > 0 && (
                <div className="mb-4">
                  <div className="text-xs font-medium text-surface-500 mb-1">Capabilities addressed:</div>
                  <div className="flex flex-wrap gap-1">
                    {selected.capabilities_addressed.map((c: string, i: number) => (
                      <span key={i} className="text-xs px-2 py-0.5 rounded-full bg-brand-100 text-brand-700">{c}</span>
                    ))}
                  </div>
                </div>
              )}
              <div className="prose prose-sm max-w-none">
                <div className="whitespace-pre-wrap text-sm leading-relaxed border border-surface-100 rounded-lg p-4 bg-surface-50 max-h-[50vh] overflow-y-auto">
                  {selected.content}
                </div>
              </div>
              {selected.design_spec && (
                <div className="mt-4 p-3 bg-surface-50 rounded text-xs text-surface-600">
                  <span className="font-medium">Design: </span>
                  {selected.design_spec.visual_pattern} · {selected.design_spec.text_density} density · Level {selected.design_spec.hierarchy_level}
                  {selected.design_spec.approved_pattern ? " · ✓ Approved pattern" : " · △ Review pattern"}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
