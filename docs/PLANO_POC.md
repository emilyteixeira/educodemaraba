# EduCode Marabá — Plano técnico da PoC

Versão 0.1

## 1. Objetivo da PoC
Mostrar que o núcleo do EduCode funciona em infraestrutura limitada (lab Ubuntu + celulares):
1. **Planejador (professor):** a IA generativa sugere metodologia e recursos para a aula.
2. **Aventuras do Edu (aluno):** missões gamificadas com **adaptação por nível e um tutor offline baseados em regras**, sem IA generativa para alunos.
3. **Painel (professor):** acompanhamento individual (nível, acertos, dicas, alertas) e ranking por trio.

## 2. Fora do escopo (visão futura, sem código)
- EaD completo, tutoria remota com professores reais, IA generativa para alunos.
- Ensino Médio e as demais séries do Fundamental II.

## 3. Decisões que a PoC respeita (inegociáveis)
- Sem IA generativa para alunos (<15 anos).
- O aluno entra por PIN (sem e-mail ou senha); só o professor ou tutor faz login.
- Gamificação: XP, ranking por trio, eras e missões (Era 1 = Pensamento Computacional).
- Stack: React + TypeScript (front), Python (back), banco SQL.
- Hospedagem: VPS com Docker.

## 4. Arquitetura
- `frontend/`: Vite + React 19 + TS, porta **5173**; proxy `/api` → 8000.
- `backend/`: FastAPI + SQLAlchemy 2, porta **8000**; SQLite em `backend/educode.db` (`DATABASE_URL` configurável).
- Autenticação: JWT HS256. Professor: 8 h. Aluno: 4 h, emitido no ingresso por PIN (`role=student`).
- LLM do Planejador: provedor plugável (`LLM_PROVIDER=anthropic|regras`). Sem `ANTHROPIC_API_KEY`, usa o **catálogo de regras** (fallback offline).

## 5. Modelo de dados
`Teacher` · `Classroom (pin 6 dígitos)` · `Trio` · `Student (nickname, avatar, level 1–3, xp, consentimento)` · `Mission (era, ordem)` · `Question (level, opções, resposta, 3 dicas, dica_por_erro)` · `Attempt (correct, hints_used)` · `LessonPlan (entrada, saída, fonte llm|regras)`

## 6. Regras de adaptação (`backend/app/adaptive.py`)
| Regra | Valor |
|---|---|
| Nível inicial | 1 (de 1 a 3) |
| Sobe de nível | 3 acertos seguidos no nível atual, **sem dica** |
| Desce de nível | 2 erros seguidos no nível atual (mínimo 1) |
| XP por acerto | `10 × nível − 3 × dicas` (mínimo 2) |
| XP por erro | 0 |
| Dicas | 3, progressivas (conceito → pista → quase resposta) |
| Tutor offline | Mostra o feedback específico da alternativa errada (`dica_por_erro`) |
| Alerta ao professor | ≥ 3 dicas numa questão, **ou** 2 erros seguidos, **ou** acerto < 50 % nas últimas 6 tentativas (com ≥ 6 tentativas) |
| Próxima questão | A primeira do nível atual ainda não acertada, na ordem das missões |

## 7. Planejador (IA só para o professor)
- **Entrada:** série, tema, duração (min), nº de alunos, recursos (lab Ubuntu, celulares, internet, projetor), turma com níveis heterogêneos (s/n).
- **Saída (JSON):** metodologia, justificativa, roteiro em blocos de tempo, recursos, adaptação por nível e alertas.
- O professor revisa antes de usar; a saída **nunca** é exibida ao aluno.

## 8. Critérios de sucesso da PoC
1. O aluno entra pelo PIN em ≤ 30 s, num desktop Ubuntu ou celular.
2. O nível muda conforme as regras da seção 6 (cobertas por testes automatizados).
3. O professor vê alertas e o ranking do trio no painel (atualização a cada 10 s).
4. O Planejador responde mesmo sem internet (fallback por regras).

