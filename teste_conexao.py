import base64
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lê ANTHROPIC_API_KEY do arquivo .env

caminho = Path(sys.argv[1])
tipos = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
media_type = tipos[caminho.suffix.lower()]
imagem = base64.standard_b64encode(caminho.read_bytes()).decode("utf-8")

client = anthropic.Anthropic()
resposta = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=2000,
    messages=[{
        "role": "user",
        "content": [
            {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": imagem}},
            {"type": "text", "text": "Descreva em português, em poucas frases, o que você vê nesta imagem."},
        ],
    }],
)

for bloco in resposta.content:
    if bloco.type == "text":
        print(bloco.text)
