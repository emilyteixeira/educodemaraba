type Role = 'teacher' | 'student'

const key = (r: Role) => `educode_${r}_token`
export const getToken = (r: Role) => sessionStorage.getItem(key(r))
export const setToken = (r: Role, t: string) => sessionStorage.setItem(key(r), t)
export const clearToken = (r: Role) => sessionStorage.removeItem(key(r))

export async function api<T = any>(path: string, opts: { method?: string; body?: unknown; role?: Role } = {}): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  const tok = opts.role ? getToken(opts.role) : null
  if (tok) headers.Authorization = `Bearer ${tok}`
  const res = await fetch(`/api${path}`, {
    method: opts.method ?? (opts.body ? 'POST' : 'GET'),
    headers,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : `Erro ${res.status}`)
  return data as T
}
