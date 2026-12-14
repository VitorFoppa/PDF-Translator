from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from app.ai.model_manager import ModelManager


class ModelManagerWindow(QDialog):
    """Janela de gerenciamento dos modelos de inteligência artificial."""

    modelo_selecionado = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.gerenciador = ModelManager()

        self.setWindowTitle("Gerenciador de modelos")
        self.setMinimumSize(620, 450)
        self.resize(700, 500)

        self.criar_interface()
        self.carregar_modelos()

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
            "Gerencie os modelos de inteligência artificial "
            "instalados no computador."
        )
        descricao.setStyleSheet("color: #9ba4b2;")
        descricao.setWordWrap(True)

        self.lista_modelos = QListWidget()
        self.lista_modelos.setSpacing(5)
        self.lista_modelos.currentItemChanged.connect(
            self.atualizar_detalhes
        )

        self.detalhes = QFrame()
        self.detalhes.setStyleSheet("""
            QFrame {
                background-color: #20242d;
                border: 1px solid #343b49;
                border-radius: 8px;
            }
        """)

        layout_detalhes = QVBoxLayout(self.detalhes)

        self.nome_modelo = QLabel("Selecione um modelo")
        self.nome_modelo.setStyleSheet(
            "font-size: 13px; font-weight: bold; border: none;"
        )

        self.tamanho_modelo = QLabel("Tamanho: --")
        self.tamanho_modelo.setStyleSheet(
            "color: #9ba4b2; border: none;"
        )

        self.status_modelo = QLabel("Status: --")
        self.status_modelo.setStyleSheet(
            "color: #9ba4b2; border: none;"
        )

        layout_detalhes.addWidget(self.nome_modelo)
        layout_detalhes.addWidget(self.tamanho_modelo)
        layout_detalhes.addWidget(self.status_modelo)

        layout_botoes = QHBoxLayout()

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

        self.botao_fechar = QPushButton("Fechar")
        self.botao_fechar.clicked.connect(self.close)

        layout_botoes.addWidget(self.botao_atualizar)
        layout_botoes.addWidget(self.botao_ativar)
        layout_botoes.addWidget(self.botao_remover)
        layout_botoes.addWidget(self.botao_fechar)

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(descricao)
        layout_principal.addWidget(self.lista_modelos, 1)
        layout_principal.addWidget(self.detalhes)
        layout_principal.addLayout(layout_botoes)

        self.setStyleSheet("""
            QDialog {
                background-color: #171a21;
                color: #e6e8ec;
            }

            QLabel {
                color: #e6e8ec;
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
        """)

    def carregar_modelos(self):
        """Atualiza a lista de modelos instalados."""

        self.lista_modelos.clear()

        modelos = self.gerenciador.listar_modelos()

        for modelo in modelos:
            nome = modelo["nome"]

            if modelo["ativo"]:
                texto = f"● {nome} — ATIVO"
            else:
                texto = nome

            item = QListWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, nome)

            self.lista_modelos.addItem(item)

        if modelos:
            self.lista_modelos.setCurrentRow(0)
        else:
            self.nome_modelo.setText("Nenhum modelo instalado")
            self.tamanho_modelo.setText("Tamanho: --")
            self.status_modelo.setText("Status: --")

        self.atualizar_botoes()

    def atualizar_detalhes(self, item_atual, item_anterior=None):
        """Apresenta os detalhes do modelo selecionado."""

        if item_atual is None:
            self.nome_modelo.setText("Selecione um modelo")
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
            None
        )

        if modelo is None:
            return

        self.nome_modelo.setText(modelo["nome"])
        self.tamanho_modelo.setText(
            f"Tamanho: {modelo['tamanho_mb']:.2f} MB"
        )

        if modelo["ativo"]:
            self.status_modelo.setText("Status: Modelo ativo")
        else:
            self.status_modelo.setText("Status: Instalado")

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

        self.botao_ativar.setEnabled(not ativo)
        self.botao_remover.setEnabled(not ativo)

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
                "Ele será utilizado na próxima inicialização "
                "do serviço de tradução."
            )

            self.carregar_modelos()

        except (ValueError, FileNotFoundError, OSError) as erro:
            QMessageBox.warning(
                self,
                "Erro ao ativar modelo",
                str(erro)
            )

    def remover_modelo(self):
        """Remove um modelo que não esteja ativo."""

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
            QMessageBox.StandardButton.No
        )

        if resposta != QMessageBox.StandardButton.Yes:
            return

        try:
            self.gerenciador.remover_modelo(nome)

            QMessageBox.information(
                self,
                "Modelo removido",
                f"O modelo {nome} foi removido."
            )

            self.carregar_modelos()

        except (ValueError, FileNotFoundError, OSError) as erro:
            QMessageBox.warning(
                self,
                "Erro ao remover modelo",
                str(erro)
            )