
from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class TranslationPopup(QDialog):
    """Janela flutuante que apresenta o texto original e a tradução."""

    def __init__(self, texto_original, parent=None):
        super().__init__(parent)

        self.posicao_inicial = QPoint()

        self.setWindowTitle("PDF Translator")
        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
        )
        self.setMinimumSize(360, 300)
        self.resize(400, 360)

        self.criar_interface(texto_original)

    def criar_interface(self, texto_original):
        """Monta os elementos visuais da janela."""

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        # Barra superior.
        barra_titulo = QFrame()
        barra_titulo.setObjectName("barraTitulo")
        barra_titulo.setFixedHeight(42)

        layout_titulo = QHBoxLayout(barra_titulo)
        layout_titulo.setContentsMargins(12, 4, 8, 4)

        titulo = QLabel("PDF Translator")
        titulo.setObjectName("titulo")

        botao_fechar = QPushButton("×")
        botao_fechar.setFixedSize(30, 30)
        botao_fechar.setObjectName("botaoFechar")
        botao_fechar.clicked.connect(self.close)

        layout_titulo.addWidget(titulo)
        layout_titulo.addStretch()
        layout_titulo.addWidget(botao_fechar)

        # Permite arrastar a janela pela barra superior.
        barra_titulo.installEventFilter(self)

        # Conteúdo.
        conteudo = QWidget()
        layout_conteudo = QVBoxLayout(conteudo)
        layout_conteudo.setContentsMargins(14, 12, 14, 14)
        layout_conteudo.setSpacing(8)

        rotulo_original = QLabel("TEXTO ORIGINAL")
        rotulo_original.setObjectName("rotulo")

        self.campo_original = QTextEdit()
        self.campo_original.setPlainText(texto_original)
        self.campo_original.setReadOnly(True)

        rotulo_traducao = QLabel("TRADUÇÃO")
        rotulo_traducao.setObjectName("rotulo")

        self.campo_traducao = QTextEdit()
        self.campo_traducao.setPlaceholderText(
            "A tradução aparecerá aqui."
        )
        self.campo_traducao.setReadOnly(True)

        layout_conteudo.addWidget(rotulo_original)
        layout_conteudo.addWidget(self.campo_original, 1)
        layout_conteudo.addWidget(rotulo_traducao)
        layout_conteudo.addWidget(self.campo_traducao, 1)

        layout_principal.addWidget(barra_titulo)
        layout_principal.addWidget(conteudo)

        self.setStyleSheet("""
            QDialog {
                background-color: #20242b;
                color: #eeeeee;
                border: 1px solid #414854;
                border-radius: 8px;
            }

            #barraTitulo {
                background-color: #292f38;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }

            #titulo {
                color: #ffffff;
                font-weight: bold;
            }

            #rotulo {
                color: #aab4c3;
                font-size: 10px;
                font-weight: bold;
            }

            QTextEdit {
                background-color: #171b21;
                color: #eeeeee;
                border: 1px solid #414854;
                border-radius: 5px;
                padding: 6px;
            }

            #botaoFechar {
                background-color: transparent;
                color: #ffffff;
                border: none;
                font-size: 20px;
            }

            #botaoFechar:hover {
                background-color: #c0392b;
                border-radius: 5px;
            }
        """)

    def eventFilter(self, objeto, evento):
        """Permite mover a janela segurando a barra de título."""

        if evento.type() == QEvent.Type.MouseButtonPress:
            if evento.button() == Qt.MouseButton.LeftButton:
                self.posicao_inicial = (
                    evento.globalPosition().toPoint()
                    - self.frameGeometry().topLeft()
                )
                return True

        elif evento.type() == QEvent.Type.MouseMove:
            if evento.buttons() & Qt.MouseButton.LeftButton:
                nova_posicao = (
                    evento.globalPosition().toPoint()
                    - self.posicao_inicial
                )
                self.move(nova_posicao)
                return True

        return super().eventFilter(objeto, evento)


