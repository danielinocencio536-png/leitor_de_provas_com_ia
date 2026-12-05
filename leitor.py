"""Leitura das provas corrigidas de uma turma.

Dois modos:
- Demonstração (padrão): devolve a turma simulada de turma_demo.json (6 alunos),
  sem chamar a API.
- Leitura real: com LEITOR_USAR_API=1 no arquivo .env, cada foto é enviada à
  API do Claude, que transcreve a prova e classifica o erro de cada questão.

Os dois modos devolvem o mesmo formato, então o resto do app não muda.

Testar a leitura real pelo terminal (uma foto por aluno):
    python leitor.py foto1.jpg foto2.jpg
"""

import base64
import io
import json
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from PIL import Image, ImageOps

from textos import texto

load_dotenv()

ARQUIVO_DEMO = Path(__file__).parent / "turma_demo.json"
MODELO = "claude-opus-5-5"

TIPOS_ERRO = {
    "sinal": "Regra de sinais",
    "procedimento": "Passo errado na resolução",
    "conceito": "Conceito não compreendido",
    "interpretacao": "Interpretação do enunciado",
    "calculo": "Erro de conta",
    "em_branco": "Em branco",
}

TIPOS_IMAGEM = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

# A API aceita imagens de até 5 MB; fotos de celular costumam passar disso.
# Acima de ~1600 px no lado maior a API reduz a imagem de qualquer forma.
LADO_MAXIMO = 1600
TAMANHO_MAXIMO = 4 * 1024 * 1024

INSTRUCOES = f"""Você recebe a foto de uma prova de matemática de um aluno de escola pública \
brasileira, já corrigida pelo professor. Sua tarefa é ajudar o professor a entender onde \
o aluno travou.

Para cada questão da prova:
1. Transcreva o enunciado e a resposta final do aluno, como estão escritos.
2. Escreva a resposta esperada (resolva a questão você mesmo).
3. Diga se a resposta do aluno está correta. Use as marcas do professor como apoio, \
mas confira a matemática você mesmo.
4. Se estiver errada, classifique o erro principal em um destes tipos:
{chr(10).join(f"   - {chave}: {nome}" for chave, nome in TIPOS_ERRO.items())}
   Olhe a resolução do aluno, não só a resposta final: o tipo de erro está no \
raciocínio. Use "calculo" só para erros de conta numa resolução que estava no caminho \
certo, e "em_branco" quando o aluno não respondeu.
5. Explique o erro em uma ou duas frases curtas, em português, para o professor.

Regras do formato:
- Questão correta: tipo_erro e explicacao são null.
- Questão em branco: resposta_aluno é null.
- Se um trecho estiver ilegível, escreva [ilegível] no lugar dele.
- "prova" é o título ou assunto da prova; se não houver, descreva o conteúdo em poucas palavras.
- "aluno" é o nome escrito na prova; se não houver nome, use "Sem nome".
"""

