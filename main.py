"""Ponto de entrada do gerador de etiquetas."""
import ctypes
import sys

from PySide6.QtWidgets import QApplication

from app.controllers.etiqueta_controller import EtiquetaController
from app.views.janela_principal import JanelaPrincipal, aplicar_estilo


def main() -> int:
    if sys.platform == "win32":
        # Sem isto, rodando como .py a barra de tarefas mostra o ícone do Python
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("GeradorEtiquetasABB")
    app = QApplication(sys.argv)
    aplicar_estilo(app)
    janela = JanelaPrincipal()
    controller = EtiquetaController(janela)  # noqa: F841 (precisa continuar vivo)
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
