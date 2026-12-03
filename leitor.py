"""Leitura das provas corrigidas de uma turma.

Por enquanto devolve as respostas simuladas de turma_demo.json (6 alunos).
Quando houver crédito na API, só o corpo de ler_prova() e ler_turma() muda:
o formato devolvido continua o mesmo, então o resto do app não precisa mexer.
"""

import json
import sys
from pathlib import Path

ARQUIVO_DEMO = Path(__file__).parent / "turma_demo.json"

TIPOS_ERRO = {
    "sinal": "Regra de sinais",
    "procedimento": "Passo errado na resolução",
    "conceito": "Conceito não compreendido",
    "interpretacao": "Interpretação do enunciado",
    "calculo": "Erro de conta",
    "em_branco": "Em branco",
}


def ler_prova(imagem=None) -> dict:
    """Lê uma prova e classifica o erro de cada questão.

    Hoje ignora a imagem e devolve a prova do primeiro aluno de demonstração.
    """
    return ler_turma()[0]


def ler_turma(imagens=None) -> list[dict]:
    """Lê as provas de uma turma, uma por imagem.

    Hoje ignora as imagens e devolve a turma de demonstração.
    Com a API, vira: [ler_prova(imagem) for imagem in imagens].
    """
    provas = json.loads(ARQUIVO_DEMO.read_text(encoding="utf-8"))["provas"]
    for prova in provas:
        validar(prova)
    return provas


def validar(dados: dict) -> None:
    """Confere se a leitura tem o formato esperado; levanta ValueError se não tiver."""
    for campo in ("prova", "aluno", "questoes"):
        if campo not in dados:
            raise ValueError(f"Falta o campo '{campo}'")
    if not isinstance(dados["questoes"], list) or not dados["questoes"]:
        raise ValueError("'questoes' deve ser uma lista com pelo menos uma questão")
    campos_questao = ("numero", "enunciado", "resposta_esperada", "resposta_aluno",
                      "correta", "tipo_erro", "explicacao")
    for q in dados["questoes"]:
        n = q.get("numero", "?")
        for campo in campos_questao:
            if campo not in q:
                raise ValueError(f"Questão {n}: falta o campo '{campo}'")
        if not isinstance(q["correta"], bool):
            raise ValueError(f"Questão {n}: 'correta' deve ser true ou false")
        if q["correta"] and q["tipo_erro"] is not None:
            raise ValueError(f"Questão {n}: correta, mas tem tipo de erro")
        if not q["correta"] and q["tipo_erro"] not in TIPOS_ERRO:
            raise ValueError(f"Questão {n}: tipo de erro inválido: {q['tipo_erro']!r}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for prova in ler_turma():
        erradas = [q for q in prova["questoes"] if not q["correta"]]
        print(f"{prova['aluno']}: {len(erradas)} erros em {len(prova['questoes'])} questões")
        for q in erradas:
            print(f"  Q{q['numero']}: {TIPOS_ERRO[q['tipo_erro']]}")
