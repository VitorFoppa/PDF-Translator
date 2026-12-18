
from PySide6.QtCore import QObject, Signal, Slot


class PDFTranslatorBridge(QObject):
    """Comunicação entre o PDF.js e a aplicação Python."""

    texto_recebido = Signal(str)
    pagina_atualizada = Signal(int, int)

    # Novo sinal para enviar a página completa à tradução.
    pagina_recebida = Signal(str)

    # Sinal para informar problemas na extração da página.
    erro_pagina = Signal(str)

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

    @Slot(int, int)
    def atualizar_pagina(self, pagina_atual, total_paginas):
        """Recebe a página atual e o total de páginas."""

        self.pagina_atualizada.emit(
            pagina_atual,
            total_paginas
        )
