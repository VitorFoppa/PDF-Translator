from PySide6.QtCore import QObject, Signal, Slot


class PDFTranslatorBridge(QObject):
    """Comunicação entre o PDF.js e a aplicação Python."""

    texto_recebido = Signal(str)
    pagina_atualizada = Signal(int, int)

    # Envia o conteúdo completo de uma página para tradução.
    pagina_recebida = Signal(str)

    # Informa problemas na extração de texto.
    erro_pagina = Signal(str)

    # Solicita OCR de uma página sem texto nativo.
    ocr_solicitado = Signal(int)

    @Slot(str)
    def receber_texto_selecionado(self, texto):
        """Recebe o texto selecionado no documento PDF."""

        texto = texto.strip()

        if texto:
            self.texto_recebido.emit(texto)

    @Slot(str)
    def receber_pagina_para_traduzir(self, texto):
        """Recebe o conteúdo completo de uma página."""

        texto = texto.strip()

        if texto:
            self.pagina_recebida.emit(texto)
        else:
            self.erro_pagina.emit(
                "Não foi possível extrair texto desta página."
            )

    @Slot(str)
    def receber_erro_pagina(self, mensagem):
        """Recebe erros durante a extração da página."""

        self.erro_pagina.emit(mensagem)

    @Slot(int)
    def solicitar_ocr_pagina(self, numero_pagina):
        """Solicita o reconhecimento OCR de uma página."""

        if numero_pagina > 0:
            self.ocr_solicitado.emit(numero_pagina)

    @Slot(int, int)
    def atualizar_pagina(self, pagina_atual, total_paginas):
        """Recebe a página atual e o total de páginas."""

        self.pagina_atualizada.emit(
            pagina_atual,
            total_paginas
        )
