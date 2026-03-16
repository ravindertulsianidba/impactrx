"use client"
import { useEffect, useState } from "react"
import { api } from "@/lib/api"

export default function WorkspacesPage() {
  const [workspaces, setWorkspaces] = useState<any[]>([])
  const [name, setName] = useState("")
  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)

  const load = () => api.get("/workspaces/").then(r => setWorkspaces(r.data)).finally(() => setLoading(false))
  useEffect(() => { load() }, [])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault(); if (!name.trim()) return
    setCreating(true)
    await api.post("/workspaces/", { name }).catch(() => {})
    setName(""); await load(); setCreating(false)
  }

  return (
    <div className="max-w-2xl mx-auto px-6 py-8">
      <h1 className="text-2xl font-bold mb-6">Workspaces</h1>
      <form onSubmit={handleCreate} className="card p-4 mb-6 flex gap-3">
        <input value={name} onChange={e => setName(e.target.value)} placeholder="New workspace name"
          className="flex-1 border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" />
        <button type="submit" disabled={creating} className="btn-primary">{creating ? "Creating..." : "Create"}</button>
      </form>
      {loading ? <div className="text-surface-400 text-center py-8">Loading...</div> : (
        <div className="space-y-3">
          {workspaces.map((w: any) => (
            <div key={w.id} className="card p-4">
              <div className="font-semibold">{w.name}</div>
              {w.description && <div className="text-sm text-surface-500 mt-1">{w.description}</div>}
            </div>
          ))}
          {workspaces.length === 0 && <div className="card p-8 text-center text-surface-400">No workspaces yet.</div>}
        </div>
      )}
    </div>
  )
}
