"""Janela principal. Só desenha a tela e avisa o controller por sinais."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.config import PADRAO, SAIDA, caminho_recurso
from app.models.codigos import COLUNAS, PRATELEIRAS

LIMITE_PREVIA = 30


def aplicar_estilo(app: QApplication) -> None:
    """Ícone, tema claro e cores ABB (arquivo estilo.qss)."""
    app.setWindowIcon(QIcon(str(caminho_recurso("app/views/icone.ico"))))
    app.setStyle("Fusion")
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setStyleSheet(caminho_recurso("app/views/estilo.qss").read_text(encoding="utf-8"))


def _rotulo(texto: str, nome: str) -> QLabel:
    label = QLabel(texto)
    label.setObjectName(nome)
    return label


def _botao(texto: str, tipo: str, sinal) -> QPushButton:
    botao = QPushButton(texto)
    botao.setProperty("tipo", tipo)
    botao.setCursor(Qt.CursorShape.PointingHandCursor)
    botao.setAutoDefault(False)
    botao.clicked.connect(lambda _marcado=False: sinal.emit())
    return botao


def _campo(texto: str, widget: QWidget) -> QVBoxLayout:
    layout = QVBoxLayout()
    layout.setSpacing(4)
    layout.addWidget(_rotulo(texto, "campo"))
    layout.addWidget(widget)
    return layout


def _combo(valores: list[str]) -> QComboBox:
    combo = QComboBox()
    combo.addItems(valores)
    return combo


class JanelaPrincipal(QMainWindow):
    gerar_solicitado = Signal()
    gerar_e_imprimir_solicitado = Signal()
    limpar_solicitado = Signal()
    escolher_pasta_solicitado = Signal()
    abrir_solicitado = Signal()
    imprimir_solicitado = Signal()
    selecao_alterada = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ABB | Gerador de etiquetas")
        self.resize(1020, 780)
        self.setMinimumSize(900, 740)

        central = QWidget()
        central.setObjectName("fundo")
        self.setCentralWidget(central)
        raiz = QVBoxLayout(central)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)
        raiz.addWidget(self._montar_cabecalho())

        corpo = QGridLayout()
        corpo.setContentsMargins(28, 24, 28, 24)
        corpo.setHorizontalSpacing(18)
        corpo.setVerticalSpacing(18)
        corpo.addWidget(self._montar_formulario(), 0, 0)
        corpo.addWidget(self._montar_previa(), 0, 1)
        corpo.addLayout(self._montar_rodape(), 1, 0, 1, 2)
        corpo.setColumnStretch(0, 3)
        corpo.setColumnStretch(1, 2)
        corpo.setRowStretch(0, 1)
        raiz.addLayout(corpo, 1)

    # ------------------------------------------------------------ montagem ---
    def _montar_cabecalho(self) -> QFrame:
        cabecalho = QFrame()
        cabecalho.setObjectName("cabecalho")
        cabecalho.setFixedHeight(100)
        layout = QHBoxLayout(cabecalho)
        layout.setContentsMargins(0, 0, 30, 0)

        faixa = QFrame()
        faixa.setObjectName("faixa")
        faixa.setFixedWidth(10)
        layout.addWidget(faixa)

        textos = QVBoxLayout()
        textos.setContentsMargins(22, 16, 0, 16)
        textos.addWidget(_rotulo("GERADOR DE ETIQUETAS", "titulo"))
        textos.addWidget(_rotulo("Almoxarifado  /  Controle de localização", "subtitulo"))
        layout.addLayout(textos)
        layout.addStretch(1)
        layout.addWidget(_rotulo("ABB", "marca"))
        return cabecalho

    def _montar_formulario(self) -> QFrame:
        cartao = QFrame()
        cartao.setProperty("cartao", True)
        layout = QVBoxLayout(cartao)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)

        layout.addWidget(_rotulo("Nova geração", "secao"))
        layout.addWidget(_rotulo("Escolha o tipo de impressão", "campo"))
        modos = QHBoxLayout()
        modos.setSpacing(18)
        self.radio_lote = QRadioButton("Lote")
        self.radio_manual = QRadioButton("Manual")
        self.radio_lote.setChecked(True)
        grupo = QButtonGroup(self)
        grupo.addButton(self.radio_lote)
        grupo.addButton(self.radio_manual)
        modos.addWidget(self.radio_lote)
        modos.addWidget(self.radio_manual)
        modos.addStretch(1)
        layout.addLayout(modos)

        self.combo_prateleira = _combo(PRATELEIRAS)
        self.combo_inicial = _combo(COLUNAS)
        self.combo_final = _combo(COLUNAS)
        pagina_lote = QWidget()
        grade_lote = QGridLayout(pagina_lote)
        grade_lote.setContentsMargins(0, 0, 0, 0)
        grade_lote.setSpacing(12)
        grade_lote.addLayout(_campo("Prateleira", self.combo_prateleira), 0, 0)
        grade_lote.addLayout(_campo("Coluna inicial", self.combo_inicial), 0, 1)
        grade_lote.addLayout(_campo("Coluna final", self.combo_final), 1, 0)
        grade_lote.setColumnStretch(0, 1)
        grade_lote.setColumnStretch(1, 1)

        self.entrada_codigo = QLineEdit()
        self.entrada_codigo.setPlaceholderText("ex.: 02-2-F2")
        pagina_manual = QWidget()
        coluna_manual = QVBoxLayout(pagina_manual)
        coluna_manual.setContentsMargins(0, 0, 0, 0)
        coluna_manual.addLayout(_campo("Código da etiqueta", self.entrada_codigo))
        coluna_manual.addStretch(1)

        self.paginas = QStackedWidget()
        self.paginas.addWidget(pagina_lote)
        self.paginas.addWidget(pagina_manual)
        layout.addWidget(self.paginas)

        layout.addWidget(_rotulo("Dados da etiqueta", "secao"))
        self.entrada_titulo = QLineEdit(PADRAO["titulo"])
        self.entrada_rotulo = QLineEdit(PADRAO["rotulo"])
        self.entrada_numero = QLineEdit(PADRAO["numero"])
        dados = QGridLayout()
        dados.setSpacing(12)
        dados.addLayout(_campo("Título", self.entrada_titulo), 0, 0)
        dados.addLayout(_campo("Rótulo do rodapé", self.entrada_rotulo), 0, 1)
        dados.addLayout(_campo("Número do rodapé", self.entrada_numero), 1, 0)
        dados.setColumnStretch(0, 1)
        dados.setColumnStretch(1, 1)
        layout.addLayout(dados)

        self.entrada_pasta = QLineEdit(str(SAIDA))
        pasta = QHBoxLayout()
        pasta.setSpacing(10)
        pasta.addWidget(self.entrada_pasta, 1)
        pasta.addWidget(_botao("Escolher pasta...", "secundario", self.escolher_pasta_solicitado))
        bloco_pasta = QVBoxLayout()
        bloco_pasta.setSpacing(4)
        bloco_pasta.addWidget(_rotulo("Pasta de saída", "campo"))
        bloco_pasta.addLayout(pasta)
        layout.addLayout(bloco_pasta)

        acoes = QHBoxLayout()
        acoes.setSpacing(10)
        acoes.addWidget(_botao("Gerar documento", "destaque", self.gerar_solicitado))
        acoes.addWidget(_botao("Gerar e imprimir", "destaque", self.gerar_e_imprimir_solicitado))
        acoes.addWidget(_botao("Limpar", "secundario", self.limpar_solicitado))
        acoes.addStretch(1)
        layout.addSpacing(8)
        layout.addLayout(acoes)
        layout.addStretch(1)

        self.radio_lote.toggled.connect(self._alternar_modo)
        for combo in (self.combo_prateleira, self.combo_inicial, self.combo_final):
            combo.currentTextChanged.connect(lambda _texto: self.selecao_alterada.emit())
        return cartao

    def _montar_previa(self) -> QFrame:
        cartao = QFrame()
        cartao.setProperty("cartao", True)
        layout = QVBoxLayout(cartao)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(8)
        layout.addWidget(_rotulo("Prévia do lote", "secao"))
        explicacao = _rotulo("A sequência respeita prateleira, andar e coluna.", "explicacao")
        explicacao.setWordWrap(True)
        layout.addWidget(explicacao)
        layout.addSpacing(8)
        layout.addWidget(_rotulo("Códigos selecionados", "cabecalhoLista"))
        self.lista_previa = QListWidget()
        self.lista_previa.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.lista_previa.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.lista_previa, 1)
        return cartao

    def _montar_rodape(self) -> QHBoxLayout:
        rodape = QHBoxLayout()
        rodape.setSpacing(8)
        self.label_status = _rotulo("Pronto para gerar etiquetas", "status")
        rodape.addWidget(self.label_status, 1)
        self.botao_imprimir = _botao("Imprimir último", "destaque", self.imprimir_solicitado)
        self.botao_abrir = _botao("Abrir último", "secundario", self.abrir_solicitado)
        rodape.addWidget(self.botao_imprimir)
        rodape.addWidget(self.botao_abrir)
        self.habilitar_ultimo(False)
        return rodape

    def _alternar_modo(self, lote: bool) -> None:
        self.paginas.setCurrentIndex(0 if lote else 1)
        self.selecao_alterada.emit()

    # --------------------------------------------------- leitura dos campos ---
    def modo(self) -> str:
        return "lote" if self.radio_lote.isChecked() else "manual"

    def selecao_lote(self) -> tuple[str, str, str]:
        return (
            self.combo_prateleira.currentText(),
            self.combo_inicial.currentText(),
            self.combo_final.currentText(),
        )

    def codigo_manual(self) -> str:
        return self.entrada_codigo.text()

    def dados_etiqueta(self) -> tuple[str, str, str]:
        """Título, rótulo e número do rodapé."""
        return (
            self.entrada_titulo.text(),
            self.entrada_rotulo.text(),
            self.entrada_numero.text(),
        )

    def pasta_saida(self) -> str:
        return self.entrada_pasta.text()

    # ----------------------------------------------------------- atualização ---
    def mostrar_previa(self, codigos: list[str]) -> None:
        self.lista_previa.clear()
        linhas = codigos[:LIMITE_PREVIA]
        if len(codigos) > LIMITE_PREVIA:
            linhas.append(f"... e mais {len(codigos) - LIMITE_PREVIA} etiquetas")
        for linha in linhas:
            item = QListWidgetItem(linha)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lista_previa.addItem(item)

    def definir_status(self, texto: str) -> None:
        self.label_status.setText(texto)

    def definir_pasta(self, pasta: str) -> None:
        self.entrada_pasta.setText(pasta)

    def habilitar_ultimo(self, habilitado: bool) -> None:
        self.botao_abrir.setEnabled(habilitado)
        self.botao_imprimir.setEnabled(habilitado)

    def limpar_campos(self) -> None:
        self.radio_lote.setChecked(True)
        for entrada in (self.entrada_titulo, self.entrada_rotulo, self.entrada_numero, self.entrada_codigo):
            entrada.clear()
        for combo in (self.combo_prateleira, self.combo_inicial, self.combo_final):
            combo.setCurrentIndex(0)
        self.entrada_pasta.setText(str(SAIDA))

    # --------------------------------------------------------------- diálogos ---
    def pedir_pasta(self, inicial: str) -> str:
        return QFileDialog.getExistingDirectory(self, "Escolha onde salvar os documentos", inicial)

    def informar(self, titulo: str, mensagem: str) -> None:
        QMessageBox.information(self, titulo, mensagem)

    def alertar_erro(self, titulo: str, mensagem: str) -> None:
        QMessageBox.critical(self, titulo, mensagem)
