"""Abrir e imprimir os documentos gerados."""
import os
import subprocess
import sys
from pathlib import Path


def abrir(caminho: Path) -> None:
    if sys.platform.startswith("win"):
        os.startfile(caminho)
    elif sys.platform == "darwin":
        subprocess.run(["open", caminho], check=False)
    else:
        subprocess.run(["xdg-open", caminho], check=False)


def imprimir(caminho: Path) -> None:
    """Envia para a impressora padrão."""
    if sys.platform.startswith("win"):
        os.startfile(caminho, "print")  # usa o Word instalado
    else:
        # macOS/Linux: converte para PDF com o LibreOffice e envia com 'lp'
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(caminho.parent), str(caminho)],
            check=True,
        )
        subprocess.run(["lp", str(caminho.with_suffix(".pdf"))], check=True)
