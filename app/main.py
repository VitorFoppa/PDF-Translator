
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
)


class PDFTranslator(QMainWindow):
    """Janela principal do PDF Translator."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PDF Translator")
        self.setMinimumSize(1000, 650)

        mensagem = QLabel("PDF Translator - Projeto iniciado")

        mensagem.setStyleSheet("""
            QLabel {
                font-size: 22px;
                padding: 30px;
            }
        """)

        self.setCentralWidget(mensagem)


def main():
    """Inicializa a aplicação."""

    app = QApplication(sys.argv)

    janela = PDFTranslator()
    janela.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
