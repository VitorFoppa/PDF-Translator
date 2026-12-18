
import os
import sys

# Configura o QtWebEngine para utilizar renderização por software.
# Deve ser definido antes de inicializar o QApplication.
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (
    "--disable-gpu "
    "--disable-gpu-compositing "
    "--disable-features=VaapiVideoDecoder"
)

os.environ["QT_OPENGL"] = "software"
os.environ["LIBVA_DRIVER_NAME"] = "dummy"

from PySide6.QtCore import Qt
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
