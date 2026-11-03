# EduCode Marabá — PoC

O núcleo do TCC: o **Planejador** (IA só para o professor) + o **Aventuras do Edu** (gamificação, com adaptação e tutor offline por regras).
O plano completo está em `docs/PLANO_POC.md`; o contexto para retomar o trabalho, em `docs/HANDOVER.md`.

## Rodar localmente
| Passo | Comando / valor |
|---|---|
| Backend | `cd backend && pip install -r requirements.txt && uvicorn app.main:app --port 8000` |
| Frontend | `cd frontend && npm install && npm run dev` → http://localhost:5173 |
| Testes | `cd backend && pytest -q` (9 testes) |
| Login demo | `professora@educode.local` / `educode123` |
| IA do Planejador | `ANTHROPIC_API_KEY=...` (opcional; sem a chave, usa o catálogo por regras) |

## Deploy (VPS Hostinger)
`JWT_SECRET=<aleatório> docker compose up -d --build` → nginx na porta 80 (TLS/HTTPS a configurar à parte).
