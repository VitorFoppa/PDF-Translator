
from pathlib import Path


from PySide6.QtCore import QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QPoint


from app.interface.translation_popup import TranslationPopup

from app.pdf.local_server import LocalPDFServer
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtWebEngineCore import QWebEngineScript
from PySide6.QtGui import QCursor
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWidgets import QMenu

from app.pdf.bridge import PDFTranslatorBridge


from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStatusBar,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    """Janela principal do PDF Translator."""

    def carregar_script_qwebchannel(self):
        """Carrega a biblioteca QWebChannel diretamente pelo Qt."""

        arquivo = QFile(":/qtwebchannel/qwebchannel.js")

        if not arquivo.open(
            QIODevice.OpenModeFlag.ReadOnly
            | QIODevice.OpenModeFlag.Text
        ):
            raise RuntimeError(
                "Não foi possível carregar a biblioteca QWebChannel."
            )

        codigo = bytes(arquivo.readAll()).decode("utf-8")
        arquivo.close()

        script = QWebEngineScript()
        script.setName("QWebChannel")
        script.setInjectionPoint(
            QWebEngineScript.InjectionPoint.DocumentCreation
        )
        script.setWorldId(
            QWebEngineScript.ScriptWorldId.MainWorld
        )
        script.setRunsOnSubFrames(False)
        script.setSourceCode(codigo)

        self.visualizador_pdf.page().scripts().insert(script)

        print("Biblioteca QWebChannel carregada.")

    
    def abrir_menu_traducao(self, texto):
        """Exibe o menu de contexto para o texto selecionado."""

        texto = texto.strip()

        if not texto:
            return

        menu = QMenu(self)

        acao_traduzir = menu.addAction("Traduzir")

        acao_traduzir.triggered.connect(
            lambda: self.preparar_traducao(texto)
        )

        menu.exec(QCursor.pos())


    def preparar_traducao(self, texto):
        """Exibe o texto selecionado no painel e na janela flutuante."""

        texto = texto.strip()

        if not texto:
            return

        # Atualiza o painel lateral.
        self.texto_original.setPlainText(texto)
        self.texto_traduzido.clear()

        # Fecha uma janela anterior, caso exista.
        if hasattr(self, "janela_traducao"):
            self.janela_traducao.close()

        # Cria a janela flutuante.
        self.janela_traducao = TranslationPopup(texto, self)

        # Posiciona próximo ao cursor.
        self.janela_traducao.move(
            QCursor.pos() + QPoint(15, 15)
        )

        self.janela_traducao.show()
        self.janela_traducao.raise_()

        self.statusBar().showMessage(
            f"Texto selecionado: {len(texto)} caracteres."
        )


    def __init__(self):
        super().__init__()

        self.arquivo_pdf = None

        self.servidor_pdf = LocalPDFServer(
        Path(__file__).resolve().parents[2] / "resources" / "pdfjs"
)

        self.url_servidor = self.servidor_pdf.iniciar()

        self.setWindowTitle("PDF Translator")
        self.setMinimumSize(1000, 650)
        self.resize(1280, 800)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #171a21;
            }

            QWidget {
                color: #e6e8ec;
                font-family: "Noto Sans";
                font-size: 10pt;
            }

            QMenuBar {
                background-color: #20242d;
                padding: 5px;
            }

            QMenuBar::item {
                padding: 6px 10px;
            }

            QMenuBar::item:selected {
                background-color: #343b49;
            }

            QMenu {
                background-color: #252a34;
                border: 1px solid #3b4352;
            }

            QMenu::item {
                padding: 7px 25px;
            }

            QMenu::item:selected {
                background-color: #343b49;
            }

            QToolBar {
                background-color: #20242d;
                border: none;
                spacing: 8px;
                padding: 8px;
            }

            QPushButton {
                background-color: #303746;
                border: 1px solid #414b5e;
                border-radius: 6px;
                padding: 9px 14px;
            }

            QPushButton:hover {
                background-color: #3c4658;
            }

            QPushButton:disabled {
                color: #777f8c;
                background-color: #272c35;
            }

            QFrame#painel {
                background-color: #20242d;
                border: 1px solid #343b49;
                border-radius: 8px;
            }

            QLabel#tituloPainel {
                font-size: 12pt;
                font-weight: bold;
                color: #ffffff;
            }

            QLabel#textoSecundario {
                color: #9ba4b2;
            }

            QLabel#areaLeitura {
                font-size: 16pt;
                font-weight: bold;
                color: #aeb8c8;
            }

            QTextEdit {
                background-color: #191d25;
                border: 1px solid #343b49;
                border-radius: 6px;
                padding: 8px;
            }

            QStatusBar {
                background-color: #20242d;
                color: #aeb8c8;
            }

            QSplitter::handle {
                background-color: #171a21;
                width: 5px;
            }
        """)

        self.criar_menu()
        self.criar_barra_ferramentas()
        self.criar_area_principal()
        self.criar_barra_status()

    def criar_menu(self):
        """Cria os menus superiores."""

        menu_arquivo = self.menuBar().addMenu("Arquivo")

        acao_abrir = QAction("Abrir PDF", self)
        acao_abrir.setShortcut("Ctrl+O")
        acao_abrir.triggered.connect(self.abrir_pdf)

        menu_arquivo.addAction(acao_abrir)

        menu_arquivo.addSeparator()

        acao_sair = QAction("Sair", self)
        acao_sair.setShortcut("Ctrl+Q")
        acao_sair.triggered.connect(self.close)

        menu_arquivo.addAction(acao_sair)

        menu_editar = self.menuBar().addMenu("Editar")

        acao_copiar = QAction("Copiar tradução", self)
        acao_copiar.setShortcut("Ctrl+C")
        acao_copiar.triggered.connect(self.copiar_traducao)

        menu_editar.addAction(acao_copiar)

        menu_ia = self.menuBar().addMenu("Inteligência Artificial")

        acao_modelos = QAction("Gerenciador de modelos", self)
        acao_modelos.setEnabled(False)
        menu_ia.addAction(acao_modelos)

        menu_ajuda = self.menuBar().addMenu("Ajuda")

        acao_sobre = QAction("Sobre o PDF Translator", self)
        acao_sobre.triggered.connect(self.mostrar_sobre)

        menu_ajuda.addAction(acao_sobre)

    def criar_barra_ferramentas(self):
        """Cria a barra de ferramentas."""

        toolbar = QToolBar("Ferramentas")
        toolbar.setMovable(False)

        self.addToolBar(toolbar)

        botao_abrir = QPushButton("Abrir PDF")
        botao_abrir.clicked.connect(self.abrir_pdf)

        toolbar.addWidget(botao_abrir)

        toolbar.addSeparator()

        botao_traduzir = QPushButton("Traduzir seleção")
        botao_traduzir.setEnabled(False)
        botao_traduzir.setToolTip(
            "A tradução estará disponível após a implementação "
            "da seleção de texto."
        )

        toolbar.addWidget(botao_traduzir)

        toolbar.addSeparator()

        identificacao = QLabel("PDF Translator")
        identificacao.setStyleSheet(
            "font-size: 12pt; font-weight: bold; padding-left: 10px;"
        )

        toolbar.addWidget(identificacao)

    def criar_area_principal(self):
        """Organiza os três painéis principais."""

        divisor = QSplitter(Qt.Orientation.Horizontal)

        painel_documento = self.criar_painel_documento()
        painel_leitura = self.criar_painel_leitura()
        painel_traducao = self.criar_painel_traducao()

        divisor.addWidget(painel_documento)
        divisor.addWidget(painel_leitura)
        divisor.addWidget(painel_traducao)

        divisor.setSizes([220, 740, 320])
        divisor.setStretchFactor(0, 0)
        divisor.setStretchFactor(1, 1)
        divisor.setStretchFactor(2, 0)

        self.setCentralWidget(divisor)

    def criar_painel_documento(self):
        """Cria o painel lateral de informações do PDF."""

        painel = QFrame()
        painel.setObjectName("painel")
        painel.setMinimumWidth(170)
        painel.setMaximumWidth(320)

        layout = QVBoxLayout(painel)
        layout.setContentsMargins(14, 18, 14, 14)
        layout.setSpacing(12)

        titulo = QLabel("Documento")
        titulo.setObjectName("tituloPainel")

        self.nome_documento = QLabel("Nenhum PDF aberto")
        self.nome_documento.setObjectName("textoSecundario")
        self.nome_documento.setWordWrap(True)

        separador = QLabel("NAVEGAÇÃO")
        separador.setObjectName("textoSecundario")

        self.informacao_pagina = QLabel("Página: -- / --")

        self.botao_anterior = QPushButton("Página anterior")
        self.botao_anterior.setEnabled(False)

        self.botao_proxima = QPushButton("Próxima página")
        self.botao_proxima.setEnabled(False)

        layout.addWidget(titulo)
        layout.addWidget(self.nome_documento)
        layout.addSpacing(15)
        layout.addWidget(separador)
        layout.addWidget(self.informacao_pagina)
        layout.addWidget(self.botao_anterior)
        layout.addWidget(self.botao_proxima)
        layout.addStretch()

        return painel

    

    
    def criar_painel_leitura(self):
        """Cria a área central do leitor de PDF."""

        painel = QFrame()
        painel.setObjectName("painel")

        layout = QVBoxLayout(painel)
        layout.setContentsMargins(8, 8, 8, 8)

        self.visualizador_pdf = QWebEngineView()

        # Cria o objeto responsável pela comunicação com JavaScript.
        self.bridge_pdf = PDFTranslatorBridge(self)

        # Recebe o texto enviado pelo JavaScript.
        self.bridge_pdf.texto_recebido.connect(
            self.abrir_menu_traducao
        )

        # Cria o canal de comunicação do Qt.
        self.canal_web = QWebChannel(self.visualizador_pdf.page())

        # Registra o objeto Python com o nome utilizado no JavaScript.
        self.canal_web.registerObject(
            "pdfTranslatorBridge",
            self.bridge_pdf
        )

        # Conecta o canal à página do PDF.js.
        self.visualizador_pdf.page().setWebChannel(
            self.canal_web
        )

        self.carregar_script_qwebchannel()

        self.visualizador_pdf.setHtml("""
            <!DOCTYPE html>
            <html lang="pt-BR">
            <head>
                <meta charset="UTF-8">
                <style>
                    body {
                        background: #191d25;
                        color: #aeb8c8;
                        font-family: sans-serif;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        height: 90vh;
                        text-align: center;
                    }
                </style>
            </head>
            <body>
                <div>
                    <h2>PDF Translator</h2>
                    <p>Abra um documento PDF para começar.</p>
                </div>
            </body>
            </html>
        """)

        layout.addWidget(self.visualizador_pdf)

        return painel



    def criar_painel_traducao(self):
        """Cria o painel lateral de traduções."""

        painel = QFrame()
        painel.setObjectName("painel")
        painel.setMinimumWidth(230)
        painel.setMaximumWidth(420)

        layout = QVBoxLayout(painel)
        layout.setContentsMargins(14, 18, 14, 14)
        layout.setSpacing(12)

        titulo = QLabel("Tradução")
        titulo.setObjectName("tituloPainel")

        idioma = QLabel("Inglês → Português")
        idioma.setObjectName("textoSecundario")

        texto_original = QLabel("TEXTO ORIGINAL")
        texto_original.setObjectName("textoSecundario")

        self.texto_original = QTextEdit()
        self.texto_original.setPlaceholderText(
            "O texto selecionado no PDF aparecerá aqui."
        )
        self.texto_original.setReadOnly(True)

        texto_traduzido = QLabel("TRADUÇÃO")
        texto_traduzido.setObjectName("textoSecundario")

        self.texto_traduzido = QTextEdit()
        self.texto_traduzido.setPlaceholderText(
            "A tradução aparecerá aqui."
        )
        self.texto_traduzido.setReadOnly(True)

        # Adiciona os elementos ao painel na ordem correta.
        layout.addWidget(titulo)
        layout.addWidget(idioma)

        layout.addWidget(texto_original)
        layout.addWidget(self.texto_original, 1)

        layout.addWidget(texto_traduzido)
        layout.addWidget(self.texto_traduzido, 2)

        return painel


    def criar_barra_status(self):
        """Cria a barra inferior de status."""

        barra = QStatusBar()
        self.setStatusBar(barra)

        barra.showMessage("Pronto. Nenhum documento aberto.")

    
    def abrir_pdf(self):
        """Seleciona e carrega um documento PDF."""

        caminho, _ = QFileDialog.getOpenFileName(
            self,
            "Abrir documento PDF",
            str(Path.home()),
            "Arquivos PDF (*.pdf)"
        )

        if not caminho:
            return

        self.arquivo_pdf = Path(caminho).resolve()

        nome = self.arquivo_pdf.name

        self.nome_documento.setText(nome)

        self.servidor_pdf.definir_documento(self.arquivo_pdf)

        url_visualizador = (
            f"{self.url_servidor}/web/viewer.html"
            f"?file=/document.pdf"
        )

        self.visualizador_pdf.setUrl(QUrl(url_visualizador))

        self.statusBar().showMessage(
            f"Documento aberto: {nome}"
        )


    def copiar_traducao(self):
        """Copia o conteúdo do campo de tradução."""

        texto = self.texto_traduzido.toPlainText()

        if not texto.strip():
            self.statusBar().showMessage(
                "Não existe tradução para copiar."
            )
            return

        from PySide6.QtWidgets import QApplication

        QApplication.clipboard().setText(texto)

        self.statusBar().showMessage(
            "Tradução copiada para a área de transferência."
        )

    def mostrar_sobre(self):
        """Exibe informações sobre o aplicativo."""

        QMessageBox.about(
            self,
            "Sobre o PDF Translator",
            "PDF Translator\n\n"
            "Leitor de PDF com tradução por inteligência "
            "artificial executada localmente.\n\n"
            "Versão: 0.1.0"
        )
