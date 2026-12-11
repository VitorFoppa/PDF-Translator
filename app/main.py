
import sys

from PySide6.QtWidgets import QApplication

from app.interface.main_window import MainWindow


def main():
    """Inicializa a aplicação."""

    app = QApplication(sys.argv)

    app.setApplicationName("PDF Translator")
    app.setOrganizationName("PDF Translator")

    janela = MainWindow()
    janela.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
