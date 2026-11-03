"""Seed: professora demo + Era 1 (Pensamento Computacional). Conteúdo a revisar com o tutor."""
from passlib.hash import bcrypt
from .models import Teacher, Mission, Question


def Q(level, prompt, options, answer, hints, error_tips=None):
    return dict(level=level, prompt=prompt, options=options, answer=answer, hints=hints,
                error_tips={str(k): v for k, v in (error_tips or {}).items()})


ERA1 = [
    ("Sequência: o robô Edu", "Algoritmo/sequência",
     "O robô Edu precisa de instruções na ordem certa para sair da caverna.", [
        Q(1, "Para escovar os dentes, o que vem PRIMEIRO?", ["Enxaguar a boca", "Colocar pasta na escova", "Guardar a escova"], 1,
          ["Pense na ordem do que você faz no banheiro.", "Antes de escovar, a escova precisa estar pronta.", "Sem pasta, não dá para escovar!"],
          {0: "Enxaguar vem depois de escovar.", 2: "Guardar a escova é o último passo."}),
        Q(1, "Um algoritmo é...", ["Um tipo de computador", "Uma sequência de passos para resolver um problema", "Um jogo de celular"], 1,
          ["Receita de bolo é um exemplo.", "Tem a ver com 'passo a passo'.", "É uma sequência de passos."],
          {0: "Computador executa algoritmos, mas não é um."}),
        Q(1, "O Edu anda 1 casa por comando. Para andar 3 casas, quantos comandos 'andar' ele precisa?", ["1", "3", "6"], 1,
          ["Cada comando = 1 casa.", "Conte as casas.", "3 casas, 3 comandos."], {0: "1 comando anda só 1 casa."}),
        Q(2, "Ordem correta para o Edu pegar a chave: (A) virar à direita (B) andar 2 (C) pegar. A chave está 2 casas à direita.", ["C, A, B", "A, B, C", "B, C, A"], 1,
          ["Primeiro o Edu precisa olhar para o lado da chave.", "Depois ele chega até ela.", "Virar → andar → pegar."],
          {0: "Ele não pode pegar antes de chegar.", 2: "Andando antes de virar, ele vai para o lado errado."}),
        Q(2, "Se trocarmos a ordem dos passos de um algoritmo, o resultado...", ["Sempre é o mesmo", "Pode mudar", "Nunca funciona"], 1,
          ["Pense em calçar o tênis antes da meia.", "Às vezes dá certo, às vezes não.", "Pode mudar."]),
        Q(2, "Qual passo está FALTANDO? 1) Pegar o copo 2) ??? 3) Beber", ["Lavar o copo", "Colocar água no copo", "Guardar o copo"], 1,
          ["O que precisa ter no copo para beber?", "Algo líquido...", "Colocar água."]),
        Q(3, "O Edu está em (0,0) virado para cima. Comandos: andar, andar, virar direita, andar. Onde ele termina?", ["(1,2)", "(2,1)", "(0,3)"], 0,
          ["'Para cima' aumenta o segundo número.", "Depois de virar à direita, ele anda no primeiro número.", "2 para cima, 1 para a direita."],
          {1: "Você trocou os eixos: ele subiu 2 e foi 1 para a direita.", 2: "Ele virou antes do último 'andar'."}),
        Q(3, "Qual sequência é MAIS CURTA para o Edu andar 2 para a frente e voltar ao início, virado para a frente?",
          ["andar, andar, virar, virar, andar, andar", "andar, andar, virar, virar, andar, andar, virar, virar", "voltar"], 1,
          ["Ele precisa terminar virado para a frente.", "Depois de voltar, ele está de costas.", "Mais duas viradas no final."],
          {0: "Ele termina virado para trás."}),
        Q(3, "Um bug é...", ["Um vírus de computador", "Um erro no algoritmo que faz o resultado sair errado", "Um inseto no teclado"], 1,
          ["A palavra vem de 'inseto' em inglês, mas na programação significa outra coisa.", "Tem a ver com resultado errado.", "Erro no algoritmo."]),
    ]),
    ("Repetição: a ponte de pedras", "Laços/repetição",
     "Para atravessar a ponte, o Edu repete passos.", [
        Q(1, "'Repita 4 vezes: pular'. Quantos pulos o Edu dá?", ["1", "4", "8"], 1,
          ["Leia o número depois de 'repita'.", "O comando dentro é repetido.", "4 pulos."]),
        Q(1, "Por que usar 'repita' em vez de escrever o comando várias vezes?", ["Fica mais curto e fácil de ler", "Fica mais lento", "Não tem motivo"], 0,
          ["Imagine escrever 'pular' 100 vezes.", "Economiza escrita.", "Mais curto e fácil de ler."]),
        Q(1, "Qual atividade do dia a dia tem repetição?", ["Subir uma escada", "Abrir a porta uma vez", "Dizer o nome"], 0,
          ["Pense em algo que você faz várias vezes seguidas.", "Degrau, degrau, degrau...", "Subir uma escada."]),
        Q(2, "'Repita 3 vezes: (andar, pular)'. Quantos comandos o Edu executa no total?", ["3", "5", "6"], 2,
          ["Dentro do repita há 2 comandos.", "2 comandos × 3 vezes.", "6."], {0: "São 2 comandos em cada repetição."}),
        Q(2, "A ponte tem 10 pedras. Qual programa atravessa?", ["Repita 10: andar", "Repita 5: andar", "andar"], 0,
          ["1 andar por pedra.", "Quantas pedras são?", "Repita 10: andar."]),
        Q(2, "'Repita 2: (repita 3: pular)'. Quantos pulos?", ["5", "6", "3"], 1,
          ["Há um repita dentro do outro.", "3 pulos, 2 vezes.", "6."], {0: "Não é somar 2 + 3, é multiplicar."}),
        Q(3, "Para desenhar um quadrado, o Edu faz 'andar, virar direita' quantas vezes?", ["2", "4", "8"], 1,
          ["Quantos lados tem o quadrado?", "Um lado por repetição.", "4."]),
        Q(3, "Programa: repita 3: (andar 2, virar direita). Que forma o caminho faz?", ["Quadrado completo", "Quadrado com um lado faltando", "Linha reta"], 1,
          ["Um quadrado precisa de 4 lados.", "Só há 3 repetições.", "Falta um lado."]),
        Q(3, "O Edu deve pular até chegar ao fim, mas não sabe quantas pedras há. Qual comando usar?", ["Repita 10", "Repita até chegar ao fim", "Pular uma vez"], 1,
          ["O número de pedras é desconhecido.", "Repetir até uma condição ser verdadeira.", "Repita até chegar ao fim."]),
    ]),
]


def seed(db):
    if db.query(Teacher).first():
        return
    db.add(Teacher(name="Emily (demo)", email="professora@educode.local", password_hash=bcrypt.hash("educode123")))
    for i, (title, concept, story, qs) in enumerate(ERA1, start=1):
        m = Mission(era=1, order=i, title=title, concept=concept, story=story)
        db.add(m)
        db.flush()
        for q in qs:
            db.add(Question(mission_id=m.id, **q))
    db.commit()
