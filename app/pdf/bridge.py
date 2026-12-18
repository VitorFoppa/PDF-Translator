
from PySide6.QtCore import QObject, Signal, Slot


class PDFTranslatorBridge(QObject):
    """Comunicação entre o PDF.js e a aplicação Python."""

    texto_recebido = Signal(str)
    pagina_atualizada = Signal(int, int)

    @Slot(str)
    def receber_texto_selecionado(self, texto):
        """Recebe o texto selecionado no documento PDF."""

        texto = texto.strip()

        if texto:
            self.texto_recebido.emit(texto)

    @Slot(int, int)
    def atualizar_pagina(self, pagina_atual, total_paginas):
        """Recebe a página atual e o total de páginas."""

        self.pagina_atualizada.emit(
            pagina_atual,
            total_paginas
        )
