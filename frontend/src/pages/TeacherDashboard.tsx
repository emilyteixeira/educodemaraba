import { useEffect, useState, useCallback } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { api, getToken } from '../api'

type Room = { id: number; name: string; grade: string; pin: string; students: number }
type Row = { id: number; nickname: string; avatar: string; trio: string; level: number; xp: number; attempts: number; accuracy: number | null; hints_avg: number | null; alerts: string[]; consent: boolean }

const REFRESH_MS = 10_000

export default function TeacherDashboard() {
  const [rooms, setRooms] = useState<Room[]>([])
  const [sel, setSel] = useState<number>()
  const [rows, setRows] = useState<Row[]>([])
  const [ranking, setRanking] = useState<{ trio: string; xp: number }[]>([])
  const [name, setName] = useState('6º ano A')

  const loadRooms = useCallback(async () => {
    const r = await api<Room[]>('/classrooms', { role: 'teacher' })
    setRooms(r)
    if (r.length && sel === undefined) setSel(r[r.length - 1].id)
  }, [sel])

  const loadRoom = useCallback(async () => {
    if (!sel) return
    setRows((await api(`/classrooms/${sel}/dashboard`, { role: 'teacher' })).students)
    setRanking(await api(`/classrooms/${sel}/ranking`, { role: 'teacher' }))
  }, [sel])

  useEffect(() => { loadRooms().catch(() => {}) }, [loadRooms])
  useEffect(() => {
    loadRoom().catch(() => {})
    const t = setInterval(() => loadRoom().catch(() => {}), REFRESH_MS)
    return () => clearInterval(t)
  }, [loadRoom])

  if (!getToken('teacher')) return <Navigate to="/professor" />

  async function create() {
    const r = await api('/classrooms', { role: 'teacher', body: { name, grade: '6º ano', trios: 10 } })
    setSel(r.id); loadRooms()
  }

  async function toggleConsent(r: Row) {
    await api(`/students/${r.id}/consent`, { role: 'teacher', method: 'PATCH', body: { consent: !r.consent } })
    loadRoom()
  }

  const room = rooms.find(r => r.id === sel)
  const joinUrl = room ? `${location.origin}/aluno?pin=${room.pin}` : ''

  return (
    <main className="wide">
      <nav className="row between">
        <h1>Painel da turma</h1>
        <Link className="btn alt" to="/professor/planejador">🧠 Planejador (IA)</Link>
      </nav>

      <section className="row">
        <select value={sel} onChange={e => setSel(Number(e.target.value))}>
          {rooms.map(r => <option key={r.id} value={r.id}>{r.name}</option>)}
        </select>
        <input value={name} onChange={e => setName(e.target.value)} />
        <button className="btn" onClick={create}>+ Nova turma</button>
      </section>

      {room && (
        <section className="card pinbox">
          <span>PIN</span><b className="pinbig">{room.pin}</b>
          <span className="muted small">Os alunos acessam: {joinUrl}</span>
        </section>
      )}

      <div className="grid2">
        <section className="card">
          <h3>Alunos ({rows.length})</h3>
          <table>
            <thead><tr><th>Aluno</th><th>Trio</th><th>Nível</th><th>XP</th><th>Acerto</th><th>Dicas/q</th><th>Alertas</th><th>TCLE</th></tr></thead>
            <tbody>
              {rows.map(r => (
                <tr key={r.id} className={r.alerts.length ? 'alert' : ''}>
                  <td>{r.avatar} {r.nickname}</td><td>{r.trio}</td><td>{r.level}</td><td>{r.xp}</td>
                  <td>{r.accuracy === null ? '–' : `${Math.round(r.accuracy * 100)}%`}</td>
                  <td>{r.hints_avg ?? '–'}</td>
                  <td>{r.alerts.join(' · ') || '–'}</td>
                  <td><input type="checkbox" checked={r.consent} onChange={() => toggleConsent(r)} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <aside className="card">
          <h3>Ranking por trio</h3>
          <ol>{ranking.map(r => <li key={r.trio}>{r.trio} — {r.xp} XP</li>)}</ol>
        </aside>
      </div>
    </main>
  )
}
