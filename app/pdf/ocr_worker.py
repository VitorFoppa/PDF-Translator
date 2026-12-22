from PySide6.QtCore import QObject, Signal, Slot

from app.pdf.ocr_service import OCRService, OCRServiceError


class OCRWorker(QObject):
    """Executa o reconhecimento OCR em uma thread independente."""

    ocr_concluido = Signal(str, int, str)
    erro_ocorrido = Signal(str, int, str)

    solicitar_ocr = Signal(str, int)

    def __init__(self):
        super().__init__()

        self.servico = OCRService()

        self.solicitar_ocr.connect(self.executar_ocr)

    @Slot(str, int)
    def executar_ocr(self, caminho_pdf, numero_pagina):
        """Reconhece o texto de uma página do PDF."""

        try:
            texto = self.servico.extrair_texto_pagina(
                caminho_pdf,
                numero_pagina,
            )

            texto = texto.strip()

            if not texto:
                raise OCRServiceError(
                    "O OCR não conseguiu reconhecer texto nesta página."
                )

            self.ocr_concluido.emit(
                caminho_pdf,
                numero_pagina,
                texto,
            )

        except Exception as erro:
            self.erro_ocorrido.emit(
                caminho_pdf,
                numero_pagina,
                str(erro),
            )
