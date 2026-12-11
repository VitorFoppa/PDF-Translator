
from PySide6.QtCore import QObject, Signal, Slot


class PDFTranslatorBridge(QObject):
    """Faz a comunicação entre PDF.js e Python."""

    texto_recebido = Signal(str)

    @Slot(str)
    def receber_texto_selecionado(self, texto):
        """
        Recebe o texto selecionado no PDF.

        O sinal permite que a janela principal processe
        o conteúdo recebido.
        """

        texto = texto.strip()

        if not texto:
            return

        self.texto_recebido.emit(texto)
