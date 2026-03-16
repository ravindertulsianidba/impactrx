import { create } from "zustand"
import { persist } from "zustand/middleware"
import { User } from "@/lib/types"

interface AuthState {
  user: User | null; accessToken: string | null; refreshToken: string | null
  setAuth: (user: User, at: string, rt: string) => void
  logout: () => void
}
export const useAuthStore = create<AuthState>()(persist((set) => ({
  user: null, accessToken: null, refreshToken: null,
  setAuth: (user, at, rt) => { localStorage.setItem("access_token", at); localStorage.setItem("refresh_token", rt); set({ user, accessToken: at, refreshToken: rt }) },
  logout: () => { localStorage.clear(); set({ user: null, accessToken: null, refreshToken: null }) },
}), { name: "impactrx-auth" }))
