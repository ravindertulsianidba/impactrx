import axios, { AxiosInstance } from "axios"

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"

function createClient(): AxiosInstance {
  const client = axios.create({ baseURL: BASE })
  client.interceptors.request.use((config) => {
    const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  })
  client.interceptors.response.use((r) => r, async (err) => {
    const orig = err.config
    if (err.response?.status === 401 && !orig._retry && typeof window !== "undefined") {
      const rt = localStorage.getItem("refresh_token")
      if (rt) {
        orig._retry = true
        try {
          const res = await axios.post(`${BASE}/auth/refresh`, { refresh_token: rt })
          localStorage.setItem("access_token", res.data.access_token)
          localStorage.setItem("refresh_token", res.data.refresh_token)
          orig.headers.Authorization = `Bearer ${res.data.access_token}`
          return client(orig)
        } catch { localStorage.clear(); window.location.href = "/login" }
      } else { localStorage.clear(); window.location.href = "/login" }
    }
    return Promise.reject(err)
  })
  return client
}

export const api = createClient()

export const authApi = {
  register: (d: { email: string; password: string; full_name: string; organisation_name: string }) => api.post("/auth/register", d),
  login: (email: string, password: string) => { const f = new FormData(); f.append("username", email); f.append("password", password); return api.post("/auth/login", f) },
  refresh: (rt: string) => api.post("/auth/refresh", { refresh_token: rt }),
  me: () => api.get("/auth/me"),
}
export const initiativesApi = {
  list: () => api.get("/initiatives/"),
  get: (id: string) => api.get(`/initiatives/${id}`),
  create: (d: { title: string; problem_statement: string; workspace_id?: string }) => api.post("/initiatives/", d),
}
export const workflowApi = {
  advance: (initiative_id: string, problem_statement = "") => api.post("/workflow/advance", { initiative_id, problem_statement }),
  status: (id: string) => api.get(`/workflow/status/${id}`),
}
export const blueprintsApi = { getCurrent: (id: string) => api.get(`/blueprints/${id}/current`), getHistory: (id: string) => api.get(`/blueprints/${id}/history`) }
export const assetsApi = { list: (id: string) => api.get(`/assets/${id}`) }
export const reviewsApi = {
  list: (id: string) => api.get(`/reviews/${id}`),
  submit: (d: { checkpoint_id: string; action: string; review_notes?: string }) => api.post("/reviews/submit", d),
}
export const auditApi = { trail: (id: string) => api.get(`/audit/${id}`) }
export const decisionsApi = { chain: (id: string) => api.get(`/decisions/${id}`) }
export const scenariosApi = { list: (id: string) => api.get(`/scenarios/${id}`) }
export const governanceApi = { getCurrent: (id: string) => api.get(`/governance/${id}/current`) }
export const measurementApi = { getCurrent: (id: string) => api.get(`/measurement/${id}/current`) }
export const capabilitySystemsApi = { getCurrent: (id: string) => api.get(`/capability-systems/${id}/current`) }
