import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api, setToken } from '../api'

const AVATARS = ['🧑‍🚀', '🦊', '🐢', '🦜', '🐆', '🤖']

export default function StudentJoin() {
  const [params] = useSearchParams()
  const [pin, setPin] = useState(params.get('pin') ?? '')
  const [nickname, setNickname] = useState('')
  const [avatar, setAvatar] = useState(AVATARS[0])
  const [err, setErr] = useState('')
  const nav = useNavigate()

  async function join(e: React.FormEvent) {
    e.preventDefault()
    setErr('')
    try {
      const r = await api('/join', { body: { pin, nickname, avatar } })
      setToken('student', r.token)
      nav('/aluno/jogo')
    } catch (e: any) { setErr(e.message) }
  }

  return (
    <main className="center">
      <h1>Entrar na aventura</h1>
      <form onSubmit={join} className="card col">
        <label>PIN da turma
          <input inputMode="numeric" maxLength={6} value={pin} onChange={e => setPin(e.target.value.replace(/\D/g, ''))} placeholder="000000" className="pin" />
        </label>
        <label>Seu apelido
          <input maxLength={20} value={nickname} onChange={e => setNickname(e.target.value)} placeholder="Ex.: Ana" />
        </label>
        <div className="avatars">
          {AVATARS.map(a => (
            <button type="button" key={a} className={a === avatar ? 'sel' : ''} onClick={() => setAvatar(a)}>{a}</button>
          ))}
        </div>
        {err && <p className="error">{err}</p>}
        <button className="btn big" disabled={pin.length !== 6 || nickname.trim().length < 2}>Começar!</button>
      </form>
      <p className="muted small">Não use seu nome completo.</p>
    </main>
  )
}