ESQUEMA = {
    "type": "object",
    "properties": {
        "prova": {"type": "string"},
        "aluno": {"type": "string"},
        "questoes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "numero": {"type": "integer"},
                    "enunciado": {"type": "string"},
                    "resposta_esperada": {"type": "string"},
                    "resposta_aluno": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                    "correta": {"type": "boolean"},
                    "tipo_erro": {"anyOf": [{"type": "string", "enum": list(TIPOS_ERRO)},
                                            {"type": "null"}]},
                    "explicacao": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                },
                "required": ["numero", "enunciado", "resposta_esperada", "resposta_aluno",
                             "correta", "tipo_erro", "explicacao"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["prova", "aluno", "questoes"],
    "additionalProperties": False,
}


class ErroLeitura(Exception):
    """Falha ao ler uma prova pela API.

    Guarda um código (chave "leitura.<codigo>" em textos.py) para a mensagem sair
    na língua da interface; str(erro) dá a mensagem em português.
    """

    def __init__(self, codigo: str, arquivo: str | None = None, **detalhes):
        self.codigo, self.arquivo, self.detalhes = codigo, arquivo, detalhes
        super().__init__(codigo)

    def mensagem(self, idioma: str = "pt") -> str:
        msg = texto(idioma, f"leitura.{self.codigo}", **self.detalhes)
        return f"{self.arquivo}: {msg}" if self.arquivo else msg

    def __str__(self) -> str:
        return self.mensagem("pt")


def usar_api() -> bool:
    """True quando o .env pede a leitura real (LEITOR_USAR_API=1)."""
    return os.getenv("LEITOR_USAR_API") == "1"


def ler_turma(imagens=None, idioma: str = "pt") -> list[dict]:
    """Lê as provas de uma turma, uma por imagem.

    No modo demonstração ignora as imagens e devolve a turma simulada.
    Cada imagem pode ser um caminho de arquivo ou uma foto enviada pelo Streamlit.
    idioma ("pt" ou "en") é a língua em que a API escreve as explicações.
    """
    if not usar_api():
        provas = json.loads(ARQUIVO_DEMO.read_text(encoding="utf-8"))["provas"]
        for prova in provas:
            validar(prova)
        return provas

    if not imagens:
        raise ErroLeitura("sem_fotos")
    client = anthropic.Anthropic()
    provas = []
    for imagem in imagens:
        nome, dados, media_type = abrir_imagem(imagem)
        try:
            provas.append(ler_prova(client, dados, media_type, idioma))
        except ErroLeitura as erro:
            erro.arquivo = nome
            raise
        except ValueError as erro:
            raise ErroLeitura("formato_inesperado", nome, detalhe=str(erro)) from erro
    return provas


def ler_prova(client: anthropic.Anthropic, dados: bytes, media_type: str,
              idioma: str = "pt") -> dict:
    """Envia uma foto à API e devolve a prova lida, já validada."""
    instrucoes = INSTRUCOES
    if idioma == "en":
        instrucoes += ("- Escreva o campo explicacao em inglês. Os demais campos seguem "
                       "transcritos como estão na prova.\n")
    try:
        resposta = client.beta.messages.create(
            model=MODELO,
            max_tokens=16000,  # o Opus 5.5 sempre "pensa" antes de responder, e isso conta aqui
            output_config={
                "effort": "high",  # ler letra de mão e achar o erro no raciocínio pede atenção
                "format": {"type": "json_schema", "schema": ESQUEMA},
            },
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",  # se o modelo recusar, outro modelo tenta na mesma chamada
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {
                        "type": "base64", "media_type": media_type,
                        "data": base64.standard_b64encode(dados).decode("utf-8"),
                    }},
                    {"type": "text", "text": instrucoes},
                ],
            }],
        )
    except anthropic.AuthenticationError:
        raise ErroLeitura("chave_invalida")
    except anthropic.BadRequestError as erro:
        raise ErroLeitura("pedido_recusado", detalhe=erro.message)
    except anthropic.RateLimitError:
        raise ErroLeitura("limite")
    except anthropic.APIStatusError as erro:
        raise ErroLeitura("erro_api", status=erro.status_code, detalhe=erro.message)
    except anthropic.APIConnectionError:
        raise ErroLeitura("sem_conexao")

    if resposta.stop_reason == "refusal":
        raise ErroLeitura("recusa_modelo")
    if resposta.stop_reason == "max_tokens":
        raise ErroLeitura("cortada")

    lido = next((b.text for b in resposta.content if b.type == "text"), None)
    if lido is None:
        raise ErroLeitura("sem_resposta")
    prova = json.loads(lido)
    validar(prova)
    return prova


def abrir_imagem(imagem) -> tuple[str, bytes, str]:
    """Devolve (nome, bytes, media_type) de um caminho ou de uma foto do Streamlit,
    reduzindo a foto se ela for grande demais para a API."""
    if isinstance(imagem, (str, Path)):
        caminho = Path(imagem)
        if not caminho.is_file():
            raise ErroLeitura("arquivo_nao_encontrado", str(caminho))
        nome, dados = caminho.name, caminho.read_bytes()
        media_type = TIPOS_IMAGEM.get(caminho.suffix.lower())
    else:  # UploadedFile do Streamlit
        nome, dados, media_type = imagem.name, imagem.getvalue(), imagem.type
    if media_type not in TIPOS_IMAGEM.values():
        raise ErroLeitura("formato_imagem", nome, formatos=", ".join(TIPOS_IMAGEM))

    try:
        foto = Image.open(io.BytesIO(dados))
    except OSError:
        raise ErroLeitura("imagem_invalida", nome)
    if len(dados) <= TAMANHO_MAXIMO and max(foto.size) <= LADO_MAXIMO:
        return nome, dados, media_type
    foto = ImageOps.exif_transpose(foto).convert("RGB")  # mantém a foto em pé
    foto.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    saida = io.BytesIO()
    foto.save(saida, format="JPEG", quality=90)
    return nome, saida.getvalue(), "image/jpeg"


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
    sys.stderr.reconfigure(encoding="utf-8")
    fotos = sys.argv[1:]
    if fotos:
        os.environ["LEITOR_USAR_API"] = "1"  # fotos na linha de comando: leitura real
    try:
        turma = ler_turma(fotos)
    except ErroLeitura as erro:
        sys.exit(f"Erro na leitura: {erro}")
    for prova in turma:
        erradas = [q for q in prova["questoes"] if not q["correta"]]
        print(f"{prova['aluno']}: {len(erradas)} erros em {len(prova['questoes'])} questões")
        for q in erradas:
            print(f"  Q{q['numero']}: {TIPOS_ERRO[q['tipo_erro']]} — {q['explicacao']}")
