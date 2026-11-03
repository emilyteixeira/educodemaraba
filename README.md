# EduCode Marabá

Plataforma de apoio ao ensino de Computação na rede pública, em duas frentes:

- **Professor:** planejador de aulas com sugestões de metodologia e recursos, e painel de acompanhamento da turma.
- **Aluno:** missões gamificadas com níveis adaptativos, dicas progressivas e ranking por trio. O aluno entra com o PIN da turma, sem cadastro.

> Prova de conceito (PoC). Mais detalhes em [`docs/PLANO_POC.md`](docs/PLANO_POC.md).

## Stack

React + TypeScript (Vite) · Python (FastAPI + SQLAlchemy) · SQLite

## Como rodar

```bash
# backend (porta 8000)
cd backend && pip install -r requirements.txt && uvicorn app.main:app --port 8000

# frontend (porta 5173)
cd frontend && npm install && npm run dev
```

Testes: `cd backend && pytest -q`

## Variáveis de ambiente

| Variável | Uso |
|---|---|
| `DATABASE_URL` | Banco SQL (padrão: `sqlite:///./educode.db`) |
| `JWT_SECRET` | Segredo para assinar os tokens (obrigatório em produção) |
| `ANTHROPIC_API_KEY` | Opcional: ativa as sugestões de IA no planejador; sem ela, o planejador usa regras |
| `CORS_ORIGINS` | Origens permitidas, separadas por vírgula |

## Deploy

```bash
JWT_SECRET=<valor-aleatório> docker compose up -d --build
```
