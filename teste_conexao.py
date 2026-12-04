import base64
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lê ANTHROPIC_API_KEY do arquivo .env

TIPOS = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

if len(sys.argv) != 2:
    sys.exit("Uso: python teste_conexao.py caminho/da/foto.jpg")

caminho = Path(sys.argv[1])
if not caminho.exists():
    sys.exit(f"Arquivo não encontrado: {caminho}")
media_type = TIPOS.get(caminho.suffix.lower())
if media_type is None:
    sys.exit(f"Formato não suportado: {caminho.suffix} (use {', '.join(TIPOS)})")

imagem = base64.standard_b64encode(caminho.read_bytes()).decode("utf-8")

client = anthropic.Anthropic()
try:
    resposta = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,  # o Opus 5.5 sempre "pensa" antes de responder, e isso conta aqui
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # se o modelo recusar, outro modelo tenta na mesma chamada
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": imagem}},
                {"type": "text", "text": "Descreva em português, em poucas frases, o que você vê nesta imagem."},
            ],
        }],
    )
except anthropic.AuthenticationError:
    sys.exit("Chave da API inválida ou ausente: confira o ANTHROPIC_API_KEY no arquivo .env.")
except anthropic.BadRequestError as erro:
    sys.exit(f"A API recusou o pedido (sem crédito, por exemplo): {erro.message}")
except anthropic.RateLimitError:
    sys.exit("Limite de uso atingido. Tente de novo em alguns minutos.")
except anthropic.APIStatusError as erro:
    sys.exit(f"Erro da API ({erro.status_code}): {erro.message}")
except anthropic.APIConnectionError:
    sys.exit("Sem conexão com a API. Confira a internet.")

if resposta.stop_reason == "refusal":
    sys.exit("O modelo recusou a imagem.")
if resposta.stop_reason == "max_tokens":
    print("(aviso: a resposta foi cortada pelo limite de tokens)")

for bloco in resposta.content:
    if bloco.type == "text":
        print(bloco.text)
