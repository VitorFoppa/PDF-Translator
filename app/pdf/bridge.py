
from PySide6.QtCore import QObject, Signal, Slot


class PDFTranslatorBridge(QObject):
    """Comunicação entre o PDF.js e a aplicação Python."""

    texto_recebido = Signal(str)
    pagina_atualizada = Signal(int, int)

    # Tradução de página inteira.
    pagina_recebida = Signal(str)
    erro_pagina = Signal(str)

    # OCR convencional.
    ocr_solicitado = Signal(int)

    # OCR estruturado para seleção de texto.
    ocr_estruturado_solicitado = Signal(int)

    @Slot(str)
    def receber_texto_selecionado(self, texto):
        texto = texto.strip()

        if texto:
            self.texto_recebido.emit(texto)

    @Slot(str)
    def receber_pagina_para_traduzir(self, texto):
        texto = texto.strip()

        if texto:
            self.pagina_recebida.emit(texto)
        else:
            self.erro_pagina.emit(
                "Não foi possível extrair texto desta página."
            )

    @Slot(str)
    def receber_erro_pagina(self, mensagem):
        self.erro_pagina.emit(mensagem)

    @Slot(int)
    def solicitar_ocr_pagina(self, numero_pagina):
        if numero_pagina > 0:
            self.ocr_solicitado.emit(numero_pagina)

    @Slot(int)
    def solicitar_ocr_estruturado(self, numero_pagina):
        if numero_pagina > 0:
            self.ocr_estruturado_solicitado.emit(numero_pagina)

    @Slot(int, int)
    def atualizar_pagina(self, pagina_atual, total_paginas):
        self.pagina_atualizada.emit(
            pagina_atual,
            total_paginas,
        )
