"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { authApi } from "@/lib/api"
import { useAuthStore } from "@/store/auth"

export default function RegisterPage() {
  const router = useRouter()
  const setAuth = useAuthStore((s) => s.setAuth)
  const [form, setForm] = useState({ email:"", password:"", full_name:"", organisation_name:"" })
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault(); setLoading(true); setError("")
    try {
      const res = await authApi.register(form)
      const { access_token, refresh_token } = res.data
      const me = await authApi.me()
      setAuth(me.data, access_token, refresh_token)
      router.push("/dashboard")
    } catch (err: any) {
      setError(err.response?.data?.detail || "Registration failed.")
    } finally { setLoading(false) }
  }

  return (
    <div className="w-full max-w-md px-4">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-white">ImpactRx</h1>
        <p className="text-surface-300 mt-2 text-sm">Create your organisation account</p>
      </div>
      <div className="card p-8">
        <h2 className="text-xl font-semibold mb-6">Register</h2>
        {error && <div className="stop-banner mb-4 text-sm">{error}</div>}
        <form onSubmit={handleRegister} className="space-y-4">
          {[["Organisation name","organisation_name","text"],["Full name","full_name","text"],["Email","email","email"],["Password","password","password"]].map(([label, key, type]) => (
            <div key={key}><label className="block text-sm font-medium mb-1">{label}</label>
              <input type={type} value={(form as any)[key]} onChange={e => setForm({ ...form, [key]: e.target.value })} required
                className="w-full border border-surface-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500" /></div>
          ))}
          <button type="submit" disabled={loading} className="btn-primary w-full">{loading ? "Creating account..." : "Create account"}</button>
        </form>
        <p className="text-sm text-center mt-4 text-surface-500">Already have an account? <a href="/login" className="text-brand-500 hover:underline">Sign in</a></p>
      </div>
    </div>
  )
}
