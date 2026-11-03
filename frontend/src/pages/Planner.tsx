import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { api, getToken } from '../api'

type Plan = { metodologia: string; justificativa: string; roteiro: { minutos: number; atividade: string }[]; recursos: string[]; adaptacao_por_nivel: Record<string, string>; alertas: string[] }

const RES = [['lab_ubuntu', 'Lab Ubuntu'], ['celulares', 'Celulares'], ['internet', 'Internet estável'], ['projetor', 'Projetor']] as const

export default function Planner() {
  const [tema, setTema] = useState('Algoritmos e sequência')
  const [duracao, setDuracao] = useState(120)
  const [alunos, setAlunos] = useState(30)
  const [hetero, setHetero] = useState(true)
  const [rec, setRec] = useState<Record<string, boolean>>({ lab_ubuntu: true, celulares: true, internet: false, projetor: false })
  const [out, setOut] = useState<{ source: string; plan: Plan }>()
  const [loading, setLoading] = useState(false)

  if (!getToken('teacher')) return <Navigate to="/professor" />

  async function gerar() {
    setLoading(true)
    try {
      setOut(await api('/planner', { role: 'teacher', body: { tema, duracao_min: duracao, num_alunos: alunos, niveis_heterogeneos: hetero, recursos: rec } }))
    } finally { setLoading(false) }
  }

  return (
    <main className="wide">
      <nav className="row between"><h1>Planejador de aula</h1><Link className="btn alt" to="/professor/painel">← Painel</Link></nav>
      <section className="card col">
        <label>Tema<input value={tema} onChange={e => setTema(e.target.value)} /></label>
        <div className="row">
          <label>Duração (min)<input type="number" value={duracao} onChange={e => setDuracao(+e.target.value)} /></label>
          <label>Nº de alunos<input type="number" value={alunos} onChange={e => setAlunos(+e.target.value)} /></label>
          <label className="chk"><input type="checkbox" checked={hetero} onChange={e => setHetero(e.target.checked)} /> Níveis heterogêneos</label>
        </div>
        <div className="row">
          {RES.map(([k, l]) => (
            <label key={k} className="chk"><input type="checkbox" checked={rec[k]} onChange={e => setRec({ ...rec, [k]: e.target.checked })} /> {l}</label>
          ))}
        </div>
        <button className="btn big" onClick={gerar} disabled={loading}>{loading ? 'Gerando…' : 'Sugerir metodologia'}</button>
      </section>

      {out && (
        <section className="card">
          <p className="muted small">Fonte: {out.source === 'llm' ? 'IA generativa' : 'catálogo por regras (offline)'} · Revise antes de usar</p>
          <h2>{out.plan.metodologia}</h2>
          <p>{out.plan.justificativa}</p>
          <h3>Roteiro</h3>
          <ol>{out.plan.roteiro.map((b, i) => <li key={i}><b>{b.minutos} min</b> — {b.atividade}</li>)}</ol>
          <h3>Recursos</h3>
          <ul>{out.plan.recursos.map(r => <li key={r}>{r}</li>)}</ul>
          <h3>Adaptação por nível</h3>
          <ul>{Object.entries(out.plan.adaptacao_por_nivel).map(([k, v]) => <li key={k}><b>{k.replace('_', ' ')}:</b> {v}</li>)}</ul>
          {out.plan.alertas.length > 0 && <><h3>Alertas</h3><ul>{out.plan.alertas.map(a => <li key={a}>⚠️ {a}</li>)}</ul></>}
        </section>
      )}
    </main>
  )
}
