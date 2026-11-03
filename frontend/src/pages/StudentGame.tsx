import { useEffect, useState, useCallback } from 'react'
import { Navigate } from 'react-router-dom'
import { api, getToken } from '../api'

type Me = { nickname: string; avatar: string; level: number; xp: number; trio: string; classroom_id: number }
type Next = { done: boolean; mission?: { title: string; concept: string; story: string; order: number }; question?: { id: number; prompt: string; options: string[]; level: number } }
type Result = { correct: boolean; xp_gained: number; feedback: string; level: number; level_change: number }

export default function StudentGame() {
  const [me, setMe] = useState<Me>()
  const [next, setNext] = useState<Next>()
  const [hints, setHints] = useState<string[]>([])
  const [result, setResult] = useState<Result>()
  const [chosen, setChosen] = useState<number>()
  const [ranking, setRanking] = useState<{ trio: string; xp: number }[]>([])

  const load = useCallback(async () => {
    const m = await api<Me>('/student/me', { role: 'student' })
    setMe(m)
    setNext(await api<Next>('/student/next', { role: 'student' }))
    setRanking(await api(`/classrooms/${m.classroom_id}/ranking`, { role: 'student' }))
    setHints([]); setResult(undefined); setChosen(undefined)
  }, [])

  useEffect(() => { load().catch(() => {}) }, [load])

  if (!getToken('student')) return <Navigate to="/aluno" />
  if (!me || !next) return <main className="center">Carregando…</main>

  async function askHint() {
    const r = await api('/student/hint', { role: 'student', body: { question_id: next!.question!.id, n: hints.length + 1 } })
    setHints([...hints, r.hint])
  }

  async function answer(i: number) {
    setChosen(i)
    const r = await api<Result>('/student/answer', { role: 'student', body: { question_id: next!.question!.id, chosen: i, hints_used: hints.length } })
    setResult(r)
    setMe({ ...me!, xp: me!.xp + r.xp_gained, level: r.level })
  }

  return (
    <main className="game">
      <header className="hud">
        <span>{me.avatar} {me.nickname}</span>
        <span>⭐ {me.xp} XP</span>
        <span>Nível {me.level}</span>
        <span>👥 {me.trio}</span>
      </header>

      {next.done ? (
        <section className="card"><h2>🏆 Você concluiu a Era 1 no seu nível!</h2><p>Avise o(a) professor(a).</p></section>
      ) : (
        <section className="card">
          <p className="muted">Era 1 · Missão {next.mission!.order}: {next.mission!.title}</p>
          <p className="story">{next.mission!.story}</p>
          <h2>{next.question!.prompt}</h2>
          <div className="options">
            {next.question!.options.map((o, i) => (
              <button key={i} disabled={!!result}
                className={`opt ${result && i === chosen ? (result.correct ? 'ok' : 'bad') : ''}`}
                onClick={() => answer(i)}>{o}</button>
            ))}
          </div>

          {!result && hints.length < 3 && (
            <button className="btn alt" onClick={askHint}>💡 Pedir dica ({hints.length}/3) · −3 XP</button>
          )}
          {hints.map((h, i) => <p key={i} className="hint">Dica {i + 1}: {h}</p>)}

          {result && (
            <div className={`feedback ${result.correct ? 'ok' : 'bad'}`}>
              <p><b>{result.correct ? `✅ Acertou! +${result.xp_gained} XP` : '🤖 Edu diz:'}</b> {result.correct ? '' : result.feedback}</p>
              {result.level_change > 0 && <p>🚀 Subiu para o nível {result.level}!</p>}
              {result.level_change < 0 && <p>🧭 Vamos reforçar no nível {result.level}.</p>}
              <button className="btn" onClick={load}>{result.correct ? 'Próxima' : 'Tentar de novo'}</button>
            </div>
          )}
        </section>
      )}

      <aside className="card">
        <h3>Ranking dos trios</h3>
        <ol>{ranking.map(r => <li key={r.trio} className={r.trio === me.trio ? 'me' : ''}>{r.trio} — {r.xp} XP</li>)}</ol>
      </aside>
    </main>
  )
}
