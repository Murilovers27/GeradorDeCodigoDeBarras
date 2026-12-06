"""Caminhos e valores padrão, tanto rodando como .py quanto como .exe."""
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    PASTA = Path(sys.executable).resolve().parent  # onde está o .exe
    RECURSOS = Path(getattr(sys, "_MEIPASS", PASTA))  # arquivos embutidos
else:
    PASTA = Path(__file__).resolve().parent.parent  # raiz do projeto
    RECURSOS = PASTA


def caminho_recurso(nome: str) -> Path:
    """Arquivo embutido no .exe (ou dentro do projeto, quando roda como .py)."""
    return RECURSOS / nome


# Se existir um modelo ao lado do .exe, ele tem prioridade; senão usa o embutido
MODELO = PASTA / "modelo_etiqueta.docx"
if not MODELO.exists():
    MODELO = caminho_recurso("modelo_etiqueta.docx")

SAIDA = PASTA / "saida"

# Valores sugeridos ao abrir o programa
PADRAO = {"titulo": "AUEN", "rotulo": "CENTRO", "numero": "1062"}
