"""Preenchimento do modelo Word e montagem dos documentos."""
import re
import tempfile
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.shared import Cm
from docxcompose.composer import Composer
from docxtpl import DocxTemplate, InlineImage

from app.config import MODELO, SAIDA
from app.models.codigo_barras import criar_codigo_barras

LARGURA_CODIGO_CM = 21.67  # mesma largura da imagem do modelo original


def _renderizar_documento(titulo: str, codigo: str, rotulo: str, numero: str, destino: Path) -> None:
    doc = DocxTemplate(MODELO)
    imagem = InlineImage(doc, criar_codigo_barras(codigo), width=Cm(LARGURA_CODIGO_CM))
    doc.render(
        {"titulo": titulo, "codigo_barras": imagem, "rotulo": rotulo, "numero": numero},
        autoescape=True,
    )

    doc.save(destino)


def montar_documento(
    titulo: str, codigo: str, rotulo: str, numero: str, pasta_saida: Path | None = None
) -> Path:
    """Preenche o modelo e salva em ./saida. Devolve o caminho do arquivo."""
    pasta = Path(pasta_saida) if pasta_saida else SAIDA
    pasta.mkdir(parents=True, exist_ok=True)
    nome = re.sub(r"[^\w\-]+", "_", codigo)
    destino = pasta / f"etiqueta_{nome}.docx"
    try:
        _renderizar_documento(titulo, codigo, rotulo, numero, destino)
    except PermissionError:  # o arquivo antigo está aberto no Word
        destino = pasta / f"etiqueta_{nome}_{datetime.now():%H%M%S}.docx"
        _renderizar_documento(titulo, codigo, rotulo, numero, destino)
    return destino


def montar_lote(
    titulo: str,
    codigos: list[str],
    rotulo: str,
    numero: str,
    pasta_saida: Path | None = None,
) -> Path:
    """Monta todas as etiquetas em um único documento Word."""
    pasta = Path(pasta_saida) if pasta_saida else SAIDA
    pasta.mkdir(parents=True, exist_ok=True)
    prateleira = codigos[0].split("-")[0]
    nome = (
        f"etiquetas_{prateleira}_"
        f"{codigos[0].split('-')[2][0]}_{codigos[-1].split('-')[2][0]}"
    )
    destino = pasta / f"{nome}.docx"

    with tempfile.TemporaryDirectory() as pasta_temporaria:
        primeiro = Path(pasta_temporaria) / "etiqueta_1.docx"
        _renderizar_documento(titulo, codigos[0], rotulo, numero, primeiro)
        documento = Composer(Document(primeiro))
        for indice, codigo in enumerate(codigos[1:], start=2):
            etiqueta = Path(pasta_temporaria) / f"etiqueta_{indice}.docx"
            _renderizar_documento(titulo, codigo, rotulo, numero, etiqueta)
            documento.append(Document(etiqueta))

        try:
            documento.save(destino)
        except PermissionError:
            destino = pasta / f"{nome}_{datetime.now():%H%M%S}.docx"
            documento.save(destino)
    return destino
