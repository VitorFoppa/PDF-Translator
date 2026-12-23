from pathlib import Path

import json

from PySide6.QtCore import (
    QFile,
    QIODevice,
    QPoint,
    QThread,
    QUrl,
    Qt,
)
from PySide6.QtGui import QAction, QCursor
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEngineScript
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QMenu,
    QSplitter,
    QStatusBar,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
)

from app.ai.translation_worker import TranslationWorker
from app.interface.translation_popup import TranslationPopup
from app.pdf.bridge import PDFTranslatorBridge
from app.pdf.ocr_worker import OCRWorker
from app.pdf.local_server import LocalPDFServer
from app.interface.model_manager_window import ModelManagerWindow
from app.paths import caminho_recurso


class MainWindow(QMainWindow):
    """Janela principal do PDF Translator."""

    def atualizar_status_carregamento(self, nome_modelo):
        """Informa qual modelo está sendo carregado."""

        self.statusBar().showMessage(
            f"Carregando modelo: {nome_modelo}..."
        )


    def solicitar_troca_modelo(self, nome_modelo):
        """Solicita ao worker a troca do modelo em uso."""

        if self.troca_modelo_em_andamento:
            QMessageBox.information(
                self,
                "Troca em andamento",
                "Aguarde a conclusão da troca atual."
            )
            return

        self.troca_modelo_em_andamento = True

        self.statusBar().showMessage(
            f"Preparando troca para {nome_modelo}..."
        )

        self.worker_ia.solicitar_troca_modelo.emit(nome_modelo)


    def modelo_trocado_com_sucesso(self, nome_modelo):
        """Atualiza a interface após a troca bem-sucedida."""

        self.troca_modelo_em_andamento = False

        self.statusBar().showMessage(
            f"Modelo ativo: {nome_modelo}"
        )


    def modelo_trocado_com_falha(self, mensagem):
        """Libera a interface após uma falha na troca."""

        self.troca_modelo_em_andamento = False

        QMessageBox.warning(
            self,
            "Falha ao trocar modelo",
            mensagem
        )

    def abrir_gerenciador_modelos(self):
        """Abre o gerenciador de modelos de IA."""

        if self.troca_modelo_em_andamento:
            QMessageBox.information(
                self,
                "Troca em andamento",
                "Aguarde o carregamento do modelo atual terminar."
            )
            return

        janela = ModelManagerWindow(self)

        janela.modelo_selecionado.connect(
            self.solicitar_troca_modelo
        )

        janela.exec()

    def __init__(self):
        super().__init__()

        self.arquivo_pdf = None
        self.janela_traducao = None
        self.pagina_atual = 0

        self.cache_ocr_selecao = {}

        # Cache dos dados OCR estruturados por documento e página.
        self.cache_ocr_estruturado = {}

        # Páginas cujo OCR estruturado está em processamento.
        self.ocr_estruturado_em_andamento = set()

        # Inicializa o servidor local do PDF.js.
        self.servidor_pdf = LocalPDFServer(
            caminho_recurso("resources", "pdfjs")
        )

        self.url_servidor = self.servidor_pdf.iniciar()

        # Configurações da janela.
        self.setWindowTitle("PDF Translator")
        self.setMinimumSize(1000, 650)
        self.resize(1280, 800)

        # Estilo visual da aplicação.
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

        # Monta a interface.
        self.criar_menu()
        self.criar_barra_ferramentas()
        self.criar_area_principal()
        self.criar_barra_status()

        self.troca_modelo_em_andamento = False

        # Inicia os workers somente depois de criar a interface.
        self.iniciar_worker_ia()
        self.iniciar_worker_ocr()

    # =========================================================
    # INTELIGÊNCIA ARTIFICIAL
    # =========================================================

    def iniciar_worker_ia(self):
        """Inicia a thread responsável pelo processamento da IA."""

        self.thread_ia = QThread(self)

        self.worker_ia = TranslationWorker()
        self.worker_ia.moveToThread(self.thread_ia)

        # Quando a thread iniciar, carrega o modelo.
        self.thread_ia.started.connect(
            self.worker_ia.carregar_modelo
        )

        # Recebe os resultados da tradução.
        self.worker_ia.traducao_concluida.connect(
            self.atualizar_traducao
        )

        # Recebe erros do processamento.
        self.worker_ia.erro_ocorrido.connect(
            self.tratar_erro_ia
        )

        # Atualiza a interface quando o modelo estiver pronto.
        self.worker_ia.modelo_carregado.connect(
            self.modelo_ia_pronto
        )

        # Libera o objeto quando a thread terminar.
        self.thread_ia.finished.connect(
            self.worker_ia.deleteLater
        )

        self.statusBar().showMessage(
            "Carregando modelo de inteligência artificial..."
        )

        self.worker_ia.modelo_carregando.connect(
            self.atualizar_status_carregamento
        )

        self.worker_ia.modelo_trocado.connect(
            self.modelo_trocado_com_sucesso
        )

        self.worker_ia.troca_modelo_falhou.connect(
            self.modelo_trocado_com_falha
        )

        self.worker_ia.modelo_descarregado.connect(
            self.thread_ia.quit,
            Qt.ConnectionType.DirectConnection
        )

        self.thread_ia.start()


    def iniciar_worker_ocr(self):
        """Inicia a thread independente de reconhecimento OCR."""

        self.thread_ocr = QThread(self)

        self.worker_ocr = OCRWorker()
        self.worker_ocr.moveToThread(self.thread_ocr)

        # OCR convencional: tradução da página inteira.
        self.worker_ocr.ocr_concluido.connect(
            self.ocr_concluido
        )

        self.worker_ocr.erro_ocorrido.connect(
            self.ocr_falhou
        )

        # OCR estruturado: seleção de palavras e trechos.
        self.worker_ocr.ocr_estruturado_concluido.connect(
            self.ocr_estruturado_concluido
        )

        self.worker_ocr.erro_ocr_estruturado.connect(
            self.ocr_estruturado_falhou
        )

        # Libera o worker quando a thread terminar.
        self.thread_ocr.finished.connect(
            self.worker_ocr.deleteLater
        )

        self.thread_ocr.start()


    def modelo_ia_pronto(self):
        """Atualiza a interface quando o modelo estiver carregado."""

        self.statusBar().showMessage(
            "Modelo de IA carregado. Pronto para traduzir."
        )

    def atualizar_traducao(self, texto_original, traducao):
        """Apresenta a tradução recebida do worker."""

        # Evita que uma tradução antiga sobrescreva uma seleção nova.
        if self.texto_original.toPlainText() != texto_original:
            return

        # Atualiza o painel lateral.
        self.texto_traduzido.setPlainText(traducao)

        # Atualiza a janela flutuante, se ela ainda estiver aberta
        # e apresentar o mesmo texto original.
        if self.janela_traducao is not None:
            if (
                self.janela_traducao.campo_original.toPlainText()
                == texto_original
            ):
                self.janela_traducao.campo_traducao.setPlainText(
                    traducao
                )

        self.statusBar().showMessage(
            "Tradução concluída."
        )

    def tratar_erro_ia(self, mensagem):
        """Apresenta erros relacionados ao processamento da IA."""

        self.statusBar().showMessage(
            f"Erro na inteligência artificial: {mensagem}"
        )

        QMessageBox.warning(
            self,
            "Erro na tradução",
            mensagem
        )

    # =========================================================
    # COMUNICAÇÃO COM PDF.JS
    # =========================================================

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

    # =========================================================
    # TRADUÇÃO
    # =========================================================

    def preparar_traducao(self, texto):
        """Exibe a seleção e solicita sua tradução à IA."""

        texto = texto.strip()

        if not texto:
            return

        if self.troca_modelo_em_andamento:
            self.statusBar().showMessage(
                "Aguarde o carregamento do novo modelo."
            )
            return

        # Atualiza o painel lateral.
        self.texto_original.setPlainText(texto)

        self.texto_traduzido.setPlainText(
            "Aguardando tradução..."
        )

        # Fecha uma janela anterior, caso exista.
        if self.janela_traducao is not None:
            self.janela_traducao.close()

        # Cria a janela flutuante.
        self.janela_traducao = TranslationPopup(
            texto,
            self
        )

        self.janela_traducao.campo_traducao.setPlainText(
            "Carregando modelo ou aguardando tradução..."
        )

        # Posiciona próximo ao cursor.
        self.janela_traducao.move(
            QCursor.pos() + QPoint(15, 15)
        )

        self.janela_traducao.show()
        self.janela_traducao.raise_()

        self.statusBar().showMessage(
            "Solicitando tradução..."
        )

        # Solicita a tradução sem bloquear a interface.
        self.worker_ia.solicitar_traducao.emit(texto)

    

    def traduzir_pagina_atual(self):
        """Solicita ao PDF.js a tradução da página atual."""

        self.statusBar().showMessage(
            "Extraindo texto da página atual..."
        )

        script = """
            (() => {
                if (
                    !window.PDFTranslatorBridge ||
                    !window.PDFTranslatorBridge.traduzirPaginaAtual
                ) {
                    return "bridge_js_indisponivel";
                }

                return window.PDFTranslatorBridge.traduzirPaginaAtual();
            })();
        """

        def verificar_resultado(resultado):
            if resultado == "bridge_js_indisponivel":
                self.statusBar().showMessage(
                    "Integração JavaScript do PDF Translator indisponível."
                )

            elif resultado == "comunicacao_indisponivel":
                self.statusBar().showMessage(
                    "Aguarde a conexão com o PDF.js."
                )

            elif resultado == "pdf_indisponivel":
                self.statusBar().showMessage(
                    "Abra um PDF antes de traduzir."
                )

            elif resultado == "iniciado":
                self.statusBar().showMessage(
                    "Página extraída. Preparando tradução..."
                )

        self.visualizador_pdf.page().runJavaScript(
            script,
            verificar_resultado
        )



    # =========================================================
    # MENU SUPERIOR
    # =========================================================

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
        acao_modelos.triggered.connect(
            self.abrir_gerenciador_modelos
        )

        menu_ia.addAction(acao_modelos)

        menu_ajuda = self.menuBar().addMenu("Ajuda")

        acao_sobre = QAction("Sobre o PDF Translator", self)
        acao_sobre.triggered.connect(self.mostrar_sobre)

        menu_ajuda.addAction(acao_sobre)

    # =========================================================
    # BARRA DE FERRAMENTAS
    # =========================================================

    def criar_barra_ferramentas(self):
        """Cria a barra de ferramentas."""

        toolbar = QToolBar("Ferramentas")
        toolbar.setMovable(False)

        self.addToolBar(toolbar)

        botao_abrir = QPushButton("Abrir PDF")
        botao_abrir.clicked.connect(self.abrir_pdf)

        toolbar.addWidget(botao_abrir)

        toolbar.addSeparator()

        botao_traduzir = QPushButton("Traduzir página")

        botao_traduzir.setToolTip(
            "Traduz todo o conteúdo da página atual do PDF."
        )

        botao_traduzir.clicked.connect(
            self.traduzir_pagina_atual
        )

        toolbar.addWidget(botao_traduzir)

        toolbar.addSeparator()

        identificacao = QLabel("PDF Translator")

        identificacao.setStyleSheet(
            "font-size: 12pt; font-weight: bold; padding-left: 10px;"
        )

        toolbar.addWidget(identificacao)

    # =========================================================
    # ÁREA PRINCIPAL
    # =========================================================

    def criar_area_principal(self):
        """Organiza os três painéis principais."""

        divisor = QSplitter(Qt.Orientation.Horizontal)

        painel_documento = self.criar_painel_documento()
        painel_leitura = self.criar_painel_leitura()
        painel_traducao = self.criar_painel_traducao()

        # Conecta os controles de navegação do painel ao PDF.js.
        self.botao_anterior.clicked.connect(
            self.ir_para_pagina_anterior
        )

        self.botao_proxima.clicked.connect(
            self.ir_para_proxima_pagina
        )

        # Recebe as mudanças de página enviadas pelo PDF.js.
        self.bridge_pdf.pagina_atualizada.connect(
            self.atualizar_informacao_pagina
        )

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

        # Recebe a página completa e utiliza o mesmo fluxo de tradução.
        self.bridge_pdf.pagina_recebida.connect(
            self.preparar_traducao
        )

        # Recebe possíveis erros na extração do texto.
        self.bridge_pdf.erro_pagina.connect(
            lambda mensagem: self.statusBar().showMessage(mensagem)
        )

        self.bridge_pdf.ocr_estruturado_solicitado.connect(
            self.solicitar_ocr_estruturado
        )

        # Encaminha solicitações de OCR para o worker independente.
        self.bridge_pdf.ocr_solicitado.connect(
            self.solicitar_ocr_pagina
        )

        # Cria o canal de comunicação do Qt.
        self.canal_web = QWebChannel(
            self.visualizador_pdf.page()
        )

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

        # Tela inicial do leitor.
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

    # =========================================================
    # BARRA DE STATUS
    # =========================================================

    def criar_barra_status(self):
        """Cria a barra inferior de status."""

        barra = QStatusBar()
        self.setStatusBar(barra)

        barra.showMessage(
            "Pronto. Nenhum documento aberto."
        )

    
    def solicitar_ocr_selecao(self, numero_pagina):
        """Solicita OCR estruturado para permitir seleção com o mouse."""

        if self.arquivo_pdf is None:
            return

        if not self.thread_ocr.isRunning():
            self.statusBar().showMessage(
                "O serviço OCR não está disponível."
            )
            return

        caminho = str(self.arquivo_pdf)
        chave = (caminho, numero_pagina)

        # Se já temos os dados, reutiliza sem executar OCR novamente.
        if chave in self.cache_ocr_estruturado:
            dados = self.cache_ocr_estruturado[chave]

            self.bridge_pdf.ocr_estruturado_disponivel.emit(
                numero_pagina,
                dados,
            )
            return

        # Evita solicitações simultâneas para a mesma página.
        if chave in self.ocr_estruturado_em_andamento:
            return

        self.ocr_estruturado_em_andamento.add(chave)

        self.statusBar().showMessage(
            f"Preparando seleção de texto da página {numero_pagina}..."
        )

        self.worker_ocr.solicitar_ocr_estruturado.emit(
            caminho,
            numero_pagina,
        )


    def ocr_estruturado_concluido(
        self,
        caminho_pdf,
        numero_pagina,
        dados,
    ):
        """Recebe e disponibiliza os dados estruturados ao PDF.js."""

        chave = (caminho_pdf, numero_pagina)

        self.ocr_estruturado_em_andamento.discard(chave)

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        # Guarda o resultado para reutilização.
        self.cache_ocr_estruturado[chave] = dados

        # Só injeta os dados se o usuário ainda estiver nessa página.
        if self.pagina_atual != numero_pagina:
            return

        self.bridge_pdf.ocr_estruturado_disponivel.emit(
            numero_pagina,
            dados,
        )

        self.statusBar().showMessage(
            f"Seleção por OCR disponível na página {numero_pagina}."
        )


    def ocr_estruturado_falhou(
        self,
        caminho_pdf,
        numero_pagina,
        mensagem,
    ):
        """Trata falhas do OCR estruturado."""

        chave = (caminho_pdf, numero_pagina)

        self.ocr_estruturado_em_andamento.discard(chave)

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        if self.pagina_atual != numero_pagina:
            return

        self.statusBar().showMessage(
            f"Falha ao preparar seleção por OCR: {mensagem}"
        )


    def solicitar_ocr_pagina(self, numero_pagina):
        """Solicita OCR para a página indicada pelo PDF.js."""

        if self.arquivo_pdf is None:
            self.statusBar().showMessage(
                "Nenhum documento PDF está aberto."
            )
            return

        if not self.thread_ocr.isRunning():
            self.statusBar().showMessage(
                "O serviço OCR não está disponível."
            )
            return

        caminho = str(self.arquivo_pdf)

        self.statusBar().showMessage(
            f"Reconhecendo texto da página {numero_pagina}..."
        )

        self.worker_ocr.solicitar_ocr.emit(
            caminho,
            numero_pagina,
        )

    
    def solicitar_ocr_estruturado(self, numero_pagina):
        """Solicita OCR com coordenadas para seleção de texto."""

        if self.arquivo_pdf is None:
            return

        if not self.thread_ocr.isRunning():
            self.statusBar().showMessage(
                "O serviço OCR não está disponível."
            )
            return

        caminho = str(self.arquivo_pdf)
        chave = (caminho, numero_pagina)

        # Se já reconhecemos a página, reutilizamos os dados.
        if chave in self.cache_ocr_selecao:
            self.enviar_ocr_estruturado_ao_pdfjs(
                numero_pagina,
                self.cache_ocr_selecao[chave],
            )
            return

        # Evita solicitações simultâneas da mesma página.
        if not hasattr(self, "ocr_selecao_em_andamento"):
            self.ocr_selecao_em_andamento = set()

        if chave in self.ocr_selecao_em_andamento:
            return

        self.ocr_selecao_em_andamento.add(chave)

        self.statusBar().showMessage(
            f"Preparando seleção de texto da página {numero_pagina}..."
        )

        self.worker_ocr.solicitar_ocr_estruturado.emit(
            caminho,
            numero_pagina,
        )


    def ocr_estruturado_concluido(
        self,
        caminho_pdf,
        numero_pagina,
        dados,
    ):
        """Recebe as coordenadas OCR e envia ao PDF.js."""

        chave = (caminho_pdf, numero_pagina)

        if hasattr(self, "ocr_selecao_em_andamento"):
            self.ocr_selecao_em_andamento.discard(chave)

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        # Guarda o resultado para não repetir o reconhecimento.
        self.cache_ocr_selecao[chave] = dados

        # Só injeta a camada se a página ainda for a atual.
        if self.pagina_atual != numero_pagina:
            return

        self.enviar_ocr_estruturado_ao_pdfjs(
            numero_pagina,
            dados,
        )


    def enviar_ocr_estruturado_ao_pdfjs(
        self,
        numero_pagina,
        dados,
    ):
        """Entrega somente as linhas OCR necessárias ao JavaScript."""

        dados_otimizados = {
            "largura_imagem": dados["largura_imagem"],
            "altura_imagem": dados["altura_imagem"],
            "linhas": [
                {
                    "texto": linha["texto"],
                    "x": linha["x"],
                    "y": linha["y"],
                    "largura": linha["largura"],
                    "altura": linha["altura"],
                }
                for linha in dados["linhas"]
            ],
        }

        dados_json = json.dumps(
            dados_otimizados,
            ensure_ascii=False,
            separators=(",", ":"),
        )

        dados_json_js = json.dumps(dados_json)

        script = f"""
            (() => {{
                if (
                    window.PDFTranslatorBridge &&
                    window.PDFTranslatorBridge.aplicarOCRPagina
                ) {{
                    window.PDFTranslatorBridge.aplicarOCRPagina(
                        {numero_pagina},
                        {dados_json_js}
                    );
                }}
            }})();
        """

        self.visualizador_pdf.page().runJavaScript(script)

        self.statusBar().showMessage(
            f"Texto selecionável preparado na página {numero_pagina}."
        )


    def ocr_estruturado_falhou(
        self,
        caminho_pdf,
        numero_pagina,
        mensagem,
    ):
        """Apresenta falhas no OCR estruturado."""

        chave = (caminho_pdf, numero_pagina)

        if hasattr(self, "ocr_selecao_em_andamento"):
            self.ocr_selecao_em_andamento.discard(chave)

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        if self.pagina_atual != numero_pagina:
            return

        self.statusBar().showMessage(
            f"Não foi possível preparar a seleção OCR: {mensagem}"
        )


    def ocr_concluido(self, caminho_pdf, numero_pagina, texto):
        """Recebe o texto reconhecido e encaminha para tradução."""

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        if self.pagina_atual != numero_pagina:
            self.statusBar().showMessage(
                "Resultado OCR descartado: a página mudou."
            )
            return

        self.statusBar().showMessage(
            f"OCR concluído na página {numero_pagina}."
        )

        self.preparar_traducao(texto)

    def ocr_falhou(self, caminho_pdf, numero_pagina, mensagem):
        """Apresenta falhas do reconhecimento OCR."""

        if self.arquivo_pdf is None:
            return

        if str(self.arquivo_pdf) != caminho_pdf:
            return

        if self.pagina_atual != numero_pagina:
            return

        self.statusBar().showMessage(
            f"Falha no OCR da página {numero_pagina}: {mensagem}"
        )

    # =========================================================
    # NAVEGAÇÃO DO DOCUMENTO
    # =========================================================

    def ir_para_pagina_anterior(self):
        """Navega para a página anterior do PDF."""

        self.visualizador_pdf.page().runJavaScript("""
            if (
                window.PDFViewerApplication &&
                window.PDFViewerApplication.pdfViewer
            ) {
                window.PDFViewerApplication.pdfViewer.previousPage();
            }
        """)

    def ir_para_proxima_pagina(self):
        """Navega para a próxima página do PDF."""

        self.visualizador_pdf.page().runJavaScript("""
            if (
                window.PDFViewerApplication &&
                window.PDFViewerApplication.pdfViewer
            ) {
                window.PDFViewerApplication.pdfViewer.nextPage();
            }
        """)

    def atualizar_informacao_pagina(
        self,
        pagina_atual,
        total_paginas
    ):
        """Atualiza o indicador e os botões de navegação."""

        self.pagina_atual = pagina_atual if total_paginas > 0 else 0

        if total_paginas <= 0:
            self.informacao_pagina.setText("Página: -- / --")
            self.botao_anterior.setEnabled(False)
            self.botao_proxima.setEnabled(False)
            return

        self.informacao_pagina.setText(
            f"Página: {pagina_atual} / {total_paginas}"
        )

        self.botao_anterior.setEnabled(
            pagina_atual > 1
        )

        self.botao_proxima.setEnabled(
            pagina_atual < total_paginas
        )

    # =========================================================
    # ARQUIVOS PDF
    # =========================================================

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
        self.pagina_atual = 0

        # Descarta dados OCR do documento anterior.
        self.cache_ocr_estruturado.clear()
        self.ocr_estruturado_em_andamento.clear()

        self.cache_ocr_selecao.clear()

        if hasattr(self, "ocr_selecao_em_andamento"):
            self.ocr_selecao_em_andamento.clear()

        nome = self.arquivo_pdf.name

        self.nome_documento.setText(nome)

        self.servidor_pdf.definir_documento(
            self.arquivo_pdf
        )

        url_visualizador = (
            f"{self.url_servidor}/web/viewer.html"
            f"?file=/document.pdf"
        )

        self.visualizador_pdf.setUrl(
            QUrl(url_visualizador)
        )

        self.statusBar().showMessage(
            f"Documento aberto: {nome}"
        )

    # =========================================================
    # OUTRAS AÇÕES
    # =========================================================

    def copiar_traducao(self):
        """Copia o conteúdo do campo de tradução."""

        texto = self.texto_traduzido.toPlainText()

        if not texto.strip():
            self.statusBar().showMessage(
                "Não existe tradução para copiar."
            )
            return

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

    # =========================================================
    # ENCERRAMENTO
    # =========================================================

    def closeEvent(self, evento):
        """Encerra a aplicação aguardando as threads de IA e OCR."""

        if getattr(self, "_encerramento_finalizado", False):
            if hasattr(self, "servidor_pdf"):
                self.servidor_pdf.encerrar()

            evento.accept()
            return

        if getattr(self, "_encerramento_iniciado", False):
            evento.ignore()
            return

        threads_ativas = []

        if hasattr(self, "thread_ia") and self.thread_ia.isRunning():
            threads_ativas.append(self.thread_ia)

        if hasattr(self, "thread_ocr") and self.thread_ocr.isRunning():
            threads_ativas.append(self.thread_ocr)

        if not threads_ativas:
            if hasattr(self, "servidor_pdf"):
                self.servidor_pdf.encerrar()

            evento.accept()
            return

        self._encerramento_iniciado = True

        # Aguarda a finalização de todas as threads ativas.
        for thread in threads_ativas:
            thread.finished.connect(
                self._verificar_threads_encerradas
            )

        # Solicita o encerramento da IA.
        if hasattr(self, "thread_ia") and self.thread_ia.isRunning():
            self.worker_ia.solicitar_encerramento.emit()

        # A thread OCR termina após concluir o processamento atual.
        if hasattr(self, "thread_ocr") and self.thread_ocr.isRunning():
            self.thread_ocr.quit()

        evento.ignore()

    def _verificar_threads_encerradas(self):
        """Verifica se todas as threads terminaram."""

        ia_ativa = (
            hasattr(self, "thread_ia")
            and self.thread_ia.isRunning()
        )

        ocr_ativo = (
            hasattr(self, "thread_ocr")
            and self.thread_ocr.isRunning()
        )

        if not ia_ativa and not ocr_ativo:
            self._finalizar_fechamento()

    def _finalizar_fechamento(self):
        """Fecha a janela depois que todas as threads terminarem."""

        if getattr(self, "_encerramento_finalizado", False):
            return

        self._encerramento_finalizado = True
        self.close()
