import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, setToken } from '../api'

export default function TeacherLogin() {
  const [email, setEmail] = useState('professora@educode.local')
  const [password, setPassword] = useState('')
  const [err, setErr] = useState('')
  const nav = useNavigate()

  async function login(e: React.FormEvent) {
    e.preventDefault()
    try {
      const r = await api('/auth/login', { body: { email, password } })
      setToken('teacher', r.token)
      nav('/professor/painel')
    } catch (e: any) { setErr(e.message) }
  }

  return (
    <main className="center">
      <h1>Área do professor</h1>
      <form onSubmit={login} className="card col">
        <label>E-mail<input value={email} onChange={e => setEmail(e.target.value)} /></label>
        <label>Senha<input type="password" value={password} onChange={e => setPassword(e.target.value)} /></label>
        {err && <p className="error">{err}</p>}
        <button className="btn big">Entrar</button>
      </form>
    </main>
  )
}
