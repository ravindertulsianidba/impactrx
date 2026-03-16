"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { initiativesApi } from "@/lib/api"

export default function NewInitiativePage() {
  const router = useRouter()
  const [title, setTitle] = useState("")
  const [problem, setProblem] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim() || !problem.trim()) { setError("Both fields are required."); return }
    setLoading(true); setError("")
    try {
      const res = await initiativesApi.create({ title, problem_statement: problem })
      router.push(`/initiatives/${res.data.id}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to create initiative.")
    } finally { setLoading(false) }
  }

  return (
    <div className="max-w-2xl mx-auto px-6 py-10">
      <div className="mb-8">
        <a href="/dashboard" className="text-sm text-surface-400 hover:text-brand-500">← Back to Dashboard</a>
        <h1 className="text-2xl font-bold mt-3">New Initiative</h1>
        <p className="text-surface-500 text-sm mt-1">
          Define the performance problem. The platform will guide you through a 12-step governed diagnostic and design process.
        </p>
      </div>
      <div className="card p-6 mb-6 bg-brand-50 border-brand-200">
        <div className="text-sm font-semibold text-brand-800 mb-2">Before you begin</div>
        <ul className="text-sm text-brand-700 space-y-1">
          <li>· Write the problem as a business observation — not a training request.</li>
          <li>· Include: what is happening, who is affected, what impact it is having.</li>
          <li>· Do NOT write "we need a course on X". Describe the gap, not the solution.</li>
          <li>· The DiagnosisAgent may determine this is not a learning problem. That is a valid and valuable outcome.</li>
        </ul>
      </div>
      {error && <div className="stop-banner mb-4 text-sm">{error}</div>}
      <form onSubmit={handleSubmit} className="card p-6 space-y-5">
        <div>
          <label className="block text-sm font-semibold mb-1">Initiative Title</label>
          <p className="text-xs text-surface-500 mb-2">A short, clear name for this initiative (e.g. "Q3 Sales Onboarding Performance Gap")</p>
          <input type="text" value={title} onChange={e => setTitle(e.target.value)} required
            placeholder="e.g. Customer Service Response Quality Initiative"
            className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" />
        </div>
        <div>
          <label className="block text-sm font-semibold mb-1">Problem Statement</label>
          <p className="text-xs text-surface-500 mb-2">
            Describe what is happening in business terms. Include observable evidence, affected roles, and business impact.
            Minimum 50 words recommended for accurate diagnosis.
          </p>
          <textarea value={problem} onChange={e => setProblem(e.target.value)} required rows={7}
            placeholder="e.g. Our customer service team (approximately 80 agents) is handling escalation calls incorrectly in roughly 34% of cases — up from 12% six months ago. Customers are requesting supervisor involvement unnecessarily, creating a 22-minute average handle time versus the 14-minute target. Team leads report agents are applying the wrong de-escalation framework and not using the approved decision tree. Three team leads have flagged this as a knowledge application problem, though we have not confirmed this independently..."
            className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 resize-none" />
          <div className="text-right text-xs text-surface-400 mt-1">{problem.split(/\s+/).filter(Boolean).length} words</div>
        </div>
        <div className="flex items-center gap-3 pt-2">
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? "Creating initiative..." : "Create Initiative & Begin Workflow"}
          </button>
          <button type="button" onClick={() => router.back()} className="btn-secondary">Cancel</button>
        </div>
      </form>
    </div>
  )
}
