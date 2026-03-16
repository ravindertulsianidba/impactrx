"use client"
import Link from "next/link"
import { usePathname, useRouter } from "next/navigation"
import { useAuthStore } from "@/store/auth"
import { useEffect } from "react"

const NAV = [
  { href:"/dashboard", icon:"◈", label:"Dashboard" },
  { href:"/workspaces", icon:"⬡", label:"Workspaces" },
]

export default function PlatformLayout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuthStore()
  const router = useRouter()
  const pathname = usePathname()

  useEffect(() => { if (!user) router.push("/login") }, [user])
  if (!user) return null

  return (
    <div className="flex min-h-screen bg-surface-50">
      <aside className="sidebar w-56 bg-surface-900 text-white flex flex-col flex-shrink-0">
        <div className="px-5 py-4 border-b border-surface-700">
          <div className="font-bold text-lg tracking-tight">ImpactRx</div>
          <div className="text-xs text-surface-400 mt-0.5 truncate">{user.full_name}</div>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-1">
          {NAV.map(({ href, icon, label }) => (
            <Link key={href} href={href} className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${pathname === href ? "bg-brand-600 text-white" : "text-surface-300 hover:bg-surface-800 hover:text-white"}`}>
              <span>{icon}</span><span>{label}</span>
            </Link>
          ))}
        </nav>
        <div className="px-3 py-4 border-t border-surface-700">
          <div className="px-3 py-1 mb-2">
            <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-brand-700 text-brand-200">{user.role.replace("_"," ")}</span>
          </div>
          <button onClick={() => { logout(); router.push("/login") }}
            className="w-full text-left px-3 py-2 rounded-lg text-sm text-surface-400 hover:bg-surface-800 hover:text-white transition-colors">
            Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-y-auto">{children}</main>
    </div>
  )
}
