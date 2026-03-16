"use client"
import { useEffect, useState } from "react"
import Link from "next/link"
import { initiativesApi } from "@/lib/api"
import { Initiative, STEP_LABELS } from "@/lib/types"

export default function DashboardPage() {
  const [initiatives, setInitiatives] = useState<Initiative[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => { initiativesApi.list().then(r => setInitiatives(r.data)).finally(() => setLoading(false)) }, [])

  const statusColor: Record<string, string> = {
    stopped:"bg-red-100 text-red-800", approved:"bg-green-100 text-green-800",
    paused:"bg-yellow-100 text-yellow-800",
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      <div className="flex items-center justify-between mb-6">
        <div><h1 className="text-2xl font-bold">Initiatives</h1>
          <p className="text-surface-500 text-sm mt-1">Each initiative runs the full 12-step governed workflow.</p></div>
        <Link href="/initiatives/new" className="btn-primary">+ New Initiative</Link>
      </div>
      {loading ? <div className="text-surface-400 py-10 text-center">Loading...</div> :
       initiatives.length === 0 ? (
        <div className="card p-12 text-center">
          <div className="text-4xl mb-4">◈</div>
          <div className="font-semibold text-lg mb-2">No initiatives yet</div>
          <p className="text-surface-500 text-sm mb-6">Start by defining a performance problem. The platform will guide you through the full 12-step process.</p>
          <Link href="/initiatives/new" className="btn-primary">Start your first initiative</Link>
        </div>
       ) : (
        <div className="space-y-3">
          {initiatives.map(i => (
            <Link key={i.id} href={`/initiatives/${i.id}`} className="card p-5 flex items-center justify-between hover:border-brand-400 transition-colors block">
              <div>
                <div className="font-semibold">{i.title}</div>
                <div className="text-sm text-surface-500 mt-1">
                  Step {i.current_step_number} of 12 · {STEP_LABELS[i.current_step] || i.current_step}
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="text-right hidden md:block">
                  <div className="text-xs text-surface-400 mb-1">{Math.round((i.current_step_number/12)*100)}%</div>
                  <div className="w-24 h-1.5 bg-surface-200 rounded-full overflow-hidden">
                    <div className="h-full bg-brand-500 rounded-full" style={{width:`${Math.round((i.current_step_number/12)*100)}%`}} />
                  </div>
                </div>
                <span className={`text-xs px-3 py-1 rounded-full font-medium ${statusColor[i.status] || "bg-brand-100 text-brand-700"}`}>
                  {i.status.replace("_"," ")}
                </span>
              </div>
            </Link>
          ))}
        </div>
       )}
    </div>
  )
}
