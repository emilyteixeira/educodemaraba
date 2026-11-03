import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

type Theme = 'light' | 'dark'
const KEY = 'educode_theme'

function readTheme(): Theme {
  try { return localStorage.getItem(KEY) === 'dark' ? 'dark' : 'light' } catch { return 'light' }
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(readTheme)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try { localStorage.setItem(KEY, theme) } catch { /* armazenamento indisponível */ }
  }, [theme])

  const dark = theme === 'dark'
  return (
    <button className="btn ghost small" aria-pressed={dark} aria-label={dark ? 'Ativar modo claro' : 'Ativar modo escuro'}
      onClick={() => setTheme(dark ? 'light' : 'dark')}>
      {dark ? '☀️ Claro' : '🌙 Escuro'}
    </button>
  )
}

export function TopBar() {
  return (
    <header className="topbar">
      <Link className="brand" to="/">EduCode Marabá</Link>
      <span className="spacer" />
      <ThemeToggle />
    </header>
  )
}
