
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCloseEvent

from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QTabWidget,
    QVBoxLayout,
)

from app.ai.model_manager import ModelManager
from app.ai.model_catalog import ModelCatalog
from app.ai.model_download_worker import ModelDownloadWorker


class ModelManagerWindow(QDialog):
    """Janela de gerenciamento dos modelos de inteligência artificial."""

    modelo_selecionado = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.gerenciador = ModelManager()
        self.catalogo = ModelCatalog()
        self.worker_download = None

        self.setWindowTitle("Gerenciador de modelos")
        self.setMinimumSize(680, 540)
        self.resize(760, 590)

        self.criar_interface()
        self.carregar_modelos()
        self.carregar_catalogo()

    def criar_interface(self):
        """Monta os componentes visuais da janela."""

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)
        layout_principal.setSpacing(14)

        titulo = QLabel("Gerenciador de modelos")
        titulo.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        descricao = QLabel(
            "Gerencie os modelos de IA instalados ou "
            "consulte os modelos disponíveis para download."
        )
        descricao.setStyleSheet("color: #9ba4b2;")
        descricao.setWordWrap(True)

        self.abas = QTabWidget()

        self.aba_instalados = self.criar_aba_instalados()
        self.aba_catalogo = self.criar_aba_catalogo()

        self.abas.addTab(self.aba_instalados, "Instalados")
        self.abas.addTab(self.aba_catalogo, "Catálogo")

        self.botao_fechar = QPushButton("Fechar")
        self.botao_fechar.clicked.connect(self.close)

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(descricao)
        layout_principal.addWidget(self.abas, 1)
        layout_principal.addWidget(self.botao_fechar)

        self.setStyleSheet("""
            QDialog {
                background-color: #171a21;
                color: #e6e8ec;
            }

            QLabel {
                color: #e6e8ec;
            }

            QTabWidget::pane {
                border: 1px solid #343b49;
                border-radius: 6px;
                background-color: #171a21;
            }

            QTabBar::tab {
                background-color: #252b36;
                color: #cbd2dc;
                padding: 9px 18px;
                margin-right: 3px;
            }

            QTabBar::tab:selected {
                background-color: #35445a;
                color: white;
            }

            QListWidget {
                background-color: #20242d;
                border: 1px solid #343b49;
                border-radius: 8px;
                padding: 6px;
            }

            QListWidget::item {
                padding: 10px;
                border-radius: 5px;
            }

            QListWidget::item:selected {
                background-color: #35445a;
            }

            QPushButton {
                background-color: #303746;
                border: 1px solid #414b5e;
                border-radius: 6px;
                padding: 9px 12px;
            }

            QPushButton:hover {
                background-color: #3c4658;
            }

            QPushButton:disabled {
                color: #777f8c;
                background-color: #272c35;
            }

            QFrame#detalhes {
                background-color: #20242d;
                border: 1px solid #343b49;
                border-radius: 8px;
            }

            QProgressBar {
                background-color: #20242d;
                border: 1px solid #414b5e;
                border-radius: 5px;
                text-align: center;
                padding: 2px;
            }

            QProgressBar::chunk {
                background-color: #3977b8;
                border-radius: 3px;
            }
        """)

    def criar_painel_detalhes(self):
        """Cria o painel utilizado para exibir detalhes dos modelos."""

        painel = QFrame()
        painel.setObjectName("detalhes")

        layout = QVBoxLayout(painel)

        nome = QLabel("Selecione um modelo")
        nome.setStyleSheet(
            "font-size: 13px; font-weight: bold; border: none;"
        )

        tamanho = QLabel("Tamanho: --")
        tamanho.setStyleSheet(
            "color: #9ba4b2; border: none;"
        )

        status = QLabel("Status: --")
        status.setStyleSheet(
            "color: #9ba4b2; border: none;"
        )

        layout.addWidget(nome)
        layout.addWidget(tamanho)
        layout.addWidget(status)

        return painel, nome, tamanho, status

    def criar_aba_instalados(self):
        """Cria a aba com os modelos instalados."""

        aba = QFrame()
        layout = QVBoxLayout(aba)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        self.lista_modelos = QListWidget()
        self.lista_modelos.setSpacing(5)

        self.lista_modelos.currentItemChanged.connect(
            self.atualizar_detalhes
        )

        (
            self.painel_detalhes,
            self.nome_modelo,
            self.tamanho_modelo,
            self.status_modelo,
        ) = self.criar_painel_detalhes()

        botoes = QHBoxLayout()

        self.botao_atualizar = QPushButton("Atualizar lista")
        self.botao_atualizar.clicked.connect(
            self.carregar_modelos
        )

        self.botao_ativar = QPushButton("Ativar modelo")
        self.botao_ativar.clicked.connect(
            self.ativar_modelo
        )

        self.botao_remover = QPushButton("Remover modelo")
        self.botao_remover.clicked.connect(
            self.remover_modelo
        )

        botoes.addWidget(self.botao_atualizar)
        botoes.addWidget(self.botao_ativar)
        botoes.addWidget(self.botao_remover)

        layout.addWidget(self.lista_modelos, 1)
        layout.addWidget(self.painel_detalhes)
        layout.addLayout(botoes)

        return aba

    def criar_aba_catalogo(self):
        """Cria a aba com os modelos disponíveis para download."""

        aba = QFrame()
        layout = QVBoxLayout(aba)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        descricao = QLabel(
            "Modelos disponíveis para instalação no PDF Translator."
        )
        descricao.setStyleSheet("color: #9ba4b2;")
        descricao.setWordWrap(True)

        self.lista_catalogo = QListWidget()
        self.lista_catalogo.setSpacing(5)

        self.lista_catalogo.currentItemChanged.connect(
            self.atualizar_detalhes_catalogo
        )

        (
            self.painel_detalhes_catalogo,
            self.nome_catalogo,
            self.tamanho_catalogo,
            self.status_catalogo,
        ) = self.criar_painel_detalhes()

        self.rotulo_progresso = QLabel("Aguardando download...")
        self.rotulo_progresso.setStyleSheet(
            "color: #9ba4b2;"
        )

        self.barra_progresso = QProgressBar()
        self.barra_progresso.setRange(0, 100)
        self.barra_progresso.setValue(0)
        self.barra_progresso.setVisible(False)

        self.botao_cancelar = QPushButton("Cancelar download")
        self.botao_cancelar.setEnabled(False)
        self.botao_cancelar.clicked.connect(
            self.cancelar_download
        )

        botoes = QHBoxLayout()

        self.botao_atualizar_catalogo = QPushButton(
            "Atualizar catálogo"
        )
        self.botao_atualizar_catalogo.clicked.connect(
            self.carregar_catalogo
        )

        self.botao_baixar = QPushButton("Baixar modelo")
        self.botao_baixar.setEnabled(False)
        self.botao_baixar.clicked.connect(
            self.iniciar_download
        )

        botoes.addWidget(self.botao_atualizar_catalogo)
        botoes.addWidget(self.botao_baixar)
        botoes.addWidget(self.botao_cancelar)

        layout.addWidget(descricao)
        layout.addWidget(self.lista_catalogo, 1)
        layout.addWidget(self.painel_detalhes_catalogo)
        layout.addWidget(self.rotulo_progresso)
        layout.addWidget(self.barra_progresso)
        layout.addLayout(botoes)

        return aba

    def carregar_modelos(self):
        """Atualiza a lista de modelos instalados."""

        self.lista_modelos.clear()

        modelos = self.gerenciador.listar_modelos()

        for modelo in modelos:
            nome = modelo["nome"]

            texto = (
                f"● {nome} — ATIVO"
                if modelo["ativo"]
                else nome
            )

            item = QListWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, nome)

            self.lista_modelos.addItem(item)

        if modelos:
            self.lista_modelos.setCurrentRow(0)
        else:
            self.atualizar_detalhes(None)

        self.carregar_catalogo()

    def atualizar_detalhes(self, item_atual, item_anterior=None):
        """Apresenta os detalhes do modelo instalado selecionado."""

        if item_atual is None:
            self.nome_modelo.setText("Nenhum modelo instalado")
            self.tamanho_modelo.setText("Tamanho: --")
            self.status_modelo.setText("Status: --")
            self.atualizar_botoes()
            return

        nome = item_atual.data(Qt.ItemDataRole.UserRole)

        modelo = next(
            (
                item
                for item in self.gerenciador.listar_modelos()
                if item["nome"] == nome
            ),
            None,
        )

        if modelo is None:
            return

        self.nome_modelo.setText(modelo["nome"])
        self.tamanho_modelo.setText(
            f"Tamanho: {modelo['tamanho_mb']:.2f} MB"
        )

        self.status_modelo.setText(
            "Status: Modelo ativo"
            if modelo["ativo"]
            else "Status: Instalado"
        )

        self.atualizar_botoes()

    def atualizar_botoes(self):
        """Controla os botões conforme a seleção atual."""

        item = self.lista_modelos.currentItem()

        if item is None:
            self.botao_ativar.setEnabled(False)
            self.botao_remover.setEnabled(False)
            return

        nome = item.data(Qt.ItemDataRole.UserRole)
        modelo_ativo = self.gerenciador.obter_modelo_ativo()

        ativo = (
            modelo_ativo is not None
            and modelo_ativo.name == nome
        )

        self.botao_ativar.setEnabled(
            not ativo and self.worker_download is None
        )
        self.botao_remover.setEnabled(
            not ativo and self.worker_download is None
        )

    def carregar_catalogo(self):
        """Atualiza a lista de modelos disponíveis no catálogo."""

        self.lista_catalogo.clear()

        modelos = self.catalogo.listar_modelos()

        for modelo in modelos:
            if modelo["instalado"]:
                texto = f"✓ {modelo['nome']} — INSTALADO"
            else:
                texto = modelo["nome"]

            item = QListWidgetItem(texto)
            item.setData(
                Qt.ItemDataRole.UserRole,
                modelo["id"],
            )

            self.lista_catalogo.addItem(item)

        if modelos:
            self.lista_catalogo.setCurrentRow(0)
        else:
            self.atualizar_detalhes_catalogo(None)

    def atualizar_detalhes_catalogo(
        self,
        item_atual,
        item_anterior=None,
    ):
        """Apresenta os detalhes do modelo selecionado no catálogo."""

        if item_atual is None:
            self.nome_catalogo.setText("Selecione um modelo")
            self.tamanho_catalogo.setText("Tamanho: --")
            self.status_catalogo.setText("Status: --")
            self.botao_baixar.setEnabled(False)
            return

        identificador = item_atual.data(
            Qt.ItemDataRole.UserRole
        )

        try:
            modelo = self.catalogo.obter_modelo(identificador)
        except ValueError:
            return

        modelos_instalados = {
            item["nome"]
            for item in self.gerenciador.listar_modelos()
        }

        instalado = modelo["arquivo"] in modelos_instalados

        self.nome_catalogo.setText(modelo["nome"])
        self.tamanho_catalogo.setText(
            f"Tamanho: {modelo['tamanho']}"
        )

        if instalado:
            self.status_catalogo.setText("Status: Já instalado")
        else:
            self.status_catalogo.setText(
                f"Status: Disponível para download\n"
                f"Formato: {modelo['formato']} | "
                f"Quantização: {modelo['quantizacao']}"
            )

        self.botao_baixar.setEnabled(
            not instalado and self.worker_download is None
        )

    def iniciar_download(self):
        """Inicia o download do modelo selecionado."""

        if self.worker_download is not None:
            return

        item = self.lista_catalogo.currentItem()

        if item is None:
            return

        identificador = item.data(Qt.ItemDataRole.UserRole)

        try:
            modelo = self.catalogo.obter_modelo(identificador)

            self.worker_download = ModelDownloadWorker(
                modelo,
                self.gerenciador.diretorio_modelos,
                self,
            )

            self.worker_download.progresso.connect(
                self.atualizar_progresso
            )

            self.worker_download.download_concluido.connect(
                self.download_concluido
            )

            self.worker_download.erro_ocorrido.connect(
                self.download_falhou
            )

            self.worker_download.finished.connect(
                self.finalizar_worker
            )

            self.barra_progresso.setValue(0)
            self.barra_progresso.setVisible(True)

            self.rotulo_progresso.setText(
                f"Baixando {modelo['nome']}..."
            )

            self.botao_baixar.setEnabled(False)
            self.botao_atualizar_catalogo.setEnabled(False)
            self.botao_atualizar.setEnabled(False)
            self.botao_ativar.setEnabled(False)
            self.botao_remover.setEnabled(False)
            self.botao_cancelar.setEnabled(True)

            self.worker_download.start()

        except (ValueError, OSError) as erro:
            self.worker_download = None

            QMessageBox.warning(
                self,
                "Erro ao iniciar download",
                str(erro),
            )

    def atualizar_progresso(self, baixado, total):
        """Atualiza a barra e o texto de progresso."""

        if total <= 0:
            self.rotulo_progresso.setText(
                f"Baixados: {self.formatar_tamanho(baixado)}"
            )
            return

        percentual = int((baixado / total) * 100)

        self.barra_progresso.setValue(percentual)

        self.rotulo_progresso.setText(
            f"{self.formatar_tamanho(baixado)} de "
            f"{self.formatar_tamanho(total)} "
            f"({percentual}%)"
        )

    @staticmethod
    def formatar_tamanho(tamanho):
        """Converte bytes para uma unidade legível."""

        mb = tamanho / (1024 * 1024)

        if mb >= 1024:
            return f"{mb / 1024:.2f} GB"

        return f"{mb:.2f} MB"

    def cancelar_download(self):
        """Solicita o cancelamento do download."""

        if self.worker_download is None:
            return

        self.worker_download.cancelar()

        self.botao_cancelar.setEnabled(False)

        self.rotulo_progresso.setText(
            "Cancelando download..."
        )

    def download_concluido(self, caminho):
        """Trata a conclusão de um download validado."""

        self.rotulo_progresso.setText(
            "Download concluído e SHA-256 validado."
        )

        self.barra_progresso.setValue(100)

        QMessageBox.information(
            self,
            "Modelo instalado",
            "O modelo foi baixado e validado com sucesso.\n\n"
            f"Arquivo: {caminho}\n\n"
            "Ele já está disponível na aba Instalados.",
        )

        self.carregar_modelos()
        self.lista_catalogo.setCurrentRow(0)

    def download_falhou(self, mensagem):
        """Apresenta erros ocorridos durante o download."""

        self.rotulo_progresso.setText(
            "Download não concluído."
        )

        self.barra_progresso.setValue(0)

        QMessageBox.warning(
            self,
            "Erro no download",
            mensagem,
        )

    def finalizar_worker(self):
        """Libera o worker depois que a thread termina."""

        worker = self.worker_download

        if worker is not None:
            self.worker_download = None
            worker.deleteLater()

        self.botao_cancelar.setEnabled(False)
        self.botao_atualizar_catalogo.setEnabled(True)
        self.botao_atualizar.setEnabled(True)

        self.atualizar_botoes()
        self.carregar_catalogo()

    def ativar_modelo(self):
        """Salva a seleção do modelo."""

        item = self.lista_modelos.currentItem()

        if item is None:
            return

        nome = item.data(Qt.ItemDataRole.UserRole)

        try:
            self.gerenciador.ativar_modelo(nome)
            self.modelo_selecionado.emit(nome)

            QMessageBox.information(
                self,
                "Modelo selecionado",
                f"O modelo {nome} foi selecionado.\n\n"
                "O PDF Translator está preparando a troca do modelo.",
            )

            self.accept()

        except (ValueError, FileNotFoundError, OSError) as erro:
            QMessageBox.warning(
                self,
                "Erro ao ativar modelo",
                str(erro),
            )

    def remover_modelo(self):
        """Remove um modelo que não esteja ativo."""

        if self.worker_download is not None:
            return

        item = self.lista_modelos.currentItem()

        if item is None:
            return

        nome = item.data(Qt.ItemDataRole.UserRole)

        resposta = QMessageBox.question(
            self,
            "Remover modelo",
            f"Deseja realmente remover o modelo {nome}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if resposta != QMessageBox.StandardButton.Yes:
            return

        try:
            self.gerenciador.remover_modelo(nome)

            QMessageBox.information(
                self,
                "Modelo removido",
                f"O modelo {nome} foi removido.",
            )

            self.carregar_modelos()

        except (ValueError, FileNotFoundError, OSError) as erro:
            QMessageBox.warning(
                self,
                "Erro ao remover modelo",
                str(erro),
            )

    def closeEvent(self, evento: QCloseEvent):
        """Impede fechar a janela enquanto o download estiver ativo."""

        if self.worker_download is not None:
            QMessageBox.warning(
                self,
                "Download em andamento",
                "Cancele ou aguarde o término do download "
                "antes de fechar o gerenciador.",
            )
            evento.ignore()
            return

        evento.accept()
