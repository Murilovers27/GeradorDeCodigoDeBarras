"""Desenho do código de barras Code 128, feito localmente."""
import io
import os

import barcode
from PIL import Image, ImageDraw, ImageFont

LARGURA_PX = 2560  # resolução da imagem (~300 dpi na largura do modelo)

# Fonte do número que aparece embaixo das barras (usa a primeira que existir)
FONTES = [
    "C:/Windows/Fonts/arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _fonte(tamanho: int):
    for caminho in FONTES:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default(tamanho)  # Pillow >= 10.1


def criar_codigo_barras(texto: str) -> io.BytesIO:
    """Desenha um Code 128 (barras + texto embaixo) como PNG em memória."""
    # build() devolve o padrão de barras como texto: "1101001..." (1 = barra preta)
    modulos = barcode.get("code128", texto).build()[0]

    px = max(1, LARGURA_PX // len(modulos))  # pixels por módulo; inteiro = barras nítidas
    largura = px * len(modulos)
    alt_barras = int(largura * 0.36)
    tam_fonte = int(largura * 0.075 * 1.10)
    altura = alt_barras + int(tam_fonte * 1.35)

    img = Image.new("L", (largura, altura), 255)
    desenho = ImageDraw.Draw(img)
    for i, bit in enumerate(modulos):
        if bit == "1":
            desenho.rectangle([i * px, 0, (i + 1) * px - 1, alt_barras], fill=0)
    desenho.text(
        (largura / 2, alt_barras + tam_fonte * 0.1),
        texto, font=_fonte(tam_fonte), fill=0, anchor="ma",
    )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG", dpi=(300, 300))
    buffer.seek(0)
    return buffer