## 9. Cronograma sugerido
| Semana | Entrega |
|---|---|
| 1 | Revisar o banco de questões da Era 1 com os tutores da turma |
| 2 | Deploy na VPS (Docker) + teste técnico em ambiente controlado |
| 3 | Ajustes de UX após o teste; aplicação em turma piloto do 6º ano |
| 4 | Coleta de dados (só alunos com consentimento) e relatório |

## 10. Incorporação do Aventuras ao vivo: decisões sobre o banco
O motor ao vivo do anexo (`aventuras-educode-maraba`, `apps/api/app/game/engine.py`) usa SQLAlchemy **async** (asyncpg) e `asyncio.Lock` por sala. O EduCode usa SQLAlchemy **síncrono** + SQLite.

### 10.1 Já decidido (08/12/2026)
- Banco **síncrono** em todo o EduCode.
- **PostgreSQL** no lugar do SQLite.
- Sem IA generativa para alunos, inclusive na futura turma de até 18 anos (IFPA).
- Domínio atual mantido por enquanto.

### 10.2 A decidir
| # | Decisão | Opções | Sugestão |
|---|---|---|---|
| D1 | Acesso ao banco no WebSocket (async) | (a) sessão síncrona via `asyncio.to_thread` só nos checkpoints; (b) módulo ao vivo async + REST sync (dois engines); (c) partida só em memória, grava no fim | (a): mantém um engine; estado da partida já fica em memória |
| D2 | Checkpoints de escrita da partida | por resposta; por fim de missão; só no fim da sessão | por resposta (XP e acertos não se perdem em queda do container) |
| D3 | Driver PostgreSQL | psycopg 3 (`postgresql+psycopg://`); psycopg2 | psycopg 3 |
| D4 | Pool e threadpool | `pool_size`/`max_overflow` vs. 40 threads do FastAPI | `pool_size=10`, `max_overflow=10`, `pool_pre_ping=True` (sala de ~35 alunos) |
| D5 | Esquema e migrações | `create_all()` (atual); Alembic; script próprio como no anexo | Alembic: `create_all()` não altera colunas existentes |
| D6 | Dados atuais em SQLite | descartar (PoC/seed); migrar | descartar e recriar pelo `seed.py`, se não houver dados reais |
| D7 | Banco nos testes | SQLite; PostgreSQL descartável (pgserver, como no anexo); ambos | ambos: SQLite rápido + PostgreSQL antes do deploy |
| D8 | Concorrência por sala | `asyncio.Lock` em memória (1 processo); `SELECT ... FOR UPDATE` | lock em memória com 1 worker do uvicorn; rever se escalar |
| D9 | Backup | `pg_dump` diário cifrado (padrão do anexo); volume Docker apenas | padrão do anexo |

## 11. Incorporação do Aventuras ao vivo: decisões sobre o nginx (WebSocket)
O motor ao vivo usa WebSocket em `/ws/sessions/{code}` e valida a origem comparando `Origin` com `Host`/`X-Forwarded-Host` (`_origin_ok` no anexo). O nginx atual (`frontend/nginx.conf`) só repassa `/api/` e não faz upgrade de conexão. O Caddy já repassa WebSocket sem configuração extra.

| # | Decisão | Opções | Sugestão |
|---|---|---|---|
| N1 | Quem serve estáticos e faz proxy | (a) manter o nginx no container do frontend e adicionar `location /ws/`; (b) remover o nginx e deixar o Caddy servir estáticos, `/api` e `/ws`; (c) FastAPI servir o `dist` (container único, como no anexo) | (a): menor mudança, e o modo LAN continua sem depender do Caddy |
| N2 | Cabeçalhos do `/ws/` (se N1 = a) | `proxy_http_version 1.1`; `Upgrade $http_upgrade`; `Connection "upgrade"`; `Host $host` | todos; sem `Host` a checagem de origem recusa a conexão |
| N3 | Timeout de conexão parada | `proxy_read_timeout` padrão (60 s); 3600 s; ping da aplicação | 3600 s + ping da aplicação a cada 25–30 s |
| N4 | IP real do aluno nos logs | `X-Forwarded-For`/`X-Real-IP` no nginx e no Caddy; não registrar | repassar só para logs técnicos; não associar a apelido (dados mínimos) |
