"""Controller das etiquetas: validação, geração em segundo plano e impressão."""
import threading
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from app.models.codigos import gerar_codigos_lote
from app.models.documento import montar_documento, montar_lote
from app.services.impressao import abrir, imprimir
from app.views.janela_principal import JanelaPrincipal


class EtiquetaController(QObject):
    # Emitidos pela thread de geração; o Qt entrega na thread da interface
    geracao_concluida = Signal(object, int, bool)
    geracao_falhou = Signal(str)

    def __init__(self, janela: JanelaPrincipal) -> None:
        super().__init__()
        self.janela = janela
        self.ultimo_arquivo: Path | None = None

        janela.gerar_solicitado.connect(self.gerar)
        janela.gerar_e_imprimir_solicitado.connect(self.gerar_e_imprimir)
        janela.limpar_solicitado.connect(self.limpar)
        janela.escolher_pasta_solicitado.connect(self.escolher_pasta)
        janela.abrir_solicitado.connect(self.abrir_ultimo)
        janela.imprimir_solicitado.connect(self.imprimir_ultimo)
        janela.selecao_alterada.connect(self.atualizar_previa)
        self.geracao_concluida.connect(self._ao_concluir)
        self.geracao_falhou.connect(self._ao_falhar)

        self.atualizar_previa()

    def atualizar_previa(self) -> None:
        try:
            if self.janela.modo() == "lote":
                codigos = gerar_codigos_lote(*self.janela.selecao_lote())
            else:
                codigo = self.janela.codigo_manual()
                codigos = [codigo] if codigo else []
        except ValueError:
            codigos = []
        self.janela.mostrar_previa(codigos)

    def gerar(self, imprimir_depois: bool = False) -> None:
        modo = self.janela.modo()
        try:
            if modo == "lote":
                codigos = gerar_codigos_lote(*self.janela.selecao_lote())
            else:
                codigo = self.janela.codigo_manual().strip()
                if not codigo:
                    raise ValueError("informe o código da etiqueta")
                codigos = [codigo]
        except ValueError as erro:
            self.janela.alertar_erro("Dados inválidos", str(erro))
            return

        self.janela.definir_status("Gerando documento... aguarde")
        self.janela.habilitar_ultimo(False)
        threading.Thread(
            target=self._trabalhar,
            args=(codigos, *self.janela.dados_etiqueta(), modo, self.janela.pasta_saida(), imprimir_depois),
            daemon=True,
        ).start()

    def gerar_e_imprimir(self) -> None:
        self.gerar(imprimir_depois=True)

    def _trabalhar(self, codigos, titulo, rotulo, numero, modo, pasta, imprimir_depois) -> None:
        """Roda fora da thread da interface: não mexe em widgets."""
        try:
            if modo == "manual":
                caminho = montar_documento(titulo, codigos[0], rotulo, numero, Path(pasta))
            else:
                caminho = montar_lote(titulo, codigos, rotulo, numero, Path(pasta))
            if imprimir_depois:
                imprimir(caminho)
            self.geracao_concluida.emit(caminho, len(codigos), imprimir_depois)
        except Exception as erro:
            self.geracao_falhou.emit(str(erro))

    def _ao_concluir(self, caminho: Path, quantidade: int, impresso: bool) -> None:
        self.ultimo_arquivo = caminho
        acao = " salva(s) e enviada(s) para impressão" if impresso else " salva(s)"
        self.janela.definir_status(f"{quantidade} etiqueta(s){acao} em {caminho.name}")
        self.janela.habilitar_ultimo(True)
        mensagem = f"Arquivo criado em:\n{caminho}"
        if impresso:
            mensagem += "\n\nO documento foi enviado para a impressora padrão."
        self.janela.informar("Documento gerado", mensagem)

    def _ao_falhar(self, erro: str) -> None:
        self.janela.definir_status("Não foi possível gerar o documento")
        self.janela.habilitar_ultimo(self.ultimo_arquivo is not None)
        self.janela.alertar_erro("Erro ao gerar", erro)

    def abrir_ultimo(self) -> None:
        if self.ultimo_arquivo:
            abrir(self.ultimo_arquivo)

    def imprimir_ultimo(self) -> None:
        if self.ultimo_arquivo:
            try:
                imprimir(self.ultimo_arquivo)
                self.janela.definir_status("Documento enviado para a impressora padrão")
            except Exception as erro:
                self.janela.alertar_erro("Erro ao imprimir", str(erro))

    def limpar(self) -> None:
        self.janela.limpar_campos()
        self.ultimo_arquivo = None
        self.janela.habilitar_ultimo(False)
        self.atualizar_previa()
        self.janela.definir_status("Campos limpos")

    def escolher_pasta(self) -> None:
        pasta = self.janela.pedir_pasta(self.janela.pasta_saida())
        if pasta:
            self.janela.definir_pasta(pasta)
            self.janela.definir_status(f"Pasta de saída: {pasta}")
