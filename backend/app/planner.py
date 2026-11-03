"""Planejador do professor: IA generativa (opcional) com fallback por regras.
A saída é exclusiva do professor e nunca é exibida a alunos."""
import json
import os
import httpx

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")
API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

CATALOG = {
    "desplugada": {
        "metodologia": "Computação desplugada",
        "recursos": ["Cartões impressos", "Quadro", "Papel e lápis"],
        "quando": "sem computador ou sem internet",
    },
    "estacoes": {
        "metodologia": "Rotação por estações",
        "recursos": ["Lab Ubuntu (Aventuras do Edu)", "Atividade desplugada", "Estação com o tutor"],
        "quando": "turma com níveis heterogêneos e poucos computadores",
    },
    "gamificada": {
        "metodologia": "Gamificação em trios (estilo Kahoot + RPG)",
        "recursos": ["Aventuras do Edu no lab ou no celular", "Ranking por trio"],
        "quando": "há dispositivos e internet; foco em engajamento",
    },
    "pares": {
        "metodologia": "Instrução por pares (Peer Instruction)",
        "recursos": ["Questões conceituais", "Votação no celular ou com cartões"],
        "quando": "conceito novo com muitas concepções equivocadas",
    },
}


def rule_based(inp: dict) -> dict:
    r = inp.get("recursos", {})
    dur = int(inp.get("duracao_min", 120))
    hetero = inp.get("niveis_heterogeneos", True)
    devices = r.get("lab_ubuntu") or r.get("celulares")
    if not devices:
        key = "desplugada"
    elif hetero and inp.get("num_alunos", 30) > 20:
        key = "estacoes"
    elif r.get("internet"):
        key = "gamificada"
    else:
        key = "pares"
    m = CATALOG[key]
    blocks = [
        (0.10, "Abertura: história da Era e objetivo da missão"),
        (0.25, "Explicação curta e exemplo resolvido no quadro"),
        (0.45, "Prática no formato escolhido (trios)"),
        (0.10, "Ranking e discussão dos erros mais comuns"),
        (0.10, "Fechamento: o que aprendemos + bilhete de saída"),
    ]
    roteiro = [{"minutos": round(dur * p), "atividade": a} for p, a in blocks]
    alertas = []
    if r.get("projetor"):
        alertas.append("Ter um plano B caso o projetor falhe (URL nos desktops)")
    if not r.get("internet") and devices:
        alertas.append("Sem internet: rode o Aventuras na rede local ou use a versão desplugada")
    return {
        "metodologia": m["metodologia"],
        "justificativa": f"Indicada quando: {m['quando']}. Tema: {inp.get('tema', '')}.",
        "roteiro": roteiro,
        "recursos": m["recursos"],
        "adaptacao_por_nivel": {
            "nivel_1": "Exemplos concretos e dicas liberadas",
            "nivel_2": "Questões padrão, dicas com custo de XP",
            "nivel_3": "Desafios extras; aluno monitor do trio",
        },
        "alertas": alertas,
    }


SYSTEM = (
    "Você é um assistente pedagógico para professores de Computação da rede pública de Marabá-PA. "
    "Sugira metodologia e recursos viáveis com infraestrutura limitada. Responda APENAS em JSON com as chaves: "
    "metodologia, justificativa, roteiro (lista de {minutos, atividade}), recursos (lista), "
    "adaptacao_por_nivel ({nivel_1, nivel_2, nivel_3}), alertas (lista)."
)


def suggest(inp: dict) -> tuple[dict, str]:
    if LLM_PROVIDER == "anthropic" and API_KEY:
        try:
            resp = httpx.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01"},
                json={
                    "model": LLM_MODEL,
                    "max_tokens": 1500,
                    "system": SYSTEM,
                    "messages": [{"role": "user", "content": json.dumps(inp, ensure_ascii=False)}],
                },
                timeout=30,
            )
            resp.raise_for_status()
            text = resp.json()["content"][0]["text"]
            start, end = text.find("{"), text.rfind("}") + 1
            return json.loads(text[start:end]), "llm"
        except Exception:
            pass  # cai para o fallback
    return rule_based(inp), "regras"
