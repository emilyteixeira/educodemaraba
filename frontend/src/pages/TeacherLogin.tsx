import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, setToken } from '../api'

const AVENTURAS_URL = 'https://aventuras.educodemaraba.com.br'

export default function TeacherLogin() {
  const [email, setEmail] = useState('professora@educode.local')
  const [password, setPassword] = useState('')
  const [err, setErr] = useState('')
  const [showToast, setShowToast] = useState(true)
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
      {showToast && (
        <div className="toast" role="status">
          <span>🎮 Conheça o <a href={AVENTURAS_URL} target="_blank" rel="noopener noreferrer">Aventuras do Edu</a></span>
          <button className="close" aria-label="Fechar aviso" onClick={() => setShowToast(false)}>×</button>
        </div>
      )}
    </main>
  )
}
