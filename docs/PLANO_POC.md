# EduCode Marabá — Plano técnico da PoC

Versão 0.1 — 03/11/2026

## 1. Objetivo da PoC
Mostrar que o núcleo do EduCode funciona em infraestrutura limitada (lab Ubuntu + celulares):
1. **Planejador (professor):** a IA generativa sugere metodologia e recursos para a aula.
2. **Aventuras do Edu (aluno):** missões gamificadas com **adaptação por nível e um tutor offline baseados em regras**, sem IA generativa para alunos.
3. **Painel (professor):** acompanhamento individual (nível, acertos, dicas, alertas) e ranking por trio.

## 2. Fora do escopo (visão futura, sem código)
- EaD completo, tutoria remota com professores reais, IA generativa para alunos.
- Ensino Médio e as demais séries do Fundamental II.

## 3. Decisões que a PoC respeita (inegociáveis)
| Decisão | Origem |
|---|---|
| Sem IA generativa para alunos (<15 anos) | 02/11/2026 |
| O aluno entra por PIN (sem e-mail ou senha); só o professor ou tutor faz login | handover |
| Gamificação: XP, ranking por trio, eras e missões (Era 1 = Pensamento Computacional) | handover |
| Stack: React + TypeScript (front), Python (back), banco SQL | handover |
| Hospedagem: VPS Hostinger com Docker, `aventuras.educodemaraba.com.br` | handover |

## 4. Arquitetura
- `frontend/`: Vite + React 18 + TS, porta **5173**; proxy `/api` → 8000.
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
| 1 | Revisar o banco de questões da Era 1 com o tutor Hernandes |
| 2 | Deploy na VPS (Docker) + teste técnico no IFPA CMI |
| 3 | Ajustes de UX após o teste; aplicação no 6º ano da João Anastácio |
| 4 | Coleta de dados (só alunos com consentimento) e relatório |
