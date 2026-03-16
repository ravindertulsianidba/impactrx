"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { authApi } from "@/lib/api"
import { useAuthStore } from "@/store/auth"

export default function LoginPage() {
  const router = useRouter()
  const setAuth = useAuthStore((s) => s.setAuth)
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault(); setLoading(true); setError("")
    try {
      const res = await authApi.login(email, password)
      const { access_token, refresh_token } = res.data
      const me = await authApi.me()
      setAuth(me.data, access_token, refresh_token)
      router.push("/dashboard")
    } catch { setError("Invalid email or password.") } finally { setLoading(false) }
  }

  return (
    <div className="w-full max-w-md px-4">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-white">ImpactRx</h1>
        <p className="text-surface-300 mt-2 text-sm">Diagnose the gap. Design the solution. Deliver measurable impact.</p>
      </div>
      <div className="card p-8">
        <h2 className="text-xl font-semibold mb-6">Sign in</h2>
        {error && <div className="stop-banner mb-4 text-sm">{error}</div>}
        <form onSubmit={handleLogin} className="space-y-4">
          <div><label className="block text-sm font-medium mb-1">Email</label>
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} required
              className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" /></div>
          <div><label className="block text-sm font-medium mb-1">Password</label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} required
              className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" /></div>
          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>
        <p className="text-sm text-center mt-4 text-surface-500">No account? <a href="/register" className="text-brand-500 hover:underline">Register your organisation</a></p>
      </div>
    </div>
  )
}
