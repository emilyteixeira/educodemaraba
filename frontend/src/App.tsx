import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import StudentJoin from './pages/StudentJoin'
import StudentGame from './pages/StudentGame'
import TeacherLogin from './pages/TeacherLogin'
import TeacherDashboard from './pages/TeacherDashboard'
import Planner from './pages/Planner'
import { TopBar } from './theme'

function Home() {
  return (
    <main className="center">
      <h1>EduCode Marabá</h1>
      <p className="muted">Aventuras do Edu · Planejador do professor</p>
      <div className="row">
        <Link className="btn big" to="/aluno">🎮 Sou aluno</Link>
        <Link className="btn big alt" to="/professor">👩‍🏫 Sou professor(a)</Link>
      </div>
      <p className="muted small">Em breve: aulas a distância e tutoria com professores (visão futura)</p>
    </main>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <TopBar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/aluno" element={<StudentJoin />} />
        <Route path="/aluno/jogo" element={<StudentGame />} />
        <Route path="/professor" element={<TeacherLogin />} />
        <Route path="/professor/painel" element={<TeacherDashboard />} />
        <Route path="/professor/planejador" element={<Planner />} />
      </Routes>
    </BrowserRouter>
  )
}
